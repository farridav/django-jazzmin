# Third-party apps

Jazzmin skins Django's own admin, so most apps that register ordinary `ModelAdmin`s just work. Some ship their own admin pages or widgets, and those take more work. We aim to support third-party apps wherever we can, but some are much harder than others, so we can't promise every one will be fully compatible.

Keep `jazzmin` above `django.contrib.admin` in `INSTALLED_APPS`, and above any app whose admin templates jazzmin overrides.

## Supported

These are tested with each change, and look like the rest of the admin with no setup beyond `INSTALLED_APPS`:

- [django-import-export](https://github.com/django-import-export/django-import-export)
- [django-filer](https://github.com/django-cms/django-filer)
- [django-solo](https://github.com/lazybird/django-solo)
- [django-simple-history](https://github.com/django-commons/django-simple-history)
- [django-reversion](https://github.com/etianen/django-reversion)

<table>
<tr><td align="center" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/import_export.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/import_export.jpg" alt="django-import-export" width="340"></a><br><sub>django-import-export</sub></td><td align="center" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/filer.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/filer.jpg" alt="django-filer" width="340"></a><br><sub>django-filer</sub></td></tr>
<tr><td align="center" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/simple_history.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/simple_history.jpg" alt="django-simple-history" width="340"></a><br><sub>django-simple-history</sub></td><td align="center" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/reversion_history.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/reversion_history.jpg" alt="django-reversion" width="340"></a><br><sub>django-reversion</sub></td></tr>
</table>

Most of this comes from jazzmin pointing Django's own admin CSS variables at Bootstrap's, so apps that style themselves with them follow your theme and light/dark mode. Jazzmin only ships templates where it has to: small overrides for django-solo, django-import-export and django-filer.

If one of these looks wrong, that's a jazzmin bug, so please [raise an issue](https://github.com/farridav/django-jazzmin/issues).

## Recipes

These work, sometimes with a little setup or CSS, and we keep notes here rather than shipping code for them. Recipes are added as they're tested against the current release:

- django-celery-beat
- django-constance
- django-modeltranslation
- django-parler ([#374](https://github.com/farridav/django-jazzmin/issues/374))
- django-admin-rangefilter ([#451](https://github.com/farridav/django-jazzmin/issues/451))
- django-autocomplete-light
- CKEditor and TinyMCE widgets
- django-object-actions

## Being re-evaluated

These replace large parts of the admin with their own templates and JavaScript, so they're the hardest to theme. We're trying each one in the test app, along with the issues and pull requests that mention it. Each will move into one of the sections above, or onto a list of apps that proved too hard, with a note on why. Until then, treat problems with them like any other bug and [raise an issue](https://github.com/farridav/django-jazzmin/issues).

- django-nested-admin
- django-admin-sortable2
- django-mptt and django-treebeard
- django-polymorphic
- django-fsm-admin and django-fsm-2

To opt a single inline out of jazzmin's styling, give it its own `template`, as described in [#358](https://github.com/farridav/django-jazzmin/issues/358).
