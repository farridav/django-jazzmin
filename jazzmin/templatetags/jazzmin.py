from __future__ import annotations

import copy
import itertools
import json
import logging
import pprint
import urllib.parse
from typing import NotRequired, TypedDict

from django.conf import settings
from django.contrib.admin import ListFilter, ModelAdmin
from django.contrib.admin.helpers import AdminForm, Fieldset, InlineAdminFormSet
from django.contrib.admin.models import LogEntry
from django.contrib.admin.sites import all_sites
from django.contrib.admin.utils import flatten
from django.contrib.admin.views.main import PAGE_VAR, ChangeList
from django.contrib.auth import get_user_model
from django.contrib.auth.context_processors import PermWrapper
from django.contrib.auth.models import AbstractUser
from django.core.handlers.wsgi import WSGIRequest
from django.db.models.base import Model
from django.http import HttpRequest
from django.template import Context, Library
from django.template.defaultfilters import capfirst
from django.template.loader import get_template
from django.templatetags.static import static
from django.utils.html import escape
from django.utils.safestring import mark_safe
from django.utils.text import get_text_list, slugify
from django.utils.translation import gettext

from .. import version
from ..settings import (
    CHANGEFORM_TEMPLATES,
    THEMES,
    JsonValue,
    ResolvedSettings,
    TemplateUITweaks,
    clean_ui_builder_tweaks,
    get_settings,
    get_ui_tweaks,
)
from ..utils import (
    MenuItem,
    get_admin_url,
    get_filter_id,
    get_installed_apps,
    has_fieldsets_check,
    make_menu,
    order_with_respect_to,
)

User = get_user_model()
register = Library()
logger = logging.getLogger(__name__)


class SideMenuApp(TypedDict):
    """An app as Django lists it for the side menu and dashboard, with the icon added"""

    name: str
    app_label: str
    app_url: str
    has_module_perms: bool
    models: list[MenuItem]
    icon: NotRequired[str]


class ChangeListHeader(TypedDict, total=False):
    """A column header as Django's change list builds it"""

    text: str
    sortable: bool
    sorted: bool
    ascending: bool
    descending: bool
    class_attrib: str


class ForLoop(TypedDict):
    """The parts of a template's forloop variable that are used"""

    counter0: int


class LogAdded(TypedDict, total=False):
    name: str
    object: str


class LogChanged(LogAdded, total=False):
    fields: list[str] | str


class LogChange(TypedDict, total=False):
    """One entry of a LogEntry's JSON change message"""

    added: LogAdded
    changed: LogChanged
    deleted: LogAdded


class ActionMessage(TypedDict):
    msg: str
    icon: str
    colour: str


def _side_menu_items_for_app(
    app: SideMenuApp,
    app_label: str,
    app_custom_links: list[MenuItem],
    options: ResolvedSettings,
    ordering: list[str],
) -> list[MenuItem]:
    """Build ordered menu items (models + custom links) for one app in the side menu."""
    menu_items: list[MenuItem] = []
    for model in app.get("models", []):
        model_str = "{}.{}".format(app_label, model["object_name"]).lower()
        if model_str in options.get("hide_models", []):
            continue
        model["url"] = model["admin_url"]
        model["model_str"] = model_str
        model["icon"] = options["icons"].get(model_str, options["default_icon_children"])
        menu_items.append(model)

    menu_items.extend(app_custom_links)
    custom_link_names = [x.get("name", "").lower() for x in app_custom_links]
    model_ordering = [x for x in ordering if x.lower().startswith(f"{app_label}.") or x.lower() in custom_link_names]
    if model_ordering:
        menu_items = order_with_respect_to(
            menu_items,
            model_ordering,
            getter=lambda x: x.get("model_str", x.get("name", "").lower()),
        )
    return menu_items


@register.simple_tag(takes_context=True)
def get_side_menu(context: Context, using: str = "available_apps") -> list[SideMenuApp]:
    """
    Get the list of apps and models to render out in the side menu and on the dashboard page

    N.B - Permissions are not checked here, as context["available_apps"] has already been filtered by django
    """
    user = context.get("user")
    if not user:
        return []

    options = get_settings()
    ordering = [x.lower() for x in options.get("order_with_respect_to", [])]
    installed_apps = get_installed_apps()
    available_apps: list[SideMenuApp] = copy.deepcopy(context.get(using) or [])

    for app_label in options.get("custom_links", {}):
        if app_label.lower() not in installed_apps:
            available_apps.append(
                {"name": app_label, "app_label": app_label, "app_url": "#", "has_module_perms": True, "models": []}
            )

    custom_links = {
        app_name: make_menu(user, links, options, allow_appmenus=False, request=context.get("request"))
        for app_name, links in options.get("custom_links", {}).items()
    }

    menu: list[SideMenuApp] = []
    for app in available_apps:
        app_label = app["app_label"]
        if app_label.lower() in options["hide_apps"]:
            continue
        app_custom_links = custom_links.get(app_label, [])
        app["icon"] = options["icons"].get(app_label, options["default_icon_parents"])
        menu_items = _side_menu_items_for_app(app, app_label, app_custom_links, options, ordering)
        if menu_items:
            app["models"] = menu_items
            menu.append(app)

    if ordering:
        apps_order = [x for x in ordering if "." not in x]
        menu = order_with_respect_to(menu, apps_order, getter=lambda x: x["app_label"].lower())

    return menu


@register.simple_tag(takes_context=True)
def get_top_menu(context: Context, user: AbstractUser, admin_site: str = "admin") -> list[MenuItem]:
    """
    Produce the menu for the top nav bar
    """
    options = get_settings()
    return make_menu(
        user,
        options.get("topmenu_links", []),
        options,
        allow_appmenus=True,
        admin_site=admin_site,
        request=context.get("request"),
    )


@register.simple_tag(takes_context=True)
def get_user_menu(context: Context, user: AbstractUser, admin_site: str = "admin") -> list[MenuItem]:
    """
    Produce the menu for the user dropdown
    """
    options = get_settings()
    return make_menu(
        user,
        options.get("usermenu_links", []),
        options,
        allow_appmenus=False,
        admin_site=admin_site,
        request=context.get("request"),
    )


@register.simple_tag
def get_jazzmin_settings(request: WSGIRequest) -> ResolvedSettings:
    """
    Get Jazzmin settings, update any defaults from the request, and return
    """
    settings = get_settings()

    # Admin views set current_app to the serving site's name; fall back to the default site elsewhere
    sites = {x.name: x for x in all_sites}
    admin_site = sites.get(getattr(request, "current_app", None) or "admin") or sites.get("admin")
    if not settings["site_title"]:
        settings["site_title"] = getattr(admin_site, "site_title", None)

    if not settings["site_header"]:
        settings["site_header"] = getattr(admin_site, "site_header", None)

    if not settings["site_brand"]:
        settings["site_brand"] = getattr(admin_site, "site_header", None)

    return settings


@register.simple_tag(takes_context=True)
def get_jazzmin_ui_tweaks(context: Context) -> TemplateUITweaks:
    """
    Return Jazzmin ui tweaks, with any the UI builder has saved for this staff user
    """
    # Inclusion tags (e.g. search_form) get a fresh context that only keeps request as an attribute
    request = context.get("request") or getattr(context, "request", None)
    overrides: JsonValue = None
    if request and request.user.is_staff and getattr(settings, "JAZZMIN_SETTINGS", {}).get("show_ui_builder"):
        try:
            overrides = json.loads(urllib.parse.unquote(request.COOKIES.get("jazzmin_ui_tweaks", "{}")))
        except (ValueError, RecursionError):
            pass
    return get_ui_tweaks(clean_ui_builder_tweaks(overrides))


@register.simple_tag
def get_theme_urls(min_css: str) -> dict[str, str]:
    """
    Each Bootswatch theme's stylesheet URL, for the theme chooser. Built file by file, so hashed static storages
    can find every one
    """
    return {name: static(f"vendor/bootswatch/{name}/bootstrap{min_css}") for name in THEMES if name != "default"}


@register.simple_tag
def get_jazzmin_version() -> str:
    """
    Get the version for this package
    """
    return str(version)


@register.simple_tag
def get_user_avatar(user: AbstractUser) -> str:
    """
    For the given user, try to get the avatar image, which can be one of:

        - ImageField on the user model
        - URLField/Charfield on the model
        - A callable that receives the user instance e.g lambda u: u.profile.image.url
    """
    no_avatar = str(static("vendor/adminlte/img/user2-160x160.jpg"))
    options = get_settings()
    avatar_field_name = options["user_avatar"]

    if not avatar_field_name:
        return no_avatar

    if callable(avatar_field_name):
        return str(avatar_field_name(user))

    # If we find the property directly on the user model (imagefield or URLfield)
    avatar_field = getattr(user, avatar_field_name, None)
    if avatar_field is not None:
        if not avatar_field:
            return no_avatar
        if isinstance(avatar_field, str):
            return avatar_field
        if hasattr(avatar_field, "url"):
            return str(avatar_field.url)
        if callable(avatar_field):
            return str(avatar_field())

    logger.warning("Avatar field must be an ImageField/URLField on the user model, or a callable")

    return no_avatar


@register.simple_tag
def jazzmin_page_url(change_list: ChangeList, page: int) -> str:
    """
    Query string for a page of the change list
    """
    return str(change_list.get_query_string({PAGE_VAR: page}))


@register.simple_tag
def admin_extra_filters(cl: ChangeList) -> dict[str, str]:
    """
    Return the dict of used filters which is not included in list_filters form
    """
    used_parameters = list(itertools.chain(*(s.used_parameters.keys() for s in cl.filter_specs)))
    return {k: v for k, v in cl.params.items() if k not in used_parameters}


@register.simple_tag
def jazzmin_list_filter(cl: ChangeList, spec: ListFilter) -> str:
    """
    Render out our list filter in a dropdown friendly format, for use by filter.html, see original implementation here

    django.contrib.admin.templatetags.admin_list.admin_list_filter

    """
    tpl = get_template(spec.template)
    choices = [dict(choice) for choice in spec.choices(cl)]
    field_key = get_filter_id(spec)
    matched_key = field_key

    for choice in choices:
        qs = choice.get("query_string")
        if not qs or not isinstance(qs, str):
            continue

        value = ""
        matches = {}
        query_parts = urllib.parse.parse_qs(qs[1:])
        for key in query_parts.keys():
            if key == field_key:
                value = query_parts[key][0]
                matched_key = key
            elif key.startswith(field_key + "__") or "__" + field_key + "__" in key:
                value = query_parts[key][0]
                matched_key = key

            if value:
                matches[matched_key] = value

        # Iterate matches, use original as actual values, additional for hidden
        i = 0
        for key, value in matches.items():
            if i == 0:
                choice["name"] = key
                choice["value"] = value
            i += 1

    return tpl.render(
        {"field_name": field_key, "title": getattr(spec, "title", None) or "", "choices": choices, "spec": spec}
    )


@register.simple_tag
def jazzy_admin_url(value: str | type[Model] | Model, admin_site: str = "admin") -> str:
    """
    Get the admin url for a given object
    """
    return str(get_admin_url(value, admin_site=admin_site))


@register.filter
def has_jazzmin_setting(settings: ResolvedSettings, key: str) -> bool:
    return settings.get(key) is not None


@register.filter
def has_fieldsets(adminform: AdminForm) -> bool:
    """
    Do we have fieldsets
    """
    return has_fieldsets_check(adminform)


@register.simple_tag
def get_sections(
    admin_form: AdminForm, inline_admin_formsets: list[InlineAdminFormSet]
) -> list[Fieldset | InlineAdminFormSet]:
    """
    Get and sort all of the sections that need rendering out in a change form
    """
    fieldsets: list[Fieldset | InlineAdminFormSet] = list(admin_form)

    # Make inlines behave like formsets
    for fieldset in inline_admin_formsets:
        setattr(fieldset, "name", capfirst(fieldset.opts.verbose_name_plural))
        setattr(fieldset, "is_inline", True)
        fieldsets.append(fieldset)

    section_order = getattr(admin_form.model_admin, "jazzmin_section_order", None)
    if section_order is not None:
        fieldsets = order_with_respect_to(fieldsets, section_order, getter=lambda x: getattr(x, "name"))

    return fieldsets


@register.filter
def has_errors(section: Fieldset | InlineAdminFormSet) -> bool:
    """
    Whether a change form section (a fieldset or an inline) has validation errors, so its tab can say so
    """
    if isinstance(section, InlineAdminFormSet):
        return bool(section.formset.total_error_count())
    return any(name in section.form.errors for name in flatten(getattr(section, "fields")))


@register.filter
def remove_lang(url: str, language_code: str) -> str:
    """
    Remove the language code from the url, if we have one
    """
    prefix = f"/{language_code}/"
    return url[len(prefix) - 1 :] if url.startswith(prefix) else url


register.filter("pformat", pprint.pformat)


@register.simple_tag
def get_changeform_template(adminform: AdminForm) -> str:
    """
    Go get the correct change form template based on the modeladmin being used,
    the default template, or the overridden one for this modeladmin
    """
    options = get_settings()
    has_fieldsets = has_fieldsets_check(adminform)
    model_admin = adminform.model_admin
    if not isinstance(model_admin, ModelAdmin):
        return CHANGEFORM_TEMPLATES["single"]

    has_inlines = len(model_admin.inlines) > 0
    model = model_admin.model
    model_name = f"{model._meta.app_label}.{model._meta.model_name}".lower()

    changeform_format = options.get("changeform_format", "")
    if model_name in options.get("changeform_format_overrides", {}):
        changeform_format = options["changeform_format_overrides"][model_name]

    if not has_fieldsets and not has_inlines:
        return CHANGEFORM_TEMPLATES["single"]

    if not changeform_format or changeform_format not in CHANGEFORM_TEMPLATES.keys():
        return CHANGEFORM_TEMPLATES["horizontal_tabs"]

    return CHANGEFORM_TEMPLATES[changeform_format]


@register.simple_tag
def sidebar_status(request: HttpRequest) -> str:
    """
    Check if our sidebar is open or closed
    """

    if request.COOKIES.get("jazzy_menu", "") == "closed":
        return "sidebar-collapse"
    return ""


@register.filter
def can_view_self(perms: PermWrapper) -> bool:
    """
    Determines whether a user has sufficient permissions to view its own profile
    """
    view_perm = f"view_{User._meta.model_name}"
    return bool(perms[User._meta.app_label][view_perm])


@register.simple_tag
def header_class(header: ChangeListHeader, forloop: ForLoop) -> str:
    """
    Adds CSS classes to header HTML element depending on its attributes
    """
    classes = []
    sorted, asc, desc = (
        header.get("sorted"),
        header.get("ascending"),
        header.get("descending"),
    )

    is_checkbox_column_conditions = (
        forloop["counter0"] == 0,
        header.get("class_attrib") == ' class="action-checkbox-column"',
    )
    if all(is_checkbox_column_conditions):
        classes.append("djn-checkbox-select-all")

    if not header["sortable"]:
        return " ".join(classes)

    if sorted and asc:
        classes.append("sorting_asc")
    elif sorted and desc:
        classes.append("sorting_desc")
    else:
        classes.append("sorting")

    return " ".join(classes)


@register.filter
def app_is_installed(app: str) -> bool:
    """
    Checks if an app has been installed under INSTALLED_APPS on the project settings
    """
    return app in settings.INSTALLED_APPS


@register.simple_tag
def action_message_to_list(action: LogEntry) -> list[ActionMessage]:  # noqa: C901
    """
    Retrieves a formatted list with all actions taken by a user given a log entry object
    """
    messages: list[ActionMessage] = []

    def added(x: str) -> ActionMessage:
        return {
            "msg": x,
            "icon": "plus-circle",
            "colour": "success",
        }

    def changed(x: str) -> ActionMessage:
        return {
            "msg": x,
            "icon": "edit",
            "colour": "blue",
        }

    def deleted(x: str) -> ActionMessage:
        return {
            "msg": x,
            "icon": "trash",
            "colour": "danger",
        }

    if action.change_message and action.change_message[0] == "[":
        try:
            change_message: list[LogChange] = json.loads(action.change_message)
            for sub_message in change_message:
                if "added" in sub_message:
                    if sub_message["added"]:
                        sub_message["added"]["name"] = gettext(sub_message["added"]["name"])
                        messages.append(added(gettext("Added {name} “{object}”.").format(**sub_message["added"])))
                    else:
                        messages.append(added(gettext("Added.")))

                elif "changed" in sub_message:
                    sub_message["changed"]["fields"] = get_text_list(
                        [gettext(field_name) for field_name in sub_message["changed"]["fields"]],
                        gettext("and"),
                    )
                    if "name" in sub_message["changed"]:
                        sub_message["changed"]["name"] = gettext(sub_message["changed"]["name"])
                        messages.append(
                            changed(gettext("Changed {fields} for {name} “{object}”.").format(**sub_message["changed"]))
                        )
                    else:
                        messages.append(changed(gettext("Changed {fields}.").format(**sub_message["changed"])))

                elif "deleted" in sub_message:
                    sub_message["deleted"]["name"] = gettext(sub_message["deleted"]["name"])
                    messages.append(deleted(gettext("Deleted “{object}”.").format(**sub_message["deleted"])))
        except (ValueError, RecursionError, KeyError, TypeError, AttributeError):
            # Custom log_change() code can write any JSON; show what doesn't fit Django's shape as raw text
            return [changed(action.change_message)]

    return messages if len(messages) else [changed(gettext(action.change_message))]


@register.filter
def style_bold_first_word(message: str) -> str:
    """
    Wraps first word in a message with <strong> HTML element
    """
    message_words = escape(message).split()

    if not len(message_words):
        return ""

    message_words[0] = f"<strong>{message_words[0]}</strong>"

    message = " ".join(list(message_words))

    return mark_safe(message)


@register.filter
def unicode_slugify(message: str) -> str:
    return str(slugify(message, allow_unicode=True))
