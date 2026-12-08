# Menus

Jazzmin has three menus: the side menu (which the dashboard follows), the top menu and the user menu. With no
configuration, the side menu lists every app and model you have an admin for, filtered to what each user is allowed to
see. The top and user menus start empty.

<table>
<tr><td align="center" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/dashboard.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/dashboard.jpg" alt="Side and top menus" width="340"></a><br><sub>Side and top menus</sub></td><td align="center" width="50%"><a href="https://assets.shipit.ltd/django-jazzmin/light/desktop/user_menu.png"><img src="https://assets.shipit.ltd/django-jazzmin/thumbs/light/desktop/user_menu.jpg" alt="User menu" width="340"></a><br><sub>User menu</sub></td></tr>
</table>

When you want something different, pick the lightest option that does the job:

| You want to… | Use |
| --- | --- |
| Rename an app or model, hide one from some users, or reorder apps | [Django's own options](#1-djangos-own-options) |
| Hide apps or models, add a link to an app's group, reorder models, set icons | [Jazzmin's menu settings](#2-jazzmins-menu-settings) |
| Build the menu yourself, group models however you like, or nest groups | [Full control](#3-full-control) |

## 1. Django's own options

The side menu is built from Django's [`AdminSite.get_app_list()`](https://docs.djangoproject.com/en/stable/ref/contrib/admin/#django.contrib.admin.AdminSite.get_app_list),
so anything that changes Django's admin index changes the menu too, along with the dashboard, breadcrumbs and app pages.
Reach for these first: they're plain Django, and they work with or without jazzmin.

- **Names.** An app's name comes from its `AppConfig.verbose_name`, and a model's from `Meta.verbose_name_plural`.
- **What's listed.** Only models registered with the admin appear. Unregister one (`admin.site.unregister(Model)`) to
  drop it everywhere.
- **Who sees what.** Each user only sees models they have permission for. To hide something more selectively, override
  `has_module_permission()` or `has_view_permission()` on the `ModelAdmin`.
- **Ordering and filtering.** Override `get_app_list()` on your own `AdminSite`:

```python
from django.contrib import admin


class LibraryAdminSite(admin.AdminSite):
    def get_app_list(self, request, app_label=None):
        apps = super().get_app_list(request, app_label)
        # Books first, then everything else alphabetically
        return sorted(apps, key=lambda app: (app["app_label"] != "books", app["name"]))
```

## 2. Jazzmin's menu settings

These tweak the menu built from your apps and models, so new models still appear on their own.

```python
from jazzmin.menu import App, Link
from jazzmin.settings import Settings

JAZZMIN_SETTINGS = Settings(
    # Leave these apps and models out of the side menu
    hide_apps=["auth"],
    hide_models=["books.genre"],
    # Order apps, models and custom links. A partial list is fine: anything not in it follows, in Django's order
    order_with_respect_to=["books", "books.author", "Make Messages", "loans"],
    # Add links to an app's group, keyed on its app label. A label that isn't an installed app makes a new group
    custom_links={
        "books": [Link("Make Messages", "make_messages", icon="fas fa-comments", permissions=["books.view_book"])],
        "help": [Link("Docs", "https://example.com/docs", new_window=True)],
    },
    # Icons for apps and models, from the free Font Awesome 7 set: https://fontawesome.com/search?ic=free
    icons={"books": "fas fa-book", "books.author": "fas fa-user"},
    # Links along the top, and in the user menu on the top right
    topmenu_links=[Link("Home", "admin:index"), App("books")],
    usermenu_links=[Link("Support", "https://example.com/support", new_window=True)],
)
```

A few examples of `order_with_respect_to`:

```python
# Auth before books, then everything else
order_with_respect_to = ["auth", "books"]
# The same, with authors and books first inside the books app
order_with_respect_to = ["auth", "books", "books.author", "books.book"]
# Apps in Django's order, but authors and our custom link first inside books (custom links are matched on name)
order_with_respect_to = ["books.author", "Make Messages"]
```

## 3. Full control

`side_menu` replaces the side menu (and the dashboard) entirely, and `topmenu_links` and `usermenu_links` take the same
things. Each is a list of menu entries:

- `Model("books.book")`: a model's change list. Shown to users who can view or change it.
- `App("books")`: an app's models, as a group of its own.
- `Link("Docs", "https://example.com/docs")`: a url, or a url name to reverse such as `"admin:index"`.
- `Group("Library", [...])`: a named group of entries. Groups can hold groups, and a group nobody can see anything in
  is left out.

Every entry also takes `icon`, `permissions` (all needed to see it), `new_window`, and `is_visible`: a function that gets
the request and decides whether the entry shows, for anything permissions can't express.

```python
from jazzmin.menu import App, Group, Link, Model
from jazzmin.settings import Settings

JAZZMIN_SETTINGS = Settings(
    side_menu=[
        Group(
            "Catalogue",
            [
                Model("books.book"),
                Model("books.author"),
                Group("Lending", [Model("loans.bookloan"), Model("loans.library")]),
            ],
            icon="fas fa-book",
        ),
        Group("Staff", [Model("auth.user"), Link("Rota", "/rota/")], permissions=["auth.view_user"]),
    ],
)
```

For a menu that depends on the request, give a function instead. It gets the request and returns a list of entries:

```python
from django.http import HttpRequest
from jazzmin.menu import Link, MenuEntry
from jazzmin.settings import Settings


def top_menu(request: HttpRequest) -> list[MenuEntry]:
    menu: list[MenuEntry] = [Link("Home", "admin:index")]
    if request.user.groups.filter(name="editors").exists():
        menu.append(Link("Editorial calendar", "/calendar/"))
    return menu


JAZZMIN_SETTINGS = Settings(topmenu_links=top_menu)
```

Settings files can import `jazzmin.settings` and `jazzmin.menu`: neither needs Django to be set up.

### How nesting shows

You decide the structure; each menu shows it as well as it can:

- The side menu nests groups to any depth, and opens every group above the current page.
- In the top menu a group is a dropdown, and a group inside it becomes a heading over its entries.
- In the user menu a group becomes a heading over its entries.
- On the dashboard, each top-level group is a card, and groups inside it are sub-headings.

### Checks

`manage.py check` warns (`jazzmin.W003`) about entries that won't resolve, such as a model that doesn't exist or a url
name that doesn't reverse, since they're left out of the menu. Menus given as a function are checked when they render.

## Dict settings

Everything above also works in the dict form of `JAZZMIN_SETTINGS`, with links as dicts:

```python
JAZZMIN_SETTINGS = {
    "topmenu_links": [
        {"name": "Home", "url": "admin:index", "permissions": ["auth.view_user"]},
        {"model": "auth.user"},
        {"app": "books"},
    ],
    "custom_links": {
        "books": [{"name": "Make Messages", "url": "make_messages", "icon": "fas fa-comments"}],
    },
}
```
