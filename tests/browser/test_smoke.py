import re

import pytest
from django.templatetags.static import static
from django.urls import reverse
from playwright.sync_api import expect

from ..test_app.library.factories import AuthorFactory, BookFactory

pytestmark = pytest.mark.browser

SIDEBAR_COLLAPSED = re.compile(r"\bsidebar-collapse\b")


@pytest.fixture
def book():
    return BookFactory()


@pytest.mark.parametrize(
    "url_name", ["admin:index", "admin:books_book_changelist", "admin:books_book_add", "admin:auth_user_changelist"]
)
def test_pages_load_without_js_errors(visit, url_name):
    page = visit(reverse(url_name))

    expect(page.locator("#jazzy-navbar")).to_be_visible()


@pytest.mark.parametrize("changeform_format", ["horizontal_tabs", "vertical_tabs"])
def test_changeform_tabs_switch(visit, book, custom_jazzmin_settings, changeform_format):
    custom_jazzmin_settings["changeform_format"] = changeform_format
    page = visit(reverse("admin:books_book_change", args=(book.pk,)))

    page.click("#jazzy-tabs a[href='#other-tab']")

    expect(page.locator("#other-tab")).to_be_visible()
    expect(page.locator("#general-tab")).to_be_hidden()


def test_changeform_collapsible_expands(visit, book, custom_jazzmin_settings):
    custom_jazzmin_settings["changeform_format"] = "collapsible"
    page = visit(reverse("admin:books_book_change", args=(book.pk,)))
    summary = page.locator("#id_summary")

    expect(summary).to_be_hidden()
    page.locator(".collapsible-header", has_text="other").click()
    expect(summary).to_be_visible()


def test_related_modal_lookup_fills_raw_id(visit, book, custom_jazzmin_settings):
    custom_jazzmin_settings["related_modal_active"] = True
    author = AuthorFactory()
    page = visit(reverse("admin:books_book_change", args=(book.pk,)))

    page.click("#lookup_id_author")
    # related-modal.js only links the popup back to this page once the iframe has loaded
    page.wait_for_function("document.querySelector('.modal.show iframe')?.contentWindow.opener === window")
    page.frame_locator(".modal.show iframe").locator(f"a[data-popup-opener='{author.pk}']").click()

    expect(page.locator(".modal.show")).to_have_count(0)
    expect(page.locator("#id_author")).to_have_value(str(author.pk))


@pytest.mark.xfail(
    strict=True,
    reason="#676: AdminLTE 4 re-expands the sidebar on load at desktop widths unless the body also has sidebar-mini",
)
def test_sidebar_state_survives_reload(visit):
    page = visit(reverse("admin:index"))
    body = page.locator("body")

    page.click("[data-lte-toggle=sidebar]")
    expect(body).to_have_class(SIDEBAR_COLLAPSED)

    visit(reverse("admin:index"))
    expect(body).to_have_class(SIDEBAR_COLLAPSED)


def test_sidebar_avatar_is_round(visit, custom_jazzmin_settings):
    avatar = static("vendor/adminlte/img/user2-160x160.jpg")
    custom_jazzmin_settings["user_avatar"] = lambda user: avatar
    page = visit(reverse("admin:index"))

    expect(page.locator(f".user-panel img[src='{avatar}']")).to_have_css("border-radius", "50%")


def test_navbar_colour_classes_apply(visit, settings):
    settings.JAZZMIN_UI_TWEAKS = {"navbar": "navbar-dark bg-danger"}
    page = visit(reverse("admin:index"))
    danger = page.evaluate(
        "() => { const el = document.createElement('div'); el.className = 'bg-danger'; document.body.append(el);"
        " return getComputedStyle(el).backgroundColor }"
    )

    expect(page.locator("#jazzy-navbar")).to_have_css("background-color", danger)


def test_hidden_class_hides_elements(visit):
    page = visit(reverse("admin:index"))
    page.evaluate("document.body.insertAdjacentHTML('beforeend', '<div id=probe class=hidden>Probe</div>')")

    expect(page.locator("#probe")).to_be_hidden()
