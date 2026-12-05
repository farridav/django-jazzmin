import pytest
from bs4 import BeautifulSoup
from django.contrib.admin.helpers import AdminForm, InlineAdminFormSet
from django.contrib.auth.models import User
from django.test import Client
from django.urls import reverse

from jazzmin.settings import CHANGEFORM_TEMPLATES, Settings
from jazzmin.templatetags.jazzmin import get_sections

from .test_app.library.books.admin import BookAdmin
from .test_app.library.factories import BookFactory, UserFactory
from .utils import as_tag, templates_used


@pytest.mark.django_db
def test_update_site_logo(admin_client: Client, custom_jazzmin_settings: Settings) -> None:
    """
    We can add a site logo, and it renders out
    """
    url = reverse("admin:index")

    custom_jazzmin_settings.site_logo = "books/img/logo.png"
    response = admin_client.get(url)
    soup = BeautifulSoup(response.content, "html.parser")

    assert as_tag(as_tag(soup.find("a", class_="brand-link")).find("img"))["src"] == "/static/books/img/logo.png"


@pytest.mark.django_db
def test_update_login_logo(client: Client, custom_jazzmin_settings: Settings) -> None:
    """
    We can add a login logo, and it renders out
    """
    url = reverse("admin:login")

    custom_jazzmin_settings.login_logo = "books/img/logo-login.png"
    response = client.get(url)
    soup = BeautifulSoup(response.content, "html.parser")

    assert as_tag(as_tag(soup.find(class_="login-logo")).find("img"))["src"] == "/static/books/img/logo-login.png"


@pytest.mark.django_db
@pytest.mark.parametrize("config_value,template", list(CHANGEFORM_TEMPLATES.items()))
def test_changeform_templates(
    config_value: str, template: str, admin_client: Client, custom_jazzmin_settings: Settings
) -> None:
    """
    All changeform config values use the correct templates
    """
    custom_jazzmin_settings.changeform_format = config_value
    book = BookFactory.create()
    url = reverse("admin:books_book_change", args=(book.pk,))

    response = admin_client.get(url)

    assert template in templates_used(response)


@pytest.mark.django_db
def test_changeform_template_override(admin_client: Client, custom_jazzmin_settings: Settings) -> None:
    """
    We can set a global template, and override it per model
    """
    custom_jazzmin_settings.changeform_format = "vertical_tabs"
    custom_jazzmin_settings.changeform_format_overrides = {"books.book": "collapsible"}

    user = UserFactory.create()
    book = BookFactory.create()

    books_url = reverse("admin:books_book_change", args=(book.pk,))
    users_url = reverse("admin:auth_user_change", args=(user.pk,))

    response = admin_client.get(books_url)

    assert CHANGEFORM_TEMPLATES["collapsible"] in templates_used(response)

    response = admin_client.get(users_url)

    assert CHANGEFORM_TEMPLATES["vertical_tabs"] in templates_used(response)


@pytest.mark.django_db
def test_changeform_template_default(admin_client: Client, custom_jazzmin_settings: Settings) -> None:
    """
    The horizontal_tabs template is used by default
    """
    assert custom_jazzmin_settings.changeform_format == "horizontal_tabs"
    book = BookFactory.create()

    books_url = reverse("admin:books_book_change", args=(book.pk,))

    response = admin_client.get(books_url)

    assert CHANGEFORM_TEMPLATES["horizontal_tabs"] in templates_used(response)


@pytest.mark.django_db
def test_changeform_single(admin_client: Client, monkeypatch: pytest.MonkeyPatch) -> None:
    """
    The single template is used when the modeladmin has no fieldsets, or inlines
    """
    book = BookFactory.create()
    books_url = reverse("admin:books_book_change", args=(book.pk,))
    monkeypatch.setattr(BookAdmin, "fieldsets", None)
    monkeypatch.setattr(BookAdmin, "inlines", [])

    response = admin_client.get(books_url)

    assert CHANGEFORM_TEMPLATES["single"] in templates_used(response)


@pytest.mark.django_db
@pytest.mark.parametrize("order", [("Book loans", "general", "other"), ("other", "Book loans", "general")])
def test_changeform_section_ordering(
    change_form_context: tuple[AdminForm, list[InlineAdminFormSet]],
    order: tuple[str, ...],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    We respect the given order for sections
    """
    admin_form, inline_formsets = change_form_context

    assert isinstance(admin_form.model_admin, BookAdmin)
    monkeypatch.setattr(admin_form.model_admin, "jazzmin_section_order", order, raising=False)
    fieldsets = get_sections(admin_form, inline_formsets)

    assert tuple(getattr(x, "name") for x in fieldsets) == order


@pytest.mark.django_db
@pytest.mark.parametrize("url_name", ["admin:index", "admin:login"])
def test_google_fonts_only_load_when_enabled(
    client: Client, admin_user: User, custom_jazzmin_settings: Settings, url_name: str
) -> None:
    """
    Admin pages make no request to Google unless use_google_fonts_cdn is on
    """
    if url_name == "admin:index":
        client.force_login(admin_user)
    url = reverse(url_name)

    assert b"fonts.googleapis.com" not in client.get(url).content

    custom_jazzmin_settings.use_google_fonts_cdn = True
    assert b"family=Source+Sans+3" in client.get(url).content


@pytest.mark.django_db
def test_theme_chooser_picks_the_changeform_layout(admin_client: Client, custom_jazzmin_settings: Settings) -> None:
    """
    With the theme chooser on, the layout picked there (kept in a cookie) wins over the settings
    """
    custom_jazzmin_settings.changeform_format_overrides = {"books.book": "vertical_tabs"}
    custom_jazzmin_settings.show_theme_chooser = False
    url = reverse("admin:books_book_change", args=(BookFactory.create().pk,))
    admin_client.cookies["jazzmin_changeform_format"] = "collapsible"

    assert CHANGEFORM_TEMPLATES["vertical_tabs"] in templates_used(admin_client.get(url))

    custom_jazzmin_settings.show_theme_chooser = True
    assert CHANGEFORM_TEMPLATES["collapsible"] in templates_used(admin_client.get(url))
