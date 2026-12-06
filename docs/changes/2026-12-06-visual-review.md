# Visual review against AdminLTE 4

A screen-by-screen pass over every admin page, comparing each with AdminLTE 4's own examples. Most fixes are markup: Django's pages moved onto AdminLTE's cards, timelines and form patterns. Custom CSS is only for real interop, where Django or a third-party app emits markup we can't add classes to. Select2 gave way to Tom Select and flatpickr, matching AdminLTE 4.

```mermaid
flowchart LR
    subgraph Before
        S2[Vendored Select2 on every select] --> F[Forms]
        DJ[Django calendar and clock] --> F
        RM[required-marker.js] --> PW[Password pages, hand-built per field]
        FC[Django forms.css on import-export] --> IE[Tiny labels, SUBMIT]
        TL[AdminLTE 3 timeline markup] --> H[History]
    end
    subgraph After
        TS[Tom Select: multi-selects, filters, JazzminSelect] --> F2[Forms]
        FP[flatpickr with Django's formats and month names] --> F2
        DS[Django's own Select2, themed] --> AC[autocomplete_fields only]
        LOOP[Field loop + aria-invalid bridge] --> PW2[Password pages]
        T4[AdminLTE 4 timeline] --> H2[History and dashboard]
    end
```

```mermaid
flowchart TD
    A[Change form loads] --> B{Field type}
    B -->|plain multi-select| C[Tom Select with remove buttons]
    B -->|autocomplete / filter_horizontal / DAL| D[Django's or the package's widget]
    B -->|date / time with mappable format| E[flatpickr, Django pickers removed]
    B -->|unmappable format| G[Django's calendar and clock kept]
    H[Inline row added: formset:added] --> C
    H --> E
    I[Related popup saves] -->|jQuery change| J[tomselect.sync]
```

| File | Change | Reason |
| --- | --- | --- |
| `admin/login.html`, `registration/logged_out.html` | AdminLTE login-box markup; no welcome line on log-out | Match AdminLTE's login example |
| `admin/index.html`, `admin/app_index.html`, `jazzmin/includes/dashboard_rows.html` | Cards, info boxes and AdminLTE 4 timeline; app index trimmed to its models | Dashboard follows AdminLTE 4; app index mirrors Django's |
| `admin/change_list.html`, `actions.html`, `search_form.html`, `pagination.html`, `filter.html` | One table card; search as input group; action bars hidden on empty pages; tools wrapper | AdminLTE's table card; empty lists read as empty, not broken |
| `admin/date_hierarchy.html`, `templatetags/jazzmin.py` | Date hierarchy as a timeline | Gaps in time show as gaps |
| `admin/change_form.html`, `jazzmin/includes/*`, `includes/fieldset.html`, `submit_line.html` | AdminLTE form patterns; carousel removed; tab error badge; checkbox alignment (`is_checkbox`, was a non-existent `is_checkcard`) | Layouts follow AdminLTE's pages; red tab text was unreadable on the active pill |
| `admin/base.html`, `js/main.js` | Theme chooser can pick the form layout (cookie) | Layout is rendered server-side |
| `js/change_form.js`, `js/change_list.js`, `js/select_widget.js`, `widgets.py` | Tom Select and flatpickr replace Select2 | AdminLTE 4 moved to them |
| `css/main.css` | Bridges: `.errorlist`/`aria-invalid` to Bootstrap invalid styles, bare password inputs, Tom Select/flatpickr colours, related-widget flex, third-party `<li>` tools, filer search | Interop where we can't change the markup |
| `admin/delete_confirmation.html`, `delete_selected_confirmation.html`, `includes/object_delete_summary.html` | Question, summary and tree in the body; actions in the footer; secondary cancel | Buttons were in a narrow column, both red |
| `admin/object_history.html` | Django's title; AdminLTE 4 timeline | AdminLTE 3 markup rendered as tiny misplaced squares |
| `registration/password_change_*.html`, `admin/auth/user/change_password.html`, `add_form.html` | Field loop; card footer; Django's usable-password toggle via Django's own CSS; `required-marker.js` removed | Inputs were 190px wide, errors far right; restores a Django 5.1 feature |
| `admin/import_export/base.html` | Heading; no `forms.css` | `forms.css` shrank labels and capitalised the button |
| `admin/filer/folder/directory_listing.html` | Heading in place of filer's empty `h2` | Pages need a title |
| `admin/solo/change_form.html` | Object tools as list-group rows | Matched other change forms |
| `admin/404.html`, `admin/500.html` | jazzmin heading, breadcrumbs, callout | Django's spare admin error pages, for projects that use them |
| `tests/…` | Browser tests for Tom Select, flatpickr, filters; render tests for password and error pages | Cover the new behaviour |
| `tests/test_app/…` | Shelf many-to-many; custom view with title; reset seeds publishers | Demo exercises every screen |
| `README.md`, `docs/*.md` | Tom Select/flatpickr notes, filter performance, upgrading entries; carousel removed | Docs match behaviour |

## Not done, and why

- `autocomplete_fields` keep Django's bundled Select2; jazzmin only themes it. Moving them to Tom Select would mean reimplementing a Django widget and breaking packages that hook Select2's events.
- Loading AdminLTE's Select2 theme after `extrahead` is deliberate, so it beats Django's own Select2 CSS.
- Tom Select and flatpickr CSS load on every admin page, before `main.css`, so the bridges win on ties. Loading them per page would put them after `main.css`.
- A form using `JazzminSelect` loads Tom Select's script twice (widget media and the change form). It's cached and harmless; every widget is created after both have run.

## Extraction candidates (not acted on)

- The two password templates share the same field loop. Extract an include on a third form page.
- The two delete confirmations share the card footer buttons. Same rule.
- `index.html` and `app_index.html` both render the app card around `dashboard_rows.html`. A third use should become a partial.
- The form layout `<option>`s in `base.html` repeat `CHANGEFORM_TEMPLATES`' keys. Loop over them if a layout is added or removed.
- `ui-builder.js` and `main.js` both write cookies by hand. Extract a helper on a third.
- Three `new TomSelect(` call sites with different options. Not worth a shared initialiser yet.
