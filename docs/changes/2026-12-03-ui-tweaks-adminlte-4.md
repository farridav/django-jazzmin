# UI tweaks on AdminLTE 4

Existing `JAZZMIN_UI_TWEAKS` keep working. Jazzmin translates the AdminLTE 3 values into what AdminLTE 4 understands.

```mermaid
flowchart LR
    subgraph In["JAZZMIN_UI_TWEAKS (AdminLTE 3 values)"]
        A[accent-olive]
        N[navbar-dark navbar-primary]
        S[sidebar-light-teal]
        B[brand_colour: navbar-navy]
        F[navbar_fixed / footer_fixed]
        I[child indent / compact]
    end
    subgraph Out["AdminLTE 4 / Bootstrap 5.3"]
        A2["html data-lte-primary=olive"]
        N2["header bg-primary, data-bs-theme=dark"]
        S2["sidebar follows colour mode, --lte-sidebar-menu-active-bg: var(--bs-teal)"]
        B2["sidebar-brand bg-navy, data-bs-theme=dark"]
        F2[body fixed-header / fixed-footer]
        I2[menu nav-indent / nav-compact]
    end
    A --> A2
    N --> N2
    S --> S2
    B --> B2
    F --> F2
    I --> I2
    X[layout_boxed, sidebar_disable_expand, legacy and flat styles] --> W[ignored, with a warning]
```

| File | Change | Reason |
| --- | --- | --- |
| `jazzmin/settings.py` | `_translate_navbar`, `_translate_sidebar` and `_translate_accent`; new `fixed-header`, `fixed-footer` and `nav-indent` classes; dead keys dropped with a warning | AdminLTE 4 renamed or dropped every AdminLTE 3 class the tweaks emitted, so most did nothing |
| `jazzmin/templates/admin/base.html` | `data-lte-primary` on `<html>`, `data-bs-theme` on the header, sidebar and brand, sidebar active colour via CSS variables | AdminLTE 4 styles these with attributes and variables, not colour classes |
| `jazzmin/templates/registration/base.html` | `data-lte-primary` and the colour sheet | The login page picks up the accent too |
| `jazzmin/static/vendor/adminlte/css/adminlte-colors-v3*` | Added (LTR and RTL) | AdminLTE's own AdminLTE 3 palette, so `navy`, `olive` and the rest resolve |
| `jazzmin/static/jazzmin/css/main.css` | `.text-sm` | AdminLTE 4 dropped it; it sits one step below jazzmin's 0.875rem base |
| `tests/test_ui_tweaks.py` | Old config in, AdminLTE 4 attributes out; defaults; warning | Covers the translation end to end through the rendered page |
| `tests/test_app/library/settings.py` | `AJAZZMIN_UI_TWEAKS` typo fixed, dead keys removed | The test app's tweaks were never applied |
| `pyproject.toml`, `uv.lock` | Lock limited to Python 3.11.5+ | Lets the dev lock drop soupsieve 2.10, clearing three Dependabot alerts |
| `docs/ui_customisation.md`, `docs/upgrading.md` | Colours and layout section; behaviour changes | |

With no config, the sidebar's active item is now Bootstrap blue again, as it was in jazzmin 3.0.

## Noticed, not acted on

- The UI builder (`ui-builder.js`, `ui_builder_panel.html`) still speaks AdminLTE 3 and needs rebuilding on the same vocabulary (#683). That comes next, as a separate PR.
- Dark Bootswatch themes (Darkly, Cyborg…) in light mode have unreadable bits. They need their own decision.
