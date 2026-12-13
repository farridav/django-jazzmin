import re
from datetime import date

import django
import pytest
from bs4 import BeautifulSoup
from django.contrib import messages
from django.contrib.admin import site
from django.contrib.auth.models import User
from django.core import mail
from django.template.loader import render_to_string
from django.test import Client, RequestFactory
from django.urls import reverse
from django.utils import translation
from pytest_django.fixtures import Settings as DjangoSettings

from jazzmin.settings import Settings

from .test_app.library.books.admin import BookAdmin
from .test_app.library.books.models import Book
from .test_app.library.factories import BookFactory, BookLoanFactory, UserFactory
from .utils import as_tag, form_data, templates_used


@pytest.mark.django_db
def test_login(client: Client, admin_user: User) -> None:
    """
    We can render the login page, and logging in lands us on the dashboard
    """
    url = reverse("admin:login")

    response = client.get(url)

    assert response.status_code == 200
    assert templates_used(response) == {"admin/login.html", "registration/base.html"}

    next_url = as_tag(BeautifulSoup(response.content, "html.parser").find("input", attrs={"name": "next"}))["value"]
    response = client.post(url, data={"username": admin_user.username, "password": "password", "next": next_url})

    assert response["Location"] == reverse("admin:index")


@pytest.mark.django_db
def test_logout(admin_client: Client) -> None:
    """
    We can log out, and render the logout page
    """
    url = reverse("admin:logout")

    response = admin_client.post(url)

    assert response.status_code == 200
    assert templates_used(response) == {"registration/logged_out.html", "registration/base.html"}


@pytest.mark.django_db
def test_reset_password(client: Client, admin_user: User) -> None:
    """
    We can render the password reset views
    """
    # Step 1: Password reset form
    url = reverse("admin_password_reset")

    response = client.get(url)

    assert response.status_code == 200
    assert templates_used(response) == {"registration/password_reset_form.html", "registration/base.html"}

    # Step 2: Password reset done
    response = client.post(
        url,
        data={"email": admin_user.email},
        follow=True,
    )

    assert response.status_code == 200
    assert response.resolver_match.url_name == "password_reset_done"
    assert templates_used(response) == {"registration/password_reset_done.html", "registration/base.html"}
    assert "We’ve emailed you instructions for setting your password" in response.content.decode()

    # Get password reset link from reset email
    email = mail.outbox[0]
    match = re.search(r"https?://[^/]*(/.*reset/\S*)", str(email.body))
    assert match
    url = match.group(1)

    # Step 3: Password reset confirm
    response = client.get(url, follow=True)

    assert response.status_code == 200
    assert response.resolver_match.url_name == "password_reset_confirm"
    assert templates_used(response) == {"registration/password_reset_confirm.html", "registration/base.html"}

    # Step 4: Password reset complete
    response = client.post(
        response.request["PATH_INFO"],
        data={"username": admin_user.username, "new_password1": "new_password", "new_password2": "new_password"},
        follow=True,
    )

    assert response.status_code == 200
    assert response.resolver_match.url_name == "password_reset_complete"
    assert templates_used(response) == {"registration/password_reset_complete.html", "registration/base.html"}
    assert "Your password has been set." in response.content.decode()


@pytest.mark.django_db
def test_password_change(admin_client: Client) -> None:
    """
    We can render the password change form, and successfully change our password
    """
    url = reverse("admin:password_change")

    response = admin_client.get(url)

    assert response.status_code == 200
    assert templates_used(response) == {
        "registration/password_change_form.html",
        "admin/base_site.html",
        "admin/base.html",
    }

    response = admin_client.post(
        url,
        data={"old_password": "password", "new_password1": "PickleRick123!!", "new_password2": "PickleRick123!!"},
        follow=True,
    )

    assert "Password change successful" in response.content.decode()
    assert templates_used(response) == {
        "registration/password_change_done.html",
        "admin/base.html",
        "admin/base_site.html",
    }


@pytest.mark.django_db
def test_admin_can_disable_password_login(admin_client: Client) -> None:
    """
    The user password page keeps Django's choice to disable password-based login
    """
    user = UserFactory.create()
    url = reverse("admin:auth_user_password_change", args=(user.pk,))

    page = BeautifulSoup(admin_client.get(url).content, "html.parser")
    assert page.select_one("#id_usable_password input[value=false]")
    assert page.select_one("input[name=unset-password]")

    admin_client.post(url, data={"usable_password": "false", "unset-password": "1"})
    user.refresh_from_db()
    assert not user.has_usable_password()


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("template", "heading"), [("admin/404.html", "Page not found"), ("admin/500.html", "Server error")]
)
def test_admin_error_pages(rf: RequestFactory, admin_user: User, template: str, heading: str) -> None:
    """
    Django's spare admin error templates render inside jazzmin's layout, for projects that use them
    """
    request = rf.get("/")
    request.current_app = site.name
    request.user = admin_user
    page = BeautifulSoup(render_to_string(template, site.each_context(request), request), "html.parser")

    h1 = page.select_one("h1")
    assert h1 is not None and h1.get_text(strip=True) == heading
    assert page.select_one(".breadcrumb .active") is not None


@pytest.mark.django_db
def test_dashboard(admin_client: Client) -> None:
    """
    We can render the dashboard
    """
    response = admin_client.get(reverse("admin:index"))

    assert response.status_code == 200
    assert templates_used(response) == {"admin/index.html", "admin/base_site.html", "admin/base.html"}


@pytest.mark.django_db
def test_dashboard_counts(client: Client, custom_jazzmin_settings: Settings) -> None:
    """
    The dashboard shows record counts for the dashboard_counts models the user can view, and skips unknown models
    """
    custom_jazzmin_settings.dashboard_counts = ["books.Book", "auth.user", "books.nonsense"]
    BookFactory.create_batch(3)
    user = UserFactory.create(is_staff=True, permissions=["books.view_book"])
    client.force_login(user)

    soup = BeautifulSoup(client.get(reverse("admin:index")).content, "html.parser")

    counts = [
        (as_tag(box.select_one(".info-box-text")).text, as_tag(box.select_one(".info-box-number")).text)
        for box in soup.select(".info-box")
    ]
    assert counts == [("Books", "3")]


@pytest.mark.django_db
def test_app_index(admin_client: Client, custom_jazzmin_settings: Settings) -> None:
    """
    The app index lists only that app's models, without the dashboard's counts or recent actions
    """
    custom_jazzmin_settings.dashboard_counts = ["books.book", "auth.user"]

    soup = BeautifulSoup(admin_client.get(reverse("admin:app_list", args=("books",))).content, "html.parser")

    assert [a.text for a in soup.select(".card td:first-child a")] == ["Authors", "Books", "Genres"]
    assert not soup.select(".info-box, #recent-actions-module")


@pytest.mark.django_db
def test_detail(admin_client: Client) -> None:
    """
    We can render the detail view, and saving the form as rendered changes our object
    """
    book = BookFactory.create()
    url = reverse("admin:books_book_change", args=(book.pk,))

    response = admin_client.get(url)

    assert response.status_code == 200
    assert templates_used(response) == {
        "admin/base.html",
        "admin/base_site.html",
        "admin/change_form.html",
        "admin/change_form_object_tools.html",
        "admin/edit_inline/stacked.html",
        "admin/includes/fieldset.html",
        "admin/prepopulated_fields_js.html",
        "admin/submit_line.html",
        "admin/widgets/date.html",
        "admin/widgets/foreign_key_raw_id.html",
        "admin/widgets/related_widget_wrapper.html",
        "admin/widgets/split_datetime.html",
        "jazzmin/includes/horizontal_tabs.html",
    }

    data = form_data(response, "book_form")
    data["title"] = "A changed title"
    response = admin_client.post(url, data=data, follow=True)

    assert response.resolver_match.url_name == "books_book_changelist"
    book.refresh_from_db()
    assert book.title == "A changed title"


@pytest.mark.django_db
def test_list(admin_client: Client) -> None:
    """
    We can render the list view
    """
    BookFactory.create_batch(5)

    response = admin_client.get(reverse("admin:books_book_changelist"))

    assert response.status_code == 200
    assert templates_used(response) == {
        "admin/actions.html",
        "admin/base.html",
        "admin/base_site.html",
        "admin/change_list.html",
        "admin/change_list_object_tools.html",
        "admin/change_list_results.html",
        "admin/date_hierarchy.html",
        "admin/pagination.html",
        "admin/search_form.html",
    }


@pytest.mark.django_db
def test_list_pagination(admin_client: Client) -> None:
    """
    Pagination renders previous/next links around the page numbers, with the current page active (#655)
    """
    BookFactory.create_batch(45)  # 3 pages at list_per_page = 20

    response = admin_client.get(reverse("admin:books_book_changelist") + "?p=2")
    items = BeautifulSoup(response.content, "html.parser").select("ul.pagination li")

    assert [li.text.strip() for li in items] == ["«", "1", "2", "3", "»"]
    assert "active" in items[2]["class"]
    assert as_tag(items[0].a)["href"] == "?p=1"
    assert as_tag(items[-1].a)["href"] == "?p=3"


@pytest.mark.django_db
def test_list_filters(admin_client: Client) -> None:
    """
    List filters render as dropdowns with the active choice selected, and other query params are kept
    """
    BookLoanFactory.create()

    response = admin_client.get(reverse("admin:loans_bookloan_changelist") + "?status__exact=a&o=1")
    soup = BeautifulSoup(response.content, "html.parser")

    status = as_tag(soup.find("select", attrs={"data-name": "status"}))
    selected = as_tag(status.find("option", selected=True))
    assert (selected["data-name"], selected["value"]) == ("status__exact", "a")
    assert soup.find("select", attrs={"data-name": "due_back"}) is not None
    assert soup.find("input", attrs={"type": "hidden", "name": "o", "value": "1"}) is not None


@pytest.mark.django_db
def test_history(admin_client: Client) -> None:
    """
    We can render the object history page
    """
    book = BookFactory.create()

    response = admin_client.get(reverse("admin:books_book_history", args=(book.pk,)))

    assert response.status_code == 200
    assert templates_used(response) == {"admin/object_history.html", "admin/base.html", "admin/base_site.html"}


@pytest.mark.django_db
def test_delete(admin_client: Client) -> None:
    """
    We can load the confirm delete page, and POST it, and it deletes our object
    """
    book = BookFactory.create()
    url = reverse("admin:books_book_delete", args=(book.pk,))

    response = admin_client.get(url)

    assert response.status_code == 200
    assert templates_used(response) == {
        "admin/delete_confirmation.html",
        "admin/base_site.html",
        "admin/base.html",
        "admin/includes/object_delete_summary.html",
    }

    response = admin_client.post(url, data={"post": "yes"}, follow=True)

    # We deleted our object, and are now back on the changelist
    assert not Book.objects.all().exists()
    assert response.resolver_match.url_name == "books_book_changelist"


@pytest.mark.django_db
def test_messages_styled_by_level(admin_client: Client, settings: DjangoSettings) -> None:
    """
    Messages are styled by level, so projects that rename them with MESSAGE_TAGS keep their alert colours
    """
    settings.MESSAGE_TAGS = {messages.SUCCESS: "ok"}
    url = reverse("admin:books_book_change", args=(BookFactory.create().pk,))

    response = admin_client.post(url, data=form_data(admin_client.get(url), "book_form"), follow=True)

    assert BeautifulSoup(response.content, "html.parser").select(".alert-success")


@pytest.mark.django_db
@pytest.mark.parametrize("changeform_format", ["horizontal_tabs", "vertical_tabs", "collapsible"])
def test_sections_with_errors_are_flagged(
    admin_client: Client, custom_jazzmin_settings: Settings, changeform_format: str
) -> None:
    """
    Every tab holding a validation error says so, not just the one opened first
    """
    custom_jazzmin_settings.changeform_format = changeform_format
    url = reverse("admin:books_book_change", args=(BookFactory.create().pk,))
    data = {**form_data(admin_client.get(url), "book_form"), "isbn": ""}

    page = BeautifulSoup(admin_client.post(url, data=data).content, "html.parser")

    flagged = [
        el.get_text(strip=True) for el in page.select(":is(#jazzy-tabs, #jazzy-collapsible) :has(> .text-bg-danger)")
    ]
    assert flagged == ["otherPlease correct the error below."], flagged


@pytest.mark.django_db
@pytest.mark.skipif(django.VERSION < (6, 1), reason="Change form actions are new in Django 6.1")
def test_change_form_actions(admin_client: Client) -> None:
    book = BookFactory.create()
    assert book.author is not None
    url = reverse("admin:books_author_change", args=(book.author.pk,))

    page = BeautifulSoup(admin_client.get(url).content, "html.parser")
    assert page.select_one("#author_form select[name='CHANGE_FORM-action'] option[value='count_books']")

    data = {"CHANGE_FORM-action": "count_books", "_selected_action": book.author.pk, "index": 0}
    response = admin_client.post(url, data, follow=True)
    assert "1 books" in response.content.decode()


@pytest.mark.django_db
def test_list_search_box_is_well_formed(admin_client: Client) -> None:
    """
    The search box only carries its own attributes, falling back to a "Search" placeholder without search_help_text
    """
    response = admin_client.get(reverse("admin:books_book_changelist"))
    searchbar = as_tag(BeautifulSoup(response.content, "html.parser").find(id="searchbar"))

    assert set(searchbar.attrs) == {"class", "type", "name", "value", "id", "placeholder", "aria-label"}
    assert searchbar["placeholder"] == "Search"


@pytest.mark.django_db
def test_list_filter_input_length_reaches_the_page(admin_client: Client, monkeypatch: pytest.MonkeyPatch) -> None:
    """
    filter_input_length on a ModelAdmin is handed to the page as JSON, and left out when unset
    """
    url = reverse("admin:books_book_changelist")
    assert BeautifulSoup(admin_client.get(url).content, "html.parser").find(id="jazzmin-filter-input-length") is None

    monkeypatch.setattr(BookAdmin, "filter_input_length", {"author": 3}, raising=False)
    script = as_tag(BeautifulSoup(admin_client.get(url).content, "html.parser").find(id="jazzmin-filter-input-length"))

    assert script.string == '{"author": 3}'


@pytest.mark.django_db
def test_collapsed_inlines_stay_visible(admin_client: Client, monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Bootstrap hides anything with a collapse class, so it is stripped from inlines as it is from fieldsets (#370)
    """
    from .test_app.library.loans.admin import BookLoanInline

    monkeypatch.setattr(BookLoanInline, "classes", ["collapse", "wide"])
    book = BookFactory.create()
    response = admin_client.get(reverse("admin:books_book_change", args=(book.pk,)))
    fieldset = as_tag(BeautifulSoup(response.content, "html.parser").select_one(".inline-group fieldset.module"))

    assert "wide" in fieldset["class"]
    assert "collapse" not in fieldset["class"]


@pytest.mark.django_db
@pytest.mark.parametrize("changeform_format", ["horizontal_tabs", "vertical_tabs"])
def test_tab_panes_are_labelled_by_their_tabs(
    admin_client: Client, custom_jazzmin_settings: Settings, changeform_format: str
) -> None:
    """
    Each tab pane's aria-labelledby points at the tab link that opens it
    """
    custom_jazzmin_settings.changeform_format = changeform_format
    book = BookFactory.create()
    soup = BeautifulSoup(admin_client.get(reverse("admin:books_book_change", args=(book.pk,))).content, "html.parser")

    panes = soup.select(".tab-pane")
    assert panes
    for pane in panes:
        link = as_tag(soup.find(id=pane["aria-labelledby"]))
        assert link.name == "a" and link["href"] == f"#{pane['id']}"


@pytest.mark.django_db
def test_list_filter_facet_counts(admin_client: Client) -> None:
    """
    Django's facet counts can be switched on and off, and show in the filter options (#607)
    """
    BookLoanFactory.create(status="a")
    url = reverse("admin:loans_bookloan_changelist")

    soup = BeautifulSoup(admin_client.get(url).content, "html.parser")
    assert as_tag(soup.find("a", string=re.compile("Show counts")))["href"] == "?_facets=True"

    soup = BeautifulSoup(admin_client.get(url + "?_facets=True&status__exact=a").content, "html.parser")
    status = as_tag(soup.find("select", attrs={"data-name": "status"}))
    assert re.search(r"\(1\)", as_tag(status.find("option", selected=True)).text)
    assert soup.find("a", string=re.compile("Hide counts")) is not None
    assert soup.find("a", string=re.compile("Clear all filters")) is not None


@pytest.mark.django_db
def test_search_show_all_link_keeps_facets(admin_client: Client) -> None:
    """
    The "Show all" link after a search keeps facet counts on, as Django's own search form does
    """
    BookLoanFactory.create()
    url = reverse("admin:loans_bookloan_changelist") + "?_facets=True&q=zzz"

    soup = BeautifulSoup(admin_client.get(url).content, "html.parser")

    assert as_tag(soup.find("a", string=re.compile(r"total|Show all")))["href"] == "?_facets"


@pytest.mark.django_db
def test_app_index_lists_models_with_links(admin_client: Client) -> None:
    """
    An app's index page lists its models, each linking to its changelist
    """
    response = admin_client.get(reverse("admin:app_list", args=("books",)))
    soup = BeautifulSoup(response.content, "html.parser")

    assert response.status_code == 200
    assert "admin/app_index.html" in templates_used(response)
    assert as_tag(soup.find(id="jazzy-sidebar"))
    links = {a["href"] for a in soup.select(".app-content table a") if a.get("href")}
    assert {
        reverse("admin:books_author_changelist"),
        reverse("admin:books_book_changelist"),
        reverse("admin:books_genre_changelist"),
    } <= links


@pytest.mark.django_db
def test_user_add_form_creates_user(admin_client: Client) -> None:
    """
    The user add form renders in jazzmin's layout, and posting a username and password creates the user and lands on
    their change page
    """
    url = reverse("admin:auth_user_add")

    response = admin_client.get(url)
    soup = BeautifulSoup(response.content, "html.parser")

    assert response.status_code == 200
    assert "admin/auth/user/add_form.html" in templates_used(response)
    assert as_tag(soup.find(id="jazzy-sidebar"))
    assert "After you’ve created a user" in as_tag(soup.find(id="user_form")).text

    response = admin_client.post(
        url, data={"username": "newreader", "password1": "PickleRick123!!", "password2": "PickleRick123!!"}
    )

    user = User.objects.get(username="newreader")
    assert response["Location"] == reverse("admin:auth_user_change", args=(user.pk,))


@pytest.mark.django_db
def test_bulk_delete_action(admin_client: Client) -> None:
    """
    The delete action asks for confirmation listing the selected objects, and deletes them once confirmed
    """
    books = BookFactory.create_batch(3)
    keep = BookFactory.create()
    url = reverse("admin:books_book_changelist")
    selected = [str(b.pk) for b in books]

    response = admin_client.post(url, data={"action": "delete_selected", "_selected_action": selected})

    assert response.status_code == 200
    assert "admin/delete_selected_confirmation.html" in templates_used(response)
    page = response.content.decode()
    for book in books:
        assert book.title in page
    assert Book.objects.count() == 4

    response = admin_client.post(
        url, data={"action": "delete_selected", "_selected_action": selected, "post": "yes"}, follow=True
    )

    assert response.resolver_match.url_name == "books_book_changelist"
    assert list(Book.objects.all()) == [keep]


@pytest.mark.django_db
@pytest.mark.ignore_template_errors  # admindocs views don't set request.current_app, which the user menu defaults
@pytest.mark.parametrize(
    "url_name,kwargs",
    [
        ("django-admindocs-docroot", {}),
        ("django-admindocs-bookmarklets", {}),
        ("django-admindocs-tags", {}),
        ("django-admindocs-filters", {}),
        ("django-admindocs-views-index", {}),
        ("django-admindocs-views-detail", {"view": "django.contrib.admin.sites.AdminSite.index"}),
        ("django-admindocs-models-index", {}),
        ("django-admindocs-models-detail", {"app_label": "books", "model_name": "book"}),
        ("django-admindocs-templates", {"template": "admin/base.html"}),
    ],
)
def test_admin_docs_pages_render_inside_jazzmin(admin_client: Client, url_name: str, kwargs: dict[str, str]) -> None:
    """
    Every admin documentation page renders in jazzmin's layout, including the please-install-docutils page when
    docutils is missing
    """
    response = admin_client.get(reverse(url_name, kwargs=kwargs))
    soup = BeautifulSoup(response.content, "html.parser")

    assert response.status_code == 200
    assert as_tag(soup.find(id="jazzy-sidebar"))
    assert "admin-docs" in as_tag(soup.body)["class"]
    assert soup.select_one("#content-main .card-body")


@pytest.mark.django_db
@pytest.mark.ignore_template_errors  # admindocs views don't set request.current_app, which the user menu defaults
def test_admin_docs_take_branding_from_the_admin_site(
    admin_client: Client, custom_jazzmin_settings: Settings, monkeypatch: pytest.MonkeyPatch
) -> None:
    """
    Admin docs, which aren't served by an admin site, fall back to the default site's branding (#404)
    """
    monkeypatch.setattr(site, "site_header", "Acme admin")
    custom_jazzmin_settings.site_header = custom_jazzmin_settings.site_brand = None

    response = admin_client.get(reverse("django-admindocs-docroot"))
    soup = BeautifulSoup(response.content, "html.parser")

    assert as_tag(soup.select_one(".brand-text")).get_text(strip=True) == "Acme admin"


@pytest.mark.django_db
def test_add_book_save_buttons(admin_client: Client) -> None:
    """
    Saving a new book lands on the changelist with a success message, save and add another returns to the add form,
    and save and continue lands on the new book's change page
    """
    url = reverse("admin:books_book_add")
    existing = BookFactory.create()
    author, library, genre = existing.author, existing.library, existing.genre.first()
    assert author and genre
    existing.delete()

    def book_data(title: str, button: str) -> dict[str, str | list[str]]:
        data = form_data(admin_client.get(url), "book_form")
        data.update(
            title=title,
            author=str(author.pk),
            library=str(library.pk),
            genre=[str(genre.pk)],
            summary="A summary",
            isbn="9780123456472",
            published_on="1999-01-01",
            pages="100",
        )
        data[button] = "Save"
        return data

    response = admin_client.post(url, data=book_data("Plain", "_save"), follow=True)
    assert response.resolver_match.url_name == "books_book_changelist"
    assert BeautifulSoup(response.content, "html.parser").select(".alert-success")

    response = admin_client.post(url, data=book_data("Another", "_addanother"))
    assert response["Location"] == url

    response = admin_client.post(url, data=book_data("Continued", "_continue"))
    assert response["Location"] == reverse("admin:books_book_change", args=(Book.objects.get(title="Continued").pk,))
    assert Book.objects.count() == 3


@pytest.mark.django_db
def test_list_editable_saves_from_changelist(admin_client: Client) -> None:
    """
    Editing a list_editable column on the changelist and saving persists the change
    """
    book = BookFactory.create()
    url = reverse("admin:books_book_changelist")

    soup = BeautifulSoup(admin_client.get(url).content, "html.parser")
    assert as_tag(soup.find("input", attrs={"name": "form-0-title"}))["value"] == book.title

    data = form_data(admin_client.get(url), "changelist-form")
    data.update({"form-0-title": "Edited in the list", "_save": "Save"})
    response = admin_client.post(url, data=data, follow=True)

    book.refresh_from_db()
    assert book.title == "Edited in the list"
    assert BeautifulSoup(response.content, "html.parser").select(".alert-success")


@pytest.mark.django_db
def test_date_hierarchy_filters_rows(admin_client: Client) -> None:
    """
    The date hierarchy filters the changelist to the chosen year and month, and links down to the next level
    """
    BookFactory.create(published_on=date(1990, 3, 5), title="March nineties")
    BookFactory.create(published_on=date(1990, 7, 5), title="July nineties")
    BookFactory.create(published_on=date(1980, 3, 5), title="March eighties")
    url = reverse("admin:books_book_changelist")

    soup = BeautifulSoup(admin_client.get(url).content, "html.parser")
    years = {a["href"] for a in soup.select("a[href*='published_on__year']")}
    assert {"?published_on__year=1990", "?published_on__year=1980"} <= years

    soup = BeautifulSoup(admin_client.get(url + "?published_on__year=1990").content, "html.parser")
    assert {a.text.strip() for a in soup.select("#result_list tbody th a") if a.text.strip().endswith("nineties")} == {
        "March nineties",
        "July nineties",
    }
    months = {a["href"] for a in soup.select("a[href*='published_on__month']")}
    assert "?published_on__month=3&published_on__year=1990" in months

    soup = BeautifulSoup(
        admin_client.get(url + "?published_on__month=3&published_on__year=1990").content, "html.parser"
    )
    titles = [a.text.strip() for a in soup.select("#result_list tbody th a")]
    assert titles == ["March nineties"]
    assert soup.select("a[href*='published_on__day']")


@pytest.mark.django_db
def test_navbar_search_finds_users(admin_client: Client) -> None:
    """
    Searching from the navbar lands on the user changelist, filtered by the search term
    """
    UserFactory.create(username="findable")
    UserFactory.create(username="other")
    soup = BeautifulSoup(admin_client.get(reverse("admin:index")).content, "html.parser")
    form = as_tag(soup.select_one(f"#jazzy-navbar form[action='{reverse('admin:auth_user_changelist')}']"))
    field = as_tag(form.find("input", attrs={"type": "search"}))

    response = admin_client.get(str(form["action"]), data={str(field["name"]): "findable"})
    page = BeautifulSoup(response.content, "html.parser")

    assert response.resolver_match.url_name == "auth_user_changelist"
    assert [a.text for a in page.select("#result_list tbody th a")] == ["findable"]


@pytest.mark.django_db
def test_language_chooser_switches_language(admin_client: Client) -> None:
    """
    Picking a language in the navbar chooser switches the language of the admin pages that follow
    """
    url = reverse("admin:index")
    soup = BeautifulSoup(admin_client.get(url).content, "html.parser")
    assert as_tag(soup.html)["lang"] == "en"
    form = as_tag(soup.select_one("#jazzy-languagemenu form"))
    assert form["action"] == reverse("set_language")
    next_url = as_tag(form.find("input", attrs={"name": "next"}))["value"]

    # The request leaves the thread's active language switched, so put it back for the tests that follow
    with translation.override("en"):
        response = admin_client.post(str(form["action"]), data={"next": next_url, "language": "fr"}, follow=True)
        soup = BeautifulSoup(response.content, "html.parser")

        assert response.redirect_chain[-1][0] == "/fr/admin/"
        assert as_tag(soup.html)["lang"] == "fr"
        assert as_tag(soup.select_one("#jazzy-languagemenu button.active"))["lang"] == "fr"


@pytest.mark.django_db
def test_show_sidebar_off_removes_sidebar(admin_client: Client, custom_jazzmin_settings: Settings) -> None:
    """
    Turning show_sidebar off leaves the page without a sidebar
    """
    url = reverse("admin:index")
    assert BeautifulSoup(admin_client.get(url).content, "html.parser").find(id="jazzy-sidebar")

    custom_jazzmin_settings.show_sidebar = False
    soup = BeautifulSoup(admin_client.get(url).content, "html.parser")

    assert soup.find(id="jazzy-sidebar") is None
    assert "no-sidebar" in as_tag(soup.body)["class"]


@pytest.mark.django_db
def test_custom_css_and_js_are_linked(admin_client: Client, custom_jazzmin_settings: Settings) -> None:
    """
    custom_css and custom_js appear as a stylesheet link and a script tag
    """
    custom_jazzmin_settings.custom_css = "books/css/custom.css"
    custom_jazzmin_settings.custom_js = "books/js/custom.js"
    soup = BeautifulSoup(admin_client.get(reverse("admin:index")).content, "html.parser")

    assert soup.find("link", rel="stylesheet", href="/static/books/css/custom.css")
    assert soup.find("script", src="/static/books/js/custom.js")


@pytest.mark.django_db
def test_welcome_sign_shows_on_login(client: Client, custom_jazzmin_settings: Settings) -> None:
    """
    The welcome sign text is shown on the login page
    """
    custom_jazzmin_settings.welcome_sign = "Shh, books sleeping"
    soup = BeautifulSoup(client.get(reverse("admin:login")).content, "html.parser")

    assert as_tag(soup.select_one(".login-box-msg")).text.strip() == "Shh, books sleeping"


@pytest.mark.django_db
def test_date_hierarchy_timeline(admin_client: Client) -> None:
    """
    The date hierarchy lays out every year, then every month, across the range, linking only those with records
    """
    for published_on in (date(1950, 3, 1), date(1953, 11, 5)):
        BookFactory.create(published_on=published_on)
    url = reverse("admin:books_book_changelist")

    def timeline(query: str) -> tuple[str, list[tuple[str, bool]]]:
        page = BeautifulSoup(admin_client.get(url + query).content, "html.parser")
        nav = as_tag(page.find(id="change-list-date-hierarchy"))
        period = nav.select_one(".fw-semibold")
        slots = [(li.text.strip(), li.a is not None) for li in nav.select(".date-timeline li")]
        return (period.text if period else ""), slots

    assert timeline("") == ("", [("1950", True), ("1951", False), ("1952", False), ("1953", True)])

    period, months = timeline("?published_on__year=1953")
    assert period == "1953"
    assert len(months) == 12
    assert [label for label, linked in months if linked] == ["Nov"]


@pytest.mark.django_db
@pytest.mark.parametrize("save_on_top", [True, False])
def test_save_on_top_adds_buttons_above_the_form(
    admin_client: Client, monkeypatch: pytest.MonkeyPatch, save_on_top: bool
) -> None:
    """
    Django's ModelAdmin.save_on_top adds a row of save buttons above the fields, and the usual ones stay
    """
    monkeypatch.setattr(BookAdmin, "save_on_top", save_on_top)
    book = BookFactory.create()

    response = admin_client.get(reverse("admin:books_book_change", args=(book.pk,)))
    form = as_tag(BeautifulSoup(response.content, "html.parser").select_one("#book_form"))

    names = [field.get("name") for field in form.select(".d-flex > [name=_save], .d-grid > [name=_save], [name=title]")]
    assert names == ["_save"] * save_on_top + ["title", "_save"]
    assert form.select_one("#jazzy-actions .d-grid > [name=_save]")
