# Tab error markers and menu link visibility

Two community PRs ported onto main: change form tabs flag validation errors (#507), and menu links take an `is_visible` callable (#502). A third (#639) turned out to be fixed already; its test stays as a guard.

```mermaid
flowchart LR
    subgraph Tabs["Change form, after an invalid save"]
        S[get_sections] --> F{"section|has_errors"}
        F -- fieldset --> A[any field in it has form errors]
        F -- inline --> B[formset.total_error_count]
        A & B --> M[tab or card title: text-danger + exclamation icon]
    end
    subgraph Menu["make_menu, per link"]
        P{permissions all held?} -- no --> X[skip]
        P -- yes --> V{"is_visible(request)?"}
        V -- no --> X
        V -- yes / absent --> L[show link]
    end
```

| File | Change | Reason |
| --- | --- | --- |
| `jazzmin/templatetags/jazzmin.py` | `has_errors` filter; `get_top_menu` and `get_user_menu` take context; side menu passes the request | Tabs can mark errors; menus can see the request |
| `jazzmin/templates/jazzmin/includes/horizontal_tabs.html`, `vertical_tabs.html`, `collapsible.html` | Error marker on sections with errors | The first error tab already opens; this shows the others |
| `jazzmin/utils.py` | `make_menu(request=...)` honours `is_visible`; permission loop folded into `all()` | Visibility rules permissions can't express. The fold keeps it within the complexity limit |
| `tests/test_admin_views.py` | Errors flagged on exactly the right section, for all three layouts | Fails without the change |
| `tests/test_jazzmin_menus.py` | `is_visible` decides per request | |
| `tests/browser/test_smoke.py` | Inline tabs open on first click, both tab layouts | Guards #642, which no longer reproduces on Bootstrap 5 |
| `docs/configuration.md` | `is_visible` documented | |

## Noticed, not acted on

- The carousel layout has no per-slide titles to mark; it already jumps to the first slide with an error.
- `has_errors` isn't exercised for an inline with errors; building an invalid inline post in a test is fiddly and the branch is one line.
- #639 also proposed model filter inputs for the sidebar and dashboard. That's a separate feature, best as its own issue.
