import dataclasses
from collections.abc import Iterator, Sequence

from django.apps import AppConfig, apps
from django.conf import settings
from django.core import checks
from django.urls import NoReverseMatch, reverse

from jazzmin.menu import App, Group, Link, MenuEntry, Model, resolve_menu
from jazzmin.settings import CHANGEFORM_TEMPLATES, MenuSetting, Settings, UITweaks, get_settings, legacy_ui_tweaks
from jazzmin.utils import get_model_meta

__all__ = ["JazzminConfig"]


def check_related_modal_frame_options(
    app_configs: Sequence[AppConfig] | None, **kwargs: object
) -> list[checks.Warning]:
    """
    The related modal loads admin pages in an iframe, which Django's default X_FRAME_OPTIONS of DENY blocks
    """
    modal_active = get_settings().related_modal_active
    frames_denied = (
        "django.middleware.clickjacking.XFrameOptionsMiddleware" in settings.MIDDLEWARE
        and settings.X_FRAME_OPTIONS.upper() == "DENY"
    )
    if modal_active and frames_denied:
        return [
            checks.Warning(
                "related_modal_active is on, but X_FRAME_OPTIONS is 'DENY', so the modal will be blank.",
                hint="Set X_FRAME_OPTIONS = 'SAMEORIGIN'.",
                id="jazzmin.W001",
            )
        ]
    return []


def check_unknown_settings(app_configs: Sequence[AppConfig] | None, **kwargs: object) -> list[checks.Warning]:
    """
    Keys in a JAZZMIN_SETTINGS or JAZZMIN_UI_TWEAKS dict that jazzmin doesn't have, most likely typos, are ignored
    """
    warnings = []
    for name, cls in (("JAZZMIN_SETTINGS", Settings), ("JAZZMIN_UI_TWEAKS", UITweaks)):
        configured = getattr(settings, name, None)
        if not isinstance(configured, dict):
            continue
        known = {f.name for f in dataclasses.fields(cls)}
        warnings += [
            checks.Warning(f"{name} has no setting called {key!r}, so it's ignored.", id="jazzmin.W002")
            for key in configured
            if key not in known
        ]
    return warnings


def _walk(entries: MenuSetting) -> Iterator[MenuEntry]:
    for entry in resolve_menu(entries, None):
        yield entry
        if isinstance(entry, Group):
            yield from _walk(entry.items)


def _problem(entry: MenuEntry) -> str | None:
    if isinstance(entry, Model) and get_model_meta(entry.model) is None:
        return f"there's no model {entry.model!r}"
    if isinstance(entry, App) and entry.app not in apps.app_configs:
        return f"there's no app {entry.app!r}"
    if isinstance(entry, Link) and entry.url and "/" not in entry.url:
        try:
            reverse(entry.url.lower())
        except NoReverseMatch:
            return f"the url name {entry.url!r} doesn't reverse"
    return None


def check_menus(app_configs: Sequence[AppConfig] | None, **kwargs: object) -> list[checks.Warning]:
    """
    Menu entries that won't resolve are left out of the menu. Menus given as a function can only be checked when
    they render.
    """
    options = get_settings()
    menus: dict[str, MenuSetting | None] = {
        "side_menu": options.side_menu,
        "topmenu_links": options.topmenu_links,
        "usermenu_links": options.usermenu_links,
        **{f"custom_links[{label!r}]": links for label, links in options.custom_links.items()},
    }
    warnings = []
    for name, menu in menus.items():
        if menu is None or callable(menu):
            continue
        for entry in _walk(menu):
            if problem := _problem(entry):
                warnings.append(checks.Warning(f"{name}: {problem}, so it's left out.", id="jazzmin.W003"))
    return warnings


def check_changeform_formats(app_configs: Sequence[AppConfig] | None, **kwargs: object) -> list[checks.Warning]:
    """
    An unknown change form layout falls back to horizontal tabs
    """
    options = get_settings()
    formats = {"changeform_format": options.changeform_format} | {
        f"changeform_format_overrides[{model!r}]": layout
        for model, layout in options.changeform_format_overrides.items()
    }
    return [
        checks.Warning(f"{name}: there's no layout {layout!r}, so horizontal_tabs is used.", id="jazzmin.W004")
        for name, layout in formats.items()
        if layout and layout not in CHANGEFORM_TEMPLATES
    ]


def check_legacy_ui_tweaks(app_configs: Sequence[AppConfig] | None, **kwargs: object) -> list[checks.Warning]:
    """
    AdminLTE 3 UI tweaks still work, translated on every request, but the UI builder prints their AdminLTE 4 form
    """
    legacy = legacy_ui_tweaks()
    if not legacy:
        return []
    return [
        checks.Warning(
            f"JAZZMIN_UI_TWEAKS uses AdminLTE 3 tweaks ({', '.join(legacy)}), which are translated for now.",
            hint="Turn on show_ui_builder and copy its 'Show code' into your settings. See the upgrading docs.",
            id="jazzmin.W005",
        )
    ]


class JazzminConfig(AppConfig):
    name = "jazzmin"
    label = "jazzmin"
    verbose_name = "Jazzmin"

    def ready(self) -> None:
        checks.register(check_related_modal_frame_options)
        checks.register(check_unknown_settings)
        checks.register(check_menus)
        checks.register(check_changeform_formats)
        checks.register(check_legacy_ui_tweaks)
