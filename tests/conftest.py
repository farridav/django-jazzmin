import copy
from collections.abc import Iterator
from typing import Any

import pytest
from django.test import Client
from django.urls import reverse
from pytest_django.fixtures import Settings
from reversion.revisions import create_revision

from .test_app.library.extras.models import Publisher, Review, Shelf
from .test_app.library.factories import BookFactory


@pytest.fixture
def change_form_context(admin_client: Client) -> Iterator[Any]:
    book = BookFactory.create()
    url = reverse("admin:books_book_change", args=(book.pk,))
    response = admin_client.get(url)
    yield response.context


@pytest.fixture(scope="function")
def custom_jazzmin_settings(settings: Settings) -> Iterator[dict[str, Any]]:
    original_settings = copy.deepcopy(settings.JAZZMIN_SETTINGS)
    settings.JAZZMIN_SETTINGS = original_settings
    yield original_settings


@pytest.fixture
def third_party_urls(db: None) -> dict[str, str]:
    """
    One admin page per third-party app, with the objects they need
    """
    publisher = Publisher.objects.create(name="Penguin")
    shelf = Shelf.objects.create(name="Top")
    shelf.name = "Top shelf"
    shelf.save()
    with create_revision():
        review = Review.objects.create(text="Lovely")

    return {
        "import-export changelist": reverse("admin:extras_publisher_changelist"),
        "import-export import": reverse("admin:extras_publisher_import"),
        "import-export export": reverse("admin:extras_publisher_export"),
        "import-export change": reverse("admin:extras_publisher_change", args=(publisher.pk,)),
        "simple-history history": reverse("admin:extras_shelf_history", args=(shelf.pk,)),
        "reversion history": reverse("admin:extras_review_history", args=(review.pk,)),
        "reversion recover": reverse("admin:extras_review_recoverlist"),
        "solo change": reverse("admin:extras_siteconfiguration_change"),
        "solo history": reverse("admin:extras_siteconfiguration_history"),
        "filer folders": reverse("admin:filer-directory_listing-root"),
        "filer unsorted": reverse("admin:filer-directory_listing-unfiled_images"),
        "filer new folder": reverse("admin:filer-directory_listing-make_root_folder"),
    }
