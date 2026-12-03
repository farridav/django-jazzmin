# UI builder on AdminLTE 4

The UI builder works again (#683). It's a Bootstrap offcanvas, and the server renders the preview, so the builder and real settings can't drift apart.

```mermaid
sequenceDiagram
    participant U as Staff user
    participant JS as ui-builder.js
    participant B as Browser
    participant D as Django (get_jazzmin_ui_tweaks)
    U->>JS: picks a swatch / switch / select
    JS->>B: cookie jazzmin_ui_tweaks = JSON of all tweaks
    JS->>B: reload (panel reopens)
    B->>D: request with cookie
    D->>D: staff and show_ui_builder? merge cookie over JAZZMIN_UI_TWEAKS
    D-->>B: page rendered with the same translation as real settings
    U->>JS: Show code
    JS-->>U: JAZZMIN_UI_TWEAKS = {...}
```

Before: about 300 lines of jQuery toggled AdminLTE 3 classes in the browser, inside AdminLTE 3's `control-sidebar`, which AdminLTE 4 removed. So the panel never opened, and most of its toggles targeted classes that no longer exist.

| File | Change | Reason |
| --- | --- | --- |
| `jazzmin/templates/jazzmin/includes/ui_builder_panel.html` | Rewritten as `offcanvas-end` with no backdrop; swatches looped from `COLOURS`; Bootstrap switches; dropped controls with no AdminLTE 4 equivalent | AdminLTE 4 has no control sidebar. The page stays visible while you tweak |
| `jazzmin/static/jazzmin/js/ui-builder.js` | ~70 lines, no jQuery. Every control has `data-tweak`; a change saves a cookie and reloads | One generic handler instead of one per control. The Python translation does the preview |
| `jazzmin/templatetags/jazzmin.py` | `get_jazzmin_ui_tweaks` takes context and merges the cookie for staff when `show_ui_builder` is on; `as_json` replaced by Django's `json_script`; `pformat` filter for "Show code" | Preview without touching settings. The cookie is user input and its tweaks are rendered into a `<script>`, so they go through Django's own escaping |
| `jazzmin/settings.py` | `get_ui_tweaks(overrides)`, `COLOURS`, `THEME_MODES`, `UI_BUILDER_CHOICES`, `clean_ui_builder_tweaks` | Cookie values are kept only if the builder could have produced them |
| `jazzmin/templates/admin/base.html` | Navbar toggle opens the offcanvas; panel, code modal and script are one include under one `show_ui_builder and not is_popup` gate | The old gates disagreed, so popups got the script without the panel |
| `jazzmin/static/jazzmin/css/main.css` | Swatch styles | |
| `tests/browser/test_smoke.py`, `tests/test_ui_tweaks.py` | Builder end to end; cookie only applies for staff with the builder on, bad JSON ignored | |
| `docs/ui_customisation.md` | How the builder works now; stale icon screenshot removed | |

## Noticed, not acted on

- With both `show_theme_chooser` and the builder on, a theme saved by the navbar chooser (localStorage) wins over the builder's theme on reload.
- "Show code" prints every tweak, defaults included.
- The panel's eleven switches and five swatch rows are hand-written; a loop over `(key, label)` pairs or a swatch include would shorten them, but labels need translating and it's only one file.
- `get_jazzmin_ui_tweaks` rebuilds the tweaks on every call, and a page calls it several times. That was already true; caching per request would help if it ever shows up in profiling.
- The "primary" swatch shows the current accent, not Bootstrap blue, because the accent redefines primary.
