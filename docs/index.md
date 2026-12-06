# Jazzmin

Welcome to Jazzmin, intended as a drop-in app to jazz up your django admin site, with plenty of things you can easily
customise, including a built-in UI customizer

## Features

- Drop-in admin skin, all configuration optional
- Searchable selects and date pickers ([Tom Select](https://tom-select.js.org/) and [flatpickr](https://flatpickr.js.org/), as AdminLTE 4 uses)
- Bootstrap 5 & AdminLTE UI components
- Search bar for any given model admin
- Modal windows instead of popups
- Customisable side menu
- Customisable top menu
- Customisable user menu
- Responsive
- Customisable UI (via Live UI changes, or custom CSS/JS)
- Based on the latest [adminlte](https://adminlte.io/) + [bootstrap](https://getbootstrap.com/)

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
```

## Screenshots

![Jazzmin on desktop, tablet and mobile](https://assets.shipit.ltd/django-jazzmin/product_light.png)

### Dashboard

[![Dashboard](https://assets.shipit.ltd/django-jazzmin/light/desktop/dashboard.png)](https://assets.shipit.ltd/django-jazzmin/light/desktop/dashboard.png)

### List view

[![List view](https://assets.shipit.ltd/django-jazzmin/light/desktop/list_view.png)](https://assets.shipit.ltd/django-jazzmin/light/desktop/list_view.png)

### Change form

[![Change form](https://assets.shipit.ltd/django-jazzmin/light/desktop/detail_view.png)](https://assets.shipit.ltd/django-jazzmin/light/desktop/detail_view.png)

### Related modal

[![Related modal](https://assets.shipit.ltd/django-jazzmin/light/desktop/related_modal_bootstrap.png)](https://assets.shipit.ltd/django-jazzmin/light/desktop/related_modal_bootstrap.png)

### History page

[![History page](https://assets.shipit.ltd/django-jazzmin/light/desktop/history_page.png)](https://assets.shipit.ltd/django-jazzmin/light/desktop/history_page.png)

### Login

[![Login](https://assets.shipit.ltd/django-jazzmin/light/desktop/login.png)](https://assets.shipit.ltd/django-jazzmin/light/desktop/login.png)

### UI customiser

[![UI customiser](https://assets.shipit.ltd/django-jazzmin/light/desktop/ui_customiser.png)](https://assets.shipit.ltd/django-jazzmin/light/desktop/ui_customiser.png)

### Dark mode

[![Dark mode](https://assets.shipit.ltd/django-jazzmin/product_dark.png)](https://assets.shipit.ltd/django-jazzmin/product_dark.png)

### Admin docs (if installed)

[![Admin docs (if installed)](https://assets.shipit.ltd/django-jazzmin/light/desktop/admin_docs.png)](https://assets.shipit.ltd/django-jazzmin/light/desktop/admin_docs.png)
## Thanks

This was initially a Fork of <https://github.com/wuyue92tree/django-adminlte-ui> that we refactored so much we thought it
deserved its own package, big thanks to @wuyue92tree for all of his initial hard work, we are still patching into that
project were possible, but this project is taking a slightly different direction.

- Based on AdminLTE 4: <https://adminlte.io/>
- Using Bootstrap 5: <https://getbootstrap.com/>
- Using Font Awesome 7: <https://fontawesome.com/>
