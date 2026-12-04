import django
from django.contrib import admin
from django.contrib.admin.models import LogEntry
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from django.db.models import QuerySet
from django.http import HttpRequest
from django.utils.html import format_html
from django.utils.timesince import timesince

from jazzmin.utils import attr

from ..loans.admin import BookLoanInline
from .models import Author, Book, Genre

admin.site.unregister(User)


class BooksInline(admin.TabularInline[Book, Author]):
    model = Book


@admin.register(Book)
class BookAdmin(admin.ModelAdmin[Book]):
    fieldsets = (
        ("general", {"fields": ("title", "author", "library"), "description": "General book fields"}),
        ("other", {"fields": ("genre", "summary", "isbn", "published_on", "pages")}),
    )
    raw_id_fields = ("author",)
    list_display = ("__str__", "title", "author", "pages")
    readonly_fields = ("__str__",)
    list_per_page = 20
    list_max_show_all = 100
    list_editable = ("title",)
    search_fields = ("title", "author__last_name")
    autocomplete_fields = ("genre",)
    date_hierarchy = "published_on"
    save_as = True
    save_on_top = True
    inlines = (BookLoanInline,)

    actions_on_bottom = True

    # Order the sections within the change form
    jazzmin_section_order: tuple[str, ...] = ("book loans", "general", "other")


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin[Author]):
    list_display = ("last_name", "first_name", "date_of_birth", "date_of_death")
    fields = ("first_name", "last_name", ("date_of_birth", "date_of_death"))
    inlines = (BooksInline,)

    if django.VERSION >= (6, 1):

        @admin.action(
            description="Count books",
            location=[admin.ActionLocation.CHANGE_LIST, admin.ActionLocation.CHANGE_FORM],
        )
        def count_books(self, request: HttpRequest, queryset: QuerySet[Book]) -> None:
            self.message_user(request, f"{Book.objects.filter(author__in=queryset).count()} books")

        actions = ["count_books"]


@admin.register(LogEntry)
class LogEntryAdmin(admin.ModelAdmin[LogEntry]):
    list_display = ("user", "object", "action_flag", "change_message", "modified")
    readonly_fields = ["object", "modified"]
    search_fields = ("user__email",)
    date_hierarchy = "action_time"
    list_filter = ("action_flag", "content_type__model")
    list_per_page = 20

    def object(self, obj: LogEntry) -> str:
        assert obj.content_type is not None
        url = obj.get_admin_url()
        return str(format_html('<a href="{}">{} [{}]</a>', url, obj.object_repr, obj.content_type.model))

    @attr(admin_order_field="action_time")
    def modified(self, obj: LogEntry) -> str:
        if not obj.action_time:
            return "Never"
        return f"{timesince(obj.action_time)} ago"


@admin.register(User)
class CustomUserAdmin(UserAdmin[User]):
    def get_queryset(self, request: HttpRequest) -> QuerySet[User]:
        """
        Remove our test user from the admin, so it cant be messed with
        """
        return super().get_queryset(request).exclude(username="test@test.com")


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin[Genre]):
    search_fields = ("name",)
