from typing import Any

from jazzmin.settings import get_search_model_string, get_settings


def test_get_search_model_string() -> None:
    # model name is always lower case
    assert get_search_model_string("books.Book") == "books.book"
    assert get_search_model_string("books.book") == "books.book"
    # the app name gets never touched
    assert get_search_model_string("Books.Book") == "Books.book"
    assert get_search_model_string("BookShelf.book") == "BookShelf.book"


def test_bootstrap4_logo_class_is_translated(custom_jazzmin_settings: dict[str, Any]) -> None:
    """
    Settings written for Bootstrap 4 keep a round logo
    """
    custom_jazzmin_settings["site_logo_classes"] = "img-circle shadow"

    assert get_settings()["site_logo_classes"] == "rounded-circle shadow"
