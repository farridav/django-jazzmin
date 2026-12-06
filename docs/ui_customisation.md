# UI Tweaks

There are various things you can do to change the look and feel of your admin when using jazzmin, some are structural
changes

## UI Customizer

Jazzmin has a built-in UI builder for trying out themes, colours and layout options on your own admin.

Set `JAZZMIN_SETTINGS["show_ui_builder"] = True` and a sliders icon appears in the top navbar. It opens a panel beside
the page; each change reloads the page with it applied, so you see exactly what your settings would give you.

Your choices are kept in a cookie and only apply to you, and only while `show_ui_builder` is on. When you're happy,
press "Show code" and copy the snippet into your settings. "Reset" clears your choices.

## Colours and layout

`JAZZMIN_UI_TWEAKS` can be a dict, as below, or a `jazzmin.settings.UITweaks` instance with the same names.

Everything is optional; leave `JAZZMIN_UI_TWEAKS` out and you get a dark sidebar, a header that follows light/dark mode,
and Bootstrap's blue. The colour names are AdminLTE's palette: the Bootstrap ones (`primary`, `success`, `info`,
`warning`, `danger`, `secondary`, `dark`, `light`) plus `navy`, `lightblue`, `olive`, `lime`, `fuchsia`, `maroon`,
`teal`, `orange`, `purple`, `pink`, `indigo`, `cyan`, `red`, `green`, `yellow`, `blue` and `gray`.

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
    "body_small_text": True,                  # also navbar_, footer_, brand_ and sidebar_nav_small_text
    "no_navbar_border": True,
    "actions_sticky_top": True,               # keep the change form's save buttons in view
}
```

A light navbar or sidebar follows the visitor's light/dark mode, so it stays readable either way.

## Themes

With the ui customiser enabled (see above), you can try out different bootswatch themes, and combine the theme with our
other UI tweaks.

Each Bootswatch theme is a complete Bootstrap design, so it brings its own fonts, sizes and spacing as well as its
colours. That's on purpose: Lux and Sketchy, say, are meant to look quite different from the default.

### Color scheme (light / dark)

The light Bootswatch themes, and the default, can be shown in light or dark. Jazzmin sets Bootstrap’s `data-bs-theme`
on the `<html>` element to `"light"` or `"dark"`, so the same theme adapts to the chosen color scheme.

The dark themes (Cyborg, Darkly, Slate, Solar, Superhero and Vapor) are dark designs, and Bootswatch only gives them
dark colours for the page itself, so jazzmin always shows them in dark mode and hides the Light / Dark / Auto buttons.

- **`default_theme_mode`** in `JAZZMIN_UI_TWEAKS`: `"light"`, `"dark"`, or `"auto"`. With `"auto"`, the scheme follows
  the system preference (`prefers-color-scheme`). Default is `"light"`.
- With `show_theme_chooser` on, the palette menu in the navbar has Light, Dark and Auto buttons. This is AdminLTE's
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

**Migration from `dark_mode_theme`:** If you had `dark_mode_theme` set (e.g. `"darkly"`), it is deprecated and no longer used. For the same behaviour (dark theme when the user’s system prefers dark), set `default_theme_mode": "auto"` and remove `dark_mode_theme`. If you do not update your config, Jazzmin will treat existing `dark_mode_theme` as `default_theme_mode": "auto"` and log a deprecation warning.

Right-to-left languages such as Arabic and Hebrew work out of the box: when Django's active language is RTL, jazzmin
loads the RTL builds of AdminLTE and your Bootswatch theme, so the sidebar, menus and spacing all mirror.

You can preview any of the available themes on your site using the UI Customizer (see above), or view them on bootswatch
below.

### Available themes

- default (standard Bootstrap-based theme)
- brite [preview](https://bootswatch.com/brite/)
- cerulean [preview](https://bootswatch.com/cerulean/)
- cosmo [preview](https://bootswatch.com/cosmo/)
- cyborg [preview](https://bootswatch.com/cyborg/)
- darkly [preview](https://bootswatch.com/darkly/)
- flatly [preview](https://bootswatch.com/flatly/)
- journal [preview](https://bootswatch.com/journal/)
- litera [preview](https://bootswatch.com/litera/)
- lumen [preview](https://bootswatch.com/lumen/)
- lux [preview](https://bootswatch.com/lux/)
- materia [preview](https://bootswatch.com/materia/)
- minty [preview](https://bootswatch.com/minty/)
- morph [preview](https://bootswatch.com/morph/)
- pulse [preview](https://bootswatch.com/pulse/)
- quartz [preview](https://bootswatch.com/quartz/)
- sandstone [preview](https://bootswatch.com/sandstone/)
- simplex [preview](https://bootswatch.com/simplex/)
- sketchy [preview](https://bootswatch.com/sketchy/)
- slate [preview](https://bootswatch.com/slate/)
- solar [preview](https://bootswatch.com/solar/)
- spacelab [preview](https://bootswatch.com/spacelab/)
- superhero [preview](https://bootswatch.com/superhero/)
- united [preview](https://bootswatch.com/united/)
- vapor [preview](https://bootswatch.com/vapor/)
- yeti [preview](https://bootswatch.com/yeti/)
- zephyr [preview](https://bootswatch.com/zephyr/)

Here is the dashboard in every theme. Use the UI Customiser (see above) to try them on your own admin, then set
the one you like:

```python
JAZZMIN_UI_TWEAKS = {
    ...
    "theme": "darkly",
}
```

| Theme | Light | Dark |
| --- | --- | --- |
| default | [![default light](https://assets.shipit.ltd/django-jazzmin/themes/default_light.png)](https://assets.shipit.ltd/django-jazzmin/themes/default_light.png) | [![default dark](https://assets.shipit.ltd/django-jazzmin/themes/default_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/default_dark.png) |
| brite | [![brite light](https://assets.shipit.ltd/django-jazzmin/themes/brite_light.png)](https://assets.shipit.ltd/django-jazzmin/themes/brite_light.png) | [![brite dark](https://assets.shipit.ltd/django-jazzmin/themes/brite_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/brite_dark.png) |
| cerulean | [![cerulean light](https://assets.shipit.ltd/django-jazzmin/themes/cerulean_light.png)](https://assets.shipit.ltd/django-jazzmin/themes/cerulean_light.png) | [![cerulean dark](https://assets.shipit.ltd/django-jazzmin/themes/cerulean_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/cerulean_dark.png) |
| cosmo | [![cosmo light](https://assets.shipit.ltd/django-jazzmin/themes/cosmo_light.png)](https://assets.shipit.ltd/django-jazzmin/themes/cosmo_light.png) | [![cosmo dark](https://assets.shipit.ltd/django-jazzmin/themes/cosmo_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/cosmo_dark.png) |
| flatly | [![flatly light](https://assets.shipit.ltd/django-jazzmin/themes/flatly_light.png)](https://assets.shipit.ltd/django-jazzmin/themes/flatly_light.png) | [![flatly dark](https://assets.shipit.ltd/django-jazzmin/themes/flatly_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/flatly_dark.png) |
| journal | [![journal light](https://assets.shipit.ltd/django-jazzmin/themes/journal_light.png)](https://assets.shipit.ltd/django-jazzmin/themes/journal_light.png) | [![journal dark](https://assets.shipit.ltd/django-jazzmin/themes/journal_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/journal_dark.png) |
| litera | [![litera light](https://assets.shipit.ltd/django-jazzmin/themes/litera_light.png)](https://assets.shipit.ltd/django-jazzmin/themes/litera_light.png) | [![litera dark](https://assets.shipit.ltd/django-jazzmin/themes/litera_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/litera_dark.png) |
| lumen | [![lumen light](https://assets.shipit.ltd/django-jazzmin/themes/lumen_light.png)](https://assets.shipit.ltd/django-jazzmin/themes/lumen_light.png) | [![lumen dark](https://assets.shipit.ltd/django-jazzmin/themes/lumen_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/lumen_dark.png) |
| lux | [![lux light](https://assets.shipit.ltd/django-jazzmin/themes/lux_light.png)](https://assets.shipit.ltd/django-jazzmin/themes/lux_light.png) | [![lux dark](https://assets.shipit.ltd/django-jazzmin/themes/lux_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/lux_dark.png) |
| materia | [![materia light](https://assets.shipit.ltd/django-jazzmin/themes/materia_light.png)](https://assets.shipit.ltd/django-jazzmin/themes/materia_light.png) | [![materia dark](https://assets.shipit.ltd/django-jazzmin/themes/materia_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/materia_dark.png) |
| minty | [![minty light](https://assets.shipit.ltd/django-jazzmin/themes/minty_light.png)](https://assets.shipit.ltd/django-jazzmin/themes/minty_light.png) | [![minty dark](https://assets.shipit.ltd/django-jazzmin/themes/minty_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/minty_dark.png) |
| morph | [![morph light](https://assets.shipit.ltd/django-jazzmin/themes/morph_light.png)](https://assets.shipit.ltd/django-jazzmin/themes/morph_light.png) | [![morph dark](https://assets.shipit.ltd/django-jazzmin/themes/morph_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/morph_dark.png) |
| pulse | [![pulse light](https://assets.shipit.ltd/django-jazzmin/themes/pulse_light.png)](https://assets.shipit.ltd/django-jazzmin/themes/pulse_light.png) | [![pulse dark](https://assets.shipit.ltd/django-jazzmin/themes/pulse_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/pulse_dark.png) |
| sandstone | [![sandstone light](https://assets.shipit.ltd/django-jazzmin/themes/sandstone_light.png)](https://assets.shipit.ltd/django-jazzmin/themes/sandstone_light.png) | [![sandstone dark](https://assets.shipit.ltd/django-jazzmin/themes/sandstone_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/sandstone_dark.png) |
| simplex | [![simplex light](https://assets.shipit.ltd/django-jazzmin/themes/simplex_light.png)](https://assets.shipit.ltd/django-jazzmin/themes/simplex_light.png) | [![simplex dark](https://assets.shipit.ltd/django-jazzmin/themes/simplex_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/simplex_dark.png) |
| sketchy | [![sketchy light](https://assets.shipit.ltd/django-jazzmin/themes/sketchy_light.png)](https://assets.shipit.ltd/django-jazzmin/themes/sketchy_light.png) | [![sketchy dark](https://assets.shipit.ltd/django-jazzmin/themes/sketchy_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/sketchy_dark.png) |
| spacelab | [![spacelab light](https://assets.shipit.ltd/django-jazzmin/themes/spacelab_light.png)](https://assets.shipit.ltd/django-jazzmin/themes/spacelab_light.png) | [![spacelab dark](https://assets.shipit.ltd/django-jazzmin/themes/spacelab_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/spacelab_dark.png) |
| united | [![united light](https://assets.shipit.ltd/django-jazzmin/themes/united_light.png)](https://assets.shipit.ltd/django-jazzmin/themes/united_light.png) | [![united dark](https://assets.shipit.ltd/django-jazzmin/themes/united_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/united_dark.png) |
| yeti | [![yeti light](https://assets.shipit.ltd/django-jazzmin/themes/yeti_light.png)](https://assets.shipit.ltd/django-jazzmin/themes/yeti_light.png) | [![yeti dark](https://assets.shipit.ltd/django-jazzmin/themes/yeti_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/yeti_dark.png) |
| zephyr | [![zephyr light](https://assets.shipit.ltd/django-jazzmin/themes/zephyr_light.png)](https://assets.shipit.ltd/django-jazzmin/themes/zephyr_light.png) | [![zephyr dark](https://assets.shipit.ltd/django-jazzmin/themes/zephyr_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/zephyr_dark.png) |
| darkly | Always dark | [![darkly dark](https://assets.shipit.ltd/django-jazzmin/themes/darkly_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/darkly_dark.png) |
| cyborg | Always dark | [![cyborg dark](https://assets.shipit.ltd/django-jazzmin/themes/cyborg_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/cyborg_dark.png) |
| slate | Always dark | [![slate dark](https://assets.shipit.ltd/django-jazzmin/themes/slate_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/slate_dark.png) |
| solar | Always dark | [![solar dark](https://assets.shipit.ltd/django-jazzmin/themes/solar_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/solar_dark.png) |
| superhero | Always dark | [![superhero dark](https://assets.shipit.ltd/django-jazzmin/themes/superhero_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/superhero_dark.png) |
| vapor | Always dark | [![vapor dark](https://assets.shipit.ltd/django-jazzmin/themes/vapor_dark.png)](https://assets.shipit.ltd/django-jazzmin/themes/vapor_dark.png) |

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
