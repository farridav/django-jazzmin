# Third-party apps

Jazzmin skins Django's own admin, so most apps that register ordinary `ModelAdmin`s just work. Some ship their own admin pages or widgets, and how much help jazzmin gives depends on which kind they are.

Keep `jazzmin` above `django.contrib.admin` in `INSTALLED_APPS`, and above any app whose admin templates jazzmin overrides.

## Supported

These are tested with each change, and look like the rest of the admin with no setup beyond `INSTALLED_APPS`:

- [django-import-export](https://github.com/django-import-export/django-import-export)
- [django-filer](https://github.com/django-cms/django-filer)
- [django-solo](https://github.com/lazybird/django-solo)
- [django-simple-history](https://github.com/django-commons/django-simple-history)
- [django-reversion](https://github.com/etianen/django-reversion)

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

## Not supported

These replace large parts of the admin with their own templates and JavaScript, and no admin theme we know of supports them. They may well work, but we only accept small, contained CSS fixes for them:

- django-nested-admin
- django-admin-sortable2
- django-mptt and django-treebeard
- django-polymorphic
- django-fsm-admin and django-fsm-2

To opt a single inline out of jazzmin's styling, give it its own `template`, as described in [#358](https://github.com/farridav/django-jazzmin/issues/358).
