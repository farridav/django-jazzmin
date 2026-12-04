import dataclasses
from collections.abc import Iterator, Sequence

from django.apps import AppConfig, apps
from django.conf import settings
from django.core import checks
from django.urls import NoReverseMatch, reverse

from jazzmin.menu import App, Group, Link, MenuEntry, Model, from_link
from jazzmin.settings import MenuLink, MenuSetting, Settings, UITweaks, get_settings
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


def _walk(entries: Sequence[MenuEntry | MenuLink]) -> Iterator[MenuEntry]:
    for link in entries:
        entry = from_link(link)
        if entry is None:
            continue
        yield entry
        if isinstance(entry, Group):
            yield from _walk(entry.items)


def _problem(entry: MenuEntry) -> str | None:
    if isinstance(entry, Model) and get_model_meta(entry.model) is None:
        return f"there's no model {entry.model!r}"
    if isinstance(entry, App) and entry.app not in apps.app_configs:
        return f"there's no app {entry.app!r}"
    if isinstance(entry, Link) and "/" not in entry.url:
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
            elif name == "usermenu_links" and isinstance(entry, App):
                warnings.append(
                    checks.Warning(
                        f"{name}: apps can't go in the user menu, so {entry.app!r} is left out.", id="jazzmin.W003"
                    )
                )
    return warnings


class JazzminConfig(AppConfig):
    name = "jazzmin"
    label = "jazzmin"
    verbose_name = "Jazzmin"

    def ready(self) -> None:
        checks.register(check_related_modal_frame_options)
        checks.register(check_unknown_settings)
        checks.register(check_menus)
