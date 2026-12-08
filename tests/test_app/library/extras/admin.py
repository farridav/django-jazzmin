import nested_admin
from adminsortable2.admin import SortableAdminBase, SortableAdminMixin, SortableTabularInline
from advanced_filters.admin import AdminAdvancedFiltersMixin
from django.contrib import admin
from django_fsm.admin import FSMAdminMixin
from import_export.admin import ImportExportActionModelAdmin, ImportExportModelAdmin
from mptt.admin import DraggableMPTTAdmin
from parler.admin import TranslatableAdmin
from polymorphic.admin import PolymorphicChildModelAdmin, PolymorphicParentModelAdmin
from rangefilter.filters import DateRangeFilterBuilder, NumericRangeFilterBuilder
from reversion.admin import VersionAdmin
from simple_history.admin import SimpleHistoryAdmin
from solo.admin import SingletonModelAdmin
from taggit_helpers.admin import TaggitCounter, TaggitListFilter
from treebeard.admin import TreeAdmin
from treebeard.forms import movenodeform_factory

from .models import (
    Announcement,
    Audiobook,
    Bookcase,
    Bookmark,
    Category,
    Ebook,
    ExportablePublisher,
    Floor,
    Location,
    Media,
    Order,
    Publisher,
    ReadingList,
    ReadingListItem,
    Review,
    Room,
    Shelf,
    SiteConfiguration,
)

admin.site.register(Publisher, ImportExportActionModelAdmin)
admin.site.register(ExportablePublisher, ImportExportModelAdmin)
admin.site.register(Shelf, SimpleHistoryAdmin)
admin.site.register(Review, VersionAdmin)
admin.site.register(SiteConfiguration, SingletonModelAdmin)


class ReadingListItemInline(SortableTabularInline):  # type: ignore[misc]
    model = ReadingListItem
    extra = 0


@admin.register(ReadingList)
class ReadingListAdmin(SortableAdminMixin, SortableAdminBase, admin.ModelAdmin):  # type: ignore[misc,type-arg]
    list_display = ("name",)
    inlines = (ReadingListItemInline,)


class BookcaseInline(nested_admin.NestedTabularInline):  # type: ignore[misc]
    model = Bookcase
    extra = 0
    readonly_fields = ("created_at",)


class RoomInline(nested_admin.NestedStackedInline):  # type: ignore[misc]
    model = Room
    extra = 0
    readonly_fields = ("created_at",)
    inlines = (BookcaseInline,)


@admin.register(Floor)
class FloorAdmin(nested_admin.NestedModelAdmin):  # type: ignore[misc]
    inlines = (RoomInline,)


@admin.register(Category)
class CategoryAdmin(DraggableMPTTAdmin):  # type: ignore[misc]
    list_display = ("tree_actions", "indented_title")
    list_display_links = ("indented_title",)


@admin.register(Location)
class LocationAdmin(TreeAdmin):  # type: ignore[misc]
    form = movenodeform_factory(Location)


class MediaChildAdmin(PolymorphicChildModelAdmin):  # type: ignore[misc]
    base_model = Media


@admin.register(Ebook)
class EbookAdmin(MediaChildAdmin):
    pass


@admin.register(Audiobook)
class AudiobookAdmin(MediaChildAdmin):
    pass


@admin.register(Media)
class MediaAdmin(PolymorphicParentModelAdmin):  # type: ignore[misc]
    base_model = Media
    child_models = (Ebook, Audiobook)
    list_display = ("title", "polymorphic_ctype")


@admin.register(Order)
class OrderAdmin(FSMAdminMixin, admin.ModelAdmin):  # type: ignore[misc,type-arg]
    fsm_fields = ["state"]
    list_display = ("reference", "state", "placed_on", "total")
    list_filter = (
        ("placed_on", DateRangeFilterBuilder()),
        ("total", NumericRangeFilterBuilder()),
        "state",
    )
    search_fields = ("reference",)


@admin.register(Announcement)
class AnnouncementAdmin(TranslatableAdmin):  # type: ignore[misc]
    list_display = ("__str__", "published")


@admin.register(Bookmark)
class BookmarkAdmin(AdminAdvancedFiltersMixin, TaggitCounter, admin.ModelAdmin):  # type: ignore[misc,type-arg]
    list_display = ("title", "url", "taggit_counter")
    list_filter = (TaggitListFilter, "added_on")
    advanced_filter_fields = ("title", "url", "added_on")
    search_fields = ("title",)
