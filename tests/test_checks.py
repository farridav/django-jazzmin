from django.test import override_settings

from jazzmin.apps import (
    check_changeform_formats,
    check_menus,
    check_related_modal_frame_options,
    check_unknown_settings,
)
from jazzmin.menu import App, Group, Link, Model
from jazzmin.settings import Settings, get_settings

MODAL_ON = {"related_modal_active": True}


@override_settings(JAZZMIN_SETTINGS=MODAL_ON, X_FRAME_OPTIONS="DENY")
def test_related_modal_warns_when_frames_denied() -> None:
    assert [w.id for w in check_related_modal_frame_options(None)] == ["jazzmin.W001"]


@override_settings(JAZZMIN_SETTINGS=MODAL_ON, X_FRAME_OPTIONS="SAMEORIGIN")
def test_related_modal_quiet_when_frames_allowed() -> None:
    assert check_related_modal_frame_options(None) == []


@override_settings(JAZZMIN_SETTINGS={"site_titel": "Typo"}, JAZZMIN_UI_TWEAKS={"navbar": "navbar-dark", "colour": "x"})
def test_unknown_setting_keys_warn() -> None:
    assert [w.msg for w in check_unknown_settings(None)] == [
        "JAZZMIN_SETTINGS has no setting called 'site_titel', so it's ignored.",
        "JAZZMIN_UI_TWEAKS has no setting called 'colour', so it's ignored.",
    ]


@override_settings(
    JAZZMIN_SETTINGS=Settings(
        side_menu=[
            Group("Library", [Model("books.book"), Model("books.nope"), Group("More", [Link("Bad", "no:such")])])
        ],
        topmenu_links=[{"app": "nope"}, {"name": "Home", "url": "admin:index"}],
        usermenu_links=[App("books")],
        custom_links={"books": [{"model": "nope.thing"}]},
    )
)
def test_menus_warn_about_entries_that_wont_resolve() -> None:
    assert [w.msg for w in check_menus(None)] == [
        "side_menu: there's no model 'books.nope', so it's left out.",
        "side_menu: the url name 'no:such' doesn't reverse, so it's left out.",
        "topmenu_links: there's no app 'nope', so it's left out.",
        "custom_links['books']: there's no model 'nope.thing', so it's left out.",
    ]


@override_settings(JAZZMIN_SETTINGS=Settings(side_menu=lambda request: [Model("nope.nope")]))
def test_menus_given_as_functions_are_not_checked() -> None:
    assert check_menus(None) == []


def test_dict_and_typed_settings_resolve_the_same() -> None:
    """
    A plain dict still works, and a key set to None means the default
    """
    as_dict = {"site_logo": "logo.png", "hide_apps": "Auth", "copyright": None, "not_a_setting": True}
    with override_settings(JAZZMIN_SETTINGS=as_dict):
        from_dict = get_settings()
    with override_settings(JAZZMIN_SETTINGS=Settings(site_logo="logo.png", hide_apps="Auth")):
        typed = get_settings()

    assert from_dict == typed
    assert (typed.hide_apps, typed.site_icon, typed.copyright) == (["auth"], "logo.png", "")


@override_settings(JAZZMIN_SETTINGS={"topmenu_links": [{"name": "Empty", "url": None}]})
def test_menu_check_copes_with_a_link_without_a_url() -> None:
    """
    The menu renders such a link as "#", so the check mustn't fall over on it either
    """
    assert check_menus(None) == []


@override_settings(
    JAZZMIN_SETTINGS=Settings(changeform_format="carousel", changeform_format_overrides={"books.book": "single"})
)
def test_unknown_changeform_formats_warn() -> None:
    assert [w.msg for w in check_changeform_formats(None)] == [
        "changeform_format: there's no layout 'carousel', so horizontal_tabs is used."
    ]
