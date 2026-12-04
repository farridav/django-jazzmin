"""
What the side, top and user menus are made of, and how they turn into what the templates render.

Entries are plain data, so they can be built in settings before Django's app registry is ready. Anything that doesn't
resolve, or that the user can't see, is dropped when the menu renders.
"""

from __future__ import annotations

import functools
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NotRequired, TypeAlias, TypedDict

from django.apps import apps
from django.utils.text import capfirst

if TYPE_CHECKING:
    from django.contrib.auth.models import AbstractUser
    from django.http import HttpRequest

    from jazzmin.settings import MenuLink, MenuSetting, Settings

from jazzmin.utils import (
    MenuItem,
    get_admin_url,
    get_app_admin_urls,
    get_custom_url,
    get_installed_apps,
    get_model_meta,
    get_view_permissions,
    order_with_respect_to,
)


class AppListModel(TypedDict):
    """A model as Django's AdminSite.get_app_list() lists it"""

    name: str
    object_name: str
    admin_url: str | None
    add_url: str | None
    # Only there when the user can view or change the model
    view_only: NotRequired[bool]


class SideMenuApp(TypedDict):
    """An app as Django's AdminSite.get_app_list() lists it"""

    name: str
    app_label: str
    app_url: str
    has_module_perms: bool
    models: list[AppListModel]
    icon: NotRequired[str]


@dataclass(kw_only=True)
class Entry:
    icon: str | None = None
    # Every permission is needed for the entry to show
    permissions: Sequence[str] = ()
    new_window: bool = False
    # Gets the request, and decides whether the entry shows, on top of its permissions
    is_visible: Callable[[HttpRequest], bool] | None = None


@dataclass
class Link(Entry):
    """A url, or the name of one to reverse"""

    name: str
    url: str


@dataclass
class Model(Entry):
    """A model's change list, as "app_label.model_name". Shows when the user can view or change the model."""

    model: str
    name: str | None = None


@dataclass
class App(Entry):
    """A dropdown of an app's models"""

    app: str
    name: str | None = None


@dataclass
class Group(Entry):
    """A named group of entries. Shows when anything in it does."""

    name: str
    items: list[MenuEntry] = field(default_factory=list)


MenuEntry: TypeAlias = Group | Model | App | Link


def from_link(link: MenuEntry | MenuLink) -> MenuEntry | None:
    """
    The entry for a link in the dict form the menu settings also take. Entries pass straight through.
    """
    if not isinstance(link, dict):
        return link
    entry: MenuEntry
    if "url" in link:
        entry = Link(link.get("name", "unspecified"), link["url"])
    elif "model" in link:
        entry = Model(link["model"])
    elif "app" in link:
        entry = App(link["app"])
    else:
        return None
    entry.icon = link.get("icon")
    entry.permissions = link.get("permissions", ())
    entry.new_window = link.get("new_window", False)
    entry.is_visible = link.get("is_visible")
    return entry


def resolve_menu(setting: MenuSetting, request: HttpRequest | None) -> list[MenuEntry]:
    """
    The entries a menu setting gives for this request, calling it first if it's a function
    """
    if callable(setting):
        if request is None:
            return []
        setting = setting(request)
    return [entry for link in setting if (entry := from_link(link))]


def _order_key(entry: MenuEntry) -> str:
    """What order_with_respect_to matches an entry on: a model's label, or the name of anything else"""
    if isinstance(entry, Model):
        return entry.model.lower()
    if isinstance(entry, App):
        return entry.app.lower()
    return entry.name.lower()


def default_side_menu(app_list: Sequence[SideMenuApp], options: Settings) -> list[Group]:
    """
    One group per app in Django's app list, with hide_apps, hide_models, custom_links, order_with_respect_to and icons
    applied. A custom_links key that isn't an installed app gets a group of its own.
    """
    ordering = [x.lower() for x in options.order_with_respect_to]
    installed_apps = get_installed_apps()
    apps_and_models = [(app["app_label"], app["name"], [m["object_name"] for m in app["models"]]) for app in app_list]
    apps_and_models += [(label, label, []) for label in options.custom_links if label.lower() not in installed_apps]

    groups: list[tuple[str, Group]] = []
    for label, name, object_names in apps_and_models:
        if label.lower() in options.hide_apps:
            continue

        model_strs = [f"{label}.{object_name}".lower() for object_name in object_names]
        models: list[MenuEntry] = [Model(m) for m in model_strs if m not in options.hide_models]
        links = [entry for link in options.custom_links.get(label, []) if (entry := from_link(link))]

        link_keys = {_order_key(entry) for entry in links}
        items_order = [x for x in ordering if x.startswith(f"{label.lower()}.") or x in link_keys]
        items = order_with_respect_to(models + links, items_order, getter=_order_key)

        groups.append((label.lower(), Group(name, items, icon=options.icons.get(label, options.default_icon_parents))))

    apps_order = [x for x in ordering if "." not in x]
    return [group for _, group in order_with_respect_to(groups, apps_order, getter=lambda pair: pair[0])]


def _model_item(
    entry: Model,
    options: Settings,
    admin_site: str,
    known_models: Mapping[str, AppListModel],
    model_permissions: Callable[[], set[str]],
) -> MenuItem | None:
    model_str = entry.model.lower()
    icon = entry.icon or options.icons.get(model_str, options.default_icon_children)
    if model_str in known_models:
        listed = known_models[model_str]
        return {
            "name": entry.name or listed["name"],
            "url": listed["admin_url"],
            "add_url": listed["add_url"],
            "view_only": listed.get("view_only", False),
            "new_window": entry.new_window,
            "icon": icon,
        }
    if model_str not in model_permissions():
        return None
    meta = get_model_meta(entry.model)
    return {
        "name": entry.name or (str(capfirst(meta.verbose_name_plural)) if meta else entry.model),
        "url": get_admin_url(entry.model, admin_site=admin_site),
        "new_window": entry.new_window,
        "icon": icon,
    }


def _app_item(
    entry: App, options: Settings, admin_site: str, model_permissions: Callable[[], set[str]]
) -> MenuItem | None:
    app_models: list[MenuItem] = [
        {"name": child["name"], "url": child["url"], "children": None, "new_window": entry.new_window}
        for child in get_app_admin_urls(entry.app, admin_site=admin_site)
        if child["model"] in model_permissions()
    ]
    if not app_models:
        return None
    return {
        "name": entry.name or str(capfirst(apps.app_configs[entry.app].verbose_name)),
        "url": "#",
        "children": app_models,
        "new_window": entry.new_window,
        "icon": entry.icon or options.icons.get(entry.app, options.default_icon_children),
    }


def render_menu(
    entries: Sequence[MenuEntry],
    user: AbstractUser,
    request: HttpRequest | None,
    options: Settings,
    admin_site: str = "admin",
    known_models: Mapping[str, AppListModel] | None = None,
) -> list[MenuItem]:
    """
    What the templates render for these entries, leaving out anything the user can't see. known_models are Django's
    own listings, keyed on "app_label.model_name", used for models in them instead of looking the model up.
    """
    known_models = known_models or {}
    # Only needed for entries outside Django's app list, so worked out on first use
    model_permissions = functools.cache(lambda: get_view_permissions(user))

    def visible(entry: Entry) -> bool:
        if not all(user.has_perm(perm) for perm in entry.permissions):
            return False
        return entry.is_visible is None or (request is not None and entry.is_visible(request))

    def render(entry: MenuEntry) -> MenuItem | None:
        if not visible(entry):
            return None

        if isinstance(entry, Link):
            return {
                "name": entry.name,
                "url": get_custom_url(entry.url, admin_site=admin_site),
                "children": None,
                "new_window": entry.new_window,
                "icon": entry.icon or options.default_icon_children,
            }

        if isinstance(entry, Model):
            return _model_item(entry, options, admin_site, known_models, model_permissions)

        if isinstance(entry, App):
            return _app_item(entry, options, admin_site, model_permissions)

        children = [item for item in map(render, entry.items) if item]
        if not children:
            return None
        return {
            "name": entry.name,
            "url": "#",
            "children": children,
            "new_window": entry.new_window,
            "icon": entry.icon or options.default_icon_parents,
        }

    return [item for item in map(render, entries) if item]
