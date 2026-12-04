# Typed settings and menus

The menu rethink, rolled into one PR. `JAZZMIN_SETTINGS` and `JAZZMIN_UI_TWEAKS` become dataclasses (dicts still work), every menu is built from typed entries in `jazzmin/menu.py`, and menus can be replaced outright, given as a function of the request, and nested. Django's own hooks lead the new Menus docs page.

```mermaid
flowchart LR
    subgraph Settings
        D[dict JAZZMIN_SETTINGS] --> FS[_from_setting]
        S[Settings instance] --> FS
        FS --> GS[get_settings: normalise, default logos]
    end
    subgraph Menus
        AL[Django get_app_list] --> DSM[default_side_menu]
        GS --> DSM
        GS --> RM1[resolve_menu: list, dicts or function of request]
        RM1 --> E[Group / Model / App / Link]
        DSM --> E
        E --> R[render_menu: permissions, urls, icons]
        R --> T[side_menu_item / dropdown_items / dashboard_rows]
    end
    GS --> C[checks W002 unknown keys, W003 bad entries]
```

| File | Change | Reason |
| --- | --- | --- |
| `jazzmin/settings.py` | `Settings` and `UITweaks` dataclasses replace `DEFAULT_SETTINGS`, `UserSettings`, `ResolvedSettings` and the tweak equivalents; `get_settings()` copies and normalises | One definition per setting, with its default; code reads attributes |
| `jazzmin/menu.py` | New: `Group`, `Model`, `App`, `Link`, `from_link`, `resolve_menu`, `default_side_menu`, `render_menu` | One structure behind every menu, plain data so it can live in settings |
| `jazzmin/apps.py` | `jazzmin.W002` for unknown setting keys, `jazzmin.W003` for menu entries that won't resolve | A typo or a bad entry was silently ignored |
| `utils.py`, `menu.py` | `AbstractUser` imported for typing only; `make_menu` removed | `jazzmin.settings` and `jazzmin.menu` import before Django is set up, so settings files can use them |
| `templatetags/jazzmin.py` | Menu tags resolve the settings and render entries; `side_menu` replaces the side menu and dashboard | Full control, including a function of the request |
| `includes/side_menu_item.html`, `dropdown_items.html`, `dashboard_rows.html` | Recursive menu markup | Nested groups in every menu (#195, #525, #312) |
| `main.js` | `.parents()` rather than `.closest()` | Opens every group above the current page |
| `admin/base.html`, `admin/index.html` | Use the includes; `app.models` becomes `app.children` | Groups and dropdowns share one shape |
| `tests/test_app/library/settings.py` | Uses `Settings(...)` and `UITweaks(...)` | Dogfoods the typed form; dict form stays covered in `test_checks.py` and `test_ui_tweaks.py` |
| `tests/` | Schema, `side_menu`, function menus, nested browser test, checks, dict/typed equivalence, dashboard buttons | Covers the new paths; `templates_used` ignores the menu partials |
| `docs/menus.md`, `configuration.md`, `ui_customisation.md`, `upgrading.md` | Menus by level of control, Django first; typed settings | As agreed on the board |

## Review fixes

- `dark_mode_theme` in a dict only switches to `auto` when no `default_theme_mode` is given alongside it.
- `jazzmin.W003` copes with a dict link whose `url` is `None`.
- An `App` in the user menu renders as a heading over its models, as it does in a dropdown, instead of being dropped. The check no longer warns about it.
- An `app` link in dict `custom_links` now renders its models rather than being dropped.

## Noticed, not acted on

- Dropdown items don't show icons, but the user menu's own links do. This was already the case and is left for the UI/UX pass.

- A `Model` renders from Django's app list when it's there, and falls back to `get_model_meta` / `get_view_permissions` otherwise. One resolver on the admin site's registry would be tidier, but it's a behaviour risk for little gain.
- `str(capfirst(...verbose_name...))` appears three times (`_model_item`, `_app_item`, `get_app_admin_urls`). Not worth a helper yet.
- The top menu's app dropdown lists models in `get_models()` order rather than Django's alphabetical order. Kept to avoid a visible change.
- `get_ui_tweaks` still works through a dict internally (`asdict`) to build its class strings. Typing that path end to end would mean rewriting the AdminLTE 3 translation, for no change to users.
- The URL check in `_problem` mirrors `get_custom_url`'s reverse-or-not logic; the check wants a warning rather than a `#` fallback, so they stay separate.
- The user menu's own link markup and `dropdown_items.html` overlap, but the user menu shows icons and translates names; merging them would add switches to the include.
