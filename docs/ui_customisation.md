# UI Tweaks

There are various things you can do to change the look and feel of your admin when using jazzmin, from colours and
themes to structural changes.

## UI customiser

Jazzmin has a built-in UI builder for trying out colours, layouts and themes on your own admin. It follows AdminLTE
4's [theme generator](https://adminlte.io/themes/v4/generate/theme.html).

Set `show_ui_builder=True` in `JAZZMIN_SETTINGS` and a sliders icon appears in the top navbar. It opens a panel beside
the page with:

- **Presets**: the generator's ready-made looks, from all-white to full dark. Start from one and adjust.
- **Primary colour**: a swatch, or any colour of your own from the picker.
- **Navbar, sidebar and footer**: a background each, and a colour scheme (Automatic, Light or Dark).
- **Default colour scheme**, **corners** and **font**.
- **Layout** and **small text** switches, and solid or outline **buttons**.
- **Messages as toasts**, and the corner they sit in. This one shows from the next message.
- **Bootswatch theme**, which swaps Bootstrap's whole look.

Changes show straight away, without leaving the page, and the page is drawn by the same code your settings will use.
A Bootswatch theme, the default colour scheme, button styles and moving the save buttons reload the page instead.

Your choices are kept in a cookie and only apply to you, and only while `show_ui_builder` is on. When you're happy,
press "Show code" and copy the `JAZZMIN_UI_TWEAKS` it shows into your settings. The snippet lists every tweak as it
currently stands, defaults included, as a dict, which works as is. "Reset" clears your choices.

## Colours and layout

`JAZZMIN_UI_TWEAKS` is a `jazzmin.settings.UITweaks` instance, as below, or a dict with the same names as keys.

Everything is optional; leave `JAZZMIN_UI_TWEAKS` out and you get a dark sidebar, a header that follows light/dark mode,
and Bootstrap's blue. The tweaks are AdminLTE 4's own [theming](https://adminlte.io/themes/v4/docs/colors.html): each
of the navbar, sidebar and footer takes a background and a colour scheme, and `primary` recolours links, buttons and
badges.

Colours are Bootstrap's (`primary`, `secondary`, `success`, `info`, `warning`, `danger`, `dark`, `light`) plus
AdminLTE's designed palette: `navy`, `midnight`, `slate`, `steel`, `graphite`, `sky`, `indigo`, `violet`, `fuchsia`,
`pink`, `orange`, `amber`, `olive` and `teal`.

```python
from jazzmin.settings import UITweaks

JAZZMIN_UI_TWEAKS = UITweaks(
    primary="teal",  # primary colour for links, buttons and badges, or your own: "#7a1fa2"
    navbar="text-bg-navy",  # header background: text-bg-<colour>, or bg-body / bg-body-secondary / bg-body-tertiary
    navbar_theme="auto",  # "light", "dark", or "auto" to have it worked out for you
    sidebar="bg-body-secondary",  # sidebar background, as for the header
    sidebar_theme="dark",
    footer="bg-body-tertiary",  # footer background and colour scheme, as for the header
    footer_theme="auto",
    navbar_fixed=True,  # keep the header in view while scrolling
    footer_fixed=True,  # keep the footer in view
    sidebar_nav_child_indent=True,  # indent child menu items
    sidebar_nav_compact_style=True,  # tighter sidebar menu
    compact_mode=True,  # denser layout: AdminLTE's compact mode
    border_radius="small",  # corners: "none", "small" or "large"; leave out for the theme's own
    font="system",  # "system", "serif" or "mono"; leave out for the theme's own
    body_small_text=True,  # small text everywhere
    navbar_small_text=True,  # or just one part
    footer_small_text=True,
    brand_small_text=True,
    sidebar_nav_small_text=True,
    no_navbar_border=True,
    actions_sticky_top=True,  # keep the save buttons beside the change form in view as you scroll
    actions_below_form=True,  # put them below the form instead: see "Where the save buttons sit" below
    message_toasts=True,  # show messages as toasts in a corner of the screen: see "Messages as toasts" below
    message_toasts_position="bottom-end",  # or "bottom-start", "top-end" or "top-start"
    button_classes={  # solid (btn-x) or outline (btn-outline-x), per button type
        "primary": "btn-primary",
        "secondary": "btn-secondary",
        "info": "btn-info",
        "warning": "btn-warning",
        "danger": "btn-danger",
        "success": "btn-success",
    },
)
```

With a `_theme` of `"auto"`, the default for the header and footer, jazzmin picks for you: on a colour it matches the
text `text-bg-<colour>` gives, so links stay readable, and on a `bg-body` background it follows the visitor's
light/dark mode. Set `"light"` or `"dark"` to keep a part that way whatever the mode, like the default dark sidebar.

Backgrounds can also be AdminLTE's gradients, `bg-gradient-<colour>`, as two of the presets use.

A `primary` of your own goes through AdminLTE's `data-lte-primary="brand"`, as its
[customisation docs](https://adminlte.io/themes/v4/docs/customization.html) describe. Links get a lighter shade in
dark mode, but buttons keep the colour itself, so a very dark brand colour is hard to see on a dark page. AdminLTE's
own dark palette colours, such as `navy`, behave the same way.

Give `button_classes` all six keys if you set it: a partial dict replaces the defaults, so a missing key renders no
class.

`layout_boxed`, `sidebar_disable_expand`, `sidebar_nav_legacy_style` and `sidebar_nav_flat_style` have no AdminLTE 4
equivalent. They're ignored, with a logged warning.

Tweaks written for AdminLTE 3 (`accent`, `navbar-dark navbar-primary`, `sidebar-dark-teal`, `brand_colour`) still
work for now; see [Upgrading](upgrading.md).

## Where the save buttons sit

The change form's save buttons sit beside the form, or below it on a narrow screen. Two options change that:

- **Below the form:** the `actions_below_form` UI tweak gives the form the full width and puts the buttons, with History
  and any other links, underneath.
- **Above the form too:** Django's own
  [`save_on_top`](https://docs.djangoproject.com/en/stable/ref/contrib/admin/#django.contrib.admin.ModelAdmin.save_on_top),
  set per model admin, adds a second row of save buttons above the form.

On a long form, `actions_sticky_top` keeps the buttons beside it in view as you scroll. It does nothing for buttons
above or below the form.

Use both for Django's own layout, with buttons above and below:

```python
# settings.py
from jazzmin.settings import UITweaks

JAZZMIN_UI_TWEAKS = UITweaks(actions_below_form=True)

# admin.py
class BookAdmin(admin.ModelAdmin):
    save_on_top = True
```

## Messages as toasts

Django's messages ("The book was changed successfully") show as alerts above the content. Turn on `message_toasts` to
show them as [Bootstrap toasts](https://getbootstrap.com/docs/5.3/components/toasts/) in a corner of the screen instead:

```python
from jazzmin.settings import UITweaks

JAZZMIN_UI_TWEAKS = UITweaks(
    message_toasts=True,
    message_toasts_position="bottom-end",  # the default
)
```

- Success and info toasts go after five seconds, pausing while you hover or focus them. Warnings and errors stay until
  they're closed.
- On a touch screen, swipe a toast sideways to dismiss it.
- Form validation errors stay next to the form.

`message_toasts_position` picks the corner:

| Position | Left-to-right languages | Right-to-left languages |
|---|---|---|
| `bottom-end` | Bottom right | Bottom left |
| `bottom-start` | Bottom left | Bottom right |
| `top-end` | Top right | Top left |
| `top-start` | Top left | Top right |

The change form's save buttons sit at the top end by default, so toasts there cover them until they go.

If you override the `messages` block in `admin/base.html`, your own markup is used and these tweaks do nothing.

## Themes

With the UI customiser enabled (see above), you can try out the Bootswatch themes, and combine them with the other UI
tweaks.

Each Bootswatch theme is a complete Bootstrap design, so it brings its own fonts, sizes and spacing as well as its
colours. That's on purpose: Lux and Sketchy, say, are meant to look quite different from the default.

The other tweaks still apply on top: `primary` recolours the theme, and `border_radius` and `font` win over its own
corners and body font. Some themes style parts directly, though: Cyborg, Solar, Superhero and Morph keep their own
primary button colours, and Lux and Sketchy their own heading styles.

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

Example: one theme for everyone, defaulting to dark:

```python
JAZZMIN_UI_TWEAKS = UITweaks(theme="flatly", default_theme_mode="dark")  # or "auto" to follow the system
```

**Migration from `dark_mode_theme`:** `dark_mode_theme` (e.g. `"darkly"`) is deprecated and no longer used. For the same behaviour (dark when the visitor's system prefers dark), set `default_theme_mode="auto"` and remove `dark_mode_theme`. If you don't, jazzmin treats `dark_mode_theme` as `default_theme_mode="auto"` and logs a deprecation warning. An explicit `default_theme_mode` always wins.

Right-to-left languages such as Arabic and Hebrew work out of the box: when Django's active language is RTL, jazzmin
loads the RTL builds of AdminLTE and your Bootswatch theme, so the sidebar, menus and spacing all mirror.

You can preview any of the available themes on your site using the UI Customizer (see above), or view them on bootswatch
below.

### Available themes

`default` is Bootstrap as AdminLTE ships it; the rest are from [Bootswatch](https://bootswatch.com/). Here
is the dashboard in every theme. Use the UI customiser (see above) to try them on your own admin, then set
the one you like:

```python
JAZZMIN_UI_TWEAKS = UITweaks(theme="darkly")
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
from jazzmin.settings import Settings

JAZZMIN_SETTINGS = Settings(custom_css="common/css/main.css", custom_js="common/js/main.js")
```

Ensure these files can be found by the static file finder.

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
