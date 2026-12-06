# Jazzmin

Welcome to Jazzmin, intended as a drop-in app to jazz up your django admin site, with plenty of things you can easily
customise, including a built-in UI customiser.

## Features

- Drop-in admin skin, all configuration optional
- Searchable selects and date pickers ([Tom Select](https://tom-select.js.org/) and [flatpickr](https://flatpickr.js.org/), as AdminLTE 4 uses)
- Bootstrap 5 & AdminLTE UI components
- Search bar for any given model admin
- Modal windows instead of popups
- Customisable side menu
- Customisable top menu
- Customisable user menu
- Responsive, with light and dark modes
- Customisable UI (via Live UI changes, or custom CSS/JS)
- Based on [AdminLTE 4](https://adminlte.io/) and [Bootstrap 5](https://getbootstrap.com/)

## Demo

Live demo https://django-jazzmin-test.onrender.com

**Username**: test@test.com

**Password**: test

*Note: Data resets nightly*

*Note: ☕ If the app seems sleepy, give it a minute - it's just having its power nap on the free tier.*

You can also view the demo app by cloning the repository, and running the following commands:

```bash
make deps
make test_app
uv run python tests/test_app/manage.py reset  # in a second terminal, to add demo data and the test user
```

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
[screenshot gallery](screenshots.md).

## Thanks

This was initially a Fork of <https://github.com/wuyue92tree/django-adminlte-ui> that we refactored so much we thought it
deserved its own package, big thanks to @wuyue92tree for all of his initial hard work, we are still patching into that
project where possible, but this project is taking a slightly different direction.

- Based on AdminLTE 4: <https://adminlte.io/>
- Using Bootstrap 5: <https://getbootstrap.com/>
- Using Font Awesome 7: <https://fontawesome.com/>
