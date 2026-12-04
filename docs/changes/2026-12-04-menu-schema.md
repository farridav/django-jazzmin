# Menu schema

First step of the menu rethink. Every menu is now built from typed entries in `jazzmin/menu.py` (`Group`, `Model`, `App`, `Link`) and rendered by one function that applies permissions. Nothing changes on screen; the later steps (`side_menu`, nesting, checks, docs) build on this.

```mermaid
flowchart LR
    subgraph Before
        AL1[Django app list] --> SM1[get_side_menu + _side_menu_items_for_app]
        CL1[custom_links] --> MM1[make_menu] --> SM1
        TL1[topmenu_links] --> MM1
        UL1[usermenu_links] --> MM1
    end
    subgraph After
        AL2[Django app list] --> DSM[default_side_menu]
        CL2[custom_links] --> FL[from_link]
        TL2[topmenu_links] --> FL
        UL2[usermenu_links] --> FL
        FL --> DSM
        DSM --> E[Group / Model / App / Link]
        FL --> E
        E --> RM[render_menu: permissions, urls, icons] --> T[templates]
    end
```

| File | Change | Reason |
| --- | --- | --- |
| `jazzmin/menu.py` | New: entry dataclasses, `from_link`, `default_side_menu`, `render_menu` | One structure behind every menu, plain data so it can live in settings |
| `templatetags/jazzmin.py` | Side, top and user menu tags build entries and render them | Replaces `_side_menu_items_for_app` and the dict copying |
| `utils.py` | `make_menu` removed; `MenuItem` gains `add_url` and `view_only`, loses unused keys | Its job moved to `render_menu` |
| `admin/base.html`, `admin/index.html` | `app.models` becomes `app.children`; the dashboard's never-reached "Go" branch is gone | Groups and dropdowns share one shape |
| `tests/test_menu.py` | Filtering, nesting and `from_link` | Covers the schema directly |
| `tests/test_jazzmin_menus.py` | Dashboard Add, Change and View buttons follow permissions | Nothing covered them; written before the refactor |

## Noticed, not acted on

- `allow_apps` on `render_menu` keeps `App` out of the side and user menus, as today. Once `App` can render as a group (nesting ticket) and the checks reject it in the user menu, the flag can go.
- A `Model` renders from Django's app list when it's there, and falls back to `get_model_meta` / `get_view_permissions` otherwise. One resolver on the admin site's registry would be tidier, but it's a behaviour risk for little gain.
- `str(capfirst(...verbose_name...))` appears three times (`_model_item`, `_app_item`, `get_app_admin_urls`). Not worth a helper yet.
- The top menu's app dropdown lists models in `get_models()` order rather than Django's alphabetical order. Kept to avoid a visible change; worth aligning with Django when nesting lands.
