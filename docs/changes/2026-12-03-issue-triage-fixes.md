# Fixes from issue triage

Small fixes for open issues that still reproduced on main: hashed static storage (#684), Django 6.1 change form actions (#687), admindocs tab state (#666) and header spacing (#662). Plus regression tests for two that are already fixed (#678, theme chooser).

```mermaid
flowchart LR
    subgraph Before["Theme chooser, before"]
        A["static('vendor/bootswatch')"] --> E[ValueError under ManifestStaticFilesStorage]
    end
    subgraph After["Theme chooser, after"]
        T["get_theme_urls(min_css)"] --> M["static() per theme file"] --> J["json_script #jazzmin-theme-urls"]
        J --> R[head: restore saved theme]
        J --> C[main.js: switch theme]
    end
```

| File | Change | Reason |
| --- | --- | --- |
| `jazzmin/templatetags/jazzmin.py` | `get_theme_urls` | `{% static %}` on a directory has no manifest entry, so every admin page raised with hashed storages (#684) |
| `jazzmin/templates/admin/base.html` | Theme URLs as `json_script`; header row gets `g-2 align-items-center` | #684; title and breadcrumbs touched when stacked (#662) |
| `jazzmin/static/jazzmin/js/main.js` | Chooser looks the theme URL up | #684 |
| `jazzmin/templates/admin/change_form.html` | Includes Django's `change_form_actions.html` when `action_form` is set | Django 6.1 actions with `location=CHANGE_FORM` showed nowhere (#687). Earlier Django never sets it |
| `jazzmin/templates/admin_doc/*_index.html` | First tab link active, `aria-selected` only on it | Tab state and ARIA didn't match the visible pane (#666) |
| `tests/test_collectstatic.py` | Admin renders after collectstatic with manifest storage, chooser on and off | Fails without the fix |
| `tests/test_admin_views.py`, `tests/test_app/library/books/admin.py` | Author admin gets a change form action on 6.1; test renders and runs it | Fails without the fix |
| `tests/browser/test_smoke.py` | Theme chooser switches and remembers; RTL sidebar toggle | Guards #684's JS path and #678 |

## Noticed, not acted on

- docutils isn't a dev dependency, so tests only see admindocs' "install docutils" page; the #666 fix has no test.
- Admindocs views don't set `request.current_app`; `base.html` falls back with `|default`, but pytest-django's strict template variables flag it.
- #669 (nested related modals) is a real bug but needs an A → B → C foreign key chain the test app doesn't have.
