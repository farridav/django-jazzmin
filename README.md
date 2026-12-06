
# Django jazzmin (Jazzy Admin)

[![Docs](https://readthedocs.org/projects/django-jazzmin/badge/?version=latest)](https://django-jazzmin.readthedocs.io)
![PyPI download month](https://img.shields.io/pypi/dm/django-jazzmin.svg)
[![PyPI version](https://badge.fury.io/py/django-jazzmin.svg)](https://pypi.python.org/pypi/django-jazzmin/)
![Python versions](https://img.shields.io/badge/python-%3E=3.11-brightgreen)
![Django Versions](https://img.shields.io/badge/django-%3E=5.2-brightgreen)
[![Coverage Status](https://coveralls.io/repos/github/farridav/django-jazzmin/badge.svg?branch=main)](https://coveralls.io/github/farridav/django-jazzmin?branch=main)

Drop-in theme for Django admin, built on AdminLTE 4 and Bootstrap 5 to make yo' admin look jazzy.

<table>
<tr><td align="center" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/product_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/product_light.png" alt="Jazzmin in light mode on a desktop, tablet and phone" width="420"></a><br><sub>Light</sub></td><td align="center" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/product_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/product_dark.png" alt="Jazzmin in dark mode on a desktop, tablet and phone" width="420"></a><br><sub>Dark</sub></td></tr>
</table>

## Installation

```bash
pip install django-jazzmin
```

Then add `"jazzmin"` to `INSTALLED_APPS` above `django.contrib.admin`. See the [installation guide](https://django-jazzmin.readthedocs.io/installation/).

## Documentation

See [Documentation](https://django-jazzmin.readthedocs.io) or the [Test App settings](https://github.com/farridav/django-jazzmin/blob/main/tests/test_app/library/settings.py)

## Demo

Live demo https://django-jazzmin-test.onrender.com

**Username**: test@test.com

**Password**: test

*Note: Data resets whenever the demo restarts*

*Note: ☕ If the app seems sleepy, give it a minute - it's just having its power nap on the free tier.*

## Highlights

<table>
<tr><td valign="top" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/dashboard.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/dashboard.jpg" alt="Drop-in, no config needed" width="340"></a><br><b>Drop-in, no config needed</b><br>Add it to <code>INSTALLED_APPS</code> and your admin is restyled. Every setting is optional. <a href="https://django-jazzmin.readthedocs.io/installation/">Read more</a></td><td valign="top" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/changeform_horizontal_tabs.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/changeform_horizontal_tabs.jpg" alt="Four change form layouts" width="340"></a><br><b>Four change form layouts</b><br>Horizontal tabs, vertical tabs, collapsible sections or a single page, per model or site-wide. <a href="https://django-jazzmin.readthedocs.io/configuration/#change-form-templates">Read more</a></td></tr>
<tr><td valign="top" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/ui_customiser.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/ui_customiser.jpg" alt="Live UI customiser" width="340"></a><br><b>Live UI customiser</b><br>Try colours, layout and themes in the browser, then copy the settings it gives you. <a href="https://django-jazzmin.readthedocs.io/ui_customisation/#ui-customiser">Read more</a></td><td valign="top" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/dark/desktop/user_menu.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/dark/desktop/user_menu.jpg" alt="Light and dark modes" width="340"></a><br><b>Light and dark modes</b><br>Visitors pick light, dark or follow their system. You choose the default. <a href="https://django-jazzmin.readthedocs.io/ui_customisation/#colour-scheme-light-dark">Read more</a></td></tr>
<tr><td valign="top" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/list_view.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/list_view.jpg" alt="Menus your way" width="340"></a><br><b>Menus your way</b><br>Reorder, group, hide and add links in the side, top and user menus, with permission checks. <a href="https://django-jazzmin.readthedocs.io/menus/">Read more</a></td><td valign="top" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/related_modal_bootstrap.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/related_modal_bootstrap.jpg" alt="Related objects in a modal" width="340"></a><br><b>Related objects in a modal</b><br>Add and edit related objects in a modal rather than a popup window. <a href="https://django-jazzmin.readthedocs.io/configuration/#related-modal">Read more</a></td></tr>
<tr><td valign="top" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/mobile/detail_view.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/mobile/detail_view.jpg" alt="Works on phones and tablets" width="180"></a><br><b>Works on phones and tablets</b><br>The sidebar folds away, forms stack and wide tables scroll. <a href="https://django-jazzmin.readthedocs.io/screenshots/#on-a-phone">Read more</a></td><td valign="top" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/import_export.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/import_export.jpg" alt="Plays well with other apps" width="340"></a><br><b>Plays well with other apps</b><br>django-import-export, django-filer, django-simple-history, django-reversion and more pick up the theme. <a href="https://django-jazzmin.readthedocs.io/third_party_apps/">Read more</a></td></tr>
<tr><td valign="top" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/rtl_dashboard.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/rtl_dashboard.jpg" alt="Right-to-left and translations" width="340"></a><br><b>Right-to-left and translations</b><br>Arabic, Hebrew and Persian lay out right-to-left, with an optional language chooser in the navbar. <a href="https://django-jazzmin.readthedocs.io/configuration/#language-chooser">Read more</a></td><td valign="top" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/detail_view.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/detail_view.jpg" alt="Searchable selects and date pickers" width="340"></a><br><b>Searchable selects and date pickers</b><br>Tom Select and flatpickr, as AdminLTE 4 uses, wired into Django's own widgets. <a href="https://django-jazzmin.readthedocs.io/screenshots/#change-forms">Read more</a></td></tr>
</table>

## Themes

Pick from 26 themes, Bootstrap's own plus [Bootswatch](https://bootswatch.com/), each in light and dark where it has
both. See [all of them](https://django-jazzmin.readthedocs.io/ui_customisation/#available-themes).

<table>
<tr><td align="center" width="33%"><a href="https://assets.shipit.ltd/django-jazzmin/themes/minty_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/minty_light.jpg" alt="minty light" width="260"></a><br><sub>minty</sub></td><td align="center" width="33%"><a href="https://assets.shipit.ltd/django-jazzmin/themes/vapor_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/vapor_dark.jpg" alt="vapor dark" width="260"></a><br><sub>vapor</sub></td><td align="center" width="33%"><a href="https://assets.shipit.ltd/django-jazzmin/themes/sketchy_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/sketchy_light.jpg" alt="sketchy light" width="260"></a><br><sub>sketchy</sub></td></tr>
<tr><td align="center" width="33%"><a href="https://assets.shipit.ltd/django-jazzmin/themes/superhero_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/superhero_dark.jpg" alt="superhero dark" width="260"></a><br><sub>superhero</sub></td><td align="center" width="33%"><a href="https://assets.shipit.ltd/django-jazzmin/themes/lux_light.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/lux_light.jpg" alt="lux light" width="260"></a><br><sub>lux</sub></td><td align="center" width="33%"><a href="https://assets.shipit.ltd/django-jazzmin/themes/solar_dark.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/themes/solar_dark.jpg" alt="solar dark" width="260"></a><br><sub>solar</sub></td></tr>
</table>

Every page in light and dark, at desktop, tablet and phone sizes, is in the [screenshot gallery](https://django-jazzmin.readthedocs.io/screenshots/).

## Project status

This project is being actively maintained, and we are looking for contributors to help
maintain and improve it. Please get in touch if you would like to help.

Help needed with:

- Triaging issues
- Frontend fixes and UI improvements
- Testing
- Documentation

Pull requests are welcome. Reviews can be slow, as I'm busy with other projects, but I'm working through them.

## Thanks

This was initially a Fork of <https://github.com/wuyue92tree/django-adminlte-ui> that we refactored so much we thought it
deserved its own package, big thanks to @wuyue92tree for all of his initial hard work, we are still patching into that
project were possible, but this project has taken a different direction.

The javascript modal implementation uses some code from [django-admin-interface](https://github.com/fabiocaccamo/django-admin-interface/blob/main/admin_interface/static/admin/js/popup_response.js), so thanks to @fabiocaccamo for original work

- Based on AdminLTE 4: <https://adminlte.io/>
- Using Bootstrap 5: <https://getbootstrap.com/>
- Using Font Awesome 7: <https://fontawesome.com/>
