import pytest
from bs4 import BeautifulSoup
from django.test import Client
from django.urls import reverse
from pytest_django.fixtures import Settings as DjangoSettings

from jazzmin.settings import Settings, get_ui_tweaks

from .utils import as_tag


def render_index(client: Client) -> BeautifulSoup:
    return BeautifulSoup(client.get(reverse("admin:index")).content, "html.parser")


@pytest.mark.django_db
def test_adminlte_3_tweaks_carry_over(admin_client: Client, settings: DjangoSettings) -> None:
    """
    UI tweaks written for AdminLTE 3 (as the UI builder generated them) still colour and arrange the admin
    """
    settings.JAZZMIN_UI_TWEAKS = {
        "navbar": "navbar-dark navbar-primary",
        "sidebar": "sidebar-light-teal",
        "accent": "accent-olive",
        "brand_colour": "navbar-navy",
        "navbar_fixed": True,
        "footer_fixed": True,
        "sidebar_nav_child_indent": True,
        "sidebar_nav_compact_style": True,
        "body_small_text": True,
    }

    page = render_index(admin_client)

    assert as_tag(page.html)["data-lte-primary"] == "olive"
    assert {"fixed-header", "fixed-footer", "text-sm"} <= set(as_tag(page.body)["class"])
    navbar = as_tag(page.select_one("#jazzy-navbar"))
    assert navbar["data-bs-theme"] == "dark"
    assert "bg-primary" in navbar["class"]
    sidebar = as_tag(page.select_one("#jazzy-sidebar"))
    assert not sidebar.has_attr("data-bs-theme")
    assert "sidebar-active-teal" in sidebar["class"]
    brand = as_tag(page.select_one(".sidebar-brand"))
    assert "bg-navy" in brand["class"]
    assert brand["data-bs-theme"] == "dark"
    assert {"nav-indent", "nav-compact"} <= set(as_tag(page.select_one("#navigation"))["class"])


@pytest.mark.django_db
def test_default_tweaks_give_a_dark_sidebar_and_a_header_that_follows_the_colour_mode(
    admin_client: Client, settings: DjangoSettings
) -> None:
    settings.JAZZMIN_UI_TWEAKS = {}

    page = render_index(admin_client)

    assert not as_tag(page.html).has_attr("data-lte-primary")
    assert not as_tag(page.select_one("#jazzy-navbar")).has_attr("data-bs-theme")
    assert as_tag(page.select_one("#jazzy-sidebar"))["data-bs-theme"] == "dark"


@pytest.mark.django_db
@pytest.mark.parametrize(("theme", "dark"), [("cyborg", True), ("flatly", False)])
def test_dark_bootswatch_themes_are_always_dark(
    admin_client: Client, settings: DjangoSettings, theme: str, dark: bool
) -> None:
    """
    A dark Bootswatch theme only darkens the page itself, so it forces dark mode and keeps AdminLTE's ColorMode out
    """
    settings.JAZZMIN_UI_TWEAKS = {"theme": theme, "default_theme_mode": "light"}

    html = as_tag(render_index(admin_client).html)

    assert html["data-bs-theme"] == ("dark" if dark else "light")
    assert html.has_attr("data-lte-color-mode") == dark


@pytest.mark.django_db
def test_compact_mode_is_opt_in(admin_client: Client, settings: DjangoSettings) -> None:
    settings.JAZZMIN_UI_TWEAKS = {}
    assert "compact-mode" not in as_tag(render_index(admin_client).body)["class"]

    settings.JAZZMIN_UI_TWEAKS = {"compact_mode": True}
    assert "compact-mode" in as_tag(render_index(admin_client).body)["class"]


@pytest.mark.parametrize(
    ("tweaks", "mode"),
    [({"dark_mode_theme": "darkly"}, "auto"), ({"dark_mode_theme": "darkly", "default_theme_mode": "light"}, "light")],
)
def test_dark_mode_theme_means_auto_unless_a_mode_is_given(
    settings: DjangoSettings, tweaks: dict[str, str], mode: str
) -> None:
    settings.JAZZMIN_UI_TWEAKS = tweaks

    assert get_ui_tweaks()["default_theme_mode"] == mode


def test_tweaks_without_an_adminlte_4_equivalent_warn(
    settings: DjangoSettings, caplog: pytest.LogCaptureFixture
) -> None:
    settings.JAZZMIN_UI_TWEAKS = {"layout_boxed": True}

    get_ui_tweaks()

    assert "layout_boxed" in caplog.text


@pytest.mark.django_db
@pytest.mark.parametrize(
    "show_ui_builder,cookie,applied",
    [
        (True, '{"navbar": "navbar-navy"}', True),
        (False, '{"navbar": "navbar-navy"}', False),
        (True, "not json", False),
        (True, '{"navbar": "navbar-navy evil-class", "theme": []}', False),
        # Nested deep enough to raise RecursionError on every supported Python
        (True, "[" * 100_000 + "]" * 100_000, False),
    ],
)
def test_ui_builder_cookie_previews_tweaks(
    admin_client: Client, custom_jazzmin_settings: Settings, show_ui_builder: bool, cookie: str, applied: bool
) -> None:
    custom_jazzmin_settings.show_ui_builder = show_ui_builder
    admin_client.cookies["jazzmin_ui_tweaks"] = cookie

    navbar = as_tag(render_index(admin_client).select_one("#jazzy-navbar"))

    assert ("bg-navy" in navbar["class"]) is applied


@pytest.mark.django_db
def test_ui_builder_cookie_cannot_inject_script(
    admin_client: Client, custom_jazzmin_settings: Settings, settings: DjangoSettings
) -> None:
    """
    The builder's cookie is user input, and its tweaks are rendered inside a <script> tag
    """
    custom_jazzmin_settings.show_ui_builder = True
    settings.JAZZMIN_UI_TWEAKS = {"navbar": "</script><script>window.pwned=1</script>"}
    admin_client.cookies["jazzmin_ui_tweaks"] = (
        '{"sidebar_nav_compact_style": "</script><script>window.pwned=1</script>"}'
    )

    content = admin_client.get(reverse("admin:index")).content.decode()

    assert "<script>window.pwned" not in content
