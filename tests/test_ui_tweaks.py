import pytest
from bs4 import BeautifulSoup
from django.contrib import messages
from django.test import Client
from django.urls import reverse
from pytest_django.fixtures import Settings as DjangoSettings

from jazzmin.apps import check_legacy_ui_tweaks
from jazzmin.settings import PRESETS, UI_BUILDER_CHOICES, Settings, UIBuilderTweaks, get_ui_tweaks

from .utils import as_tag


def render_index(client: Client) -> BeautifulSoup:
    return BeautifulSoup(client.get(reverse("admin:index")).content, "html.parser")


@pytest.mark.django_db
def test_adminlte_3_tweaks_carry_over(admin_client: Client, settings: DjangoSettings) -> None:
    """
    UI tweaks written for AdminLTE 3 (as the UI builder generated them) still colour and arrange the admin, in their
    nearest AdminLTE 4 form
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
    assert "text-bg-primary" in navbar["class"]
    sidebar = as_tag(page.select_one("#jazzy-sidebar"))
    assert not sidebar.has_attr("data-bs-theme")
    assert "bg-body-secondary" in sidebar["class"]
    assert {"nav-indent", "nav-compact"} <= set(as_tag(page.select_one("#navigation"))["class"])
    assert [w.id for w in check_legacy_ui_tweaks(None)] == ["jazzmin.W005"]


@pytest.mark.parametrize(
    ("legacy", "upgraded"),
    [
        ({"accent": "accent-lightblue"}, {"primary": "sky"}),
        ({"navbar": "navbar-light navbar-maroon"}, {"navbar": "text-bg-pink"}),
        ({"navbar": "navbar-dark"}, {"navbar": "", "navbar_theme": "dark"}),
        ({"sidebar": "sidebar-light-lime"}, {"sidebar": "bg-body-secondary", "sidebar_theme": "auto"}),
    ],
)
def test_adminlte_3_tweaks_show_as_their_adminlte_4_form(
    settings: DjangoSettings, legacy: dict[str, str], upgraded: dict[str, str]
) -> None:
    """
    The UI builder's "Show code" prints the translated tweaks, so it doubles as the upgrade path
    """
    settings.JAZZMIN_UI_TWEAKS = legacy

    raw = get_ui_tweaks()["raw"]

    assert raw.items() >= upgraded.items()
    assert not {"accent", "brand_colour"} & raw.keys()


@pytest.mark.parametrize(
    ("tweaks", "builder"),
    [
        ({"sidebar": "sidebar-light-teal"}, {}),
        ({}, {"sidebar": "text-bg-sky", "sidebar_theme": "auto"}),
        ({}, {"navbar": "text-bg-amber", "navbar_theme": "auto", "footer": "bg-body-tertiary", "footer_theme": "dark"}),
        ({}, {"primary": "#7a1fa2", "sidebar": "bg-gradient-teal", "border_radius": "none", "font": "serif"}),
    ],
)
def test_show_code_gives_what_the_preview_shows(
    settings: DjangoSettings, tweaks: dict[str, str], builder: UIBuilderTweaks
) -> None:
    """
    Pasting the UI builder's "Show code" into settings renders the same as the preview it came from
    """
    settings.JAZZMIN_UI_TWEAKS = tweaks
    preview = get_ui_tweaks(builder)

    settings.JAZZMIN_UI_TWEAKS = preview["raw"]
    pasted = get_ui_tweaks()

    keys = (
        *("navbar_classes", "navbar_theme", "sidebar_classes", "sidebar_theme", "footer_classes", "footer_theme"),
        *("primary", "brand", "border_radius", "font"),
    )
    assert {k: pasted[k] for k in keys} == {k: preview[k] for k in keys}  # type: ignore[literal-required]


def test_old_default_tweaks_need_no_warning(settings: DjangoSettings) -> None:
    settings.JAZZMIN_UI_TWEAKS = {
        "accent": "accent-primary",
        "navbar": "navbar-white navbar-light",
        "sidebar": "sidebar-dark-primary",
        "brand_colour": False,
    }

    assert check_legacy_ui_tweaks(None) == []


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("tweaks", "theme"),
    [
        ({"navbar": "text-bg-amber"}, "dark"),
        ({"navbar": "text-bg-warning"}, "light"),
        ({"navbar": "text-bg-amber", "navbar_theme": "light"}, "light"),
        ({"navbar": "bg-body-tertiary", "navbar_theme": "dark"}, "dark"),
    ],
)
def test_coloured_regions_default_to_a_readable_colour_scheme(
    admin_client: Client, settings: DjangoSettings, tweaks: dict[str, str], theme: str
) -> None:
    settings.JAZZMIN_UI_TWEAKS = tweaks

    navbar = as_tag(render_index(admin_client).select_one("#jazzy-navbar"))

    assert tweaks["navbar"] in navbar["class"]
    assert navbar["data-bs-theme"] == theme


@pytest.mark.django_db
def test_footer_takes_a_background_and_colour_scheme(admin_client: Client, settings: DjangoSettings) -> None:
    settings.JAZZMIN_UI_TWEAKS = {"footer": "text-bg-navy"}

    footer = as_tag(render_index(admin_client).select_one(".app-footer"))

    assert "text-bg-navy" in footer["class"]
    assert footer["data-bs-theme"] == "dark"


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
        (True, '{"navbar": "text-bg-navy"}', True),
        (False, '{"navbar": "text-bg-navy"}', False),
        (True, "not json", False),
        (True, '{"navbar": "text-bg-navy evil-class", "theme": []}', False),
        (True, '{"navbar": "text-bg-navy", "primary": "#12345g", "font": "comic"}', True),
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

    assert ("text-bg-navy" in navbar["class"]) is applied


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


@pytest.mark.django_db
def test_own_primary_colour_radius_and_font_go_on_html(admin_client: Client, settings: DjangoSettings) -> None:
    settings.JAZZMIN_UI_TWEAKS = {"primary": "#7a1fa2", "border_radius": "large", "font": "mono"}

    content = admin_client.get(reverse("admin:index")).content.decode()
    html = as_tag(BeautifulSoup(content, "html.parser").html)

    assert html["data-lte-primary"] == "brand"
    assert html["data-jazzmin-brand"] == "#7a1fa2"
    assert html["data-jazzmin-radius"] == "large"
    assert html["data-jazzmin-font"] == "mono"
    # Under a strict CSP the colour goes on through CSSOM, never a style attribute
    assert "style=" not in content


@pytest.mark.parametrize("primary", ["#12345g", "red; color: x", "#fff"])
def test_primary_that_is_neither_a_colour_name_nor_rrggbb_is_not_a_brand(
    settings: DjangoSettings, primary: str
) -> None:
    settings.JAZZMIN_UI_TWEAKS = {"primary": primary}

    assert get_ui_tweaks()["brand"] == ""


@pytest.mark.parametrize("preset", PRESETS, ids=lambda preset: preset["name"])
def test_presets_only_use_choices_the_ui_builder_accepts(preset: dict[str, object]) -> None:
    tweaks = preset["tweaks"]
    assert isinstance(tweaks, dict)
    assert all(value in UI_BUILDER_CHOICES[key] for key, value in tweaks.items())


@pytest.mark.django_db
def test_message_toasts(admin_client: Client, settings: DjangoSettings) -> None:
    """
    Messages become toasts, styled by level whatever MESSAGE_TAGS calls it, and only warnings and errors stay put
    """
    settings.JAZZMIN_UI_TWEAKS = {"message_toasts": True}
    settings.MESSAGE_TAGS = {messages.SUCCESS: "ok"}

    soup = BeautifulSoup(admin_client.get(reverse("make_messages"), follow=True).content, "html.parser")

    toasts = soup.select("#jazzy-toasts .toast")
    assert [(toast.get_text(strip=True), toast.get("data-bs-autohide"), toast["role"]) for toast in toasts] == [
        ("Info message", None, "status"),
        ("Error message", "false", "alert"),
        ("Warning message", "false", "alert"),
        ("Success message", None, "status"),
    ]
    assert "bg-success-subtle" in toasts[-1]["class"]
    assert not soup.select(".alert")


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("position", "classes"),
    [(None, {"bottom-0", "end-0"}), ("top-start", {"top-0", "start-0"}), ("middle", {"bottom-0", "end-0"})],
)
def test_message_toasts_position(
    admin_client: Client, settings: DjangoSettings, position: str | None, classes: set[str]
) -> None:
    """
    Toasts go in the chosen corner, and in the default one if it's left out or isn't a corner
    """
    settings.JAZZMIN_UI_TWEAKS = {
        "message_toasts": True,
        **({"message_toasts_position": position} if position else {}),
    }

    container = as_tag(render_index(admin_client).select_one("#jazzy-toasts"))

    assert classes <= set(container["class"])
