from datetime import timedelta
from random import choice

from django.contrib.admin.models import ADDITION, CHANGE, DELETION, LogEntry
from django.contrib.auth.models import Group, User
from django.contrib.contenttypes.models import ContentType
from django.core.management import BaseCommand
from django.utils import timezone
from reversion.models import Revision
from reversion.revisions import create_revision, set_comment, set_user
from simple_history.utils import get_history_model_for_model

from ....extras.models import Publisher, Review, Shelf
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


class Command(BaseCommand):
    """
    A management script for resetting all data
    """

    def handle(self, *args: str, **options: str | int | bool | None) -> None:
        for Model in [Group, User, Library, Author, Book, BookLoan, Genre, Publisher, Shelf, Review]:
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

        self.stdout.write("All Data reset")
