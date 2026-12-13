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
    # Whether to auto expand the menu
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
    # Whether to show the UI customiser icon in the top navbar
    show_ui_builder: bool = False
    # Whether to show the theme chooser dropdown in the top navbar, which also lets visitors pick a change form layout
    show_theme_chooser: bool = False
    ###############
    # Change view #
    ###############
    # Render out the change view as a single form, or in tabs, current options are
    # - single
    # - horizontal_tabs (default)
    # - vertical_tabs
    # - collapsible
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
    # Primary colour for links, buttons and badges: a colour name (teal, sky, violet...) or your own as "#rrggbb"
    primary: str = "primary"
    # Header background: bg-body, bg-body-secondary, bg-body-tertiary or text-bg-<colour>; empty for AdminLTE's own
    navbar: str = ""
    # Header data-bs-theme, "light" or "dark". "auto" works it out: readable on a colour, else follows the colour mode
    navbar_theme: str = "auto"
    # topmenu border
    no_navbar_border: bool = False
    # Make the top navbar sticky, keeping it in view as you scroll
    navbar_fixed: bool = False
    # Make the footer sticky, keeping it in view all the time
    footer_fixed: bool = False
    # Keep the change form's save buttons in view as you scroll
    actions_sticky_top: bool = False
    # Put the change form's save buttons below the form, rather than beside it
    actions_below_form: bool = False
    # Show messages as toasts in a corner of the screen, rather than alerts above the content
    message_toasts: bool = False
    # Corner for the toasts: "bottom-end", "bottom-start", "top-end" or "top-start". End is right, or left in
    # right-to-left languages
    message_toasts_position: str = "bottom-end"
    # Sidebar background and data-bs-theme, as for the navbar
    sidebar: str = "bg-body-secondary"
    sidebar_theme: str = "dark"
    # Footer background and data-bs-theme, as for the navbar
    footer: str = ""
    footer_theme: str = "auto"
    # sidemenu small text
    sidebar_nav_small_text: bool = False
    # Indent child menu items on sidebar
    sidebar_nav_child_indent: bool = False
    # Use a compact sidebar
    sidebar_nav_compact_style: bool = False
    # Denser layout: AdminLTE's compact mode
    compact_mode: bool = False
    # Corner rounding, "none", "small" or "large"; empty for the theme's own
    border_radius: str = ""
    # Font, "system", "serif" or "mono"; empty for the theme's own
    font: str = ""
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
    # AdminLTE 3 tweaks, translated to the ones above (see LEGACY_TWEAKS)
    accent: str | None = None
    brand_colour: str | bool | None = None


# The UI builder's choices from its cookie, keyed on UITweaks field names
UIBuilderTweaks: TypeAlias = "dict[str, str | bool | dict[str, str]]"

S = TypeVar("S", Settings, UITweaks)


class ThemeName(TypedDict):
    name: str
    # A dark design, shown in dark mode only
    dark: bool


class Preset(TypedDict):
    group: str
    name: str
    tweaks: dict[str, str]


class TemplateUITweaks(TypedDict):
    """The UI tweaks as the templates use them"""

    # The tweaks as set, for the UI builder to show and start from
    raw: dict[str, JsonValue]
    theme: ThemeName
    default_theme_mode: str
    primary: str
    # A primary colour of your own, as #rrggbb
    brand: str
    border_radius: str
    font: str
    navbar_classes: str
    navbar_theme: str
    sidebar_classes: str
    sidebar_theme: str
    body_classes: str
    actions_classes: str
    actions_below_form: bool
    # Empty when messages are alerts
    toast_classes: str
    sidebar_list_classes: str
    brand_classes: str
    footer_classes: str
    footer_theme: str
    button_classes: ButtonClasses
    theme_list: list[str]
    colours: list[str]
    surfaces: list[str]
    presets: list[Preset]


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
    raw = upgrade_ui_tweaks(configured)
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

    brand = raw.primary if HEX_COLOUR.fullmatch(raw.primary) else ""
    ret: TemplateUITweaks = {
        "raw": raw_tweaks,
        "theme": {"name": theme, "dark": theme in DARK_THEMES},
        "default_theme_mode": default_theme_mode,
        "primary": "brand" if brand else "" if raw.primary == "primary" else raw.primary,
        "brand": brand,
        "border_radius": raw.border_radius if raw.border_radius in BORDER_RADII else "",
        "font": raw.font if raw.font in FONTS else "",
        "navbar_classes": classes("navbar", "no_navbar_border", "navbar_small_text"),
        "navbar_theme": _region_theme(raw.navbar, raw.navbar_theme),
        "sidebar_classes": classes("sidebar"),
        "sidebar_theme": _region_theme(raw.sidebar, raw.sidebar_theme),
        "body_classes": classes("body_small_text", "compact_mode", "navbar_fixed", "footer_fixed") + theme_body_classes,
        "actions_classes": classes("actions_sticky_top"),
        "actions_below_form": raw.actions_below_form,
        "toast_classes": TOAST_POSITIONS.get(raw.message_toasts_position, TOAST_POSITIONS["bottom-end"])
        if raw.message_toasts
        else "",
        "sidebar_list_classes": classes(
            "sidebar_nav_small_text",
            "sidebar_nav_child_indent",
            "sidebar_nav_compact_style",
        ),
        "brand_classes": classes("brand_small_text"),
        "footer_classes": classes("footer", "footer_small_text"),
        "footer_theme": _region_theme(raw.footer, raw.footer_theme),
        "button_classes": raw.button_classes,
        "theme_list": THEMES,
        "colours": COLOURS,
        "surfaces": SURFACES,
        "presets": PRESETS,
    }

    return ret


# Bootstrap's theme colours and AdminLTE 4's designed palette (adminlte-colors.css), as offered by the UI builder
COLOURS = [
    "primary",
    "secondary",
    "success",
    "info",
    "warning",
    "danger",
    "dark",
    "navy",
    "midnight",
    "slate",
    "steel",
    "graphite",
    "sky",
    "indigo",
    "violet",
    "fuchsia",
    "pink",
    "orange",
    "amber",
    "olive",
    "teal",
]

# The parts of the page that take a background and colour scheme
REGIONS = ("navbar", "sidebar", "footer")

# The neutral backgrounds, which follow the colour mode
SURFACES = ["bg-body", "bg-body-secondary", "bg-body-tertiary"]

# Bootstrap's text-bg-<colour> puts dark text on these; every other colour, and every bg-gradient-<colour>, gets white
LIGHT_COLOURS = {"info", "warning", "light"}

HEX_COLOUR = re.compile(r"#[0-9a-fA-F]{6}")
BORDER_RADII = ("none", "small", "large")
FONTS = ("system", "serif", "mono")


def _preset(group: str, name: str, primary: str, navbar: str, sidebar: str, sidebar_theme: str = "auto") -> Preset:
    return {
        "group": group,
        "name": name,
        "tweaks": {
            "primary": primary,
            "navbar": navbar,
            "navbar_theme": "auto",
            "sidebar": sidebar,
            "sidebar_theme": sidebar_theme,
        },
    }


# AdminLTE 4's theme generator presets. It marks white surfaces "light"; "auto" lets them follow the colour mode, so
# a white sidebar doesn't stay white in dark mode. The colours work out their own scheme either way.
PRESETS = [
    _preset("Light", "Light", "primary", "bg-body", "bg-body"),
    _preset("Light", "Light & indigo", "indigo", "text-bg-indigo", "bg-body-tertiary"),
    _preset("Light", "Light & sky", "sky", "text-bg-sky", "bg-body"),
    # AdminLTE's default header is jazzmin's default, so no background class
    _preset("Semi-dark", "Default", "primary", "", "bg-body-secondary", "dark"),
    _preset("Semi-dark", "Graphite", "indigo", "bg-body", "text-bg-graphite"),
    _preset("Semi-dark", "Navy", "teal", "bg-body", "text-bg-navy"),
    _preset("Semi-dark", "Steel", "sky", "bg-body", "text-bg-steel"),
    _preset("Semi-dark", "Midnight", "violet", "bg-body", "text-bg-midnight"),
    _preset("Semi-dark", "Indigo", "indigo", "bg-body", "text-bg-indigo"),
    _preset("Full dark", "Navy & sky", "sky", "text-bg-sky", "text-bg-navy"),
    _preset("Full dark", "Midnight mono", "indigo", "text-bg-midnight", "text-bg-midnight"),
    _preset("Full dark", "Steel mono", "sky", "text-bg-steel", "text-bg-steel"),
    _preset("Full dark", "Slate & teal", "teal", "text-bg-teal", "text-bg-slate"),
    _preset("Full dark", "Graphite & orange", "orange", "text-bg-orange", "text-bg-graphite"),
    _preset("Coloured", "Violet mono", "violet", "text-bg-violet", "text-bg-violet"),
    _preset("Coloured", "Gradient indigo", "indigo", "bg-body", "bg-gradient-indigo"),
    _preset("Coloured", "Gradient teal", "teal", "bg-body", "bg-gradient-teal"),
]


THEME_MODES = ("light", "dark", "auto")

# Bootstrap's classes for each corner. Its RTL stylesheets swap start and end
TOAST_POSITIONS = {
    "bottom-end": "bottom-0 end-0",
    "bottom-start": "bottom-0 start-0",
    "top-end": "top-0 end-0",
    "top-start": "top-0 start-0",
}

BOOLEAN_TWEAKS = {key for key, value in dataclasses.asdict(UITweaks()).items() if isinstance(value, bool)}

# Every value the UI builder can offer, so its cookie can be checked against them
UI_BUILDER_CHOICES: dict[str, set[str | bool]] = {
    "theme": set(THEMES),
    "default_theme_mode": set(THEME_MODES),
    "message_toasts_position": set(TOAST_POSITIONS),
    "primary": set(COLOURS),
    **{
        region: {"", *SURFACES, *(f"{kind}-{c}" for kind in ("text-bg", "bg-gradient") for c in COLOURS)}
        for region in REGIONS
    },
    "border_radius": {"", *BORDER_RADII},
    "font": {"", *FONTS},
    **{f"{region}_theme": {"light", "dark", "auto"} for region in REGIONS},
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
        elif key == "primary" and isinstance(value, str) and HEX_COLOUR.fullmatch(value):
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


def _region_theme(background: str, theme: str) -> str:
    """
    The data-bs-theme for the navbar, sidebar or footer. On "auto", it matches text-bg-<colour>'s text, so links stay
    readable, and on a neutral background it's left to the colour mode.
    """
    if theme in ("light", "dark"):
        return theme
    if background.startswith("text-bg-"):
        return "light" if background.removeprefix("text-bg-") in LIGHT_COLOURS else "dark"
    if background.startswith("bg-gradient-"):
        return "dark"
    return ""


# AdminLTE 3 colour names, and their nearest in Bootstrap or AdminLTE 4's designed palette
LEGACY_COLOURS = {
    "lightblue": "sky",
    "maroon": "pink",
    "purple": "violet",
    "lime": "olive",
    "red": "danger",
    "green": "success",
    "yellow": "warning",
    "cyan": "info",
    "blue": "primary",
    "gray": "secondary",
    "gray-dark": "dark",
    "white": "light",
}

# The AdminLTE 3 tweaks and the values the UI builder used to print by default, which need no warning
LEGACY_TWEAKS = {
    "accent": "accent-primary",
    "navbar": "navbar-white navbar-light",
    "sidebar": "sidebar-dark-primary",
    "brand_colour": False,
}


def legacy_ui_tweaks() -> list[str]:
    """The AdminLTE 3 tweaks in JAZZMIN_UI_TWEAKS that get translated, other than at their old defaults"""
    tweaks = _from_setting(UITweaks, "JAZZMIN_UI_TWEAKS")
    upgraded = upgrade_ui_tweaks(tweaks)
    return [
        key
        for key, default in LEGACY_TWEAKS.items()
        if getattr(tweaks, key) not in (None, default) and getattr(tweaks, key) != getattr(upgraded, key)
    ]


def upgrade_ui_tweaks(tweaks: UITweaks) -> UITweaks:
    """
    Translate AdminLTE 3 tweaks (accent-teal, navbar-dark navbar-primary, sidebar-dark-teal) into AdminLTE 4's. The
    sidebar's active item colour and brand_colour have no AdminLTE 4 equivalent, so they're dropped.
    """
    upgraded = dataclasses.replace(tweaks, accent=None, brand_colour=None)
    if tweaks.accent:
        colour = tweaks.accent.removeprefix("accent-")
        upgraded.primary = LEGACY_COLOURS.get(colour, colour)
    tokens = tweaks.navbar.split()
    if any(t.startswith("navbar-") for t in tokens):
        # Classes of your own, such as bg-danger, carry over
        upgraded.navbar = " ".join(
            "text-bg-" + LEGACY_COLOURS.get(colour, colour) if (colour := t.removeprefix("navbar-")) != t else t
            for t in tokens
            if t not in ("navbar-dark", "navbar-light", "navbar-white")
        )
        if "navbar-dark" in tokens:
            upgraded.navbar_theme = "dark"
    if match := re.fullmatch(r"sidebar-(dark|light)-[\w-]+", tweaks.sidebar):
        upgraded.sidebar = "bg-body-secondary"
        upgraded.sidebar_theme = "dark" if match.group(1) == "dark" else "auto"
    return upgraded
