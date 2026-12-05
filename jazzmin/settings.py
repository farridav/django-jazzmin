"""
Jazzmin's settings: JAZZMIN_SETTINGS and JAZZMIN_UI_TWEAKS, given as a Settings / UITweaks instance or as a dict of
the same names. Settings files import this before Django is set up, so nothing here touches the app registry at
import time.
"""

from __future__ import annotations

import dataclasses
import logging
import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, TypeAlias, TypedDict, TypeVar

from django.conf import settings
from django.utils.text import capfirst

from .utils import get_admin_url, get_model_meta

if TYPE_CHECKING:
    from django.contrib.auth.models import AbstractUser
    from django.http import HttpRequest
    from django.utils.functional import Promise

    from .menu import MenuEntry

logger = logging.getLogger(__name__)

JsonValue: TypeAlias = "str | int | float | bool | None | list[JsonValue] | dict[str, JsonValue]"


class MenuLink(TypedDict, total=False):
    """A link in the top, user or side menu, in dict form: to a url, a model or an app"""

    name: str
    url: str
    model: str
    app: str
    icon: str
    new_window: bool
    permissions: list[str]
    # Gets the request, and decides whether the link shows on top of its permissions
    is_visible: Callable[[HttpRequest], bool]


MenuSetting: TypeAlias = "Sequence[MenuEntry | MenuLink] | Callable[[HttpRequest], Sequence[MenuEntry | MenuLink]]"


class SearchModel(TypedDict):
    search_url: str
    search_name: str


@dataclass
class Settings:
    """JAZZMIN_SETTINGS. Every field is optional."""

    # title of the window (Will default to current_admin_site.site_title)
    site_title: str | Promise | None = None
    # Title on the login screen (19 chars max) (will default to current_admin_site.site_header)
    site_header: str | Promise | None = None
    # Title on the brand (19 chars max) (will default to current_admin_site.site_header)
    site_brand: str | Promise | None = None
    # Relative path to logo for your site, used for brand on top left (must be present in static files)
    site_logo: str = "vendor/adminlte/img/AdminLTELogo.png"
    # Relative path to logo for your site, used for login logo (must be present in static files. Defaults to site_logo)
    login_logo: str | None = None
    # Logo to use when data-bs-theme is dark (must be present in static files. Defaults to login_logo)
    login_logo_dark: str | None = None
    # CSS classes that are applied to the logo
    site_logo_classes: str = "rounded-circle"
    # Relative path to a favicon for your site, will default to site_logo if absent (ideally 32x32 px)
    site_icon: str | None = None
    # Welcome text on the login screen
    welcome_sign: str | Promise = "Welcome"
    # Copyright on the footer
    copyright: str = ""
    # The model admin to search from the search bar, search bar omitted if excluded
    search_model: str | list[str] | None = None
    # Field name on user model that contains avatar ImageField/URLField/Charfield or a callable that receives the user
    user_avatar: str | Callable[[AbstractUser], str] | None = None
    ############
    # Top Menu #
    ############
    # Links to put along the nav bar
    topmenu_links: MenuSetting = field(default_factory=list)
    #############
    # User Menu #
    #############
    # Additional links to include in the user menu on the top right
    usermenu_links: MenuSetting = field(default_factory=list)
    #############
    # Side Menu #
    #############
    # Replaces the whole side menu, and the dashboard with it. Leave unset to build it from your apps and models
    side_menu: MenuSetting | None = None
    # Whether to display the side menu
    show_sidebar: bool = True
    # Whether to aut expand the menu
    navigation_expanded: bool = True
    # Hide these apps when generating side menu e.g (auth)
    hide_apps: str | list[str] = field(default_factory=list)
    # Hide these models when generating side menu (e.g auth.user)
    hide_models: str | list[str] = field(default_factory=list)
    # List of apps to base side menu ordering off of
    order_with_respect_to: list[str] = field(default_factory=list)
    # Custom links to append to side menu app groups, keyed on lower case app label
    # or makes a new group if the given app label doesnt exist in installed apps
    custom_links: Mapping[str, Sequence[MenuEntry | MenuLink]] = field(default_factory=dict)
    # Custom icons for side menu apps/models, from the free Font Awesome 7 set: https://fontawesome.com/search?ic=free
    icons: dict[str, str] = field(
        default_factory=lambda: {"auth": "fas fa-users-cog", "auth.user": "fas fa-user", "auth.Group": "fas fa-users"}
    )
    # Icons that are used when one is not manually specified
    default_icon_parents: str = "fas fa-chevron-circle-right"
    default_icon_children: str = "far fa-circle"
    #############
    # Dashboard #
    #############
    # Models to show record counts for along the top of the dashboard (e.g ["books.book", "auth.user"])
    dashboard_counts: list[str] = field(default_factory=list)
    #################
    # Related Modal #
    #################
    # Activate Bootstrap modal
    related_modal_active: bool = False
    #############
    # UI Tweaks #
    #############
    # Relative paths to custom CSS/JS scripts (must be present in static files)
    custom_css: str | None = None
    custom_js: str | None = None
    # Whether to link font from fonts.googleapis.com (use custom_css to supply font otherwise)
    use_google_fonts_cdn: bool = False
    # Whether to show the UI customizer on the sidebar
    show_ui_builder: bool = False
    # Whether to show the theme chooser dropdown in the top navbar
    show_theme_chooser: bool = False
    ###############
    # Change view #
    ###############
    # Render out the change view as a single form, or in tabs, current options are
    # - single
    # - horizontal_tabs (default)
    # - vertical_tabs
    # - collapsible
    # - carousel
    changeform_format: str = "horizontal_tabs"
    # override change forms on a per modeladmin basis
    changeform_format_overrides: dict[str, str] = field(default_factory=dict)
    # Add a language dropdown into the admin
    language_chooser: bool = False

    @property
    def search_models_parsed(self) -> list[SearchModel]:
        parsed: list[SearchModel] = []
        for search_model in self.search_model or []:
            model_meta = get_model_meta(search_model)
            if model_meta:
                search_name = str(capfirst(model_meta.verbose_name_plural))
            else:
                search_name = search_model.split(".")[-1] + "s"
            parsed.append(
                {"search_url": get_admin_url(get_search_model_string(search_model)), "search_name": search_name}
            )
        return parsed


class ButtonClasses(TypedDict, total=False):
    primary: str
    secondary: str
    info: str
    warning: str
    danger: str
    success: str


def _default_button_classes() -> ButtonClasses:
    return {
        "primary": "btn-primary",
        "secondary": "btn-secondary",
        "info": "btn-info",
        "warning": "btn-warning",
        "danger": "btn-danger",
        "success": "btn-success",
    }


#######################################
# Currently available UI tweaks       #
# Use the UI builder to generate this #
#######################################


@dataclass
class UITweaks:
    """JAZZMIN_UI_TWEAKS. Every field is optional."""

    # Small text on the top navbar
    navbar_small_text: bool = False
    # Small text on the footer
    footer_small_text: bool = False
    # Small text everywhere
    body_small_text: bool = False
    # Small text on the brand/logo
    brand_small_text: bool = False
    # brand/logo background colour
    brand_colour: str | bool = False
    # Primary colour for links and buttons, from the AdminLTE 3 palette (accent-teal, accent-navy, accent-olive...)
    accent: str = "accent-primary"
    # topmenu colour
    navbar: str = "navbar-white navbar-light"
    # topmenu border
    no_navbar_border: bool = False
    # Make the top navbar sticky, keeping it in view as you scroll
    navbar_fixed: bool = False
    # Make the footer sticky, keeping it in view all the time
    footer_fixed: bool = False
    # Keep the change form's save buttons in view as you scroll
    actions_sticky_top: bool = False
    # sidemenu colour
    sidebar: str = "sidebar-dark-primary"
    # sidemenu small text
    sidebar_nav_small_text: bool = False
    # Indent child menu items on sidebar
    sidebar_nav_child_indent: bool = False
    # Use a compact sidebar
    sidebar_nav_compact_style: bool = False
    # Denser layout: AdminLTE's compact mode, with a 14px base font rather than 16px
    compact_mode: bool = False
    # Bootstrap theme to use (default, or from bootswatch, see THEMES below)
    theme: str = "default"
    # Default color scheme: "light", "dark", or "auto" (follow prefers-color-scheme).
    # Light themes can be shown in light or dark; the dark Bootswatch themes (DARK_THEMES) are always dark.
    default_theme_mode: str = "light"
    # The classes/styles to use with buttons
    button_classes: ButtonClasses = field(default_factory=_default_button_classes)
    # Removed tweaks, still read so they can be warned about
    dark_mode_theme: str | None = None
    layout_boxed: bool | None = None
    sidebar_disable_expand: bool | None = None
    sidebar_nav_legacy_style: bool | None = None
    sidebar_nav_flat_style: bool | None = None


# The UI builder's choices from its cookie, keyed on UITweaks field names
UIBuilderTweaks: TypeAlias = "dict[str, str | bool | dict[str, str]]"

S = TypeVar("S", Settings, UITweaks)


class ThemeName(TypedDict):
    name: str
    # A dark design, shown in dark mode only
    dark: bool


class TemplateUITweaks(TypedDict):
    """The UI tweaks as the templates use them, with the AdminLTE 3 classes translated"""

    # The tweaks as set, for the UI builder to show and start from
    raw: dict[str, JsonValue]
    theme: ThemeName
    default_theme_mode: str
    accent: str
    sidebar_theme: str
    sidebar_active_class: str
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
    # dark themes, see DARK_THEMES
    "darkly",
    "cyborg",
    "slate",
    "solar",
    "superhero",
    "vapor",
]

# Bootswatch's dark designs only set dark colours for light mode, so in light mode AdminLTE's light surfaces show
# through; jazzmin always shows them in dark mode
DARK_THEMES = {"darkly", "cyborg", "slate", "solar", "superhero", "vapor"}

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


def _from_setting(cls: type[S], name: str) -> S:
    """
    The named Django setting as an instance of cls. A dict keeps only the keys cls has (the jazzmin.W002 check reports
    the others), and a key set to None means use the default.
    """
    configured = getattr(settings, name, None)
    if isinstance(configured, cls):
        return dataclasses.replace(configured)
    known = {f.name for f in dataclasses.fields(cls)}
    return cls(**{x: y for x, y in (configured or {}).items() if x in known and y is not None})


def _lower_list(value: str | list[str]) -> list[str]:
    return [x.lower() for x in ([value] if isinstance(value, str) else value)]


def get_settings() -> Settings:
    """
    JAZZMIN_SETTINGS with older forms normalised (a single string for hide_apps, Bootstrap 4 logo classes) and the
    logos and icon defaulted from site_logo
    """
    resolved = _from_setting(Settings, "JAZZMIN_SETTINGS")
    if isinstance(resolved.search_model, str):
        resolved.search_model = [resolved.search_model]
    resolved.hide_apps = _lower_list(resolved.hide_apps)
    resolved.hide_models = _lower_list(resolved.hide_models)
    resolved.dashboard_counts = _lower_list(resolved.dashboard_counts)
    resolved.icons = {x.lower(): y.lower() for x, y in resolved.icons.items()}
    # img-circle is Bootstrap 4; rounded-circle is its Bootstrap 5 name
    resolved.site_logo_classes = resolved.site_logo_classes.replace("img-circle", "rounded-circle")
    resolved.site_icon = resolved.site_icon or resolved.site_logo
    resolved.login_logo = resolved.login_logo or resolved.site_logo
    resolved.login_logo_dark = resolved.login_logo_dark or resolved.login_logo
    resolved.changeform_format_overrides = {
        x.lower(): y.lower() for x, y in resolved.changeform_format_overrides.items()
    }
    return resolved


def get_ui_tweaks(overrides: UIBuilderTweaks | None = None) -> TemplateUITweaks:
    configured = _from_setting(UITweaks, "JAZZMIN_UI_TWEAKS")
    raw = dataclasses.replace(configured)
    # clean_ui_builder_tweaks only lets through UITweaks field names with values the builder offers
    for key, value in (overrides or {}).items():
        setattr(raw, key, value)
    raw_tweaks: dict[str, JsonValue] = {x: y for x, y in dataclasses.asdict(raw).items() if y is not None}
    enabled = {x: y for x, y in raw_tweaks.items() if isinstance(y, str | bool) and y not in ("", False)}

    # Backward compatibility: dark_mode_theme is removed; use default_theme_mode instead
    # dark_mode_theme only ever appears in dict settings, where an explicit default_theme_mode can be told apart
    given = getattr(settings, "JAZZMIN_UI_TWEAKS", None)
    mode_given = isinstance(given, dict) and "default_theme_mode" in given
    if configured.dark_mode_theme is not None and not mode_given:
        raw_tweaks["default_theme_mode"] = "auto"
        enabled["default_theme_mode"] = "auto"
        logger.warning(
            "JAZZMIN_UI_TWEAKS['dark_mode_theme'] is deprecated and ignored. "
            "Use default_theme_mode='auto' (or 'light'/'dark') instead. "
            "Light themes now support light/dark via data-bs-theme."
        )
    raw_tweaks.pop("dark_mode_theme", None)
    enabled.pop("dark_mode_theme", None)

    for key in ("layout_boxed", "sidebar_disable_expand", "sidebar_nav_legacy_style", "sidebar_nav_flat_style"):
        raw_tweaks.pop(key, None)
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
        "compact_mode": "compact-mode",
        "navbar_fixed": "fixed-header",
        "footer_fixed": "fixed-footer",
        "actions_sticky_top": "sticky-top",
    }

    for key, value in bool_map.items():
        if key in enabled:
            enabled[key] = value

    tweaks = {x: y for x, y in enabled.items() if isinstance(y, str)}

    navbar_classes, navbar_theme = _translate_navbar(tweaks.get("navbar", ""))
    sidebar_theme, sidebar_active_class = _translate_sidebar(tweaks.get("sidebar", ""))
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
        "theme": {"name": theme, "dark": theme in DARK_THEMES},
        "default_theme_mode": default_theme_mode,
        "accent": _translate_accent(tweaks.get("accent", "")),
        "sidebar_theme": sidebar_theme,
        "sidebar_active_class": sidebar_active_class,
        "navbar_theme": navbar_theme,
        "navbar_classes": classes("navbar", "no_navbar_border", "navbar_small_text"),
        "body_classes": classes("body_small_text", "compact_mode", "navbar_fixed", "footer_fixed") + theme_body_classes,
        "actions_classes": classes("actions_sticky_top"),
        "sidebar_list_classes": classes(
            "sidebar_nav_small_text",
            "sidebar_nav_child_indent",
            "sidebar_nav_compact_style",
        ),
        "brand_classes": classes("brand_small_text", "brand_colour"),
        "brand_theme": brand_theme,
        "footer_classes": classes("footer_small_text"),
        "button_classes": raw.button_classes,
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

BOOLEAN_TWEAKS = {key for key, value in dataclasses.asdict(UITweaks()).items() if isinstance(value, bool)}

# Every value the UI builder can offer, so its cookie can be checked against them
UI_BUILDER_CHOICES: dict[str, set[str | bool]] = {
    "theme": set(THEMES),
    "default_theme_mode": set(THEME_MODES),
    "accent": {f"accent-{c}" for c in COLOURS},
    "navbar": {"navbar-white navbar-light", *(f"navbar-{c}" for c in COLOURS)},
    "sidebar": {f"sidebar-{mode}-{c}" for mode in ("dark", "light") for c in COLOURS},
    "brand_colour": {False, *(f"navbar-{c}" for c in COLOURS)},
}


def clean_ui_builder_tweaks(overrides: JsonValue) -> UIBuilderTweaks:
    """
    Keep only the UI builder's own choices from its cookie. The cookie is user input, so anything the builder
    couldn't have produced is dropped rather than rendered.
    """
    if not isinstance(overrides, dict):
        return {}
    cleaned: UIBuilderTweaks = {}
    for key, value in overrides.items():
        if not isinstance(value, str | bool):
            continue
        if key in UI_BUILDER_CHOICES and value in UI_BUILDER_CHOICES[key]:
            cleaned[key] = value
        elif key in BOOLEAN_TWEAKS and isinstance(value, bool):
            cleaned[key] = value
    buttons = overrides.get("button_classes")
    if isinstance(buttons, dict):
        defaults = {k: v for k, v in UITweaks().button_classes.items() if isinstance(v, str)}
        cleaned["button_classes"] = {
            **defaults,
            **{
                k: v
                for k, v in buttons.items()
                if isinstance(v, str) and k in defaults and v in (f"btn-{k}", f"btn-outline-{k}")
            },
        }
    return cleaned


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
    Turn an AdminLTE 3 sidebar class (sidebar-dark-primary) into a data-bs-theme value and the class that colours
    the active menu item (see main.css). A light sidebar follows the colour mode.
    """
    match = re.fullmatch(r"sidebar-(dark|light)-(\w+)", value)
    theme, colour = match.groups() if match else ("dark", "")
    return ("dark" if theme == "dark" else ""), (f"sidebar-active-{colour}" if colour else "")


def _translate_accent(value: str) -> str:
    """
    Turn an AdminLTE 3 accent class (accent-teal) into AdminLTE 4's data-lte-primary value, which makes that colour
    Bootstrap's primary. accent-primary is the default, so needs nothing.
    """
    colour = value.removeprefix("accent-")
    return "" if colour in ("", "primary") else colour
