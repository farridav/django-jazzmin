from random import choice

from django.contrib.auth.models import Group, User
from django.core.management import BaseCommand

from ....extras.models import Publisher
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
        for Model in [Group, User, Library, Author, Book, BookLoan, Genre, Publisher]:
            Model._default_manager.all().delete()

        library = LibraryFactory.create()
        UserFactory.create(
            username="test@test.com",
            email="test@test.com",
            password="test",
            is_superuser=True,
        )

        users = UserFactory.create_batch(2, is_staff=False)

        GroupFactory.create_batch(5)
        Publisher.objects.bulk_create(Publisher(name=name) for name in ("Penguin", "Faber", "Bloomsbury"))

        for author in AuthorFactory.create_batch(10):
            for book in BookFactory.create_batch(5, author=author, library=library):
                BookLoanFactory.create(book=book, borrower=choice(users))

        self.stdout.write("All Data reset")
