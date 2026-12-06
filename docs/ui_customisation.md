# UI Tweaks

There are various things you can do to change the look and feel of your admin when using jazzmin, from colours and
themes to structural changes.

## UI customiser

Jazzmin has a built-in UI builder for trying out themes, colours and layout options on your own admin.

Set `JAZZMIN_SETTINGS["show_ui_builder"] = True` and a sliders icon appears in the top navbar. It opens a panel beside
the page; each change reloads the page with it applied, so you see exactly what your settings would give you.

Your choices are kept in a cookie and only apply to you, and only while `show_ui_builder` is on. When you're happy,
press "Show code" and copy the `JAZZMIN_UI_TWEAKS` it shows into your settings. The snippet lists every tweak as it
currently stands, defaults included. "Reset" clears your choices.

## Colours and layout

`JAZZMIN_UI_TWEAKS` can be a dict, as below, or a `jazzmin.settings.UITweaks` instance with the same names.

Everything is optional; leave `JAZZMIN_UI_TWEAKS` out and you get a dark sidebar, a header that follows light/dark mode,
and Bootstrap's blue. The colour names are AdminLTE's palette: the Bootstrap ones (`primary`, `success`, `info`,
`warning`, `danger`, `secondary`, `dark`, `light`) plus `navy`, `lightblue`, `olive`, `lime`, `fuchsia`, `maroon`,
`teal`, `orange`, `purple`, `pink`, `indigo`, `cyan`, `red`, `green`, `yellow` and `gray`.

```python
JAZZMIN_UI_TWEAKS = {
    "accent": "accent-teal",                  # primary colour for links, buttons and badges
    "navbar": "navbar-dark navbar-primary",   # header: colour, and dark or light text
    "sidebar": "sidebar-dark-teal",           # sidebar: dark or light, and the active item's colour
    "brand_colour": "navbar-navy",            # background behind the logo
    "navbar_fixed": True,                     # keep the header in view while scrolling
    "footer_fixed": True,                     # keep the footer in view
    "sidebar_nav_child_indent": True,         # indent child menu items
    "sidebar_nav_compact_style": True,        # tighter sidebar menu
    "compact_mode": True,                     # denser layout: AdminLTE's compact mode and a 14px base font
    "body_small_text": True,                  # small text everywhere
    "navbar_small_text": True,                # or per part: navbar_, footer_, brand_ and sidebar_nav_small_text
    "no_navbar_border": True,
    "actions_sticky_top": True,               # keep the change form's save buttons in view
    "button_classes": {                       # solid (btn-x) or outline (btn-outline-x), per button type
        "primary": "btn-primary", "secondary": "btn-secondary", "info": "btn-info",
        "warning": "btn-warning", "danger": "btn-danger", "success": "btn-success",
    },
}
```

Give `button_classes` all six keys if you set it: a partial dict replaces the defaults, so a missing key renders no
class.

`layout_boxed`, `sidebar_disable_expand`, `sidebar_nav_legacy_style` and `sidebar_nav_flat_style` have no AdminLTE 4
equivalent. They're ignored, with a logged warning.

A light navbar or sidebar follows the visitor's light/dark mode, so it stays readable either way.

## Themes

With the ui customiser enabled (see above), you can try out different bootswatch themes, and combine the theme with our
other UI tweaks.

Each Bootswatch theme is a complete Bootstrap design, so it brings its own fonts, sizes and spacing as well as its
colours. That's on purpose: Lux and Sketchy, say, are meant to look quite different from the default.

### Colour scheme (light / dark)

The light Bootswatch themes, and the default, can be shown in light or dark. Jazzmin sets Bootstrap’s `data-bs-theme`
on the `<html>` element to `"light"` or `"dark"`, so the same theme adapts to the chosen color scheme.

The dark themes (Cyborg, Darkly, Slate, Solar, Superhero and Vapor) are dark designs, and Bootswatch only gives them
dark colours for the page itself, so jazzmin always shows them in dark mode and hides the Light / Dark / Auto buttons.

- **`default_theme_mode`** in `JAZZMIN_UI_TWEAKS`: `"light"`, `"dark"`, or `"auto"`. With `"auto"`, the scheme follows
  the system preference (`prefers-color-scheme`). Default is `"light"`.
- With `show_theme_chooser` on, the palette menu in the navbar lets visitors pick a theme and a change form layout, and
  has Light, Dark and Auto buttons. The buttons are AdminLTE's
  own [colour mode switcher](https://adminlte.io/themes/v4/docs/color-mode.html): a visitor's choice is stored in their
  browser (`localStorage`, key `lte-theme`) and wins over `default_theme_mode` on that device.
- You can add your own toggles anywhere with AdminLTE's `data-bs-theme-value="light|dark|auto"` buttons.

Example: default to dark, with one theme for everyone:

```python
JAZZMIN_UI_TWEAKS = {
    ...
    "theme": "flatly",
    "default_theme_mode": "dark",
}
```

Example: follow system preference:

```python
JAZZMIN_UI_TWEAKS = {
    ...
    "theme": "flatly",
    "default_theme_mode": "auto",
}
```

**Migration from `dark_mode_theme`:** `dark_mode_theme` (e.g. `"darkly"`) is deprecated and no longer used. For the same behaviour (dark when the visitor's system prefers dark), set `"default_theme_mode": "auto"` and remove `dark_mode_theme`. If you don't, jazzmin treats `dark_mode_theme` as `"default_theme_mode": "auto"` and logs a deprecation warning. An explicit `default_theme_mode` always wins.

Right-to-left languages such as Arabic and Hebrew work out of the box: when Django's active language is RTL, jazzmin
loads the RTL builds of AdminLTE and your Bootswatch theme, so the sidebar, menus and spacing all mirror.

You can preview any of the available themes on your site using the UI Customizer (see above), or view them on bootswatch
below.

### Available themes

`default` is Bootstrap as AdminLTE ships it; the rest are from [Bootswatch](https://bootswatch.com/). Here
is the dashboard in every theme. Use the UI customiser (see above) to try them on your own admin, then set
the one you like:

```python
JAZZMIN_UI_TWEAKS = {
    ...
    "theme": "darkly",
}
```

<table>
<tr><th>Theme</th><th>Light</th><th>Dark</th></tr>
<tr><td><code>default</code></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/default_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/default_light.jpg" alt="default light" width="300"></a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/default_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/default_dark.jpg" alt="default dark" width="300"></a></td></tr>
<tr><td><code>brite</code><br><a href="https://bootswatch.com/brite/">Bootswatch</a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/brite_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/brite_light.jpg" alt="brite light" width="300"></a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/brite_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/brite_dark.jpg" alt="brite dark" width="300"></a></td></tr>
<tr><td><code>cerulean</code><br><a href="https://bootswatch.com/cerulean/">Bootswatch</a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/cerulean_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/cerulean_light.jpg" alt="cerulean light" width="300"></a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/cerulean_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/cerulean_dark.jpg" alt="cerulean dark" width="300"></a></td></tr>
<tr><td><code>cosmo</code><br><a href="https://bootswatch.com/cosmo/">Bootswatch</a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/cosmo_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/cosmo_light.jpg" alt="cosmo light" width="300"></a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/cosmo_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/cosmo_dark.jpg" alt="cosmo dark" width="300"></a></td></tr>
<tr><td><code>flatly</code><br><a href="https://bootswatch.com/flatly/">Bootswatch</a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/flatly_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/flatly_light.jpg" alt="flatly light" width="300"></a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/flatly_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/flatly_dark.jpg" alt="flatly dark" width="300"></a></td></tr>
<tr><td><code>journal</code><br><a href="https://bootswatch.com/journal/">Bootswatch</a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/journal_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/journal_light.jpg" alt="journal light" width="300"></a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/journal_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/journal_dark.jpg" alt="journal dark" width="300"></a></td></tr>
<tr><td><code>litera</code><br><a href="https://bootswatch.com/litera/">Bootswatch</a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/litera_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/litera_light.jpg" alt="litera light" width="300"></a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/litera_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/litera_dark.jpg" alt="litera dark" width="300"></a></td></tr>
<tr><td><code>lumen</code><br><a href="https://bootswatch.com/lumen/">Bootswatch</a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/lumen_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/lumen_light.jpg" alt="lumen light" width="300"></a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/lumen_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/lumen_dark.jpg" alt="lumen dark" width="300"></a></td></tr>
<tr><td><code>lux</code><br><a href="https://bootswatch.com/lux/">Bootswatch</a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/lux_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/lux_light.jpg" alt="lux light" width="300"></a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/lux_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/lux_dark.jpg" alt="lux dark" width="300"></a></td></tr>
<tr><td><code>materia</code><br><a href="https://bootswatch.com/materia/">Bootswatch</a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/materia_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/materia_light.jpg" alt="materia light" width="300"></a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/materia_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/materia_dark.jpg" alt="materia dark" width="300"></a></td></tr>
<tr><td><code>minty</code><br><a href="https://bootswatch.com/minty/">Bootswatch</a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/minty_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/minty_light.jpg" alt="minty light" width="300"></a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/minty_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/minty_dark.jpg" alt="minty dark" width="300"></a></td></tr>
<tr><td><code>morph</code><br><a href="https://bootswatch.com/morph/">Bootswatch</a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/morph_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/morph_light.jpg" alt="morph light" width="300"></a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/morph_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/morph_dark.jpg" alt="morph dark" width="300"></a></td></tr>
<tr><td><code>pulse</code><br><a href="https://bootswatch.com/pulse/">Bootswatch</a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/pulse_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/pulse_light.jpg" alt="pulse light" width="300"></a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/pulse_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/pulse_dark.jpg" alt="pulse dark" width="300"></a></td></tr>
<tr><td><code>sandstone</code><br><a href="https://bootswatch.com/sandstone/">Bootswatch</a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/sandstone_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/sandstone_light.jpg" alt="sandstone light" width="300"></a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/sandstone_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/sandstone_dark.jpg" alt="sandstone dark" width="300"></a></td></tr>
<tr><td><code>simplex</code><br><a href="https://bootswatch.com/simplex/">Bootswatch</a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/simplex_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/simplex_light.jpg" alt="simplex light" width="300"></a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/simplex_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/simplex_dark.jpg" alt="simplex dark" width="300"></a></td></tr>
<tr><td><code>sketchy</code><br><a href="https://bootswatch.com/sketchy/">Bootswatch</a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/sketchy_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/sketchy_light.jpg" alt="sketchy light" width="300"></a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/sketchy_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/sketchy_dark.jpg" alt="sketchy dark" width="300"></a></td></tr>
<tr><td><code>spacelab</code><br><a href="https://bootswatch.com/spacelab/">Bootswatch</a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/spacelab_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/spacelab_light.jpg" alt="spacelab light" width="300"></a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/spacelab_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/spacelab_dark.jpg" alt="spacelab dark" width="300"></a></td></tr>
<tr><td><code>united</code><br><a href="https://bootswatch.com/united/">Bootswatch</a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/united_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/united_light.jpg" alt="united light" width="300"></a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/united_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/united_dark.jpg" alt="united dark" width="300"></a></td></tr>
<tr><td><code>yeti</code><br><a href="https://bootswatch.com/yeti/">Bootswatch</a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/yeti_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/yeti_light.jpg" alt="yeti light" width="300"></a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/yeti_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/yeti_dark.jpg" alt="yeti dark" width="300"></a></td></tr>
<tr><td><code>zephyr</code><br><a href="https://bootswatch.com/zephyr/">Bootswatch</a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/zephyr_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/zephyr_light.jpg" alt="zephyr light" width="300"></a></td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/zephyr_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/zephyr_dark.jpg" alt="zephyr dark" width="300"></a></td></tr>
<tr><td><code>darkly</code><br><a href="https://bootswatch.com/darkly/">Bootswatch</a></td><td align="center">Always dark</td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/darkly_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/darkly_dark.jpg" alt="darkly dark" width="300"></a></td></tr>
<tr><td><code>cyborg</code><br><a href="https://bootswatch.com/cyborg/">Bootswatch</a></td><td align="center">Always dark</td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/cyborg_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/cyborg_dark.jpg" alt="cyborg dark" width="300"></a></td></tr>
<tr><td><code>slate</code><br><a href="https://bootswatch.com/slate/">Bootswatch</a></td><td align="center">Always dark</td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/slate_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/slate_dark.jpg" alt="slate dark" width="300"></a></td></tr>
<tr><td><code>solar</code><br><a href="https://bootswatch.com/solar/">Bootswatch</a></td><td align="center">Always dark</td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/solar_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/solar_dark.jpg" alt="solar dark" width="300"></a></td></tr>
<tr><td><code>superhero</code><br><a href="https://bootswatch.com/superhero/">Bootswatch</a></td><td align="center">Always dark</td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/superhero_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/superhero_dark.jpg" alt="superhero dark" width="300"></a></td></tr>
<tr><td><code>vapor</code><br><a href="https://bootswatch.com/vapor/">Bootswatch</a></td><td align="center">Always dark</td><td><a href="https://assets.shipit.ltd/django-jazzmin/themes/vapor_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/vapor_dark.jpg" alt="vapor dark" width="300"></a></td></tr>
</table>

## DIY with custom CSS/JS

If there are things you need to do with CSS/JS, but want to avoid overriding the templates yourself, you can include a
custom CSS and/or JS file, just pass a relative path to your files e.g:

```python
"custom_css": "common/css/main.css",
"custom_js": "common/js/main.js"
```

Into your jazzmin settings (Ensure these files can be found by the static file finder)

If you want to manually tweak CSS styles for a particular theme, you can start your CSS rule with
`body.theme-<themename>` e.g:

```css
body.theme-darkly p {
    color: pink;
}
```

To target dark color scheme (when `data-bs-theme="dark"` is set on the document), use:

```css
html[data-bs-theme="dark"] body.theme-darkly p {
    color: pink;
}
```
