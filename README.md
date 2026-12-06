
# Django jazzmin (Jazzy Admin)

## Project Status

This project is being actively maintained, and we are looking for contributors to help
maintain and improve it. Please get in touch if you would like to help.

Help needed with:

- Triaging issues
- Frontend fixes and UI improvements
- Testing
- Documentation

Pull requests are welcome. Reviews can be slow, as I'm busy with other projects, but I'm working through them.

[![Docs](https://readthedocs.org/projects/django-jazzmin/badge/?version=latest)](https://django-jazzmin.readthedocs.io)
![PyPI download month](https://img.shields.io/pypi/dm/django-jazzmin.svg)
[![PyPI version](https://badge.fury.io/py/django-jazzmin.svg)](https://pypi.python.org/pypi/django-jazzmin/)
![Python versions](https://img.shields.io/badge/python-%3E=3.11-brightgreen)
![Django Versions](https://img.shields.io/badge/django-%3E=5.2-brightgreen)
[![Coverage Status](https://coveralls.io/repos/github/farridav/django-jazzmin/badge.svg?branch=main)](https://coveralls.io/github/farridav/django-jazzmin?branch=main)

Drop-in theme for Django admin, that utilises AdminLTE 4 & Bootstrap 5 to make yo' admin look jazzy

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

*Note: Data resets nightly*

*Note: ☕ If the app seems sleepy, give it a minute - it's just having its power nap on the free tier.*

## Features

- Drop-in admin skin, all configuration optional
- Customisable side menu
- Customisable top menu
- Customisable user menu
- 4 different Change form templates (horizontal tabs, vertical tabs, collapsible, single)
- Bootstrap 5 modal (instead of the old popup window, optional)
- Search bar for any given model admin
- Customisable UI (via Live UI changes, or custom CSS/JS)
- Responsive, with light and dark modes
- Searchable selects and date pickers ([Tom Select](https://tom-select.js.org/) and [flatpickr](https://flatpickr.js.org/), as AdminLTE 4 uses)
- Based on [AdminLTE 4](https://adminlte.io/) and [Bootstrap 5](https://getbootstrap.com/)

## Screenshots

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://assets.shipit.ltd/django-jazzmin/product_dark.png">
  <img src="https://assets.shipit.ltd/django-jazzmin/product_light.png" alt="Jazzmin on a desktop, tablet and phone">
</picture>

<table>
<tr><td align="center" width="33%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/dashboard.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/dashboard.jpg" alt="Dashboard" width="260"></a><br><sub>Dashboard</sub></td><td align="center" width="33%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/list_view.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/list_view.jpg" alt="Change list" width="260"></a><br><sub>Change list</sub></td><td align="center" width="33%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/detail_view.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/detail_view.jpg" alt="Change form" width="260"></a><br><sub>Change form</sub></td></tr>
<tr><td align="center" width="33%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/changeform_vertical_tabs.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/changeform_vertical_tabs.jpg" alt="Vertical tabs" width="260"></a><br><sub>Vertical tabs</sub></td><td align="center" width="33%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/inline_tabular.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/inline_tabular.jpg" alt="Tabular inline" width="260"></a><br><sub>Tabular inline</sub></td><td align="center" width="33%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/related_modal_bootstrap.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/related_modal_bootstrap.jpg" alt="Related modal" width="260"></a><br><sub>Related modal</sub></td></tr>
<tr><td align="center" width="33%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/ui_customiser.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/ui_customiser.jpg" alt="UI customiser" width="260"></a><br><sub>UI customiser</sub></td><td align="center" width="33%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/login.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/login.jpg" alt="Login" width="260"></a><br><sub>Login</sub></td><td align="center" width="33%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/rtl_dashboard.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/rtl_dashboard.jpg" alt="Right-to-left" width="260"></a><br><sub>Right-to-left</sub></td></tr>
</table>

Every page in light and dark, at desktop, tablet and phone sizes, plus all 26 themes, is in the
[screenshot gallery](https://django-jazzmin.readthedocs.io/screenshots/).

## Thanks

This was initially a Fork of <https://github.com/wuyue92tree/django-adminlte-ui> that we refactored so much we thought it
deserved its own package, big thanks to @wuyue92tree for all of his initial hard work, we are still patching into that
project were possible, but this project has taken a different direction.

The javascript modal implementation uses some code from [django-admin-interface](https://github.com/fabiocaccamo/django-admin-interface/blob/main/admin_interface/static/admin/js/popup_response.js), so thanks to @fabiocaccamo for original work

- Based on AdminLTE 4: <https://adminlte.io/>
- Using Bootstrap 5: <https://getbootstrap.com/>
- Using Font Awesome 7: <https://fontawesome.com/>
