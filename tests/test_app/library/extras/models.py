from django.db import models
from django_fsm import FSMField, transition
from filer.fields.image import FilerImageField
from mptt.models import MPTTModel, TreeForeignKey
from parler.models import TranslatableModel, TranslatedFields
from polymorphic.models import PolymorphicModel
from simple_history.models import HistoricalRecords
from solo.models import SingletonModel
from taggit.managers import TaggableManager
from treebeard.mp_tree import MP_Node


class Publisher(models.Model):
    """Exercises django-import-export"""

    name = models.CharField(max_length=100)

    def __str__(self) -> str:
        return str(self.name)


class ExportablePublisher(Publisher):
    """Exercises django-import-export's combined import and export buttons"""

    class Meta:
        proxy = True


class Shelf(models.Model):
    """Exercises django-simple-history"""

    name = models.CharField(max_length=100)
    books = models.ManyToManyField("books.Book", blank=True)
    history = HistoricalRecords()

    class Meta:
        verbose_name_plural = "shelves"

    def __str__(self) -> str:
        return str(self.name)


class Review(models.Model):
    """Exercises django-reversion"""

    text = models.TextField()

    def __str__(self) -> str:
        return str(self.text[:30])


class SiteConfiguration(SingletonModel):
    """Exercises django-solo"""

    maintenance_mode = models.BooleanField(default=False)

    def __str__(self) -> str:
        return "Site configuration"


class ReadingList(models.Model):
    """Exercises django-admin-sortable2, as a sortable changelist and sortable inlines"""

    name = models.CharField(max_length=100)
    position = models.PositiveIntegerField(default=0, db_index=True)

    class Meta:
        ordering = ["position"]

    def __str__(self) -> str:
        return str(self.name)


class ReadingListItem(models.Model):
    reading_list = models.ForeignKey(ReadingList, related_name="items", on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    position = models.PositiveIntegerField(default=0, db_index=True)

    class Meta:
        ordering = ["position"]

    def __str__(self) -> str:
        return str(self.title)


class Floor(models.Model):
    """Exercises django-nested-admin (floor, room, bookcase)"""

    name = models.CharField(max_length=100)
    notes = models.TextField(blank=True)
    opened_on = models.DateField(null=True, blank=True)

    def __str__(self) -> str:
        return str(self.name)


class Room(models.Model):
    floor = models.ForeignKey(Floor, related_name="rooms", on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return str(self.name)


class Bookcase(models.Model):
    room = models.ForeignKey(Room, related_name="bookcases", on_delete=models.CASCADE)
    label = models.CharField(max_length=50)
    shelves = models.PositiveSmallIntegerField(default=5)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return str(self.label)


class Category(MPTTModel):  # type: ignore[misc]
    """Exercises django-mptt"""

    name = models.CharField(max_length=100)
    parent = TreeForeignKey("self", null=True, blank=True, related_name="children", on_delete=models.CASCADE)

    class MPTTMeta:
        order_insertion_by = ["name"]

    class Meta:
        verbose_name_plural = "categories"

    def __str__(self) -> str:
        return str(self.name)


class Location(MP_Node):  # type: ignore[misc]
    """Exercises django-treebeard"""

    name = models.CharField(max_length=100)
    node_order_by = ["name"]

    def __str__(self) -> str:
        return str(self.name)


class Media(PolymorphicModel):  # type: ignore[misc]
    """Exercises django-polymorphic, and django-filer's image field"""

    title = models.CharField(max_length=200)
    cover = FilerImageField(null=True, blank=True, related_name="+", on_delete=models.SET_NULL)

    class Meta:
        verbose_name_plural = "media"

    def __str__(self) -> str:
        return str(self.title)


class Ebook(Media):
    file_size_mb = models.DecimalField(max_digits=6, decimal_places=1)


class Audiobook(Media):
    narrator = models.CharField(max_length=100)


class Order(models.Model):
    """Exercises django-fsm-2's admin, and django-admin-rangefilter on its changelist"""

    reference = models.CharField(max_length=20)
    state = FSMField(default="new", protected=True)
    placed_on = models.DateField()
    total = models.DecimalField(max_digits=8, decimal_places=2)

    def __str__(self) -> str:
        return str(self.reference)

    @transition(field=state, source="new", target="paid")  # type: ignore[untyped-decorator]
    def pay(self) -> None:
        pass

    @transition(field=state, source="paid", target="shipped")  # type: ignore[untyped-decorator]
    def ship(self) -> None:
        pass

    @transition(field=state, source=["new", "paid"], target="cancelled")  # type: ignore[untyped-decorator]
    def cancel(self) -> None:
        pass


class Announcement(TranslatableModel):  # type: ignore[misc]
    """Exercises django-parler"""

    translations = TranslatedFields(
        title=models.CharField(max_length=200),
        body=models.TextField(blank=True),
    )
    published = models.BooleanField(default=False)

    def __str__(self) -> str:
        return str(self.safe_translation_getter("title", any_language=True) or "")


class Bookmark(models.Model):
    """Exercises django-taggit with django-taggit-helpers, and django-advanced-filters"""

    title = models.CharField(max_length=200)
    url = models.URLField()
    added_on = models.DateField()
    tags = TaggableManager(blank=True)

    def __str__(self) -> str:
        return str(self.title)
