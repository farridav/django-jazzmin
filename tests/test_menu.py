import pytest
from django.test import RequestFactory

from jazzmin.menu import App, Group, Link, MenuEntry, Model, from_link, render_menu
from jazzmin.settings import get_settings

from .test_app.library.factories import UserFactory


@pytest.mark.django_db
def test_render_menu_filters_and_nests() -> None:
    """
    Entries the user can't see drop out, and so do groups left empty; groups nest
    """
    user = UserFactory.create(permissions=("books.view_book",))
    menu: list[MenuEntry] = [
        Group(
            "Library",
            [
                Model("books.book"),
                Model("books.author"),
                Group("Staff", [Model("auth.user"), Link("Rota", "/rota/", permissions=["auth.view_user"])]),
                Link("Help", "/help/", is_visible=lambda request: request.path == "/help-on/"),
            ],
        ),
        App("loans"),
    ]

    assert render_menu(menu, user, RequestFactory().get("/"), get_settings()) == [
        {
            "name": "Library",
            "url": "#",
            "children": [
                {
                    "name": "Books",
                    "url": "/en/admin/books/book/",
                    "children": None,
                    "new_window": False,
                    "icon": "fas fa-book",
                }
            ],
            "new_window": False,
            "icon": "fas fa-chevron-circle-right",
        }
    ]


def test_from_link_maps_each_kind() -> None:
    """
    The dict form used by topmenu_links, usermenu_links and custom_links becomes the matching entry
    """
    assert from_link({"name": "Docs", "url": "/docs/", "new_window": True}) == Link("Docs", "/docs/", new_window=True)
    assert from_link({"model": "books.book", "icon": "fas fa-book"}) == Model("books.book", icon="fas fa-book")
    assert from_link({"app": "books", "permissions": ["books.view_book"]}) == App(
        "books", permissions=["books.view_book"]
    )
    assert from_link({"name": "Nothing"}) is None
