from __future__ import annotations

import copy
import logging
import re
from collections.abc import Callable
from typing import TYPE_CHECKING, NotRequired, TypeAlias, TypedDict, cast

from django.conf import settings
from django.utils.text import capfirst

from .utils import get_admin_url, get_model_meta

if TYPE_CHECKING:
    from django.contrib.auth.models import AbstractUser
    from django.http import HttpRequest
    from django.utils.functional import Promise

logger = logging.getLogger(__name__)

JsonValue: TypeAlias = "str | int | float | bool | None | list[JsonValue] | dict[str, JsonValue]"


class MenuLink(TypedDict, total=False):
    """A link in the top, user or side menu: to a url, a model or an app"""

    name: str
    url: str
    model: str
    app: str
    icon: str
    new_window: bool
    permissions: list[str]
    # Gets the request, and decides whether the link shows on top of its permissions
    is_visible: Callable[[HttpRequest], bool]


class SearchModel(TypedDict):
    search_url: str
    search_name: str


class UserSettings(TypedDict, total=False):
    """The JAZZMIN_SETTINGS a project supplies. Every key is optional, and None means use the default"""

    site_title: str | Promise | None
    site_header: str | Promise | None
    site_brand: str | Promise | None
    site_logo: str | None
    login_logo: str | None
    login_logo_dark: str | None
    site_logo_classes: str | None
    site_icon: str | None
    welcome_sign: str | None
    copyright: str | None
    search_model: str | list[str] | None
    user_avatar: str | Callable[[AbstractUser], str] | None
    topmenu_links: list[MenuLink] | None
    usermenu_links: list[MenuLink] | None
    show_sidebar: bool | None
    navigation_expanded: bool | None
    hide_apps: str | list[str] | None
    hide_models: str | list[str] | None
    order_with_respect_to: list[str] | None
    custom_links: dict[str, list[MenuLink]] | None
    icons: dict[str, str] | None
    default_icon_parents: str | None
    default_icon_children: str | None
    related_modal_active: bool | None
    custom_css: str | None
    custom_js: str | None
    use_google_fonts_cdn: bool | None
    show_ui_builder: bool | None
    show_theme_chooser: bool | None
    changeform_format: str | None
    changeform_format_overrides: dict[str, str] | None
    language_chooser: bool | None


class ResolvedSettings(TypedDict):
    """JAZZMIN_SETTINGS once the defaults are merged in"""

    site_title: str | Promise | None
    site_header: str | Promise | None
    site_brand: str | Promise | None
    site_logo: str
    login_logo: str | None
    login_logo_dark: str | None
    site_logo_classes: str
    site_icon: str | None
    welcome_sign: str
    copyright: str
    search_model: str | list[str] | None
    user_avatar: str | Callable[[AbstractUser], str] | None
    topmenu_links: list[MenuLink]
    usermenu_links: list[MenuLink]
    show_sidebar: bool
    navigation_expanded: bool
    hide_apps: str | list[str]
    hide_models: str | list[str]
    order_with_respect_to: list[str]
    custom_links: dict[str, list[MenuLink]]
    icons: dict[str, str]
    default_icon_parents: str
    default_icon_children: str
    related_modal_active: bool
    custom_css: str | None
    custom_js: str | None
    use_google_fonts_cdn: bool
    show_ui_builder: bool
    show_theme_chooser: bool
    changeform_format: str
    changeform_format_overrides: dict[str, str]
    language_chooser: bool
    search_models_parsed: NotRequired[list[SearchModel]]


class ButtonClasses(TypedDict, total=False):
    primary: str
    secondary: str
    info: str
    warning: str
    danger: str
    success: str


class UserUITweaks(TypedDict, total=False):
    """The JAZZMIN_UI_TWEAKS a project supplies, every key is optional"""

    navbar_small_text: bool
    footer_small_text: bool
    body_small_text: bool
    brand_small_text: bool
    brand_colour: str | bool
    accent: str
    navbar: str
    no_navbar_border: bool
    navbar_fixed: bool
    footer_fixed: bool
    actions_sticky_top: bool
    sidebar: str
    sidebar_nav_small_text: bool
    sidebar_nav_child_indent: bool
    sidebar_nav_compact_style: bool
    theme: str
    default_theme_mode: str
    button_classes: ButtonClasses
    # Removed tweaks, still read so they can be warned about
    dark_mode_theme: str
    layout_boxed: bool
    sidebar_disable_expand: bool
    sidebar_nav_legacy_style: bool
    sidebar_nav_flat_style: bool


class UITweaks(TypedDict):
    """JAZZMIN_UI_TWEAKS once the defaults are merged in"""

    navbar_small_text: bool
    footer_small_text: bool
    body_small_text: bool
    brand_small_text: bool
    brand_colour: str | bool
    accent: str
    navbar: str
    no_navbar_border: bool
    navbar_fixed: bool
    footer_fixed: bool
    actions_sticky_top: bool
    sidebar: str
    sidebar_nav_small_text: bool
    sidebar_nav_child_indent: bool
    sidebar_nav_compact_style: bool
    theme: str
    default_theme_mode: str
    button_classes: ButtonClasses
    dark_mode_theme: NotRequired[str]
    layout_boxed: NotRequired[bool]
    sidebar_disable_expand: NotRequired[bool]
    sidebar_nav_legacy_style: NotRequired[bool]
    sidebar_nav_flat_style: NotRequired[bool]


class ThemeName(TypedDict):
    name: str


class TemplateUITweaks(TypedDict):
    """The UI tweaks as the templates use them, with the AdminLTE 3 classes translated"""

    raw: UITweaks
    theme: ThemeName
    default_theme_mode: str
    accent: str
    sidebar_theme: str
    sidebar_style: str
    navbar_theme: str
    navbar_classes: str
    body_classes: str
    actions_classes: str
    sidebar_list_classes: str
    brand_classes: str
    brand_theme: str
    footer_classes: str
    button_classes: ButtonClasses
    theme_list: list[str]
    colours: list[str]


DEFAULT_SETTINGS: ResolvedSettings = {
    # title of the window (Will default to current_admin_site.site_title)
    "site_title": None,
    # Title on the login screen (19 chars max) (will default to current_admin_site.site_header)
    "site_header": None,
    # Title on the brand (19 chars max) (will default to current_admin_site.site_header)
    "site_brand": None,
    # Relative path to logo for your site, used for brand on top left (must be present in static files)
    "site_logo": "vendor/adminlte/img/AdminLTELogo.png",
    # Relative path to logo for your site, used for login logo (must be present in static files. Defaults to site_logo)
    "login_logo": None,
    # Logo to use when data-bs-theme is dark (must be present in static files. Defaults to login_logo)
    "login_logo_dark": None,
    # CSS classes that are applied to the logo
    "site_logo_classes": "rounded-circle",
    # Relative path to a favicon for your site, will default to site_logo if absent (ideally 32x32 px)
    "site_icon": None,
    # Welcome text on the login screen
    "welcome_sign": "Welcome",
    # Copyright on the footer
    "copyright": "",
    # The model admin to search from the search bar, search bar omitted if excluded
    "search_model": None,
    # Field name on user model that contains avatar ImageField/URLField/Charfield or a callable that receives the user
    "user_avatar": None,
    ############
    # Top Menu #
    ############
    # Links to put along the nav bar
    "topmenu_links": [],
    #############
    # User Menu #
    #############
    # Additional links to include in the user menu on the top right ('app' url type is not allowed)
    "usermenu_links": [],
    #############
    # Side Menu #
    #############
    # Whether to display the side menu
    "show_sidebar": True,
    # Whether to aut expand the menu
    "navigation_expanded": True,
    # Hide these apps when generating side menu e.g (auth)
    "hide_apps": [],
    # Hide these models when generating side menu (e.g auth.user)
    "hide_models": [],
    # List of apps to base side menu ordering off of
    "order_with_respect_to": [],
    # Custom links to append to side menu app groups, keyed on lower case app label
    # or makes a new group if the given app label doesnt exist in installed apps
    "custom_links": {},
    # Custom icons for side menu apps/models, from the free Font Awesome 7 set: https://fontawesome.com/search?ic=free
    "icons": {"auth": "fas fa-users-cog", "auth.user": "fas fa-user", "auth.Group": "fas fa-users"},
    # Icons that are used when one is not manually specified
    "default_icon_parents": "fas fa-chevron-circle-right",
    "default_icon_children": "fas fa-circle",
    #################
    # Related Modal #
    #################
    # Activate Bootstrap modal
    "related_modal_active": False,
    #############
    # UI Tweaks #
    #############
    # Relative paths to custom CSS/JS scripts (must be present in static files)
    "custom_css": None,
    "custom_js": None,
    # Whether to link font from fonts.googleapis.com (use custom_css to supply font otherwise)
    "use_google_fonts_cdn": True,
    # Whether to show the UI customizer on the sidebar
    "show_ui_builder": False,
    # Whether to show the theme chooser dropdown in the top navbar
    "show_theme_chooser": False,
    ###############
    # Change view #
    ###############
    # Render out the change view as a single form, or in tabs, current options are
    # - single
    # - horizontal_tabs (default)
    # - vertical_tabs
    # - collapsible
    # - carousel
    "changeform_format": "horizontal_tabs",
    # override change forms on a per modeladmin basis
    "changeform_format_overrides": {},
    # Add a language dropdown into the admin
    "language_chooser": False,
}

#######################################
# Currently available UI tweaks       #
# Use the UI builder to generate this #
#######################################

DEFAULT_UI_TWEAKS: UITweaks = {
    # Small text on the top navbar
    "navbar_small_text": False,
    # Small text on the footer
    "footer_small_text": False,
    # Small text everywhere
    "body_small_text": False,
    # Small text on the brand/logo
    "brand_small_text": False,
    # brand/logo background colour
    "brand_colour": False,
    # Primary colour for links and buttons, from the AdminLTE 3 palette (accent-teal, accent-navy, accent-olive...)
    "accent": "accent-primary",
    # topmenu colour
    "navbar": "navbar-white navbar-light",
    # topmenu border
    "no_navbar_border": False,
    # Make the top navbar sticky, keeping it in view as you scroll
    "navbar_fixed": False,
    # Make the footer sticky, keeping it in view all the time
    "footer_fixed": False,
    # Keep the change form's save buttons in view as you scroll
    "actions_sticky_top": False,
    # sidemenu colour
    "sidebar": "sidebar-dark-primary",
    # sidemenu small text
    "sidebar_nav_small_text": False,
    # Indent child menu items on sidebar
    "sidebar_nav_child_indent": False,
    # Use a compact sidebar
    "sidebar_nav_compact_style": False,
    # Bootstrap theme to use (default, or from bootswatch, see THEMES below)
    "theme": "default",
    # Default color scheme: "light", "dark", or "auto" (follow prefers-color-scheme).
    # Any theme can be shown in light or dark via data-bs-theme on the html element.
    "default_theme_mode": "light",
    # The classes/styles to use with buttons
    "button_classes": {
        "primary": "btn-primary",
        "secondary": "btn-secondary",
        "info": "btn-info",
        "warning": "btn-warning",
        "danger": "btn-danger",
        "success": "btn-success",
    },
}

# default brite cerulean cosmo cyborg darkly flatly journal litera lumen lux materia minty morph pulse quartz sandstone
#  simplex sketchy slate solar spacelab superhero united vapor yeti zephyr
THEMES = [
    # light themes
    # Bootstrap as bundled in AdminLTE, so there is no stylesheet to add
    "default",
    "brite",
    "cerulean",
    "cosmo",
    "flatly",
    "journal",
    "litera",
    "lumen",
    "lux",
    "materia",
    "minty",
    "morph",
    "pulse",
    "sandstone",
    "simplex",
    "sketchy",
    "spacelab",
    "united",
    "yeti",
    "zephyr",
    "darkly",
    "cyborg",
    "slate",
    "solar",
    "superhero",
    "vapor",
]

CHANGEFORM_TEMPLATES = {
    "single": "jazzmin/includes/single.html",
    "carousel": "jazzmin/includes/carousel.html",
    "collapsible": "jazzmin/includes/collapsible.html",
    "horizontal_tabs": "jazzmin/includes/horizontal_tabs.html",
    "vertical_tabs": "jazzmin/includes/vertical_tabs.html",
}


def get_search_model_string(search_model: str) -> str:
    """
    Get a search model string for reversing an admin url.

    Ensure the model name is lower cased but remain the app name untouched.
    """

    app, model_name = search_model.split(".")
    return f"{app}.{model_name.lower()}"


def get_settings() -> ResolvedSettings:
    user_settings: UserSettings = getattr(settings, "JAZZMIN_SETTINGS", UserSettings())
    # A key set to None falls back to its default. Merging keys chosen at runtime is something a TypedDict can't
    # express, so the merge is a plain dict that is known to match the resolved shape
    merged = {**copy.deepcopy(DEFAULT_SETTINGS), **{x: y for x, y in user_settings.items() if y is not None}}
    jazzmin_settings = cast(ResolvedSettings, merged)

    # Extract search model configuration from search_model setting
    search_models = jazzmin_settings["search_model"]
    if search_models:
        if not isinstance(search_models, list):
            search_models = [search_models]
        jazzmin_settings["search_model"] = search_models

        jazzmin_settings["search_models_parsed"] = []
        for search_model in search_models:
            model_meta = get_model_meta(search_model)
            if model_meta:
                search_name = str(capfirst(model_meta.verbose_name_plural))
            else:
                search_name = search_model.split(".")[-1] + "s"
            jazzmin_settings["search_models_parsed"].append(
                {"search_url": get_admin_url(get_search_model_string(search_model)), "search_name": search_name}
            )

    # Deal with single strings in hide_apps/hide_models and make sure we lower case 'em
    hide_apps = jazzmin_settings["hide_apps"]
    if isinstance(hide_apps, str):
        hide_apps = [hide_apps]
    jazzmin_settings["hide_apps"] = [x.lower() for x in hide_apps]

    hide_models = jazzmin_settings["hide_models"]
    if isinstance(hide_models, str):
        hide_models = [hide_models]
    jazzmin_settings["hide_models"] = [x.lower() for x in hide_models]

    # Ensure icon model names and classes are lower case
    jazzmin_settings["icons"] = {x.lower(): y.lower() for x, y in jazzmin_settings["icons"].items()}

    # img-circle is Bootstrap 4; rounded-circle is its Bootstrap 5 name
    jazzmin_settings["site_logo_classes"] = jazzmin_settings["site_logo_classes"].replace(
        "img-circle", "rounded-circle"
    )

    # Default the site icon using the site logo
    jazzmin_settings["site_icon"] = jazzmin_settings["site_icon"] or jazzmin_settings["site_logo"]

    # Default the login logo using the site logo
    jazzmin_settings["login_logo"] = jazzmin_settings["login_logo"] or jazzmin_settings["site_logo"]

    # Default the login logo dark using the login logo
    jazzmin_settings["login_logo_dark"] = jazzmin_settings["login_logo_dark"] or jazzmin_settings["login_logo"]

    # ensure all model names are lower cased
    jazzmin_settings["changeform_format_overrides"] = {
        x.lower(): y.lower() for x, y in jazzmin_settings["changeform_format_overrides"].items()
    }

    return jazzmin_settings


def get_ui_tweaks(overrides: UserUITweaks | None = None) -> TemplateUITweaks:
    user_tweaks: UserUITweaks = getattr(settings, "JAZZMIN_UI_TWEAKS", UserUITweaks())
    raw_tweaks: UITweaks = {**copy.deepcopy(DEFAULT_UI_TWEAKS), **user_tweaks, **(overrides or {})}
    enabled = {x: y for x, y in raw_tweaks.items() if isinstance(y, str | bool) and y not in (None, "", False)}

    # Backward compatibility: dark_mode_theme is removed; use default_theme_mode instead
    if "dark_mode_theme" in user_tweaks and "default_theme_mode" not in user_tweaks:
        raw_tweaks["default_theme_mode"] = "auto"
        enabled["default_theme_mode"] = "auto"
        logger.warning(
            "JAZZMIN_UI_TWEAKS['dark_mode_theme'] is deprecated and ignored. "
            "Use default_theme_mode='auto' (or 'light'/'dark') instead. "
            "All themes now support light/dark via data-bs-theme."
        )
    raw_tweaks.pop("dark_mode_theme", None)
    enabled.pop("dark_mode_theme", None)

    for key in ("layout_boxed", "sidebar_disable_expand", "sidebar_nav_legacy_style", "sidebar_nav_flat_style"):
        if enabled.pop(key, None):
            logger.warning(f"JAZZMIN_UI_TWEAKS['{key}'] has no AdminLTE 4 equivalent and is ignored")

    bool_map = {
        "navbar_small_text": "text-sm",
        "footer_small_text": "text-sm",
        "body_small_text": "text-sm",
        "brand_small_text": "text-sm",
        "sidebar_nav_small_text": "text-sm",
        "no_navbar_border": "border-bottom-0",
        "sidebar_nav_child_indent": "nav-indent",
        "sidebar_nav_compact_style": "nav-compact",
        "navbar_fixed": "fixed-header",
        "footer_fixed": "fixed-footer",
        "actions_sticky_top": "sticky-top",
    }

    for key, value in bool_map.items():
        if key in enabled:
            enabled[key] = value

    tweaks = {x: y for x, y in enabled.items() if isinstance(y, str)}

    navbar_classes, navbar_theme = _translate_navbar(tweaks.get("navbar", ""))
    sidebar_theme, sidebar_style = _translate_sidebar(tweaks.get("sidebar", ""))
    tweaks["navbar"] = navbar_classes
    tweaks["brand_colour"], brand_theme = _translate_navbar(tweaks.get("brand_colour", ""))

    def classes(*args: str) -> str:
        return " ".join([tweaks.get(arg, "") for arg in args]).strip()

    theme = tweaks["theme"]
    if theme not in THEMES:
        logger.warning(f"{theme} not found in {THEMES}, using default")
        theme = "default"

    default_theme_mode = tweaks.get("default_theme_mode", "light")
    if default_theme_mode not in THEME_MODES:
        logger.warning("default_theme_mode must be light, dark, or auto; using light")
        default_theme_mode = "light"

    theme_body_classes = f" theme-{theme}"

    ret: TemplateUITweaks = {
        "raw": raw_tweaks,
        "theme": {"name": theme},
        "default_theme_mode": default_theme_mode,
        "accent": _translate_accent(tweaks.get("accent", "")),
        "sidebar_theme": sidebar_theme,
        "sidebar_style": sidebar_style,
        "navbar_theme": navbar_theme,
        "navbar_classes": classes("navbar", "no_navbar_border", "navbar_small_text"),
        "body_classes": classes("body_small_text", "navbar_fixed", "footer_fixed") + theme_body_classes,
        "actions_classes": classes("actions_sticky_top"),
        "sidebar_list_classes": classes(
            "sidebar_nav_small_text",
            "sidebar_nav_child_indent",
            "sidebar_nav_compact_style",
        ),
        "brand_classes": classes("brand_small_text", "brand_colour"),
        "brand_theme": brand_theme,
        "footer_classes": classes("footer_small_text"),
        "button_classes": raw_tweaks["button_classes"],
        "theme_list": THEMES,
        "colours": COLOURS,
    }

    return ret


# AdminLTE 3's palette, as offered by the UI builder
COLOURS = [
    "primary",
    "secondary",
    "info",
    "success",
    "warning",
    "danger",
    "dark",
    "light",
    "navy",
    "lightblue",
    "indigo",
    "purple",
    "fuchsia",
    "pink",
    "maroon",
    "red",
    "orange",
    "yellow",
    "lime",
    "olive",
    "green",
    "teal",
    "cyan",
    "gray",
]


THEME_MODES = ("light", "dark", "auto")

BOOLEAN_TWEAKS = {key for key, value in DEFAULT_UI_TWEAKS.items() if isinstance(value, bool)}

# Every value the UI builder can offer, so its cookie can be checked against them
UI_BUILDER_CHOICES: dict[str, set[str | bool]] = {
    "theme": set(THEMES),
    "default_theme_mode": set(THEME_MODES),
    "accent": {f"accent-{c}" for c in COLOURS},
    "navbar": {"navbar-white navbar-light", *(f"navbar-{c}" for c in COLOURS)},
    "sidebar": {f"sidebar-{mode}-{c}" for mode in ("dark", "light") for c in COLOURS},
    "brand_colour": {False, *(f"navbar-{c}" for c in COLOURS)},
}


def clean_ui_builder_tweaks(overrides: JsonValue) -> UserUITweaks:
    """
    Keep only the UI builder's own choices from its cookie. The cookie is user input, so anything the builder
    couldn't have produced is dropped rather than rendered.
    """
    if not isinstance(overrides, dict):
        return {}
    cleaned: dict[str, str | bool | dict[str, str]] = {}
    for key, value in overrides.items():
        if not isinstance(value, str | bool):
            continue
        if key in UI_BUILDER_CHOICES and value in UI_BUILDER_CHOICES[key]:
            cleaned[key] = value
        elif key in BOOLEAN_TWEAKS and isinstance(value, bool):
            cleaned[key] = value
    buttons = overrides.get("button_classes")
    if isinstance(buttons, dict):
        defaults = {k: v for k, v in DEFAULT_UI_TWEAKS["button_classes"].items() if isinstance(v, str)}
        cleaned["button_classes"] = {
            **defaults,
            **{
                k: v
                for k, v in buttons.items()
                if isinstance(v, str) and k in defaults and v in (f"btn-{k}", f"btn-outline-{k}")
            },
        }
    # Only the builder's own keys got through, but a TypedDict can't be built from keys chosen at runtime
    return cast(UserUITweaks, cleaned)


# AdminLTE 3 colour names whose text needs to be dark rather than white
LIGHT_COLOURS = {"light", "white", "warning", "yellow", "lime"}


def _translate_navbar(value: str) -> tuple[str, str]:
    """
    Turn AdminLTE 3 navbar classes (navbar-dark navbar-primary) into Bootstrap 5 classes and a data-bs-theme
    value, so text contrasts with the colour. White/light without a colour follows the colour mode.
    """
    classes, theme, colour = [], "", ""
    for token in value.split():
        if token == "navbar-dark":
            theme = "dark"
        elif token in ("navbar-light", "navbar-white"):
            theme = theme or "light"
        elif token.startswith("navbar-"):
            colour = token.removeprefix("navbar-")
            classes.append("bg-" + colour)
        else:
            classes.append(token)
    if not colour:
        theme = "dark" if theme == "dark" else ""
    elif not theme:
        theme = "light" if colour in LIGHT_COLOURS else "dark"
    return " ".join(classes), theme


def _translate_sidebar(value: str) -> tuple[str, str]:
    """
    Turn an AdminLTE 3 sidebar class (sidebar-dark-primary) into a data-bs-theme value and the CSS variables
    that colour the active menu item. A light sidebar follows the colour mode.
    """
    match = re.fullmatch(r"sidebar-(dark|light)-(\w+)", value)
    theme, colour = match.groups() if match else ("dark", "")
    text = "#1f2d3d" if colour in LIGHT_COLOURS else "#fff"
    style = (
        f"--lte-sidebar-menu-active-bg: var(--bs-{colour}); --lte-sidebar-menu-active-color: {text};" if colour else ""
    )
    return ("dark" if theme == "dark" else ""), style


def _translate_accent(value: str) -> str:
    """
    Turn an AdminLTE 3 accent class (accent-teal) into AdminLTE 4's data-lte-primary value, which makes that colour
    Bootstrap's primary. accent-primary is the default, so needs nothing.
    """
    colour = value.removeprefix("accent-")
    return "" if colour in ("", "primary") else colour
