from django.contrib import admin
from django.http import HttpRequest, HttpResponse
from django.urls import URLPattern, path

from ..books.models import Book
from .models import BookLoan, Library
from .views import custom_view


class BookLoanInline(admin.StackedInline[BookLoan, Book]):
    model = BookLoan
    extra = 1
    readonly_fields = ("id", "duration")
    fields = (
        "book",
        "imprint",
        "status",
        "due_back",
        "borrower",
        "loan_start",
        "duration",
    )


@admin.register(BookLoan)
class BookLoanAdmin(admin.ModelAdmin[BookLoan]):
    list_display = ("book", "status", "borrower", "due_back", "id")
    list_filter = ("status", "due_back")
    autocomplete_fields = ("borrower",)
    search_fields = ("book__title",)
    readonly_fields = ("id",)
    fieldsets = (
        (None, {"fields": ("book", "imprint", "id")}),
        ("Availability", {"fields": ("status", "due_back", "duration", "borrower")}),
    )

    def get_urls(self) -> list[URLPattern]:
        """
        Add a custom admin view
        """
        urls: list[URLPattern] = super().get_urls()
        return urls + [path("custom_view", custom_view, name="custom_view")]

    def response_change(self, request: HttpRequest, obj: BookLoan) -> HttpResponse:
        ret = super().response_change(request, obj)

        if "reserve" in request.POST:
            obj.status = "r"
            obj.save()
        return ret


class LibraryBooksInline(admin.StackedInline[Book, Library]):
    """
    Exercises raw_id_fields, prepopulated_fields and filter_horizontal inside an inline
    """

    model = Book
    extra = 1
    fields = ("title", "isbn", "author", "genre", "published_on", "summary")
    raw_id_fields = ("author",)
    prepopulated_fields = {"isbn": ("title",)}
    filter_horizontal = ("genre",)


@admin.register(Library)
class LibraryAdmin(admin.ModelAdmin[Library]):
    list_display = ("name", "address", "librarian")
    inlines = (LibraryBooksInline,)
