# Configuration

To configure the general behaviour of jazzmin, set `JAZZMIN_SETTINGS` in your django settings. Below is a full
example, with some of the more complex items explained below that. The
[test app's settings](https://github.com/farridav/django-jazzmin/blob/main/tests/test_app/library/settings.py#L161) are
a working example too.

`JAZZMIN_SETTINGS` is a `Settings` instance, which gives you autocomplete and type checking in your editor, with each
setting's default in its signature. A plain dict with the same names as keys works too.

`JAZZMIN_UI_TWEAKS` works the same way, as a `UITweaks` instance or a dict (see [UI customisation](ui_customisation.md)).

Either way every setting is optional. If you use a dict, `manage.py check` warns (`jazzmin.W002`) about keys jazzmin
doesn't have, which are most likely typos. It also warns about menu entries that won't resolve (`jazzmin.W003`) and
unknown `changeform_format` layouts (`jazzmin.W004`), and UI tweaks still written for AdminLTE 3 (`jazzmin.W005`).

## Full example

```python
from jazzmin.settings import Settings

JAZZMIN_SETTINGS = Settings(
    # title of the window (Will default to current_admin_site.site_title if absent or None)
    site_title="Library Admin",
    # Title on the login screen (19 chars max) (defaults to current_admin_site.site_header if absent or None)
    site_header="Library",
    # Title on the brand (19 chars max) (defaults to current_admin_site.site_header if absent or None)
    site_brand="Library",
    # Logo to use for your site, must be present in static files, used for brand on top left
    site_logo="books/img/logo.png",
    # Logo to use for your site, must be present in static files, used for login form logo (defaults to site_logo)
    login_logo=None,
    # Logo to use when color scheme is dark, must be present in static files (defaults to login_logo)
    login_logo_dark=None,
    # CSS classes that are applied to the logo above
    site_logo_classes="rounded-circle",
    # Relative path to a favicon for your site, will default to site_logo if absent (ideally 32x32 px)
    site_icon=None,
    # Welcome text on the login screen
    welcome_sign="Welcome to the library",
    # Copyright on the footer
    copyright="Acme Library Ltd",
    # List of model admins to search from the search bar, search bar omitted if excluded
    # If you want to use a single search field you dont need to use a list, you can use a simple string
    search_model=["auth.User", "auth.Group"],
    # Field name on user model that contains avatar ImageField/URLField/Charfield or a callable that receives the user
    user_avatar=None,
    ############
    # Top Menu #
    ############
    # Links to put along the top menu
    topmenu_links=[
        # Url that gets reversed (Permissions can be added)
        {"name": "Home", "url": "admin:index", "permissions": ["auth.view_user"]},
        # external url that opens in a new window (Permissions can be added)
        {"name": "Support", "url": "https://github.com/farridav/django-jazzmin/issues", "new_window": True},
        # model admin to link to (Permissions checked against model)
        {"model": "auth.User"},
        # App with dropdown menu to all its models pages (Permissions checked against models)
        {"app": "books"},
    ],
    #############
    # User Menu #
    #############
    # Additional links to include in the user menu on the top right
    usermenu_links=[
        {"name": "Support", "url": "https://github.com/farridav/django-jazzmin/issues", "new_window": True},
        {"model": "auth.user"},
    ],
    #############
    # Side Menu #
    #############
    # Replaces the whole side menu, and the dashboard with it (see the menus page). Leave unset to build it from your
    # apps and models
    side_menu=None,
    # Whether to display the side menu
    show_sidebar=True,
    # Whether to auto expand the menu
    navigation_expanded=True,
    # Hide these apps when generating side menu e.g (auth)
    hide_apps=[],
    # Hide these models when generating side menu (e.g auth.user)
    hide_models=[],
    # List of apps (and/or models) to base side menu ordering off of (does not need to contain all apps/models)
    order_with_respect_to=["auth", "books", "books.author", "books.book"],
    # Custom links to append to app groups
    # use the lower case app label to add links to that app, or use a new name to create a new group
    custom_links={
        "books": [
            {
                "name": "Make Messages",
                "url": "make_messages",
                "icon": "fas fa-comments",
                "permissions": ["books.view_book"],
            }
        ]
    },
    # Custom icons for side menu apps/models, from the free Font Awesome 7 set
    # See https://fontawesome.com/search?ic=free for the full list of icon classes
    icons={
        "auth": "fas fa-users-cog",
        "auth.user": "fas fa-user",
        "auth.Group": "fas fa-users",
    },
    # Icons that are used when one is not manually specified
    default_icon_parents="fas fa-chevron-circle-right",
    default_icon_children="far fa-circle",
    #############
    # Dashboard #
    #############
    # Models to show record counts for along the top of the dashboard, skipping any the user can't view
    dashboard_counts=["books.book", "auth.user"],
    #################
    # Related Modal #
    #################
    # Use modals instead of popups
    related_modal_active=False,
    #############
    # UI Tweaks #
    #############
    # Relative paths to custom CSS/JS scripts (must be present in static files)
    custom_css=None,
    custom_js=None,
    # Whether to link font from fonts.googleapis.com (use custom_css to supply font otherwise)
    use_google_fonts_cdn=False,
    # Whether to show the UI customiser icon in the top navbar
    show_ui_builder=False,
    # Whether to show the theme chooser dropdown in the top navbar, which also lets visitors pick a change form layout
    show_theme_chooser=False,
    ###############
    # Change view #
    ###############
    # Render out the change view as a single form, or in tabs, current options are
    # - single
    # - horizontal_tabs (default)
    # - vertical_tabs
    # - collapsible
    changeform_format="horizontal_tabs",
    # override change forms on a per modeladmin basis
    changeform_format_overrides={"auth.user": "collapsible", "auth.group": "vertical_tabs"},
    # Add a language dropdown into the admin
    language_chooser=True,
)
```

## Menus

The side, top and user menus have [a page of their own](menus.md).

## Change form templates

We have a few different styles for a model admins change form controlled via the `changeform_format`, this can be applied
globally via `changeform_format`, and overriden on a per model basis using `changeform_format_overrides`, which accepts
a dictionary mapping of model names to changeform templates e.g:

```python
JAZZMIN_SETTINGS = Settings(
    changeform_format="horizontal_tabs",
    # override change forms on a per modeladmin basis
    changeform_format_overrides={"auth.user": "collapsible", "auth.group": "vertical_tabs"},
)
```

Will use `horizontal_tabs` throughout the admin, but use the `collapsible` template on the user model admin, and
`vertical_tabs` on the group model admin.

The default style is horizontal tabs, *unless* you have no fieldsets and no inlines, in which case you will get the basic single form
rendered out, See [Django docs on fieldset](https://docs.djangoproject.com/en/dev/ref/contrib/admin/#django.contrib.admin.ModelAdmin.fieldsets)
on how to add fieldsets to your admin classes.

With `show_theme_chooser` on, visitors can pick a layout for themselves from the theme chooser in the navbar. Their pick is kept in a cookie and applies to every change form.

See below for the different styles:

### Single page (`single`)

Render the form out in one page, including inlines, plain and simple, closest to the original Django admin change form

<a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/changeform_single.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/changeform_single.jpg" alt="Single" width="480"></a>

### Horizontal tabs (`horizontal_tabs`)

Puts each fieldset and inline in a tab, with the tabs along the top of one card (AdminLTE's tabbed card). This is
the default for change forms that have fieldsets or inlines.

<a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/changeform_horizontal_tabs.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/changeform_horizontal_tabs.jpg" alt="Horizontal tabs" width="480"></a>

### Vertical tabs (`vertical_tabs`)

Puts each fieldset or inline in its own card, picked from a list down the left, like AdminLTE's settings page.

<a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/changeform_vertical_tabs.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/changeform_vertical_tabs.jpg" alt="Vertical tabs" width="480"></a>

### Collapsible (`collapsible`)

Puts each fieldset and inline in a Bootstrap accordion. The first is open, and any number can be open at once.

<a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/changeform_collapsible.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/changeform_collapsible.jpg" alt="Collapsible" width="480"></a>

## Ordering of page content

If you want to order the sections within your pages, you can specify `jazzmin_section_order` on your model admin class e.g:

```python
@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    resource_class = BookResource
    fieldsets = (
        ("general", {"fields": ("title", "author", "library")}),
        ("other", {"fields": ("genre", "summary", "isbn", "published_on")}),
    )
    inlines = (BookLoanInline,)

    # Order the sections within the change form
    jazzmin_section_order = ("book loans", "general", "other")
```

## Filter performance

List filters are searchable drop-downs that list every option. If a filter has a lot of options, say a many-to-many or a big related table, rendering them all can slow the page. Name it in `filter_input_length` and it renders only the first 50 matches; typing narrows them down.

```python
@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_filter = ("title",)

    # Render at most 50 matching titles at a time
    filter_input_length = {
        "title": 5,
    }
```

The number is a leftover from Select2, where it was how many characters to type before any options showed. It's ignored now; only the filter's name counts.

## Language Chooser

You can enable a language chooser dropdown using `language_chooser=True` in your `JAZZMIN_SETTINGS`, we mainly use this for
assisting with translations, but it could be of use to some people in their admin site.

To make proper use of this, please ensure you have internationalisation setup properly, See [https://docs.djangoproject.com/en/stable/topics/i18n/translation/](https://docs.djangoproject.com/en/stable/topics/i18n/translation/)

Namely:

- i18n urls for your admin
- `LocaleMiddleware` is used, and in the right place
- `LOCALE_DIRS` is setup
- `LANGUAGES` have been defined

See our [test app settings](https://github.com/farridav/django-jazzmin/tree/main/tests/test_app/library/settings.py)
for a practical example.

<a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/language_chooser.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/language_chooser.jpg" alt="Language chooser" width="480"></a>

## Related Modal

Render django related popups inside a modal using `related_modal_active=True` instead of the old popup window,
defaults to `False`

The modal loads the admin page in an iframe, so you need `X_FRAME_OPTIONS = "SAMEORIGIN"` in your settings. Django's
default of `"DENY"` makes the browser refuse to show it. Jazzmin leaves that setting to you rather than loosening it, but
`manage.py check` warns (`jazzmin.W001`) if the modal is on and frames are denied.

Modals open on top of each other, so you can add a related object from inside another modal.


<a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/related_modal_bootstrap.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/related_modal_bootstrap.jpg" alt="Related Modal" width="480"></a>

### Adding extra actions to model's form view

Add a template for your model on your main template directory,
e.g [app/templates/admin/app_name/model_name/submit_line.html](https://github.com/farridav/django-jazzmin/tree/main/tests/test_app/library/books/templates/admin/loans/bookloan/submit_line.html)

<!-- {% raw %} -->
```djangotemplate
{% extends "admin/submit_line.html" %}

{% block extra-actions %}

{# For a simple link #}
<a href="/some/url" class="btn btn-sm btn-outline-info">Some Action</a>

{# Or, to process this with form submission #}
<input type="submit" class="btn btn-sm btn-outline-info" value="SomeAction" name="_your_action">
{% endblock %}
```
<!-- {% endraw %} -->

If you are adding a button that needs processing with the form, e.g (Save and send) you will need to add the
following to your admin class:

```python
def response_change(self, request, obj):
    ret = super().response_change(request, obj)
    if "_your_action" in request.POST:
        # Do something
        pass
    return ret
```

The implementation might change slightly if your wanting to perform an action on add, or delete, for those, you can
override the response_add of response_delete methods instead/as well.

## Security notes

Jazzmin treats `JAZZMIN_SETTINGS` as trusted: it comes from you, not your users. A few settings go into the page as-is, so never build them from user data.

- `copyright` is rendered as HTML, so you can put a link in it.
- Menu `url`s (in `topmenu_links`, `usermenu_links` and `custom_links`) are used as given. Anything containing a `/` isn't checked, so a `javascript:` URL would run.
- `custom_js` and `custom_css` are loaded as a script and a stylesheet.
- Model and form `help_text` is rendered as HTML, as in Django's own admin. Use `format_html` if you build it from data.

The user menu avatar is an image URL taken from the user model (`user_avatar`). Every admin who sees that user's avatar loads it, so anyone who can edit users can point it at any server.

The related-object modal needs `X_FRAME_OPTIONS = "SAMEORIGIN"`. That still stops other sites framing yours, which is what clickjacking protection is for; it only lets your own pages frame each other. If you send a Content Security Policy, `frame-ancestors 'self'` is the equivalent.

### Content Security Policy

Jazzmin's own pages use no inline scripts or styles, so a strict policy works:

```
Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'
```

If `use_google_fonts_cdn` is on, add `https://fonts.googleapis.com` to `style-src` and `https://fonts.gstatic.com` to `font-src`.

Two things sit outside that. Visitors whose browser asks for reduced motion get a `<style>` element from AdminLTE, which the policy blocks. They lose only AdminLTE's extra animation clamp. And your own `custom_js`, `custom_css` and third-party admin packages need to meet the policy themselves.
