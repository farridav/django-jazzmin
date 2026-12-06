
# Django jazzmin (Jazzy Admin)

## Project Status

02/10/2026: I am carving out some time to clean things up here, and work through the issues and pull requests, expect some changes and overhauls on the tech and tooling side soon

This project is being actively maintained, though with a reduced feature set, we are looking for contributors to help
maintain and improve the project, please get in touch if you would like to help.

Help needed with:

- Triaging issues
- Frontend fixes and UI improvements
- Testing
- Documentation

Pull requests are welcome, though ive been pre-occupied with other projects lately, so have not been able to review
them as quickly as I would like, but im trying to get through them all now, hopefully with some outside help.

[![Docs](https://readthedocs.org/projects/django-jazzmin/badge/?version=latest)](https://django-jazzmin.readthedocs.io)
![PyPI download month](https://img.shields.io/pypi/dm/django-jazzmin.svg)
[![PyPI version](https://badge.fury.io/py/django-jazzmin.svg)](https://pypi.python.org/pypi/django-jazzmin/)
![Python versions](https://img.shields.io/badge/python-%3E=3.11-brightgreen)
![Django Versions](https://img.shields.io/badge/django-%3E=5.2-brightgreen)
[![Coverage Status](https://coveralls.io/repos/github/farridav/django-jazzmin/badge.svg?branch=main)](https://coveralls.io/github/farridav/django-jazzmin?branch=main)

Drop-in theme for django admin, that utilises AdminLTE 4 & Bootstrap 5 to make yo' admin look jazzy

## Installation

```bash
pip install django-jazzmin
```

## Documentation

See [Documentation](https://django-jazzmin.readthedocs.io) or [Test App](https://github.com/farridav/django-jazzmin/tree/main/tests/test_app/library/settings.py)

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
- Responsive
- Searchable selects and date pickers ([Tom Select](https://tom-select.js.org/) and [flatpickr](https://flatpickr.js.org/), as AdminLTE 4 uses)
- Bootstrap 5 & AdminLTE UI components
- Using the latest [adminlte](https://adminlte.io/) + [bootstrap](https://getbootstrap.com/)

## Screenshots

![Jazzmin on desktop, tablet and mobile](https://assets.shipit.ltd/django-jazzmin/product_light.png)

### Dashboard

![Dashboard](https://assets.shipit.ltd/django-jazzmin/light/desktop/dashboard.png)

### List view

![List view](https://assets.shipit.ltd/django-jazzmin/light/desktop/list_view.png)

### Change form

![Change form](https://assets.shipit.ltd/django-jazzmin/light/desktop/detail_view.png)

### Change form layout: single

![Change form layout: single](https://assets.shipit.ltd/django-jazzmin/light/desktop/changeform_single.png)

### Change form layout: horizontal tabs

![Change form layout: horizontal tabs](https://assets.shipit.ltd/django-jazzmin/light/desktop/changeform_horizontal_tabs.png)

### Change form layout: vertical tabs

![Change form layout: vertical tabs](https://assets.shipit.ltd/django-jazzmin/light/desktop/changeform_vertical_tabs.png)

### Change form layout: collapsible

![Change form layout: collapsible](https://assets.shipit.ltd/django-jazzmin/light/desktop/changeform_collapsible.png)

### Related modal

![Related modal](https://assets.shipit.ltd/django-jazzmin/light/desktop/related_modal_bootstrap.png)

### History page

![History page](https://assets.shipit.ltd/django-jazzmin/light/desktop/history_page.png)

### Login

![Login](https://assets.shipit.ltd/django-jazzmin/light/desktop/login.png)

### UI customiser

![UI customiser](https://assets.shipit.ltd/django-jazzmin/light/desktop/ui_customiser.png)

### Dark mode

![Dark mode](https://assets.shipit.ltd/django-jazzmin/product_dark.png)

### Admin docs (if installed)

![Admin docs (if installed)](https://assets.shipit.ltd/django-jazzmin/light/desktop/admin_docs.png)
## Thanks

This was initially a Fork of <https://github.com/wuyue92tree/django-adminlte-ui> that we refactored so much we thought it
deserved its own package, big thanks to @wuyue92tree for all of his initial hard work, we are still patching into that
project were possible, but this project has taken a different direction.

The javascript modal implementation uses some code from [django-admin-interface](https://github.com/fabiocaccamo/django-admin-interface/blob/main/admin_interface/static/admin/js/popup_response.js), so thanks to @fabiocaccamo for original work

- Based on AdminLTE 4: <https://adminlte.io/>
- Using Bootstrap 5: <https://getbootstrap.com/>
- Using Font Awesome 7: <https://fontawesome.com/>
