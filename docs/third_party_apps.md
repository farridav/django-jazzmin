# Third-party apps

Jazzmin skins Django's own admin, so most apps that register ordinary `ModelAdmin`s just work. Some ship their own admin pages or widgets, and those take more work. We aim to support third-party apps wherever we can, but some are much harder than others, so we can't promise every one will be fully compatible.

Keep `jazzmin` above `django.contrib.admin` in `INSTALLED_APPS`, and above any app whose admin templates jazzmin overrides.

## Supported

These are tested with each change, and look like the rest of the admin with no setup beyond `INSTALLED_APPS`:

- [django-import-export](https://github.com/django-import-export/django-import-export)
- [django-filer](https://github.com/django-cms/django-filer), including its file and image fields
- [django-solo](https://github.com/lazybird/django-solo)
- [django-simple-history](https://github.com/django-commons/django-simple-history)
- [django-reversion](https://github.com/etianen/django-reversion)
- [django-admin-sortable2](https://github.com/jrief/django-admin-sortable2), for change lists and inlines
- [django-nested-admin](https://github.com/theatlantic/django-nested-admin)
- [django-mptt](https://github.com/django-mptt/django-mptt), including `DraggableMPTTAdmin`
- [django-treebeard](https://github.com/django-treebeard/django-treebeard)
- [django-polymorphic](https://github.com/django-commons/django-polymorphic)
- [django-fsm-2](https://github.com/django-commons/django-fsm-2), with its own `FSMAdminMixin`
- [django-admin-rangefilter](https://github.com/silentsokolov/django-admin-rangefilter)
- [django-parler](https://github.com/edoburu/django-parler)
- [django-taggit](https://github.com/jazzband/django-taggit), and [django-taggit-helpers](https://github.com/mfcovington/django-taggit-helpers)' list filter

<table>
<tr><td align="center" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/import_export.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/import_export.jpg" alt="django-import-export" width="340"></a><br><sub>django-import-export</sub></td><td align="center" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/filer.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/filer.jpg" alt="django-filer" width="340"></a><br><sub>django-filer</sub></td></tr>
<tr><td align="center" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/simple_history.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/simple_history.jpg" alt="django-simple-history" width="340"></a><br><sub>django-simple-history</sub></td><td align="center" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/reversion_history.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/reversion_history.jpg" alt="django-reversion" width="340"></a><br><sub>django-reversion</sub></td></tr>
<tr><td align="center" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/sortable2.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/sortable2.jpg" alt="django-admin-sortable2" width="340"></a><br><sub>django-admin-sortable2</sub></td><td align="center" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/nested_admin.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/nested_admin.jpg" alt="django-nested-admin" width="340"></a><br><sub>django-nested-admin</sub></td></tr>
<tr><td align="center" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/mptt.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/mptt.jpg" alt="django-mptt" width="340"></a><br><sub>django-mptt</sub></td><td align="center" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/treebeard.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/treebeard.jpg" alt="django-treebeard" width="340"></a><br><sub>django-treebeard</sub></td></tr>
<tr><td align="center" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/polymorphic.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/polymorphic.jpg" alt="django-polymorphic" width="340"></a><br><sub>django-polymorphic</sub></td><td align="center" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/fsm.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/fsm.jpg" alt="django-fsm-2" width="340"></a><br><sub>django-fsm-2</sub></td></tr>
<tr><td align="center" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/rangefilter.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/rangefilter.jpg" alt="django-admin-rangefilter" width="340"></a><br><sub>django-admin-rangefilter</sub></td><td align="center" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/parler.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/parler.jpg" alt="django-parler" width="340"></a><br><sub>django-parler</sub></td></tr>
<tr><td align="center" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/taggit.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/taggit.jpg" alt="django-taggit" width="340"></a><br><sub>django-taggit</sub></td><td align="center" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/filer_widget.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/filer_widget.jpg" alt="django-filer's image field" width="340"></a><br><sub>django-filer's image field</sub></td></tr>
</table>

Most of this comes from jazzmin pointing Django's own admin CSS variables at Bootstrap's, so apps that style themselves with them follow your theme and light/dark mode. Jazzmin keeps Django's markup where other apps look for it, such as `.form-row` on each field and list filters outside the search form, and adds a few lines of CSS where an app needs it. It only ships templates for django-solo, django-import-export and django-filer.

If one of these looks wrong, that's a jazzmin bug, so please [raise an issue](https://github.com/farridav/django-jazzmin/issues).

## Recipes

These work, sometimes with a little setup, and we keep notes here rather than shipping code for them.

### django-admin-site-search

Follow [its setup](https://github.com/ahmedaljawahiry/django-admin-site-search#setup) as written. Jazzmin has the `usertools` block it puts its button in, in the navbar beside the user menu, and its search modal sits above jazzmin's navbar.

### Not yet tested

These are expected to work, and get a recipe once they're tried against the current release:

- django-celery-beat
- django-constance
- django-modeltranslation
- django-autocomplete-light
- CKEditor and TinyMCE widgets
- django-object-actions

## Known problems in other apps

These look right in jazzmin, but have bugs of their own that show up in Django's default admin too:

- **django-advanced-filters** can't save a new filter on current Django: its form posts an empty template row, which fails validation ([modlinltd/django-advanced-filters#169](https://github.com/modlinltd/django-advanced-filters/issues/169)). Jazzmin themes its popup in light and dark.

## Not supported

These proved too hard, or can't work with current Django:

- **django-fieldsets-with-inlines** uses Django's `length_is` filter, which Django 5.1 removed, so its pages error before jazzmin is involved. It hasn't had a release since 2020.
- **django-fsm-admin** and **django-fsm-2-admin** are replaced by the `FSMAdminMixin` that ships with django-fsm-2, which works, as above.

To opt a single inline out of jazzmin's styling, give it its own `template`, as described in [#358](https://github.com/farridav/django-jazzmin/issues/358).
