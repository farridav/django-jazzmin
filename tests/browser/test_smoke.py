import re
from collections.abc import Callable

import django
import pytest
from django import forms
from django.contrib.admin.helpers import ActionForm
from django.contrib.auth.models import AbstractUser, Permission
from django.templatetags.static import static
from django.test import Client
from django.urls import reverse
from django.utils import translation
from django.utils.safestring import mark_safe
from django.utils.translation import gettext_lazy
from playwright.sync_api import CDPSession, Page, expect
from pytest_django.fixtures import Settings as DjangoSettings
from pytest_django.live_server_helper import LiveServer

from jazzmin.menu import Group, Model
from jazzmin.settings import Settings, UITweaks

from ..test_app.library.books.admin import BookAdmin
from ..test_app.library.books.models import Book
from ..test_app.library.extras.models import Ebook, Order, Publisher, Shelf
from ..test_app.library.factories import (
    AuthorFactory,
    BookFactory,
    BookLoanFactory,
    GenreFactory,
    LibraryFactory,
    UserFactory,
)
from ..test_app.library.loans.admin import BookLoanAdmin, BookLoanInline, LibraryBooksInline

pytestmark = pytest.mark.browser

SIDEBAR_COLLAPSED = re.compile(r"\bsidebar-collapse\b")


@pytest.fixture
def book() -> Book:
    return BookFactory.create()


@pytest.mark.parametrize(
    "url_name", ["admin:index", "admin:books_book_changelist", "admin:books_book_add", "admin:auth_user_changelist"]
)
def test_pages_load_without_js_errors(visit: Callable[[str], Page], url_name: str) -> None:
    page = visit(reverse(url_name))

    expect(page.locator("#jazzy-navbar")).to_be_visible()


@pytest.mark.parametrize("changeform_format", ["horizontal_tabs", "vertical_tabs"])
def test_changeform_tabs_switch(
    visit: Callable[[str], Page], book: Book, custom_jazzmin_settings: Settings, changeform_format: str
) -> None:
    custom_jazzmin_settings.changeform_format = changeform_format
    page = visit(reverse("admin:books_book_change", args=(book.pk,)))

    page.click("#jazzy-tabs a[href='#other-tab']")

    expect(page.locator("#other-tab")).to_be_visible()
    expect(page.locator("#general-tab")).to_be_hidden()


@pytest.mark.parametrize("changeform_format", ["horizontal_tabs", "vertical_tabs"])
def test_changeform_inline_tab_opens_on_first_click(
    visit: Callable[[str], Page], book: Book, custom_jazzmin_settings: Settings, changeform_format: str
) -> None:
    custom_jazzmin_settings.changeform_format = changeform_format
    page = visit(reverse("admin:books_book_change", args=(book.pk,)))

    page.locator("#jazzy-tabs a", has_text="Book loans").click()

    expect(page.locator("#book-loans-tab")).to_be_visible()
    expect(page.locator("#general-tab")).to_be_hidden()


def test_changeform_collapsible_expands(
    visit: Callable[[str], Page], book: Book, custom_jazzmin_settings: Settings
) -> None:
    custom_jazzmin_settings.changeform_format = "collapsible"
    page = visit(reverse("admin:books_book_change", args=(book.pk,)))
    summary = page.locator("#id_summary")

    expect(summary).to_be_hidden()
    page.get_by_role("button", name="other").click()
    expect(summary).to_be_visible()


def test_theme_chooser_switches_the_changeform_layout(
    visit: Callable[[str], Page], book: Book, custom_jazzmin_settings: Settings
) -> None:
    custom_jazzmin_settings.show_theme_chooser = True
    page = visit(reverse("admin:books_book_change", args=(book.pk,)))

    page.get_by_role("link", name="Theme").click()
    with page.expect_navigation():
        page.get_by_label("Form layout").select_option("collapsible")
    expect(page.locator("#jazzy-collapsible")).to_be_visible()


def test_related_modal_lookup_fills_raw_id(
    visit: Callable[[str], Page], book: Book, custom_jazzmin_settings: Settings
) -> None:
    custom_jazzmin_settings.related_modal_active = True
    author = AuthorFactory.create()
    page = visit(reverse("admin:books_book_change", args=(book.pk,)))

    page.click("#lookup_id_author")
    # related-modal.js only links the popup back to this page once the iframe has loaded
    page.wait_for_function("document.querySelector('.modal.show iframe')?.contentWindow.opener === window")
    page.frame_locator(".modal.show iframe").locator(f"a[data-popup-opener='{author.pk}']").click()

    expect(page.locator(".modal.show")).to_have_count(0)
    expect(page.locator("#id_author")).to_have_value(str(author.pk))


def test_related_modal_adds_from_inside_another_modal(
    visit: Callable[[str], Page], custom_jazzmin_settings: Settings
) -> None:
    """
    An object added from a modal opened inside another modal lands in that modal's form, not the page's (#669)
    """
    custom_jazzmin_settings.related_modal_active = True
    librarian = UserFactory.create()
    page = visit(reverse("admin:loans_bookloan_add"))

    page.click("#add_id_book")
    book_form = page.frame_locator(".related-modal iframe").first
    book_form.locator("#add_id_library").click()
    library_form = page.frame_locator(".related-modal iframe").last
    library_form.locator("#id_name").fill("Branch")
    library_form.locator("#id_address").fill("1 High Street")
    library_form.locator("#id_librarian").evaluate("(el, pk) => { el.value = pk }", str(librarian.pk))
    library_form.locator("input[name=_save]").click()

    expect(page.locator(".related-modal")).to_have_count(1)
    expect(book_form.locator("#id_library option:checked")).to_have_text("1 High Street")


def test_related_modal_change_and_cancel(
    visit: Callable[[str], Page], book: Book, custom_jazzmin_settings: Settings
) -> None:
    """
    Saving a change in the modal updates the page's select; cancelling a delete closes the modal, confirming one
    removes the option
    """
    custom_jazzmin_settings.related_modal_active = True
    page = visit(reverse("admin:books_book_change", args=(book.pk,)))

    page.click("#change_id_library")
    library_form = page.frame_locator(".related-modal iframe")
    library_form.locator("#id_address").fill("2 Low Road")
    library_form.locator("input[name=_save]").click()

    expect(page.locator(".related-modal")).to_have_count(0)
    expect(page.locator("#id_library option:checked")).to_have_text("2 Low Road")

    loan = BookLoanFactory.create(book=book)
    page = visit(reverse("admin:loans_bookloan_change", args=(loan.pk,)))
    page.click("#delete_id_book")
    page.frame_locator(".related-modal iframe").locator("a.cancel-link").click()

    expect(page.locator(".related-modal")).to_have_count(0)

    page.click("#delete_id_book")
    page.frame_locator(".related-modal iframe").locator("input[type=submit]").click()

    expect(page.locator(".related-modal")).to_have_count(0)
    expect(page.locator(f"#id_book option[value='{book.pk}']")).to_have_count(0)


def test_nested_side_menu_opens_to_the_current_page(
    visit: Callable[[str], Page], custom_jazzmin_settings: Settings
) -> None:
    """
    Every group above the current page's link is open, however deep it sits
    """
    custom_jazzmin_settings.navigation_expanded = False
    custom_jazzmin_settings.side_menu = [Group("Library", [Group("Lending", [Model("loans.bookloan")])])]

    page = visit(reverse("admin:loans_bookloan_changelist"))

    link = page.locator('#navigation a.nav-link.active[href$="/loans/bookloan/"]')
    expect(link).to_be_visible()
    expect(page.locator("#navigation li.menu-open")).to_have_count(2)


def test_sidebar_state_survives_reload(visit: Callable[[str], Page]) -> None:
    page = visit(reverse("admin:index"))
    body = page.locator("body")

    page.click("[data-lte-toggle=sidebar]")
    expect(body).to_have_class(SIDEBAR_COLLAPSED)

    visit(reverse("admin:index"))
    expect(body).to_have_class(SIDEBAR_COLLAPSED)


def test_sidebar_avatar_is_round(visit: Callable[[str], Page], custom_jazzmin_settings: Settings) -> None:
    avatar = static("vendor/adminlte/img/user2-160x160.jpg")
    custom_jazzmin_settings.user_avatar = lambda user: avatar
    page = visit(reverse("admin:index"))

    expect(page.locator(f".user-menu .user-image[src='{avatar}']")).to_have_css("border-radius", "50%")


def test_navbar_colour_classes_apply(visit: Callable[[str], Page], settings: DjangoSettings) -> None:
    settings.JAZZMIN_UI_TWEAKS = {"navbar": "navbar-dark bg-danger"}
    page = visit(reverse("admin:index"))
    danger = page.evaluate(
        "() => { const el = document.createElement('div'); el.className = 'bg-danger'; document.body.append(el);"
        " return getComputedStyle(el).backgroundColor }"
    )

    expect(page.locator("#jazzy-navbar")).to_have_css("background-color", danger)


def test_coloured_sidebar_headings_match_its_text(visit: Callable[[str], Page], settings: DjangoSettings) -> None:
    """
    Group headings take the readable text colour text-bg-* gives, not the sidebar's own faded one
    """
    settings.JAZZMIN_UI_TWEAKS = {"sidebar": "text-bg-warning", "sidebar_theme": "auto", "default_theme_mode": "dark"}
    page = visit(reverse("admin:index"))

    expect(page.locator("#jazzy-sidebar .nav-header").first).to_have_css("color", "rgb(0, 0, 0)")


def test_hidden_class_hides_elements(visit: Callable[[str], Page]) -> None:
    page = visit(reverse("admin:index"))
    page.evaluate("document.body.insertAdjacentHTML('beforeend', '<div id=probe class=hidden>Probe</div>')")

    expect(page.locator("#probe")).to_be_hidden()


def test_list_filter_filters_changelist(visit: Callable[[str], Page]) -> None:
    page = visit(reverse("admin:loans_bookloan_changelist"))

    page.click("select[data-name='status'] + .ts-wrapper")
    page.click(".ts-dropdown .option >> text=Available")
    page.click("#changelist-search button[type='submit']")

    expect(page).to_have_url(re.compile(r"status__exact=a"))


def pick_filter(page: Page, name: str, value: object) -> None:
    page.click(f"select[data-name='{name}'] + .ts-wrapper")
    page.click(f".ts-dropdown:visible .option[data-value='{value}']")
    page.click("#changelist-search button[type='submit']")


def test_related_filters_sharing_a_prefix_keep_their_own_parameters(
    visit: Callable[[str], Page], monkeypatch: pytest.MonkeyPatch
) -> None:
    """
    Filtering on "book__author" leaves the "book" filter alone, so filtering again doesn't repeat the parameter
    (#479, #298)
    """
    monkeypatch.setattr(BookLoanAdmin, "list_filter", ("book", "book__author"))
    first, second = AuthorFactory.create_batch(2)
    BookLoanFactory.create(book__author=first)
    book = BookFactory.create(author=second)
    BookLoanFactory.create(book=book)
    page = visit(reverse("admin:loans_bookloan_changelist"))

    pick_filter(page, "book__author", first.pk)
    expect(page).to_have_url(re.compile(rf"\?book__author__id__exact={first.pk}&q="))
    pick_filter(page, "book__author", second.pk)
    expect(page).to_have_url(re.compile(rf"\?book__author__id__exact={second.pk}&q="))
    pick_filter(page, "book", book.pk)

    expect(page).to_have_url(re.compile(rf"\?book__id__exact={book.pk}&book__author__id__exact={second.pk}&q="))
    expect(page.locator("#result_list tbody tr")).to_have_count(1)


def test_raw_id_field_filters_changelist(visit: Callable[[str], Page], monkeypatch: pytest.MonkeyPatch) -> None:
    """
    A foreign key that's a raw_id_field still works as a list filter (#582)
    """
    monkeypatch.setattr(BookAdmin, "list_filter", ("author",))
    author = AuthorFactory.create()
    BookFactory.create(author=author)
    BookFactory.create()
    page = visit(reverse("admin:books_book_changelist"))

    pick_filter(page, "author", author.pk)

    expect(page).to_have_url(re.compile(rf"author__id__exact={author.pk}"))
    expect(page.locator("#result_list tbody tr")).to_have_count(1)


def test_list_filters_stay_compact(visit: Callable[[str], Page], monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Filter selects size to their title rather than their longest option (#346)
    """
    monkeypatch.setattr(BookLoanAdmin, "list_filter", ("book", "status", "due_back"))
    BookLoanFactory.create_batch(3)
    page = visit(reverse("admin:loans_bookloan_changelist"))

    widths = page.evaluate(
        "[...document.querySelectorAll('select.search-filter + .ts-wrapper')].map(w => w.offsetWidth)"
    )

    assert len(widths) == 3 and max(widths) < 200


def test_list_editable_foreign_key_fills_its_cell_without_add_permission(
    visit: Callable[[str], Page], monkeypatch: pytest.MonkeyPatch, admin_page: Page, live_server: LiveServer
) -> None:
    """
    An editable foreign key column leaves no gap for the add/change icons a user can't see (#368)
    """
    monkeypatch.setattr(BookLoanAdmin, "list_display", ("id", "book", "status"))
    monkeypatch.setattr(BookLoanAdmin, "list_editable", ("book", "status"))
    BookLoanFactory.create()
    user = UserFactory.create(is_staff=True)
    user.user_permissions.set(Permission.objects.filter(codename__in=["view_bookloan", "change_bookloan"]))
    client = Client()
    client.force_login(user)
    admin_page.context.clear_cookies()
    admin_page.context.add_cookies(
        [{"name": "sessionid", "value": client.cookies["sessionid"].value, "url": live_server.url}]
    )
    page = visit(reverse("admin:loans_bookloan_changelist"))
    cell = page.locator("#result_list td.field-book")

    expect(cell.locator(".related-widget-wrapper-link")).to_have_count(0)
    select_width = cell.locator("select").evaluate("el => el.offsetWidth")
    assert select_width >= cell.evaluate("el => el.clientWidth") * 0.8


@pytest.mark.ignore_template_errors  # rangefilter reads request.csp_nonce
def test_search_and_filters_submit_beside_third_party_filter_forms(visit: Callable[[str], Page]) -> None:
    """
    django-admin-rangefilter's filters bring their own <form>, which stays out of the search form (#621)
    """
    Order.objects.create(reference="ORD-1", placed_on="2026-01-01", total=10)
    page = visit(reverse("admin:extras_order_changelist"))

    expect(page.locator("#changelist-filters > details").first).not_to_have_attribute("open", "")
    page.click("select[data-name='state'] + .ts-wrapper")
    page.click(".ts-dropdown .option >> text=new")
    page.fill("#searchbar", "ORD")
    page.press("#searchbar", "Enter")

    expect(page).to_have_url(re.compile(r"state=new&q=ORD"))


def test_lookup_links_with_their_own_icon_get_no_extra_one(visit: Callable[[str], Page]) -> None:
    """
    django-filer's lookup links carry their own icons, so jazzmin's raw-id search icon stays off them (#633)
    """
    ebook = Ebook.objects.create(title="The Long Afternoon", file_size_mb=2)
    page = visit(reverse("admin:extras_ebook_change", args=(ebook.pk,)))

    expect(page.locator("#id_cover_lookup > i.fa-search")).to_have_count(0)
    expect(page.locator("#id_cover_lookup .choose-file")).to_be_visible()
    expect(page.locator("#id_cover_change")).to_be_hidden()


def test_long_list_filters_cap_what_they_render(visit: Callable[[str], Page], monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Filters named in filter_input_length render a capped number of matches; the others list every option
    """
    monkeypatch.setattr(BookLoanAdmin, "filter_input_length", {"status": 2}, raising=False)
    page = visit(reverse("admin:loans_bookloan_changelist"))

    max_options = page.evaluate(
        "[...document.querySelectorAll('select.search-filter')]"
        ".map(s => [s.dataset.name, s.tomselect.settings.maxOptions])"
    )

    assert dict(max_options) == {"status": 50, "due_back": None}


def test_multi_select_picks_and_saves(visit: Callable[[str], Page], book: Book) -> None:
    """
    A plain many-to-many is a Tom Select, and what's picked in it is saved
    """
    page = visit(reverse("admin:extras_shelf_add"))
    page.locator("#id_name").fill("Fiction")
    page.locator("#id_books + .ts-wrapper").click()
    page.locator(".ts-dropdown .option", has_text=str(book)).click()
    page.locator("input[name=_save]").click()

    expect(page.locator(".alert-success")).to_be_visible()
    assert Shelf.objects.get(name="Fiction").books.get() == book


def test_autocomplete_field_searches_and_picks(visit: Callable[[str], Page]) -> None:
    """
    An autocomplete_fields search lists its matches, and picking one selects it (#410)
    """
    GenreFactory.create(name="Science Fiction")
    GenreFactory.create(name="Romance")
    page = visit(reverse("admin:books_book_add"))

    page.locator("#jazzy-tabs a", has_text="Other").click()
    page.locator(".field-genre .select2-selection").click()
    page.locator(".select2-search__field").fill("Scien")
    expect(page.locator(".select2-results__option")).to_have_text(["Science Fiction"])
    page.locator(".select2-results__option").click()

    expect(page.locator("#id_genre option:checked")).to_have_text("Science Fiction")


def test_select_no_results_message_is_translated(visit: Callable[[str], Page]) -> None:
    """
    Tom Select's "No results found" follows the page's language, in filters and in form selects (#601)
    """
    with translation.override("de"):
        changelist = reverse("admin:loans_bookloan_changelist")
        shelf_add = reverse("admin:extras_shelf_add")

    page = visit(changelist)
    page.click("select[data-name='status'] + .ts-wrapper")
    page.locator(".ts-dropdown:visible .dropdown-input").fill("zzz")
    expect(page.locator(".ts-dropdown:visible .no-results")).to_have_text("Keine Übereinstimmungen gefunden")

    page = visit(shelf_add)
    page.locator("#id_books-ts-control").fill("zzz")
    expect(page.locator(".ts-dropdown:visible .no-results")).to_have_text("Keine Übereinstimmungen gefunden")


def test_list_editable_selects_follow_dark_mode(
    visit: Callable[[str], Page], page: Page, monkeypatch: pytest.MonkeyPatch
) -> None:
    """
    Editable selects in the change list get dark mode's colours, not white on white (#471)
    """
    monkeypatch.setattr(BookLoanAdmin, "list_display", ("id", "book", "status"))
    monkeypatch.setattr(BookLoanAdmin, "list_editable", ("book", "status"))
    BookLoanFactory.create()
    page.add_init_script("localStorage.setItem('lte-theme', 'dark')")
    page = visit(reverse("admin:loans_bookloan_changelist"))

    colours = page.evaluate(
        "[...document.querySelectorAll('#result_list select')]"
        ".map(s => [getComputedStyle(s).color, getComputedStyle(s).backgroundColor])"
    )

    assert colours and all(colour != background != "rgb(255, 255, 255)" for colour, background in colours)


def test_colour_mode_switch_applies_to_native_controls(
    visit: Callable[[str], Page], page: Page, custom_jazzmin_settings: Settings
) -> None:
    custom_jazzmin_settings.show_theme_chooser = True
    page.add_init_script("localStorage.setItem('lte-theme', 'dark')")
    page = visit(reverse("admin:index"))

    page.click("#jazzy-navbar [title='Theme']")
    page.click("[data-bs-theme-value='light']")

    expect(page.locator("html")).to_have_attribute("data-bs-theme", "light")
    assert page.evaluate("getComputedStyle(document.documentElement).colorScheme") != "dark"


@pytest.mark.parametrize("mode", ["light", "dark"])
def test_default_theme_mode_applies_until_visitor_chooses(
    visit: Callable[[str], Page], settings: DjangoSettings, mode: str
) -> None:
    settings.JAZZMIN_UI_TWEAKS = {"default_theme_mode": mode}
    page = visit(reverse("admin:index"))

    expect(page.locator("html")).to_have_attribute("data-bs-theme", mode)


def test_colour_mode_saved_before_3_1_is_kept(visit: Callable[[str], Page], page: Page) -> None:
    page.add_init_script("if (!localStorage.getItem('lte-theme')) localStorage.setItem('jazzmin-theme-mode', 'dark')")
    page = visit(reverse("admin:index"))

    expect(page.locator("html")).to_have_attribute("data-bs-theme", "dark")


def test_sidebar_starts_closed_on_mobile(visit: Callable[[str], Page], page: Page) -> None:
    page.set_viewport_size({"width": 390, "height": 844})
    page = visit(reverse("admin:index"))

    expect(page.locator("#jazzy-sidebar")).not_to_be_in_viewport()


def test_filter_horizontal_is_not_flagged_invalid(visit: Callable[[str], Page]) -> None:
    # Django's selector probes checkValidity() as it initialises, which AdminLTE used to report as an error
    page = visit(reverse("admin:auth_group_add"))

    expect(page.locator(".selector .is-invalid")).to_have_count(0)
    expect(page.locator(".selector .invalid-feedback")).to_have_count(0)


@pytest.mark.parametrize("theme", ["default", "flatly"])
def test_rtl_languages_mirror_the_layout(visit: Callable[[str], Page], settings: DjangoSettings, theme: str) -> None:
    settings.JAZZMIN_UI_TWEAKS = {"theme": theme}
    with translation.override("ar"):
        page = visit(reverse("admin:index"))

    sidebar = page.locator(".app-sidebar").bounding_box()
    assert sidebar and page.viewport_size
    assert sidebar["x"] + sidebar["width"] == page.viewport_size["width"]
    # Bootstrap's directional utilities only flip with its RTL build, for the base sheet and the theme alike
    expect(page.locator(".app-footer .float-end")).to_have_css("float", "left")


def test_ui_builder_previews_and_prints_tweaks(visit: Callable[[str], Page], custom_jazzmin_settings: Settings) -> None:
    custom_jazzmin_settings.show_ui_builder = True
    page = visit(reverse("admin:index"))

    page.click("#jazzy-navbar [aria-controls='jazzy-ui-builder']")
    page.click("#jazzy-ui-builder [data-tweak='navbar'][data-value='text-bg-orange']")

    expect(page.locator("#jazzy-navbar")).to_have_class(re.compile(r"\btext-bg-orange\b"))
    expect(page.locator("#jazzy-navbar")).to_have_attribute("data-bs-theme", "dark")
    # Links take text-bg-*'s readable white, not the navbar's translucent one
    expect(page.locator("#jazzy-navbar .nav-link").first).to_have_css("color", "rgb(255, 255, 255)")
    expect(page.locator("#jazzy-ui-builder")).to_be_visible()
    page.click("#jazzy-ui-builder [data-bs-target='#codeBox']")
    expect(page.locator("#codeBox code")).to_contain_text("'navbar': 'text-bg-orange'")

    page.click("#codeBox [data-bs-dismiss='modal']")
    with page.expect_navigation():
        page.click("#jazzy-ui-reset")
    expect(page.locator("#jazzy-navbar")).not_to_have_class(re.compile(r"\btext-bg-orange\b"))


LIVE_PREVIEW_JS = """() => Object.fromEntries(
    ["html", "body", "#jazzy-navbar", "#jazzy-sidebar", ".app-footer", "#navigation", ".sidebar-brand"].map((s) => {
        const el = document.querySelector(s)
        const tweaks = [...el.classList].filter((c) => !["app-loaded", "sidebar-open", "sidebar-collapse"].includes(c))
        // <html>'s data-bs-theme is the colour mode's, not a tweak
        const attrs = ["data-lte-primary", "data-jazzmin-brand", "data-jazzmin-radius", "data-jazzmin-font"]
        if (s !== "html") attrs.push("data-bs-theme")
        return [s, [tweaks.sort().join(" "), ...attrs.map((a) => el.getAttribute(a))]]
    })
)"""


def test_ui_builder_previews_without_reloading_and_matches_a_reload(
    visit: Callable[[str], Page], page: Page, custom_jazzmin_settings: Settings, settings: DjangoSettings
) -> None:
    """
    Under a strict CSP too: the brand colour goes on through CSSOM, and the preview is a same-origin fetch
    """
    settings.SECURE_CSP = STRICT_CSP
    custom_jazzmin_settings.show_ui_builder = True
    # AdminLTE injects a <style> element when reduced motion is asked for, which only 'unsafe-inline' allows
    page.emulate_media(reduced_motion="no-preference")
    page = visit(reverse("admin:books_book_add"))
    page.fill("#id_title", "Unsaved")
    page.click("#jazzy-navbar [aria-controls='jazzy-ui-builder']")

    page.click("#jazzy-ui-builder [data-preset='Navy & sky']")
    expect(page.locator("#jazzy-sidebar")).to_have_class(re.compile(r"\btext-bg-navy\b"))
    page.locator("#jazzy-ui-builder input[type='color']").fill("#7a1fa2")
    expect(page.locator("html")).to_have_attribute("data-jazzmin-brand", "#7a1fa2")
    page.select_option("#jazzy-ui-radius", "none")
    expect(page.locator("html")).to_have_attribute("data-jazzmin-radius", "none")
    page.click("#jazzy-ui-builder [data-tweak='footer'][data-value='text-bg-slate']")
    expect(page.locator(".app-footer")).to_have_attribute("data-bs-theme", "dark")

    # Previewed in place: the form keeps its input, and the brand colour reaches Bootstrap's primary
    expect(page.locator("#id_title")).to_have_value("Unsaved")
    assert page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--bs-primary')") == "#7a1fa2"
    expect(page.locator("#codeBox code")).to_contain_text("'primary': '#7a1fa2'")
    live = page.evaluate(LIVE_PREVIEW_JS)

    page.reload()
    expect(page.locator("body")).to_have_class(re.compile(r"\bapp-loaded\b"))
    assert page.evaluate(LIVE_PREVIEW_JS) == live


def test_ui_builder_theme_beats_the_theme_choosers_saved_one(
    visit: Callable[[str], Page], custom_jazzmin_settings: Settings
) -> None:
    custom_jazzmin_settings.show_ui_builder = True
    custom_jazzmin_settings.show_theme_chooser = True
    page = visit(reverse("admin:index"))
    page.evaluate("localStorage.setItem('jazzmin-theme', 'flatly')")

    page.click("#jazzy-navbar [aria-controls='jazzy-ui-builder']")
    with page.expect_navigation():
        page.select_option("#jazzy-ui-theme", "lux")

    expect(page.locator("#jazzmin-theme")).to_have_attribute("href", re.compile(r"bootswatch/lux/"))


def test_ui_builder_stays_out_of_popups(
    visit: Callable[[str], Page], book: Book, custom_jazzmin_settings: Settings
) -> None:
    custom_jazzmin_settings.show_ui_builder = True
    custom_jazzmin_settings.related_modal_active = True
    page = visit(reverse("admin:books_book_change", args=(book.pk,)))

    page.click("#lookup_id_author")

    expect(page.frame_locator(".modal.show iframe").locator("#result_list")).to_be_visible()
    expect(page.frame_locator(".modal.show iframe").locator("#jazzy-ui-builder")).to_have_count(0)


def test_theme_chooser_switches_and_remembers_theme(
    visit: Callable[[str], Page], custom_jazzmin_settings: Settings
) -> None:
    custom_jazzmin_settings.show_theme_chooser = True
    page = visit(reverse("admin:index"))

    page.click("#jazzy-navbar [title='Theme']")
    page.select_option("#jazzmin-theme-select", "flatly")
    expect(page.locator("#jazzmin-theme")).to_have_attribute(
        "href", re.compile(r"bootswatch/flatly/bootstrap\.min\.css")
    )

    page.reload()
    expect(page.locator("#jazzmin-theme")).to_have_attribute(
        "href", re.compile(r"bootswatch/flatly/bootstrap\.min\.css")
    )
    expect(page.locator("body")).to_have_class(re.compile(r"\btheme-flatly\b"))


def test_choosing_a_dark_theme_switches_to_dark_mode(
    visit: Callable[[str], Page], custom_jazzmin_settings: Settings
) -> None:
    """
    Picking a dark Bootswatch theme forces dark mode and hides the light/dark buttons; leaving it restores the
    visitor's own mode
    """
    custom_jazzmin_settings.show_theme_chooser = True
    page = visit(reverse("admin:index"))
    html = page.locator("html")
    expect(html).to_have_attribute("data-bs-theme", "light")

    page.click("#jazzy-navbar [title='Theme']")
    page.select_option("#jazzmin-theme-select", "cyborg")
    expect(html).to_have_attribute("data-bs-theme", "dark")
    expect(page.locator("#jazzy-colour-mode")).to_be_hidden()

    page.reload()
    expect(html).to_have_attribute("data-bs-theme", "dark")

    page.click("#jazzy-navbar [title='Theme']")
    page.select_option("#jazzmin-theme-select", "flatly")
    expect(html).to_have_attribute("data-bs-theme", "light")
    expect(page.locator("#jazzy-colour-mode")).to_be_visible()


def test_rtl_sidebar_toggle_collapses_to_a_rail(visit: Callable[[str], Page]) -> None:
    """
    In a right-to-left language the collapsed sidebar shrinks to an icon rail on the right, and the page fills the rest
    """
    with translation.override("ar"):
        page = visit(reverse("admin:index"))

    page.click("#jazzy-navbar [data-lte-toggle='sidebar']")

    expect(page.locator("body")).to_have_class(SIDEBAR_COLLAPSED)
    page.wait_for_function("document.querySelector('.app-sidebar').getBoundingClientRect().width < 100")
    sidebar = page.locator(".app-sidebar").bounding_box()
    main = page.locator(".app-main").bounding_box()
    assert sidebar and main and page.viewport_size
    assert sidebar["x"] + sidebar["width"] >= page.viewport_size["width"] - 1
    assert main["x"] + main["width"] <= sidebar["x"] + 1


@pytest.mark.parametrize("changeform_format", ["horizontal_tabs", "collapsible"])
def test_changeform_opens_unicode_section_from_url_hash(
    visit: Callable[[str], Page],
    book: Book,
    custom_jazzmin_settings: Settings,
    changeform_format: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    Browsers percent-encode the URL hash, so it is decoded before matching non-ASCII section ids (#357)
    """
    from ..test_app.library.books.admin import BookAdmin

    custom_jazzmin_settings.changeform_format = changeform_format
    monkeypatch.setattr(
        BookAdmin, "fieldsets", (("général", {"fields": ("title",)}), ("données", {"fields": ("isbn",)}))
    )
    page = visit(reverse("admin:books_book_change", args=(book.pk,)) + "#données-tab")

    expect(page.locator("#id_isbn")).to_be_visible()
    expect(page.locator("#id_title")).to_be_hidden()


@pytest.mark.parametrize("changeform_format", ["horizontal_tabs", "vertical_tabs", "collapsible"])
def test_changeform_section_links_work_in_every_language(
    visit: Callable[[str], Page],
    book: Book,
    custom_jazzmin_settings: Settings,
    changeform_format: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """
    Section ids come from the untranslated fieldset name, so a link copied in English opens that section in German
    (#361)
    """
    custom_jazzmin_settings.changeform_format = changeform_format
    monkeypatch.setattr(
        BookAdmin,
        "fieldsets",
        ((gettext_lazy("Personal info"), {"fields": ("title",)}), (gettext_lazy("Permissions"), {"fields": ("isbn",)})),
    )
    with translation.override("de"):
        url = reverse("admin:books_book_change", args=(book.pk,))
    page = visit(url + "#permissions-tab")

    expect(page.locator("#id_isbn")).to_be_visible()
    expect(page.locator("#id_title")).to_be_hidden()
    expect(page.get_by_text("Berechtigungen").first).to_be_visible()


@pytest.mark.ignore_template_errors
def test_third_party_pages_load_without_js_errors(
    visit: Callable[[str], Page], third_party_urls: dict[str, str]
) -> None:
    """
    Third-party admin pages render inside jazzmin without JavaScript errors
    """
    for url in third_party_urls.values():
        expect(visit(url).locator("#jazzy-sidebar")).to_be_visible()


@pytest.mark.ignore_template_errors
def test_import_export_exports_selected_rows(visit: Callable[[str], Page]) -> None:
    """
    The import-export "Export selected" action reaches the export page with the selection (#459)
    """
    Publisher.objects.create(name="Penguin")
    page = visit(reverse("admin:extras_publisher_changelist"))

    page.locator("input.action-select").first.check()
    page.select_option("select[name=action]", "export_admin_action")
    page.click("button[name=index]")

    expect(page.get_by_text("Export 1 selected item")).to_be_visible()


STRICT_CSP = {
    "default-src": ["'self'"],
    "script-src": ["'self'"],
    "style-src": ["'self'"],
    "img-src": ["'self'", "data:"],
    "font-src": ["'self'"],
}

COLLECT_CSP_VIOLATIONS = """
window.__cspViolations = []
document.addEventListener('securitypolicyviolation', (e) => {
    window.__cspViolations.push(`${e.effectiveDirective} ${e.blockedURI} ${e.sample || ''}`.trim())
})
"""


@pytest.mark.skipif(django.VERSION < (6, 0), reason="Django's CSP middleware arrived in 6.0")
@pytest.mark.parametrize("changeform_format", ["single", "horizontal_tabs", "vertical_tabs", "collapsible"])
def test_pages_obey_a_strict_content_security_policy(
    visit: Callable[[str], Page],
    page: Page,
    book: Book,
    admin_user: AbstractUser,
    settings: DjangoSettings,
    custom_jazzmin_settings: Settings,
    changeform_format: str,
) -> None:
    """
    No page needs inline script or style, so a policy with only 'self' sources raises no violations
    """
    settings.SECURE_CSP = STRICT_CSP
    custom_jazzmin_settings.changeform_format = changeform_format
    custom_jazzmin_settings.show_theme_chooser = True
    custom_jazzmin_settings.show_ui_builder = True
    custom_jazzmin_settings.related_modal_active = True
    # AdminLTE injects a <style> element when reduced motion is asked for, which only 'unsafe-inline' allows
    page.emulate_media(reduced_motion="no-preference")
    page.add_init_script(COLLECT_CSP_VIOLATIONS)
    urls = [
        reverse("admin:index"),
        reverse("admin:loans_bookloan_changelist") + "?status__exact=a&q=a",
        reverse("admin:books_book_change", args=(book.pk,)),
        reverse("admin:books_book_add"),
        reverse("admin:extras_shelf_add"),
        reverse("admin:books_book_history", args=(book.pk,)),
        reverse("admin:books_book_changelist") + "?_popup=1&_to_field=id",
        reverse("admin:password_change"),
        reverse("admin:auth_user_password_change", args=(admin_user.pk,)),
    ]

    violations = {}
    for url in urls:
        page.goto(url)
        violations[url] = page.evaluate("window.__cspViolations")
    page.context.clear_cookies()
    page.goto(reverse("admin:login"))
    violations["login"] = page.evaluate("window.__cspViolations")

    assert {url: found for url, found in violations.items() if found} == {}


def test_tabular_inline_add_another_and_remove(visit: Callable[[str], Page]) -> None:
    """
    "Add another" on a tabular inline adds a visible empty row, and its remove control takes it away again
    """
    author = AuthorFactory.create()
    page = visit(reverse("admin:books_author_change", args=(author.pk,)))
    total = page.locator("#id_book_set-TOTAL_FORMS")

    page.locator("#jazzy-tabs a", has_text="Books").click()
    expect(total).to_have_value("3")
    page.locator("#book_set-group .add-row a").click()

    expect(total).to_have_value("4")
    new_row = page.locator("#book_set-3")
    expect(new_row).to_be_visible()
    expect(new_row.locator("#id_book_set-3-title")).to_be_editable()
    new_row.locator("#id_book_set-3-title").fill("A new title")
    new_row.locator("a.inline-deletelink").click()

    expect(page.locator("#book_set-3")).to_have_count(0)
    expect(total).to_have_value("3")


def test_stacked_inline_add_another_and_remove(visit: Callable[[str], Page], book: Book) -> None:
    """
    "Add another" on a stacked inline adds a visible empty form, and its remove control takes it away again
    """
    page = visit(reverse("admin:books_book_change", args=(book.pk,)))
    total = page.locator("#id_bookloan_set-TOTAL_FORMS")

    page.locator("#jazzy-tabs a", has_text="Book loans").click()
    expect(total).to_have_value("1")
    page.locator("#bookloan_set-group .add-row a").click()

    expect(total).to_have_value("2")
    new_form = page.locator("#bookloan_set-1")
    expect(new_form).to_be_visible()
    expect(new_form.locator("#id_bookloan_set-1-imprint")).to_be_editable()
    new_form.locator("#id_bookloan_set-1-imprint").fill("Penguin")
    new_form.locator("a.inline-deletelink").click()

    expect(page.locator("#bookloan_set-1")).to_have_count(0)
    expect(total).to_have_value("1")


def test_date_shortcut_and_picker_fill_the_field(visit: Callable[[str], Page]) -> None:
    """
    The date field keeps Django's "Today" shortcut, and its calendar is flatpickr's
    """
    page = visit(reverse("admin:books_author_add"))
    born = page.locator("#id_date_of_birth")

    page.locator(".datetimeshortcuts a", has_text="Today").first.click()
    expect(born).not_to_have_value("")

    born.fill("")
    born.click()
    calendar = page.locator(".flatpickr-calendar.open")
    calendar.locator(".flatpickr-day:not(.prevMonthDay)", has_text=re.compile(r"^1$")).first.click()

    expect(calendar).to_have_count(0)
    expect(born).to_have_value(re.compile(r"^\d{4}-\d{2}-01$"))
    expect(page.locator("#id_date_of_birth + .datetimeshortcuts .date-icon")).to_have_count(0)


def test_time_shortcut_fills_the_field(visit: Callable[[str], Page], book: Book) -> None:
    """
    The time field's "Now" shortcut fills it
    """
    page = visit(reverse("admin:books_book_change", args=(book.pk,)))
    page.locator("#jazzy-tabs a", has_text="Book loans").click()
    loan_time = page.locator("#id_bookloan_set-0-loan_start_1")

    expect(loan_time).to_have_value("")
    page.locator("#bookloan_set-0 .datetimeshortcuts a", has_text="Now").click()

    expect(loan_time).to_have_value(re.compile(r"^\d{2}:\d{2}:\d{2}$"))


def test_autocomplete_field_selects_and_saves(visit: Callable[[str], Page], book: Book) -> None:
    """
    Typing in an autocomplete field finds the matching object, choosing it selects it, and it persists on save
    """
    genre = GenreFactory.create(name="Zymurgy")
    page = visit(reverse("admin:books_book_change", args=(book.pk,)))
    page.locator("#jazzy-tabs a", has_text="other").click()

    page.locator("#id_genre + .select2-container").click()
    page.locator(".select2-search__field").fill("Zymu")
    option = page.locator(".select2-results__option", has_text="Zymurgy")
    expect(option).to_have_count(1)
    option.click()

    expect(page.locator("#id_genre option:checked", has_text="Zymurgy")).to_have_count(1)
    page.locator("input[name=_continue]").first.click()

    expect(page.locator(".alert-success")).to_be_visible()
    assert book.genre.filter(pk=genre.pk).exists()


def test_inline_extra_form_saves(visit: Callable[[str], Page]) -> None:
    """
    An inline's extra form is counted by the formset and saves (#590), with raw_id, prepopulated and
    filter_horizontal fields filled in that new form (#296, #123, #305)
    """
    library = LibraryFactory.create()
    genre = GenreFactory.create()
    author = AuthorFactory.create()
    page = visit(reverse("admin:loans_library_change", args=(library.pk,)))
    page.locator("#jazzy-tabs a", has_text="Books").click()
    form = page.locator("#books-0")

    expect(page.locator("#id_books-TOTAL_FORMS")).to_have_value("1")
    form.locator("#id_books-0-title").press_sequentially("A Tale of Two Cities")
    expect(form.locator("#id_books-0-isbn")).to_have_value("a-tale-of-two")
    form.locator("#id_books-0-published_on").fill("2020-01-01")
    form.locator("#id_books-0-summary").fill("It was the best of times")
    form.locator(f"#id_books-0-genre_from option[value='{genre.pk}']").dblclick()
    form.locator("#id_books-0-author").fill(str(author.pk))
    page.locator("input[name=_save]").click()

    expect(page.locator(".alert-success")).to_be_visible()
    assert library.books.get().genre.get() == genre


def test_inline_added_row_prepopulates(visit: Callable[[str], Page]) -> None:
    """
    prepopulated_fields work in inline forms added with "Add another" (#123)
    """
    library = LibraryFactory.create()
    page = visit(reverse("admin:loans_library_change", args=(library.pk,)))

    page.locator("#jazzy-tabs a", has_text="Books").click()
    page.locator("#books-group .add-row a").click()
    page.locator("#id_books-1-title").press_sequentially("Bleak House")

    expect(page.locator("#id_books-1-isbn")).to_have_value("bleak-house")


def test_related_modal_lookup_fills_raw_id_in_added_inline_row(
    visit: Callable[[str], Page], custom_jazzmin_settings: Settings
) -> None:
    """
    The raw_id lookup in an inline form added with "Add another" fills that form's field (#296)
    """
    custom_jazzmin_settings.related_modal_active = True
    library = LibraryFactory.create()
    author = AuthorFactory.create()
    page = visit(reverse("admin:loans_library_change", args=(library.pk,)))

    page.locator("#jazzy-tabs a", has_text="Books").click()
    page.locator("#books-group .add-row a").click()
    page.click("#lookup_id_books-1-author")
    page.wait_for_function("document.querySelector('.modal.show iframe')?.contentWindow.opener === window")
    page.frame_locator(".modal.show iframe").locator(f"a[data-popup-opener='{author.pk}']").click()

    expect(page.locator(".modal.show")).to_have_count(0)
    expect(page.locator("#id_books-1-author")).to_have_value(str(author.pk))


@pytest.mark.parametrize("widget", ["filter_horizontal", "filter_vertical"])
def test_inline_filter_widgets_fit(visit: Callable[[str], Page], monkeypatch: pytest.MonkeyPatch, widget: str) -> None:
    """
    filter_horizontal puts its boxes side by side and filter_vertical stacks them, inside the inline (#305, #122)
    """
    monkeypatch.setattr(LibraryBooksInline, "filter_horizontal", ())
    monkeypatch.setattr(LibraryBooksInline, widget, ("genre",))
    library = LibraryFactory.create()
    page = visit(reverse("admin:loans_library_change", args=(library.pk,)))
    page.locator("#jazzy-tabs a", has_text="Books").click()

    form = page.locator("#books-0").bounding_box()
    available = page.locator("#books-0 .selector-available").bounding_box()
    chosen = page.locator("#books-0 .selector-chosen").bounding_box()
    assert form and available and chosen
    assert form["x"] <= available["x"] and chosen["x"] + chosen["width"] <= form["x"] + form["width"]
    if widget == "filter_horizontal":
        assert available["x"] + available["width"] <= chosen["x"]
    else:
        assert available["y"] + available["height"] <= chosen["y"]


class ExtraActionForm(ActionForm):
    quantity_days = forms.IntegerField(required=False)


def test_action_form_fields_show_their_labels(visit: Callable[[str], Page], monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Extra fields on a custom action_form show their labels; only the action select's is visually hidden (#598)
    """
    monkeypatch.setattr(BookLoanAdmin, "action_form", ExtraActionForm)
    BookLoanFactory.create()
    page = visit(reverse("admin:loans_bookloan_changelist"))

    expect(page.get_by_label("Quantity days").first).to_be_visible()
    expect(page.get_by_label("Action:").first).to_be_visible()
    expect(page.locator(".actions label span.visually-hidden").first).to_have_text("Action:")


@pytest.mark.parametrize("template", ["admin/edit_inline/stacked.html", "admin/edit_inline/tabular.html"])
def test_html_tables_in_inlines_get_no_inline_controls(
    visit: Callable[[str], Page], monkeypatch: pytest.MonkeyPatch, template: str
) -> None:
    """
    A table inside a read-only field (rich text, say) is left alone by the inline's add and remove controls (#402)
    """
    monkeypatch.setattr(
        BookLoanInline, "notes", lambda self, obj: mark_safe("<table><tr><td>A</td></tr></table>"), raising=False
    )
    monkeypatch.setattr(BookLoanInline, "readonly_fields", ("notes",))
    monkeypatch.setattr(BookLoanInline, "fields", ("imprint", "notes"))
    monkeypatch.setattr(BookLoanInline, "template", template)
    loan = BookLoanFactory.create()
    assert loan.book
    page = visit(reverse("admin:books_book_change", args=(loan.book.pk,)))
    page.locator("#jazzy-tabs a", has_text="Book loans").click()

    expect(page.locator(".field-notes table").first).to_be_visible()
    expect(page.locator(".field-notes table :is(a, button)")).to_have_count(0)


def test_date_picker_opens_by_its_field_in_a_tabular_inline(
    visit: Callable[[str], Page], monkeypatch: pytest.MonkeyPatch
) -> None:
    """
    The calendar for a date in a tabular inline opens under its field, not across the page (#385)
    """
    monkeypatch.setattr(BookLoanInline, "template", "admin/edit_inline/tabular.html")
    loan = BookLoanFactory.create()
    assert loan.book
    page = visit(reverse("admin:books_book_change", args=(loan.book.pk,)))
    page.locator("#jazzy-tabs a", has_text="Book loans").click()
    field = page.locator("#id_bookloan_set-0-due_back")
    field.click()
    expect(page.locator(".flatpickr-calendar.open")).to_be_visible()

    # flatpickr slides the calendar in, so wait until it settles below the field
    page.wait_for_function(
        """() => {
            const field = document.querySelector('#id_bookloan_set-0-due_back').getBoundingClientRect();
            const calendar = document.querySelector('.flatpickr-calendar.open').getBoundingClientRect();
            const gap = calendar.top - field.bottom;
            return Math.abs(calendar.left - field.left) < 20 && gap >= 0 && gap < 20;
        }"""
    )


def test_save_buttons_fit_their_text_at_every_width(visit: Callable[[str], Page], book: Book) -> None:
    """
    The change form's save buttons never clip their text or leave their card as the window narrows (#449)
    """
    page = visit(reverse("admin:books_book_change", args=(book.pk,)))

    misfits = {}
    for width in range(576, 1500, 48):
        page.set_viewport_size({"width": width, "height": 800})
        # AdminLTE's layout transitions take a few frames to reach the new width, even with reduced motion
        page.wait_for_function("!document.getAnimations().some(a => a.playState === 'running')")
        misfits[width] = page.evaluate(
            """() => {
                const edge = document.querySelector('#jazzy-actions').getBoundingClientRect().right;
                return [...document.querySelectorAll('#jazzy-actions :is(.btn, input[type=submit])')]
                    .filter(b => b.offsetParent)
                    .filter(b => b.scrollWidth > b.clientWidth + 1 || b.getBoundingClientRect().right > edge)
                    .map(b => b.value || b.textContent);
            }"""
        )

    assert {width: buttons for width, buttons in misfits.items() if buttons} == {}


@pytest.mark.parametrize("changeform_format", ["single", "horizontal_tabs", "vertical_tabs", "collapsible"])
def test_save_buttons_sit_below_a_full_width_form(
    visit: Callable[[str], Page],
    book: Book,
    custom_jazzmin_settings: Settings,
    settings: DjangoSettings,
    changeform_format: str,
) -> None:
    """
    actions_below_form puts the save buttons in a row under the form, in every layout and on a phone (#645)
    """
    settings.JAZZMIN_UI_TWEAKS = UITweaks(actions_below_form=True)
    custom_jazzmin_settings.changeform_format = changeform_format
    page = visit(reverse("admin:books_book_change", args=(book.pk,)))

    fields = page.locator("#book_form > .row > div").first.bounding_box()
    actions = page.locator("#jazzy-actions").bounding_box()
    assert fields and actions
    assert actions["y"] >= fields["y"] + fields["height"]
    assert actions["width"] > 900  # of a 1280px page, beside the sidebar
    page.set_viewport_size({"width": 375, "height": 800})
    # The page takes a moment to settle after a resize
    page.wait_for_function("document.documentElement.scrollWidth <= document.documentElement.clientWidth")

    page.locator("#jazzy-actions [name=_save]").click()
    expect(page.locator(".alert-success")).to_be_visible()


@pytest.mark.parametrize("show_sidebar", [True, False])
@pytest.mark.parametrize("sticky", [True, False])
def test_save_buttons_stay_in_view_only_when_sticky(
    visit: Callable[[str], Page],
    book: Book,
    custom_jazzmin_settings: Settings,
    settings: DjangoSettings,
    sticky: bool,
    show_sidebar: bool,
) -> None:
    """
    actions_sticky_top keeps the save buttons in view, clear of a fixed navbar, as a long form scrolls
    """
    # Without the sidebar, the test app's navbar wraps and is taller than the gap left for it
    settings.JAZZMIN_UI_TWEAKS = UITweaks(actions_sticky_top=sticky, navbar_fixed=show_sidebar)
    custom_jazzmin_settings.changeform_format = "single"
    custom_jazzmin_settings.show_sidebar = show_sidebar
    page = visit(reverse("admin:books_book_change", args=(book.pk,)))
    page.set_viewport_size({"width": 1280, "height": 500})

    page.evaluate("window.scrollTo({top: 700, behavior: 'instant'})")
    page.wait_for_function("window.scrollY === 700")

    navbar = page.locator("#jazzy-navbar").bounding_box()
    actions = page.locator("#jazzy-actions").bounding_box()
    assert navbar and actions
    if sticky:
        assert navbar["y"] + navbar["height"] <= actions["y"] < 100
    else:
        assert actions["y"] + actions["height"] < 0


def test_ui_builder_moves_the_save_buttons(
    visit: Callable[[str], Page], book: Book, custom_jazzmin_settings: Settings
) -> None:
    custom_jazzmin_settings.show_ui_builder = True
    page = visit(reverse("admin:books_book_change", args=(book.pk,)))
    expect(page.locator("#jazzy-actions .d-grid")).to_be_visible()

    page.click("#jazzy-navbar [aria-controls='jazzy-ui-builder']")
    with page.expect_navigation():
        page.get_by_label("Save buttons below the form").check()

    expect(page.locator("#jazzy-actions .d-flex [name=_save]")).to_be_visible()
    expect(page.locator("#codeBox code")).to_contain_text("'actions_below_form': True")


def test_brand_icons_show_in_the_side_menu(visit: Callable[[str], Page], custom_jazzmin_settings: Settings) -> None:
    """
    Font Awesome brand icons work for models and as the default icon (#600)
    """
    custom_jazzmin_settings.icons = {"books.book": "fab fa-microsoft"}
    custom_jazzmin_settings.default_icon_children = "fab fa-github"
    page = visit(reverse("admin:index"))

    for icon in (
        ".app-sidebar a[href$='/books/book/'] i.fa-microsoft",
        ".app-sidebar a[href$='/books/author/'] i.fa-github",
    ):
        assert "Brands" in page.locator(icon).evaluate("i => getComputedStyle(i).fontFamily")
        assert page.locator(icon).evaluate("i => getComputedStyle(i, '::before').content") not in (
            "none",
            "normal",
            '""',
        )


def drag(touch: CDPSession, x: float, y: float, dx: float = 0, dy: float = 0) -> None:
    """Put a finger down and move it, without lifting it. Real touches, so the browser may take them to scroll"""
    touch.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y}]})
    for step in range(1, 6):
        point = {"x": x + dx * step / 5, "y": y + dy * step / 5}
        touch.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [point]})


def test_message_toasts_hide_by_level(visit: Callable[[str], Page], settings: DjangoSettings, page: Page) -> None:
    """
    Success and info toasts go after five seconds, and errors stay until they're closed
    """
    settings.JAZZMIN_UI_TWEAKS = {"message_toasts": True}
    page.clock.install()
    visit(reverse("make_messages"))
    success = page.locator(".toast", has_text="Success message")
    error = page.locator(".toast", has_text="Error message")

    expect(success).to_be_in_viewport(ratio=1)
    expect(error).to_be_in_viewport(ratio=1)
    page.clock.run_for(4000)
    expect(success).to_be_visible()
    page.clock.run_for(2000)
    expect(success).to_be_hidden()
    page.clock.run_for(60_000)
    expect(error).to_be_visible()

    error.get_by_role("button", name="Close").click()
    expect(error).to_be_hidden()


@pytest.mark.parametrize(("distance", "dismissed"), [(-150, True), (150, True), (40, False)])
def test_message_toasts_swipe_away(
    visit: Callable[[str], Page], settings: DjangoSettings, page: Page, distance: int, dismissed: bool
) -> None:
    """
    A long sideways swipe dismisses a toast, either way, and a short one puts it back
    """
    settings.JAZZMIN_UI_TWEAKS = {"message_toasts": True}
    page.set_viewport_size({"width": 375, "height": 667})
    visit(reverse("make_messages"))
    error = page.locator(".toast", has_text="Error message")
    box = error.bounding_box()
    assert box

    touch = page.context.new_cdp_session(page)
    drag(touch, box["x"] + box["width"] / 2, box["y"] + box["height"] / 2, dx=distance)
    expect(error).to_have_css("translate", f"{distance}px")
    touch.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})

    expect(error).to_be_visible(visible=not dismissed)
    assert error.evaluate("el => el.style.translate") == ""


def test_tall_stack_of_toasts_scrolls_by_touch(
    visit: Callable[[str], Page], settings: DjangoSettings, page: Page
) -> None:
    """
    Dragging up on more toasts than fit the screen scrolls them, not the page behind
    """
    settings.JAZZMIN_UI_TWEAKS = {"message_toasts": True}
    page.set_viewport_size({"width": 375, "height": 200})
    visit(reverse("make_messages"))

    drag(page.context.new_cdp_session(page), 150, 150, dy=-100)

    page.wait_for_function("document.getElementById('jazzy-toasts').scrollTop > 0")
    assert page.evaluate("window.scrollY") == 0


def test_close_buttons_show_in_themes_with_a_white_icon(visit: Callable[[str], Page], settings: DjangoSettings) -> None:
    """
    Cyborg's close icon is already white, so Bootstrap's dark mode filter would turn it black on black
    """
    settings.JAZZMIN_UI_TWEAKS = {"theme": "cyborg"}
    page = visit(reverse("make_messages"))

    expect(page.locator(".alert .btn-close").first).to_have_css("filter", "brightness(0) invert(1)")


@pytest.mark.parametrize(
    ("language", "position", "right", "bottom"),
    [
        ("en", "bottom-end", True, True),
        ("ar", "bottom-end", False, True),
        ("en", "top-start", False, False),
        ("ar", "top-start", True, False),
    ],
)
def test_message_toasts_corner_follows_text_direction(
    visit: Callable[[str], Page],
    settings: DjangoSettings,
    page: Page,
    base_url: str,
    language: str,
    position: str,
    right: bool,
    bottom: bool,
) -> None:
    """
    End is the right, and the left in a right-to-left language, and toasts at the top clear the navbar
    """
    settings.JAZZMIN_UI_TWEAKS = {"message_toasts": True, "message_toasts_position": position}
    page.context.add_cookies([{"name": settings.LANGUAGE_COOKIE_NAME, "value": language, "url": base_url}])
    visit(reverse("make_messages"))
    box = page.locator(".toast").first.bounding_box()
    navbar = page.locator("#jazzy-navbar").bounding_box()
    assert box and navbar and page.viewport_size

    assert (box["x"] > page.viewport_size["width"] / 2) is right
    assert (box["y"] > page.viewport_size["height"] / 2) is bottom
    assert box["y"] >= navbar["y"] + navbar["height"]
