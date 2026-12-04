import pytest
from bs4 import BeautifulSoup
from django.contrib.auth.models import User
from django.http import HttpRequest
from django.test import Client
from django.urls import reverse

from jazzmin.settings import UserSettings
from jazzmin.templatetags.jazzmin import SideMenuApp

from .test_app.library.factories import UserFactory
from .utils import as_tag, parse_sidemenu, parse_topmenu, parse_usermenu


@pytest.mark.django_db
def test_side_menu(admin_client: Client, custom_jazzmin_settings: UserSettings) -> None:
    """
    All menu tweaking settings work as expected
    """
    url = reverse("admin:index")
    # Third-party apps installed for their own tests
    custom_jazzmin_settings["hide_apps"] = ["filer", "extras"]

    response = admin_client.get(url)

    assert parse_sidemenu(response) == {
        "Administration": ["/en/admin/admin/logentry/"],
        "Authentication and Authorization": [
            "/en/admin/auth/group/",
            "/en/admin/auth/user/",
        ],
        "Books": [
            "/en/admin/books/author/",
            "/en/admin/books/book/",
            "/en/admin/books/genre/",
        ],
        "Global": ["/en/admin/"],
        "Loans": [
            "/make_messages/",
            "/en/admin/loans/bookloan/",
            "/en/admin/loans/library/",
            "/en/admin/loans/bookloan/custom_view",
        ],
    }

    custom_jazzmin_settings["hide_models"] = ["auth.user"]
    response = admin_client.get(url)

    assert parse_sidemenu(response) == {
        "Global": ["/en/admin/"],
        "Authentication and Authorization": ["/en/admin/auth/group/"],
        "Books": [
            "/en/admin/books/author/",
            "/en/admin/books/book/",
            "/en/admin/books/genre/",
        ],
        "Loans": [
            "/make_messages/",
            "/en/admin/loans/bookloan/",
            "/en/admin/loans/library/",
            "/en/admin/loans/bookloan/custom_view",
        ],
        "Administration": ["/en/admin/admin/logentry/"],
    }


@pytest.mark.django_db
def test_permissions_on_custom_links(client: Client, custom_jazzmin_settings: UserSettings) -> None:
    """
    we honour permissions for the rendering of custom links
    """
    user = UserFactory.create()
    user2 = UserFactory.create(permissions=("books.view_book",))

    url = reverse("admin:index")

    custom_jazzmin_settings["custom_links"] = {
        "books": [
            {
                "name": "Make Messages",
                "url": "make_messages",
                "icon": "fa-comments",
                "permissions": ["books.view_book"],
            }
        ]
    }

    client.force_login(user)
    response = client.get(url)
    assert parse_sidemenu(response) == {"Global": ["/en/admin/"]}

    client.force_login(user2)
    response = client.get(url)
    assert parse_sidemenu(response) == {
        "Global": ["/en/admin/"],
        "Books": ["/make_messages/", "/en/admin/books/book/"],
    }


@pytest.mark.django_db
def test_top_menu(admin_client: Client, custom_jazzmin_settings: UserSettings) -> None:
    """
    Top menu renders out as expected
    """
    url = reverse("admin:index")

    custom_jazzmin_settings["topmenu_links"] = [
        {"name": "Home", "url": "admin:index", "permissions": ["auth.view_user"]},
        {
            "name": "Support",
            "url": "https://github.com/farridav/django-jazzmin/issues",
            "new_window": True,
        },
        {"model": "auth.User"},
        {"app": "books"},
    ]

    response = admin_client.get(url)

    assert parse_topmenu(response) == [
        {"name": "Home", "link": "/en/admin/"},
        {
            "name": "Support",
            "link": "https://github.com/farridav/django-jazzmin/issues",
        },
        {"name": "Users", "link": "/en/admin/auth/user/"},
        {
            "name": "Books",
            "link": "#",
            "children": [
                {"name": "Genres", "link": "/en/admin/books/genre/"},
                {"name": "Books", "link": "/en/admin/books/book/"},
                {"name": "Authors", "link": "/en/admin/books/author/"},
            ],
        },
    ]


@pytest.mark.django_db
def test_user_menu(admin_user: User, client: Client, custom_jazzmin_settings: UserSettings) -> None:
    """
    The User menu renders out as expected
    """
    url = reverse("admin:index")

    custom_jazzmin_settings["usermenu_links"] = [
        {"name": "Home", "url": "admin:index", "permissions": ["auth.view_user"]},
        {
            "name": "Support",
            "url": "https://github.com/farridav/django-jazzmin/issues",
            "new_window": True,
        },
        {"model": "auth.User"},
    ]

    client.force_login(admin_user)
    response = client.get(url)

    assert parse_usermenu(response) == [
        {"link": "/en/admin/password_change/", "name": "Change password"},
        {"link": "/en/admin/logout/", "name": "Log out"},
        {"link": "/en/admin/", "name": "Home"},
        {
            "link": "https://github.com/farridav/django-jazzmin/issues",
            "name": "Support",
        },
        {"link": "/en/admin/auth/user/", "name": "Users"},
        {
            "link": f"/en/admin/auth/user/{admin_user.pk}/change/",
            "name": "See Profile",
        },
    ]


@pytest.mark.django_db
def test_hide_apps_ignores_case(
    admin_client: Client, custom_jazzmin_settings: UserSettings, monkeypatch: pytest.MonkeyPatch
) -> None:
    """
    hide_apps matches app labels that aren't lower case, as AppConfig.label allows
    """
    from django.contrib.admin import AdminSite

    get_app_list = AdminSite.get_app_list

    def with_mixed_case_label(self: AdminSite, request: HttpRequest, app_label: str | None = None) -> list[SideMenuApp]:
        apps: list[SideMenuApp] = get_app_list(self, request, app_label)
        for app in apps:
            if app["app_label"] == "books":
                app["app_label"] = "Books"
        return apps

    monkeypatch.setattr(AdminSite, "get_app_list", with_mixed_case_label)
    custom_jazzmin_settings["hide_apps"] = ["Books"]

    response = admin_client.get(reverse("admin:index"))

    assert "Books" not in parse_sidemenu(response)


@pytest.mark.django_db
def test_is_visible_decides_per_request(admin_client: Client, custom_jazzmin_settings: UserSettings) -> None:
    """
    A link's is_visible callable gets the request, so menus can depend on anything about it
    """
    custom_jazzmin_settings["topmenu_links"] = [
        {"name": "Always", "url": "admin:index"},
        {"name": "Changelists only", "url": "admin:index", "is_visible": lambda request: "/books/" in request.path},
    ]

    on_index = [link["name"] for link in parse_topmenu(admin_client.get(reverse("admin:index")))]
    on_books = [link["name"] for link in parse_topmenu(admin_client.get(reverse("admin:books_book_changelist")))]

    assert on_index == ["Always"]
    assert on_books == ["Always", "Changelists only"]


@pytest.mark.django_db
def test_side_menu_custom_link_opens_new_window(admin_client: Client, custom_jazzmin_settings: UserSettings) -> None:
    """
    new_window on a custom link is honoured in the side menu, as it is in the top and user menus (#421)
    """
    custom_jazzmin_settings["custom_links"] = {
        "books": [{"name": "Docs", "url": "https://example.com", "new_window": True}]
    }
    soup = BeautifulSoup(admin_client.get(reverse("admin:index")).content, "html.parser")

    link = as_tag(soup.select_one('#jazzy-sidebar a[href="https://example.com"]'))
    assert link["target"] == "_blank"
    assert link["rel"] == ["noopener", "noreferrer"]


@pytest.mark.django_db
def test_menu_names_keep_verbose_name_casing(admin_client: Client, custom_jazzmin_settings: UserSettings) -> None:
    """
    Model names follow Django's capfirst rather than being forced into title case (#609)
    """
    custom_jazzmin_settings["topmenu_links"] = [{"model": "loans.bookloan"}]

    assert parse_topmenu(admin_client.get(reverse("admin:index"))) == [
        {"name": "Book loans", "link": "/en/admin/loans/bookloan/"}
    ]


@pytest.mark.django_db
def test_dashboard_buttons_follow_permissions(client: Client) -> None:
    """
    The dashboard offers Add and Change to a user who can change a model, and only View to one who can view it
    """
    books = reverse("admin:books_book_changelist")
    editor = UserFactory.create(permissions=("books.view_book", "books.add_book", "books.change_book"))
    viewer = UserFactory.create(permissions=("books.view_book",))

    client.force_login(editor)
    soup = BeautifulSoup(client.get(reverse("admin:index")).content, "html.parser")
    assert soup.select_one(f'a.addlink[href="{reverse("admin:books_book_add")}"]')
    assert soup.select_one(f'a.changelink[href="{books}"]')

    client.force_login(viewer)
    soup = BeautifulSoup(client.get(reverse("admin:index")).content, "html.parser")
    assert soup.select_one(f'a.viewlink[href="{books}"]')
    assert not soup.select_one("a.addlink")
