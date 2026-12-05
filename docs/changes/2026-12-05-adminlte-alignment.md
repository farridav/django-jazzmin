# AdminLTE 4 alignment

All the vendored libraries are on their latest releases: AdminLTE 4.10.4, Bootstrap 5.3.9, Font Awesome 7.3.1, Select2 4.2.0 and Bootswatch 5.3.8. Jazzmin's layout was already AdminLTE 4's. This change takes out the AdminLTE 3 leftovers and lets `adminlte.js` do the jobs we were doing by hand.

```mermaid
flowchart LR
    subgraph Before
        C[jazzy_menu cookie flipped on click] --> T[sidebar_status tag adds sidebar-collapse]
        R[ready: add active, .show, menu-is-opening] --> TV1[Treeview already ran: aria-expanded stays false]
        UP[v3 user-panel in sidebar]
    end
    subgraph After
        P[PushMenu data-enable-persistence] --> LS[localStorage lte.sidebar.state]
        A[setActiveLinks before DOMContentLoaded adds menu-open] --> TV2[Treeview opens it and sets aria-expanded]
        UM[navbar user-menu: user-header, user-footer]
        M[sidebar-mini icon rail]
    end
```

| File | Change | Reason |
| --- | --- | --- |
| `admin/base.html` | `sidebar-mini`, `data-enable-persistence`, navbar `user-menu`, sidebar `user-panel` gone, `id="navigation"` on the menu with `aria-label` on its `nav`, `h1` title, breadcrumbs in a `nav`, `aria-label` on icon-only toggles | AdminLTE 4's patterns; the skip link pointed at nothing; one `h1` per page |
| `static/jazzmin/js/main.js` | Cookie code gone; `setActiveLinks` runs before `DOMContentLoaded`, adds `menu-open` and `aria-current` | Treeview opens the groups itself and keeps `aria-expanded` right |
| `templatetags/jazzmin.py` | `sidebar_status` gone | PushMenu keeps the state |
| `includes/side_menu_item.html` | No `has-treeview` | v3 class |
| `static/jazzmin/css/main.css` | Sidebar scroll override, `.user-panel` and `.form-group` gone; form fields use Bootstrap's border, radius, height and focus-ring variables | `.sidebar-wrapper` scrolls on its own; themes and dark mode follow |
| `registration/base.html`, `admin/login.html` | `main.login-box`, `h1.login-logo`, hidden labels, no `div` inside `p` | As AdminLTE's login example; valid HTML |
| 21 templates | `aria-current="page"` on the last breadcrumb | Bootstrap's breadcrumb accessibility |
| `index.html`, `collapsible.html`, `password_change_form.html` | `text-xs`, `in`, `form-group` gone | Classes nothing defines any more |
| `related-modal.js` | `aria-label` on the close button | Icon-only button |
| `docs/upgrading.md` | Sidebar and user menu note | Template overrides and the once-only sidebar reset |
| tests | New selectors, user menu order, RTL rail test | Follow the markup |

## Noticed, not acted on

- The 25 `.sidebar-active-*` rules stay. They're one-liners that set AdminLTE's variable, and an inline `style` would break the strict CSP.
- Bare `select`s keep our own chevron SVGs. Bootstrap only defines `--bs-form-select-bg-img` on `.form-select`, so this would only go away by adding that class to Django's widgets.
- `change_form.js` uses the jQuery `.tab()`, `.collapse()` and `.carousel()` bridges. They work, because jQuery loads before Bootstrap. `bootstrap.Tab.getOrCreateInstance()` would be sturdier.
- The stacked inline puts `card-tools` inside `card-title`.
- The new labels ("Toggle navigation", "Main navigation", "Breadcrumbs", "Choose language") have no translations yet, so they show in English.
- AdminLTE also offers a sidebar search, a fullscreen toggle and card collapse, none of which we use.
