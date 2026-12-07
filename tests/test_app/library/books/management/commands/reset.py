from datetime import date, timedelta
from decimal import Decimal
from random import choice

from django.contrib.admin.models import ADDITION, CHANGE, DELETION, LogEntry
from django.contrib.auth.models import Group, User
from django.contrib.contenttypes.models import ContentType
from django.core.management import BaseCommand
from django.db import models
from django.utils import timezone
from reversion.models import Revision
from reversion.revisions import create_revision, set_comment, set_user
from simple_history.utils import get_history_model_for_model

from ....extras.models import (
    Announcement,
    Audiobook,
    Bookcase,
    Bookmark,
    Category,
    Ebook,
    Floor,
    Location,
    Media,
    Order,
    Publisher,
    ReadingList,
    Review,
    Room,
    Shelf,
)
from ....factories import (
    AuthorFactory,
    BookFactory,
    BookLoanFactory,
    GroupFactory,
    LibraryFactory,
    UserFactory,
)
from ....loans.models import BookLoan, Library
from ...models import Author, Book, Genre

THIRD_PARTY: list[type[models.Model]] = [ReadingList, Floor, Category, Location, Media, Order, Announcement, Bookmark]


class Command(BaseCommand):
    """
    A management script for resetting all data
    """

    def handle(self, *args: str, **options: str | int | bool | None) -> None:
        ours: list[type[models.Model]] = [Group, User, Library, Author, Book, BookLoan, Genre, Publisher, Shelf, Review]
        for Model in [*ours, *THIRD_PARTY]:
            Model._default_manager.all().delete()
        # History rows don't cascade from their objects, so clear them explicitly
        get_history_model_for_model(Shelf).objects.all().delete()
        Revision.objects.all().delete()

        library = LibraryFactory.create()
        admin = UserFactory.create(
            username="test@test.com",
            email="test@test.com",
            password="test",
            is_superuser=True,
        )

        users = UserFactory.create_batch(2, is_staff=False)
        # Unbroken strings are what overflow narrow layouts, sentences wrap
        UserFactory.create(
            username="z.deliberately.long.username.for.layout.testing",
            email="z.deliberately.long.email.address.for.layout.testing@an-unusually-long-domain-name.example.com",
            is_staff=False,
        )

        GroupFactory.create_batch(5)
        Publisher.objects.bulk_create(Publisher(name=name) for name in ("Penguin", "Faber", "Bloomsbury"))

        # Edge cases go in first, so they sort to the end of lists and keep out of the docs screenshots
        long_book = BookFactory.create(
            title="A Deliberately Long Book Title That Keeps Going Well Past Where Any Sensible Editor Would "
            "Have Stopped It, Just To See How Tables, Headings and Breadcrumbs Cope",
            library=library,
        )
        books = []
        for author in AuthorFactory.create_batch(10):
            for book in BookFactory.create_batch(5, author=author, library=library):
                BookLoanFactory.create(book=book, borrower=choice(users))
                books.append(book)

        for name in ("Fiction", "Reference", "Returns trolley"):
            shelf = Shelf(name=name)
            shelf._history_user = admin  # type: ignore[attr-defined]
            shelf.save()
            shelf.books.set(books[:5])
            shelf.name = f"{name} (ground floor)"
            shelf.save()

        for text in ("A gripping read from start to finish.", "Solid reference, dated in places.", "Withdrawn."):
            with create_revision():
                review = Review.objects.create(text=text)
                set_user(admin)
                set_comment("Added.")
            with create_revision():
                review.text = f"{text} Recommended."
                review.save()
                set_user(admin)
                set_comment("Changed text.")
        review.delete()  # the last ("Withdrawn.") gives reversion's recover page something to list

        now = timezone.now()
        actions = [(ADDITION, '[{"added": {}}]'), (CHANGE, '[{"changed": {"fields": ["Title"]}}]')]
        for i, book in enumerate([*reversed(books[-19:]), long_book]):
            flag, message = actions[i % 2]
            LogEntry.objects.create(
                user=admin,
                content_type=ContentType.objects.get_for_model(book),
                object_id=str(book.pk),
                object_repr=str(book),
                action_flag=flag,
                change_message=message,
                action_time=now - timedelta(hours=i * 7),
            )
        LogEntry.objects.create(
            user=admin,
            content_type=ContentType.objects.get_for_model(Author),
            object_id="0",
            object_repr="Removed, Author",
            action_flag=DELETION,
            action_time=now - timedelta(days=8),
        )

        self.third_party_structure(books)
        self.third_party_content()
        self.stdout.write("All Data reset")

    def third_party_structure(self, books: list[Book]) -> None:
        """Ordered, nested and tree rows for the third-party apps in docs/third_party_apps.md"""
        for position, name in enumerate(("Summer reading", "Book club", "Staff picks")):
            reading_list = ReadingList.objects.create(name=name, position=position)
            for i, book in enumerate(books[position * 4 : position * 4 + 4]):
                reading_list.items.create(title=book.title, position=i)

        Floor.objects.create(name="First floor")
        floor = Floor.objects.create(
            name="Ground floor", opened_on=date(1998, 4, 1), notes="Main entrance and returns."
        )
        for room_name, labels in (("Fiction", ("A1", "A2", "A3")), ("Reference", ("R1", "R2"))):
            room = Room.objects.create(floor=floor, name=room_name)
            Bookcase.objects.bulk_create(Bookcase(room=room, label=label) for label in labels)

        tree = {"Fiction": ("Crime", "Fantasy", "Romance"), "Non-fiction": ("History", "Science"), "Children's": ()}
        for parent_name, children in tree.items():
            parent = Category.objects.create(name=parent_name)
            for child in children:
                Category.objects.create(name=child, parent=parent)

        for building, rooms in (("Main library", ("Reading room", "Archive")), ("Branch library", ("Study area",))):
            node = Location.add_root(name=building)
            for room_name in rooms:
                node.add_child(name=room_name)

    def third_party_content(self) -> None:
        """Typed, stateful, translated and tagged rows for the third-party apps in docs/third_party_apps.md"""
        Ebook.objects.create(title="The Long Afternoon", file_size_mb=Decimal("2.4"))
        Ebook.objects.create(title="Northern Lights Field Guide", file_size_mb=Decimal("18.0"))
        Audiobook.objects.create(title="Small Hours", narrator="Ada Clarke")

        today = date.today()
        for i, state in enumerate(("new", "paid", "shipped", "cancelled", "new", "paid")):
            Order.objects.create(
                reference=f"ORD-{1040 + i}",
                state=state,
                placed_on=today - timedelta(days=i * 9),
                total=Decimal(12 + i * 7),
            )

        for title, body in (("Late opening on Thursdays", "Open until 9pm."), ("New study rooms", "Book at the desk.")):
            announcement = Announcement(published=True)
            announcement.set_current_language("en")
            announcement.title, announcement.body = title, body
            announcement.save()
        announcement.set_current_language("fr")
        announcement.title = "Nouvelles salles d'étude"
        announcement.save()

        for title, url, tags in (
            ("Django admin docs", "https://docs.djangoproject.com/en/stable/ref/contrib/admin/", ("django", "docs")),
            ("AdminLTE 4", "https://adminlte.io/themes/v4/", ("theme",)),
            ("Bootstrap 5.3", "https://getbootstrap.com/docs/5.3/", ("theme", "docs")),
        ):
            bookmark = Bookmark.objects.create(title=title, url=url, added_on=today - timedelta(days=len(title)))
            bookmark.tags.add(*tags)
