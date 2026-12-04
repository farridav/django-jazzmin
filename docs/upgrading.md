<!-- {% raw %} -->
# Upgrading

Most upgrades need nothing from you. This page lists the ones that do.

## 3.1

- **Python 3.11+ and Django 5.2+.** Python 3.10 and Django 4.2 are past end of life. If you're stuck on them, pin `django-jazzmin<3.1`.
- **Font Awesome 7.** The bundled icons move from Font Awesome 6 to 7. Every icon jazzmin uses itself still works, but if you name icons in your own `icons`, `default_icon_parents`, `default_icon_children`, `custom_links` or menu settings, check them against the [free icon search](https://fontawesome.com/search?ic=free). Most Font Awesome 5 and 6 names still work as aliases, but a few icons were removed. Icons are also fixed-width by default now, so add your own CSS if you relied on the old variable widths.
- **`jazzmin.compat` has gone.** If you imported `reverse` or `NoReverseMatch` from it, import them from `django.urls` instead.
- **The related-object modal needs `X_FRAME_OPTIONS = "SAMEORIGIN"`.** It loads admin pages in an iframe, which Django's default of `"DENY"` blocks. This was always true; it's now documented, and `manage.py check` warns (`jazzmin.W001`) if it's missing.
- **The related-object modal uses Django's own popup scripts.** The bootstrap-show-modal plugin, jazzmin's `admin/js/cancel.js` and the `window.showModal` and `window.dismissRelatedObjectModal` globals have gone. The modal now hooks Django's `django:show-related` and `django:lookup-related` events, so anything that opens a related popup through Django's widget links gets the modal.
- **`jazzmin_ui.theme.src` has gone.** Jazzmin now picks the Bootswatch stylesheet in the template, so right-to-left languages get the RTL build. If you override `admin/base.html` or `registration/base.html` and used it, build the path from `jazzmin_ui.theme.name` instead.
- **UI tweaks move to AdminLTE 4.** Your existing `JAZZMIN_UI_TWEAKS` keep working: jazzmin translates the AdminLTE 3 values (`navbar-dark navbar-primary`, `sidebar-dark-teal`, `accent-olive` and so on) for you. Three things behave differently:
    - `accent` now sets Bootstrap's primary colour, so it recolours buttons and badges as well as links.
    - A light navbar or sidebar follows the visitor's light/dark mode rather than staying light.
    - `layout_boxed`, `sidebar_disable_expand`, `sidebar_nav_legacy_style` and `sidebar_nav_flat_style` have no AdminLTE 4 equivalent. They're ignored, with a warning. `sidebar_fixed` is always on now.
- **Menu names keep your casing.** Model and app names in menus go through Django's `capfirst`, as in the rest of the admin, instead of being forced into title case. A `verbose_name_plural` of `"book loans"` now shows as "Book loans", not "Book Loans". Set `verbose_name_plural` if you want something else.
- **The side menu block is now `nav-sidebar`.** It was called `sidebar`, which in Django means the content sidebar, so third-party templates that emptied `sidebar` (django-filer's, for one) removed jazzmin's menu. If you override `{% block sidebar %}` in your own `admin/base_site.html` to change the menu, rename it to `nav-sidebar`.
- **django-filer and django-import-export use their own templates.** Jazzmin's copies had fallen behind both apps, so they're gone, and jazzmin themes the apps' own pages instead. If you extended jazzmin's `admin/filer/...` or `admin/import_export/import.html` / `export.html`, extend the app's templates instead.
- **Google Fonts are off by default.** `use_google_fonts_cdn` now defaults to `False`, so admin pages no longer call out to Google. The link it added asked for a font nothing used, so nothing changes on screen. Set it to `True` to load Source Sans 3, the font AdminLTE 4 is designed around.
- **No inline scripts or styles.** Jazzmin's pages now work under a strict Content Security Policy (see Security notes in the configuration docs). If you override `admin/base.html`, `jazzmin_ui.sidebar_style` has become `jazzmin_ui.sidebar_active_class`, a class for the `<aside>`. If you use a sidebar colour of your own, outside the UI builder's palette, add a `.sidebar-active-<name>` rule setting `--lte-sidebar-menu-active-bg` to your `custom_css`.
- **Templates that moved.** The change list renders its search and filters through `admin/search_form.html`, as Django's does, and the pagination markup now lives in `admin/pagination.html`. If you override either, compare yours with the new ones. Jazzmin no longer ships `admin/popup_response.html`; Django's own is used.
- **Menus are built from typed entries.** Your menu settings keep working, and menus can now nest (see [Menus](menus.md)). If you override `admin/base.html` or `admin/index.html` and loop over the side menu, each group's entries are now `children` rather than `models`. If your own code calls `jazzmin.settings.get_settings()`, it returns a `Settings` object, so read `options.hide_apps` rather than `options["hide_apps"]`; and `jazzmin.utils.make_menu` has become `jazzmin.menu.render_menu`.
<!-- {% endraw %} -->
