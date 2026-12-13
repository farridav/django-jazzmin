# UI customiser rebuilt on AdminLTE 4's theming

- `JAZZMIN_UI_TWEAKS` now speaks AdminLTE 4: `primary`, and a background (`bg-body*`, `text-bg-<colour>` or
  `bg-gradient-<colour>`) plus a `*_theme` (`light`, `dark` or `auto`) for each of `navbar`, `sidebar` and `footer`.
  It's what AdminLTE's [theme generator](https://adminlte.io/themes/v4/generate/theme.html) uses.
- The customiser previews instantly: it saves the cookie, fetches the page in the background and copies the tweak
  classes and attributes across, so the server still renders the preview and half-filled forms survive. A Bootswatch
  theme, the default colour scheme and button styles reload.
- New in the panel: the generator's 17 presets, any brand colour (`"primary": "#7a1fa2"`), footer colour, corners
  (`border_radius`) and font. Bootswatch moves to its own section, with a note on what it overrides.
- A brand colour goes on through a constructed stylesheet (CSSOM), so the strict CSP still holds, with lighter link
  shades in dark mode as AdminLTE's palette does. Corners and font are plain CSS on `html[data-jazzmin-…]`.
- AdminLTE 3 tweaks (`accent`, `navbar-…`, `sidebar-…-…`, `brand_colour`) are translated, and `manage.py check` warns
  (`jazzmin.W005`) unless they're at their old defaults. "Show code" prints the AdminLTE 4 form, so it's the upgrade
  path.
- Switched from AdminLTE's v3 palette to its designed one (`adminlte-colors.css`); old colour names map across.
- Coloured headers and sidebars pass AA: links and sidebar group headings take
  `text-bg-*`'s text colour (orange links went from 1.67:1 to 4.61:1).
- Fixed the theme chooser beating the customiser, and `body.theme-<name>` going stale when the chooser switched.
- Zero-config pages look as before, apart from the active menu item, now AdminLTE's translucent wash rather than a
  primary-tinted pill. Upgrade guide in `docs/upgrading.md` under "Next release".

## Behaviour

Before:

```mermaid
flowchart LR
    U[Visitor picks a swatch] --> C[Cookie] --> R[Full page reload]
    R --> T["_translate_* helpers<br>AdminLTE 3 classes"]
    T --> N["nav.bg-orange data-bs-theme=dark<br>(links 55% white: 1.67:1)"]
    T --> S["aside.sidebar-active-teal"]
    T --> B[".sidebar-brand.bg-navy"]
```

After:

```mermaid
sequenceDiagram
    participant P as Customiser panel
    participant S as Server (get_ui_tweaks)
    participant D as Live page
    P->>P: preset / swatch / colour / corners / font
    P->>P: write cookie
    P->>S: fetch current URL (earlier request aborted)
    S-->>P: page rendered with the tweaks
    P->>D: copy tweak classes and data attributes onto html, body, navbar, sidebar, footer, menu, brand, actions
    P->>D: update Show code, call jazzminBrand()
    Note over P,D: theme, default_theme_mode, button_classes reload instead
```

```mermaid
flowchart LR
    L["AdminLTE 3 tweaks"] --> U[upgrade_ui_tweaks] --> G
    L --> W["check: jazzmin.W005"]
    G[get_ui_tweaks] --> H["html data-lte-primary, data-jazzmin-brand / radius / font"]
    G --> N["navbar, sidebar, footer: background + data-bs-theme"]
    H --> J["colour-mode.js: brand stylesheet (CSSOM)"]
    H --> M["main.css: radius and font rules"]
```

## Files

| File | Change | Reason |
|---|---|---|
| `jazzmin/settings.py` | `UITweaks` gains `primary` (name or hex), `*_theme`, `footer`, `border_radius`, `font`; `PRESETS` from the generator; `REGIONS`, `SURFACES`, designed `COLOURS`; `upgrade_ui_tweaks`, `legacy_ui_tweaks`, `_region_theme` | Settings match AdminLTE 4; old ones still work |
| `jazzmin/apps.py` | `check_legacy_ui_tweaks` (`jazzmin.W005`) | Nudge once at startup, not on every request |
| `jazzmin/templates/admin/base.html`, `registration/base.html` | New `<html>` attributes, sidebar/footer from tweaks, brand colour gone, designed palette sheet | Render the new tweaks |
| `jazzmin/templates/jazzmin/includes/ui_builder_panel.html`, `ui_builder_region.html` | Presets, primary swatches + picker, region pickers, scheme, corners, font, layout, buttons, Bootswatch section | Mirror the generator, Bootswatch secondary |
| `jazzmin/static/jazzmin/js/ui-builder.js` | Instant preview by fetch-and-copy, presets, picker, abort of stale requests | No reloads for most changes, one renderer |
| `jazzmin/static/jazzmin/js/colour-mode.js` | `jazzminBrand`: brand colour as a constructed stylesheet | Any colour under a strict CSP |
| `jazzmin/static/jazzmin/js/theme-chooser.js`, `main.js` | `jazzminSetTheme` keeps `body.theme-<name>` in step | CSS hooks match the loaded theme |
| `jazzmin/static/jazzmin/css/main.css` | Drop `sidebar-active-*`; `currentColor` links on coloured regions; radius and font rules; preset and picker styles | AdminLTE's active item, AA contrast, new tweaks |
| `jazzmin/static/vendor/adminlte/css/` | Add `adminlte-colors(.rtl).min.css(.map)` from AdminLTE 4.10.4; drop the v3 sheets | Designed palette |
| `tests/test_ui_tweaks.py`, `tests/browser/test_smoke.py`, `tests/test_app/library/settings.py` | Translation, W005, derived schemes, footer, brand/radius/font, hex rejection, presets valid, Show code round trip, live preview matches a reload, builder vs chooser, body class | Cover the new behaviour |
| `docs/ui_customisation.md`, `docs/upgrading.md`, `docs/configuration.md` | Customiser and tweak reference, migration table, W005 | Users need the upgrade path |

## Noticed, not acted on

- `ui-builder.js` keeps its own list of target elements and a class pattern (`TARGETS`, `TWEAK_CLASS`) that mirror the
  templates and settings. A new tweak class or element needs adding there too. Marking elements in the templates would
  only move the list, and the class filter is what leaves AdminLTE's runtime classes alone.
- The reload list (`theme`, `default_theme_mode`, `button_classes`) is hand-kept; diffing the fetched stylesheets could
  derive part of it.
- Each preview renders the whole current page. Fine for a dev tool; a shell-only endpoint would be cheaper on heavy
  change lists.
- The cookie write in `ui-builder.js` and the change form layout cookie in `main.js` are the same pattern, twice.
- Brand shades are mixed in JS because Bootstrap's link colours need RGB triplets, which CSS `color-mix()` can't give.
- Cyborg, Solar, Superhero and Morph style primary buttons directly, and Lux and Sketchy their headings, so `primary`
  and `font` can't reach those. Documented rather than overridden.
- Preset names and groups aren't translated.
