# Frontend frameworks to latest

Builds on [#682](https://github.com/farridav/django-jazzmin/pull/682) from @jsa34, who bumped AdminLTE because Select2 looked out of place under Bootstrap 5. AdminLTE has since shipped an official Select2 theme for Bootstrap 5 and dark mode, so Select2 stays and we lean on that rather than removing it. Follows [the browser smoke tests](2026-12-03-browser-smoke-tests.md), which caught three of the issues below.

| Library | Was | Now |
|---------|-----|-----|
| AdminLTE | 4.0.0-rc3 | 4.10.4 |
| Bootstrap (JS bundle) | 5.3.3 | 5.3.9 |
| Font Awesome Free | 6.5.2 | 6.7.2 |
| Select2 | 4.1.0-rc.0 | 4.2.0 |
| Bootswatch | 5.3.8 | 5.3.8 (already latest) |

```mermaid
flowchart LR
    subgraph before[Before]
        S1[select2.min.css] --> M1[main.css hand-rolled Select2 dark theme]
        D1[Django autocomplete select2.css] -.->|wins, looks like Bootstrap 4| W1[Select2 widgets]
    end
    subgraph after[After]
        S2[select2.min.css] --> E[extrahead and form media]
        E --> C[adminlte-select2.min.css, once in base.html]
        C -->|wins everywhere, light and dark| W2[All Select2 widgets, ours and Django's]
    end
```

## Changes

| File | Change | Reason |
|------|--------|--------|
| `jazzmin/static/vendor/**` | AdminLTE 4.10.4, Bootstrap 5.3.9 bundle, Font Awesome 6.7.2 with webfonts, Select2 4.2.0, AdminLTE's `adminlte-select2.min.css` | Latest releases. Unused `bootstrap.min.js` removed |
| `jazzmin/templates/admin/base.html` | Load the Select2 theme once after `extrahead` | Also styles Django's own `autocomplete_fields`, whose CSS used to win |
| `base.html`, `registration/base.html` | `data-lte-color-mode="off"` on `<html>` | AdminLTE 4.10's ColorMode pins `color-scheme` on load, which then fights jazzmin's mode switcher |
| `base.html` | Drop `sidebar-open` from `<body>` | AdminLTE now honours it, so the sidebar covered the page on mobile at load |
| `jazzmin/static/jazzmin/css/main.css` | Remove the hand-rolled Select2 dark theme | The AdminLTE sheet covers it |
| `admin/includes/fieldset.html`, delete/import/export/password templates, filters | Bootstrap 5 classes (`mb-3`, `col-form-label`, `form-select`, `d-none`) | From #682 |
| `tests/browser/test_smoke.py` | Drop the #676 `xfail`; add tests for the Select2 filter, colour mode switching and the mobile sidebar | The bump fixes #676; the rest each failed before their fix |
| `README.md`, `docs/index.md`, `docs/development.md` | AdminLTE 4, Font Awesome 6 | Were still saying 3 and 5 |

From #682, not taken: removing Select2 and the jQuery-to-vanilla rewrite of `change_form.js` and `change_list.js`. Select2 drives the searchable list filters and `filterInputLength`, and the rewrite dropped the selector-height fix on tab change.

## Noticed, not acted on

- Font Awesome 7 is out. It's a major version, and users name icons in their own settings, so it wants its own decision.
- jazzmin runs its own light/dark switcher. AdminLTE 4.10 now ships one (`ColorMode`, `data-bs-theme-value` toggles), and switching to it would delete most of the mode code in `main.js` and `base.html`.
- `vendor/bootswatch/default/bootstrap.min.css` is an HTML 404 page that `make download_bootswatch_css` saved. It's never loaded, but `static()` still points at it, so deleting it needs a settings change.
- Under the Darkly theme the page title is invisible (light text on a light background). This is the case on `main` too.
- The UI builder's toggle uses `control-sidebar`, which AdminLTE 4 dropped, so the builder can't open (#683).
