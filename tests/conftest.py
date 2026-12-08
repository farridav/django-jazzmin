import copy
from collections.abc import Iterator

import pytest
from django.contrib.admin.helpers import AdminForm, InlineAdminFormSet
from django.test import Client
from django.urls import reverse
from pytest_django.fixtures import Settings as DjangoSettings
from reversion.revisions import create_revision

from jazzmin.settings import Settings

from .test_app.library.extras.models import (
    Bookmark,
    Category,
    Ebook,
    Floor,
    Location,
    Order,
    Publisher,
    ReadingList,
    Review,
    Shelf,
)
from .test_app.library.factories import BookFactory


@pytest.fixture
def change_form_context(admin_client: Client) -> tuple[AdminForm, list[InlineAdminFormSet]]:
    """
    The admin form and inline formsets a book's change form renders
    """
    book = BookFactory.create()
    url = reverse("admin:books_book_change", args=(book.pk,))
    response = admin_client.get(url)
    return response.context["adminform"], response.context["inline_admin_formsets"]


@pytest.fixture(scope="function")
def custom_jazzmin_settings(settings: DjangoSettings) -> Iterator[Settings]:
    original_settings: Settings = copy.deepcopy(settings.JAZZMIN_SETTINGS)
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
    reading_list = ReadingList.objects.create(name="Summer reading")
    reading_list.items.create(title="Small Hours")
    floor = Floor.objects.create(name="Ground floor")
    floor.rooms.create(name="Fiction").bookcases.create(label="A1")
    Category.objects.create(name="Crime", parent=Category.objects.create(name="Fiction"))
    Location.add_root(name="Main library").add_child(name="Archive")
    ebook = Ebook.objects.create(title="The Long Afternoon", file_size_mb=2)
    order = Order.objects.create(reference="ORD-1", placed_on="2026-01-01", total=10)
    Bookmark.objects.create(title="Django", url="https://djangoproject.com", added_on="2026-01-01").tags.add("docs")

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
        "sortable2 changelist": reverse("admin:extras_readinglist_changelist"),
        "sortable2 inline": reverse("admin:extras_readinglist_change", args=(reading_list.pk,)),
        "nested-admin change": reverse("admin:extras_floor_change", args=(floor.pk,)),
        "mptt changelist": reverse("admin:extras_category_changelist"),
        "treebeard changelist": reverse("admin:extras_location_changelist"),
        "polymorphic type picker": reverse("admin:extras_media_add"),
        "polymorphic change": reverse("admin:extras_ebook_change", args=(ebook.pk,)),
        "fsm change": reverse("admin:extras_order_change", args=(order.pk,)),
        "rangefilter changelist": reverse("admin:extras_order_changelist"),
        "parler add": reverse("admin:extras_announcement_add"),
        "taggit changelist": reverse("admin:extras_bookmark_changelist"),
    }
