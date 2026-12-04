import re

import django
import pytest
from bs4 import BeautifulSoup
from django.contrib import messages
from django.contrib.auth.models import User
from django.core import mail
from django.test import Client
from django.urls import reverse
from pytest_django.fixtures import Settings

from jazzmin.settings import UserSettings

from .test_app.library.books.models import Book
from .test_app.library.factories import BookFactory, BookLoanFactory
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
def test_dashboard(admin_client: Client) -> None:
    """
    We can render the dashboard
    """
    response = admin_client.get(reverse("admin:index"))

    assert response.status_code == 200
    assert templates_used(response) == {"admin/index.html", "admin/base_site.html", "admin/base.html"}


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
def test_messages_styled_by_level(admin_client: Client, settings: Settings) -> None:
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
    admin_client: Client, custom_jazzmin_settings: UserSettings, changeform_format: str
) -> None:
    """
    Every tab holding a validation error says so, not just the one opened first
    """
    custom_jazzmin_settings["changeform_format"] = changeform_format
    url = reverse("admin:books_book_change", args=(BookFactory.create().pk,))
    data = {**form_data(admin_client.get(url), "book_form"), "isbn": ""}

    page = BeautifulSoup(admin_client.post(url, data=data).content, "html.parser")

    flagged = [
        el.get_text(strip=True) for el in page.select("#jazzy-tabs .text-danger, #jazzy-collapsible .text-danger")
    ]
    assert flagged == ["other"], flagged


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
    The search box only carries its own attributes, with no stray quote when there is no search_help_text
    """
    response = admin_client.get(reverse("admin:books_book_changelist"))
    searchbar = as_tag(BeautifulSoup(response.content, "html.parser").find(id="searchbar"))

    assert set(searchbar.attrs) == {"class", "style", "type", "name", "value", "id"}


@pytest.mark.django_db
def test_list_filter_input_length_reaches_the_page(admin_client: Client, monkeypatch: pytest.MonkeyPatch) -> None:
    """
    filter_input_length on a ModelAdmin is handed to the page as JSON, and left out when unset
    """
    from .test_app.library.books.admin import BookAdmin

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
    admin_client: Client, custom_jazzmin_settings: UserSettings, changeform_format: str
) -> None:
    """
    Each tab pane's aria-labelledby points at the tab link that opens it
    """
    custom_jazzmin_settings["changeform_format"] = changeform_format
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
