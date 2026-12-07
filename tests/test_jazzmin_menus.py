import pytest
from bs4 import BeautifulSoup
from django.contrib.auth.models import User
from django.http import HttpRequest
from django.test import Client
from django.urls import reverse

from jazzmin.menu import App, Group, Link, MenuEntry, Model
from jazzmin.settings import Settings
from jazzmin.templatetags.jazzmin import SideMenuApp

from .test_app.library.factories import UserFactory
from .utils import as_tag, parse_sidemenu, parse_topmenu, parse_usermenu


@pytest.mark.django_db
def test_side_menu(admin_client: Client, custom_jazzmin_settings: Settings) -> None:
    """
    All menu tweaking settings work as expected
    """
    url = reverse("admin:index")
    # Third-party apps installed for their own tests
    custom_jazzmin_settings.hide_apps = ["filer", "extras", "advanced_filters", "taggit"]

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

    custom_jazzmin_settings.hide_models = ["auth.user"]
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
def test_permissions_on_custom_links(client: Client, custom_jazzmin_settings: Settings) -> None:
    """
    we honour permissions for the rendering of custom links
    """
    user = UserFactory.create()
    user2 = UserFactory.create(permissions=("books.view_book",))

    url = reverse("admin:index")

    custom_jazzmin_settings.custom_links = {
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
def test_top_menu(admin_client: Client, custom_jazzmin_settings: Settings) -> None:
    """
    Top menu renders out as expected
    """
    url = reverse("admin:index")

    custom_jazzmin_settings.topmenu_links = [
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
def test_user_menu(admin_user: User, client: Client, custom_jazzmin_settings: Settings) -> None:
    """
    The User menu renders out as expected
    """
    url = reverse("admin:index")

    custom_jazzmin_settings.usermenu_links = [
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
        {"link": "/en/admin/logout/", "name": "Log out"},
    ]


@pytest.mark.django_db
def test_hide_apps_ignores_case(
    admin_client: Client, custom_jazzmin_settings: Settings, monkeypatch: pytest.MonkeyPatch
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
    custom_jazzmin_settings.hide_apps = ["Books"]

    response = admin_client.get(reverse("admin:index"))

    assert "Books" not in parse_sidemenu(response)


@pytest.mark.django_db
def test_is_visible_decides_per_request(admin_client: Client, custom_jazzmin_settings: Settings) -> None:
    """
    A link's is_visible callable gets the request, so menus can depend on anything about it
    """
    custom_jazzmin_settings.topmenu_links = [
        {"name": "Always", "url": "admin:index"},
        {"name": "Changelists only", "url": "admin:index", "is_visible": lambda request: "/books/" in request.path},
    ]

    on_index = [link["name"] for link in parse_topmenu(admin_client.get(reverse("admin:index")))]
    on_books = [link["name"] for link in parse_topmenu(admin_client.get(reverse("admin:books_book_changelist")))]

    assert on_index == ["Always"]
    assert on_books == ["Always", "Changelists only"]


@pytest.mark.django_db
def test_side_menu_custom_link_opens_new_window(admin_client: Client, custom_jazzmin_settings: Settings) -> None:
    """
    new_window on a custom link is honoured in the side menu, as it is in the top and user menus (#421)
    """
    custom_jazzmin_settings.custom_links = {
        "books": [{"name": "Docs", "url": "https://example.com", "new_window": True}]
    }
    soup = BeautifulSoup(admin_client.get(reverse("admin:index")).content, "html.parser")

    link = as_tag(soup.select_one('#jazzy-sidebar a[href="https://example.com"]'))
    assert link["target"] == "_blank"
    assert link["rel"] == ["noopener", "noreferrer"]


@pytest.mark.django_db
def test_menu_names_keep_verbose_name_casing(admin_client: Client, custom_jazzmin_settings: Settings) -> None:
    """
    Model names follow Django's capfirst rather than being forced into title case (#609)
    """
    custom_jazzmin_settings.topmenu_links = [{"model": "loans.bookloan"}]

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


@pytest.mark.django_db
def test_side_menu_setting_replaces_the_menu_and_dashboard(
    admin_client: Client, custom_jazzmin_settings: Settings
) -> None:
    """
    side_menu takes over from the apps and models, groups nest, and the dashboard follows it
    """
    custom_jazzmin_settings.side_menu = [
        Group("Library", [Model("books.book"), Group("Lending", [Model("loans.bookloan"), Link("Rota", "/rota/")])]),
    ]

    response = admin_client.get(reverse("admin:index"))

    assert parse_sidemenu(response) == {
        "Global": ["/en/admin/"],
        "Library": ["/en/admin/books/book/", "#", "/en/admin/loans/bookloan/", "/rota/"],
    }
    soup = BeautifulSoup(response.content, "html.parser")
    assert [h.text.strip() for h in soup.select(".card:not(#recent-actions-module) .card-header")] == ["Library"]
    assert [th.text for th in soup.select(".card th")] == ["Lending"]


@pytest.mark.django_db
def test_menus_can_be_functions_of_the_request(admin_client: Client, custom_jazzmin_settings: Settings) -> None:
    """
    A menu setting can be a function that gets the request; a group in the top menu is a dropdown with headers
    """

    def top_menu(request: HttpRequest) -> list[MenuEntry]:
        return [Group("Reading", [Group(f"For {request.user}", [Link("Mine", "/mine/")]), Model("books.book")])]

    custom_jazzmin_settings.topmenu_links = top_menu
    response = admin_client.get(reverse("admin:index"))

    assert parse_topmenu(response) == [
        {
            "name": "Reading",
            "link": "#",
            "children": [{"name": "Mine", "link": "/mine/"}, {"name": "Books", "link": "/en/admin/books/book/"}],
        }
    ]
    soup = BeautifulSoup(response.content, "html.parser")
    reading = as_tag(soup.select_one("#jazzy-navbar .dropdown-menu"))
    assert [h.text for h in reading.select(".dropdown-header")] == [f"For {response.wsgi_request.user}"]


@pytest.mark.django_db
def test_app_in_the_user_menu_is_a_section_of_its_models(
    admin_client: Client, custom_jazzmin_settings: Settings
) -> None:
    custom_jazzmin_settings.usermenu_links = [App("books")]
    soup = BeautifulSoup(admin_client.get(reverse("admin:index")).content, "html.parser")

    user_menu = as_tag(soup.select_one("#jazzy-usermenu"))
    assert [h.text for h in user_menu.select(".dropdown-header")] == ["Books"]
    assert user_menu.select_one('a[href="/en/admin/books/book/"]')
