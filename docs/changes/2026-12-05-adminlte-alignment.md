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
| `index.html`, `includes/dashboard_rows.html` | App cards are a `card-body p-0` with a full-size `table align-middle`, padded at the edges; buttons no longer floated | AdminLTE's card table layout; text sat top-left and buttons were squeezed |
| `admin/base.html` | Theme chooser loses its "Theme" and "Color Scheme" headers and their dividers; the select gets an `aria-label` | The toggle already says what it is; on Superhero the headers were grey on grey |
| `static/jazzmin/css/main.css` | Header breadcrumb takes `--bs-breadcrumb-padding-x` | AdminLTE zeroes its padding, so themes that give breadcrumbs a background (Superhero, Darkly, Solar, Cyborg, Minty, Sandstone, Lumen) had text touching the edges |
| `static/jazzmin/css/main.css` | `.card .table` gets a transparent `--bs-table-bg` | Tables paint cells with the page background, which showed as stripes on themes that shade cards differently (Cyborg, Solar) |
| `related-modal.js` | `aria-label` on the close button | Icon-only button |
| `docs/upgrading.md` | Sidebar and user menu note | Template overrides and the once-only sidebar reset |
| tests | New selectors, user menu order, RTL rail test | Follow the markup |

## Themes and font sizes

Each Bootswatch theme is a whole Bootstrap build loaded over AdminLTE's own, so it brings its own type scale (Cyborg's `h1` is 4rem, AdminLTE's 2.5rem). Themes keep their own look on purpose; what changes is what fought them:

- The dark themes (Cyborg, Darkly, Slate, Solar, Superhero, Vapor) only set dark colours for the page itself, and leave Bootstrap's light `--bs-tertiary-bg` and navbar colours in light mode. That's why the page went white under white text. They now always render dark: `data-bs-theme="dark"` and AdminLTE's `data-lte-color-mode="off"` on `<html>`, set by the server for the configured theme and by `jazzminSetTheme` when a visitor picks one. The Light / Dark / Auto buttons hide while one is active.
- Bootswatch themes fix `.navbar` link colours for a light background, and Bootstrap only resets them on a navbar marked dark itself. A navbar that follows the page's mode now gets Bootstrap's dark navbar values in dark mode (copied from the vendored Bootstrap).
- The active sidebar item was white text on the theme's primary colour, down to 1.5:1 on Brite. For the eight theme colours, which change with every Bootswatch theme, it now uses Bootstrap's `--bs-*-bg-subtle` background with `--bs-*-text-emphasis` text. That's at least 4.5:1 on every theme, light and dark. AdminLTE's fixed palette colours (navy, teal and so on) stay solid.
- The forced 14px base font is gone, so AdminLTE's 16px applies. The denser look is the new `compact_mode` UI tweak: AdminLTE's `compact-mode` class plus the 14px base.

A contrast sweep over all 26 themes, in light and dark, covered the page title, navbar links, sidebar items and card headers. Everything is at 3:1 or better except where the theme itself chooses otherwise: Cerulean's light-blue headings and Morph's soft card headers.

## Noticed, not acted on

- The 25 `.sidebar-active-*` rules stay. They're one-liners that set AdminLTE's variable, and an inline `style` would break the strict CSP.
- Bare `select`s keep our own chevron SVGs. Bootstrap only defines `--bs-form-select-bg-img` on `.form-select`, so this would only go away by adding that class to Django's widgets.
- `change_form.js` uses the jQuery `.tab()`, `.collapse()` and `.carousel()` bridges. They work, because jQuery loads before Bootstrap. `bootstrap.Tab.getOrCreateInstance()` would be sturdier.
- The stacked inline puts `card-tools` inside `card-title`.
- The new labels ("Toggle navigation", "Main navigation", "Breadcrumbs", "Choose language") have no translations yet, so they show in English.
- AdminLTE also offers a sidebar search, a fullscreen toggle and card collapse, none of which we use.
