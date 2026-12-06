from __future__ import annotations

from collections.abc import Iterable
from datetime import date, datetime, timedelta
from random import randint

import factory
from django.contrib.auth.models import Group, Permission, User
from django.utils import timezone
from factory.django import DjangoModelFactory
from factory.fuzzy import FuzzyChoice, FuzzyDate, FuzzyInteger

from .books.models import Author, Book, Genre
from .loans.models import BookLoan, Library

NOW = timezone.now()


class GroupFactory(DjangoModelFactory[Group]):
    name: factory.Faker[Group, str] = factory.Faker("job")

    @factory.post_generation
    def permissions(self: Group, create: bool, extracted: Iterable[Permission] | None) -> None:
        if not create:
            return

        if extracted:
            for group in extracted:
                self.permissions.add(group)

    class Meta:
        model = Group


class UserFactory(DjangoModelFactory[User]):
    username = factory.Sequence(lambda n: f"user{n}")
    email: factory.Faker[User, str] = factory.Faker("email")
    is_staff = True
    is_active = True
    is_superuser = False

    @factory.post_generation
    def password(self: User, create: bool, extracted: str | None) -> None:
        self.set_password(extracted or "test")
        if create:
            self.save()

    @factory.post_generation
    def groups(self: User, create: bool, extracted: Iterable[Group] | None) -> None:
        if not create:
            return

        if extracted:
            for group in extracted:
                self.groups.add(group)

    @factory.post_generation
    def permissions(self: User, create: bool, extracted: Iterable[str] | None) -> None:
        """
        Create a user with the given permissions, e.g UserFactory(permissions=('books.view_book', 'auth.change_user'))
        """
        if not create:
            return

        if extracted:
            available_permissions = [
                f"{x[0]}.{x[1]}" for x in Permission.objects.values_list("content_type__app_label", "codename")
            ]

            for permission in extracted:
                assert permission in available_permissions, f"{permission} not in {available_permissions}"

                app, perm = permission.split(".")
                perm_obj = Permission.objects.get(content_type__app_label=app, codename=perm)

                self.user_permissions.add(perm_obj)

    class Meta:
        model = User
        skip_postgeneration_save = True


class GenreFactory(DjangoModelFactory[Genre]):
    name: factory.Faker[Genre, str] = factory.Faker("job")

    class Meta:
        model = Genre


class AuthorFactory(DjangoModelFactory[Author]):
    first_name: factory.Faker[Author, str] = factory.Faker("first_name")
    last_name: factory.Faker[Author, str] = factory.Faker("last_name")
    date_of_birth = FuzzyDate(date(1950, 1, 1), NOW.date() - timedelta(days=365))
    date_of_death: factory.LazyAttribute[Author, date] = factory.LazyAttribute(
        lambda x: x.date_of_birth.replace(year=NOW.year, day=min(28, x.date_of_birth.day))
    )

    class Meta:
        model = Author


class LibraryFactory(DjangoModelFactory[Library]):
    name: factory.Faker[Library, str] = factory.Faker("company")
    address: factory.Faker[Library, str] = factory.Faker("address")
    librarian: factory.SubFactory[Library, User] = factory.SubFactory(UserFactory)

    class Meta:
        model = Library


class BookFactory(DjangoModelFactory[Book]):
    title: factory.Faker[Book, str] = factory.Faker("sentence")
    author: factory.SubFactory[Book, Author] = factory.SubFactory(AuthorFactory)
    library: factory.SubFactory[Book, Library] = factory.SubFactory(LibraryFactory)
    summary: factory.Faker[Book, str] = factory.Faker("sentence")
    isbn = "9780123456472"
    published_on = FuzzyDate(date(1950, 1, 1), date(1999, 1, 1))
    last_print = FuzzyDate(date(2000, 1, 1), date(2020, 1, 1))
    pages = FuzzyInteger(50, 1000)

    @factory.post_generation
    def genre(self: Book, create: bool, extracted: Iterable[Genre] | None) -> None:
        if not create:
            return

        extracted = extracted or GenreFactory.create_batch(3)
        for genre in extracted:
            self.genre.add(genre)

    class Meta:
        model = Book
        skip_postgeneration_save = True


class BookLoanFactory(DjangoModelFactory[BookLoan]):
    id: factory.Faker[BookLoan, str] = factory.Faker("uuid4")
    book: factory.SubFactory[BookLoan, Book] = factory.SubFactory(BookFactory)
    imprint: factory.Faker[BookLoan, str] = factory.Faker("name")
    loan_start: factory.LazyFunction[datetime] = factory.LazyFunction(
        lambda: NOW - timedelta(days=randint(1, 30), hours=randint(0, 23))
    )
    due_back: factory.LazyAttribute[BookLoan, datetime] = factory.LazyAttribute(
        lambda x: x.loan_start + timedelta(weeks=2)
    )
    borrower: factory.SubFactory[BookLoan, User] = factory.SubFactory(UserFactory)
    status: FuzzyChoice[str, str] = FuzzyChoice(dict(BookLoan.LOAN_STATUS).keys())

    class Meta:
        model = BookLoan
