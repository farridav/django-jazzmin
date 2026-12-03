from django.contrib import admin
from import_export.admin import ImportExportActionModelAdmin
from reversion.admin import VersionAdmin
from simple_history.admin import SimpleHistoryAdmin
from solo.admin import SingletonModelAdmin

from .models import Publisher, Review, Shelf, SiteConfiguration

admin.site.register(Publisher, ImportExportActionModelAdmin)
admin.site.register(Shelf, SimpleHistoryAdmin)
admin.site.register(Review, VersionAdmin)
admin.site.register(SiteConfiguration, SingletonModelAdmin)
