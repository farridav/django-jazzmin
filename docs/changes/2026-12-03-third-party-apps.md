# Test third-party apps, and use their own templates

The test app now installs the apps jazzmin claims to support, and every one of their admin pages is checked to render inside jazzmin without JavaScript errors. Doing that showed our copies of django-import-export's and django-filer's templates had fallen behind (missing field selection, error display options, form media; JavaScript errors on filer's folder listing). The upstream templates work better once two root causes are fixed.

```mermaid
flowchart TB
    subgraph before[Before]
        F1[filer directory_listing.html] -->|"{% block sidebar %}{% endblock %}"| X1[empties jazzmin's menu]
        X1 --> C1[jazzmin ships a 258-line copy to keep the menu]
        IE1[import-export 4.x views] --> C2[jazzmin's 3.x-era import/export copies]
    end
    subgraph after[After]
        F2[filer's own templates] -->|"empties 'sidebar' (Django's content sidebar)"| OK[menu lives in 'nav-sidebar', untouched]
        IE2[import-export's own templates] --> V[Django admin CSS variables mapped to Bootstrap]
        F2 --> V
    end
```

| File | Change | Reason |
| --- | --- | --- |
| `templates/admin/base.html` | Side menu block renamed `sidebar` to `nav-sidebar` | Django's name for the navigation sidebar; filer empties `sidebar` |
| `templates/admin/filer/*`, `templates/admin/import_export/{import,export}.html` | Deleted (555 + 344 lines) | Stale copies; upstream's render properly now |
| `jazzmin/css/main.css` | Map the rest of Django's admin CSS variables; style Django's submit buttons and breadcrumbs | Third-party CSS reads them from `base.css`, which jazzmin doesn't load |
| `jazzmin/js/main.js` | Define `django.jQuery` when a page has no form media | filer's new-folder page; jazzmin's change form script expects it |
| `pyproject.toml`, `tests/test_app/library/extras/` | Dev dependencies and a small app using import-export, filer, solo, simple-history and reversion | Supported apps are now tested |
| `tests/conftest.py`, `tests/test_third_party.py`, `tests/browser/test_smoke.py` | A `third_party_urls` fixture; every third-party page renders inside jazzmin, without JS errors in the browser; export-selected works end to end | #459 |
| `docs/third_party_apps.md`, `docs/upgrading.md` | Supported list updated; block rename and removed templates noted | |

Noticed, not acted on:

- filer's toolbar search box sits a little low against jazzmin's buttons. Cosmetic.
- Upstream templates read context their own views don't always set (import-export's `export_url`, filer's `folder.id`), so strict template checks are relaxed for those four pages only, and for the browser pass.
- The `django.jQuery` guard in `main.js` stays rather than loading Django's `jquery.init.js`, which would replace `window.django` and drop `gettext` and any plugins already attached.
- The test app's extra apps mean `test_side_menu` hides them; a separate settings module would avoid that if more menu tests need it.
