from django.db import models
from simple_history.models import HistoricalRecords
from solo.models import SingletonModel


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
