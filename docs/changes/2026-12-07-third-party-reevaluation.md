# Third-party re-evaluation

We tried every app from the old "don't support" list, plus those from open issues, in the test app. Most problems were jazzmin's, not theirs. Four general fixes cover most of them: keep Django's markup where other apps look for it (`.form-row`, `header.class_attrib`, a `usertools` block), and keep list filters out of the search `<form>`. App-specific CSS is only where an app hard-codes something.

```mermaid
flowchart LR
    subgraph Before
        F1[List filters inside the search form] --> B1[rangefilter's own form nested, search broken]
        R1[Field rows without .form-row] --> B2[filer's widget CSS never matches]
        L1[Search icon added to every .related-lookup] --> B3[Stray icons on filer's links]
        H1[header_class tag, DataTables classes] --> B4[sortable2 can't find its column]
        N1[No usertools block] --> B5[admin-site-search button missing]
    end
    subgraph After
        F2[Filters beside the form, ours join via form=] --> G1[Search and third-party filters both submit]
        D2[Third-party details filters open as dropdowns] --> G1
        R2[.form-row back on field rows] --> G2[filer styles its own widget]
        L2[Icon only on empty lookups] --> G2
        H2[Django's header.class_attrib] --> G3[sortable2 drag works]
        N2[usertools block in the navbar] --> G4[admin-site-search follows its own setup]
    end
```

| File | Change | Reason |
| --- | --- | --- |
| `jazzmin/templates/admin/search_form.html` | Filters render in `#changelist-filters`, beside `<form id="changelist-search">` | rangefilter's filters bring their own `<form>`; nested, it was dropped and hijacked search (#621) |
| `jazzmin/templates/admin/filter.html`, `mptt_filter.html` | `form="changelist-search"` on the selects | Keeps jazzmin's filters submitting with the search |
| `jazzmin/static/jazzmin/js/change_list.js` | Close `<details>` filters and give the summary `form-select` | Third-party filters sit in the row as dropdowns, styled like ours |
| `jazzmin/templates/admin/includes/fieldset.html` | `form-row` on each field row | Widget CSS (filer's) scopes to Django's `form .form-row`; pixel-identical on jazzmin's own forms |
| `jazzmin/static/jazzmin/js/change_form.js`, `change_list.js` | Search icon only on empty `.related-lookup` | filer's lookup links carry their own icons (#633) |
| `jazzmin/templates/admin/change_list_results.html`, `templatetags/jazzmin.py` | Django's `header.class_attrib`; `header_class` tag removed | sortable2 and others find columns by Django's classes; the `sorting*` classes were DataTables leftovers |
| `jazzmin/templates/admin/base.html` | `{% block usertools %}` in the navbar | Where django-admin-site-search puts its button (#576) |
| `jazzmin/static/jazzmin/css/main.css` | Inline headings and widths, number inputs, `.submit-row` buttons, filter dropdown, dark-mode icons for mptt and treebeard, filer button text, site-search modal stacking, advanced-filters popup | Stock-markup inlines (sortable2, nested-admin), fsm's transition buttons, rangefilter, and apps that hard-code colours |
| `tests/test_app/...` | Models and admins for sortable2, nested-admin, mptt, treebeard, polymorphic, fsm-2, rangefilter, parler, taggit (+helpers), advanced-filters, filer image field | Each app is tried in the test app, and seeded by `reset` |
| `tests/test_third_party.py`, `tests/conftest.py` | A page per new app | Each renders inside jazzmin |
| `tests/browser/test_smoke.py` | Search beside rangefilter; filer lookup icons | Regression tests for #621 and #633 |
| `tests/screenshots.py` | Shots for each new app | Docs gallery in `third_party_apps.md` |
| `docs/third_party_apps.md`, `docs/upgrading.md` | Supported list, site-search recipe, known upstream problems, not supported | Records each outcome, as AGENTS.md asks |

## Not acted on

- The raw-id search icon line is in both `change_form.js` and `change_list.js`. It's two copies, so leave it until a third.
- `tests/conftest.py` and the `reset` command both seed third-party rows. The fixture is minimal and `reset` is a demo set, so they stay separate.
- django-admin-site-search was checked in a scratch overlay rather than the test app, because wiring it in adds a navbar button to every docs screenshot.
