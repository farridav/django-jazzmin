# Functional test coverage

Python line coverage was already 97%, so this covers the pages and flows users hit that no test exercised. I found them by recording every template the full suite renders and comparing that with what jazzmin ships. Along the way it fixes a test that leaked state into later tests.

```mermaid
flowchart LR
    S[Full suite with a template_rendered hook] --> U[Templates never rendered]
    S --> F[Settings and flows never asserted on]
    U --> T1[Server-side tests]
    F --> T1
    F --> T2[Browser tests]
    S --> L[Leak: section order left on BookAdmin]
    L --> M[monkeypatch]
```

| File | Change | Reason |
| --- | --- | --- |
| `tests/test_customisation.py` | `test_changeform_section_ordering` uses `monkeypatch` | It set `jazzmin_section_order` on the site's real `BookAdmin` for good, which broke five browser tests whenever they ran after it in one process. CI runs the suites separately, which hid it |
| `tests/test_admin_views.py` | App index, user add, bulk delete, admin docs, add-form save buttons, `list_editable`, `date_hierarchy`, navbar search, language chooser, `show_sidebar`, `custom_css`/`custom_js`, `welcome_sign` | Pages and flows no test rendered or asserted on |
| `tests/test_third_party.py` | Import-export changelist with both buttons, and its export page | The test app only used the action-based admin, so the export-button templates never rendered |
| `tests/test_app/library/extras/` | `ExportablePublisher` proxy, registered with `ImportExportModelAdmin`, plus its migration | Smallest way to render those templates |
| `tests/browser/test_smoke.py` | Tabular and stacked inline "Add another" and remove, date and time shortcuts, `autocomplete_fields` | Django's widget JavaScript running against jazzmin's markup |

No jazzmin bugs turned up.

## Noticed, not acted on

- `admin/mptt_filter.html` ships, but we don't support mptt. It's a candidate for deletion.
- The admin docs pages don't set `request.current_app`, so their tests ignore template errors. The user menu already falls back to `"admin"`, so nothing breaks.
- docutils isn't a test dependency, so the admin docs tests see the "install docutils" page. The assertions hold for both versions of each page.
- The test app's `Genre` has no `Meta.ordering`, so the autocomplete test warns about paginating an unordered list.
- Several new tests build form data by hand on top of the existing `form_data` helper. That's fine at this count.
