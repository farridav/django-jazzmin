from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, NotRequired, TypedDict

from bs4 import BeautifulSoup, Tag
from bs4.element import NavigableString
from faker import Faker

if TYPE_CHECKING:
    from django.test.client import _MonkeyPatchedWSGIResponse as TestResponse

fake = Faker()


class PageLink(TypedDict):
    name: str
    link: str


class TopMenuEntry(PageLink):
    children: NotRequired[list[PageLink]]


class UserMenuEntry(TypedDict):
    name: str
    link: str | None


def as_tag(found: Tag | NavigableString | None) -> Tag:
    """
    Narrow the result of a BeautifulSoup lookup, failing the test if nothing matched
    """
    assert isinstance(found, Tag)
    return found


def parse_sidemenu(response: TestResponse) -> dict[str, list[str | None]]:
    """
    Convert the side menu to a dict keyed on app label, containing a list of links
    """
    menu: dict[str, list[str | None]] = defaultdict(list)
    current_app = "Global"
    soup = BeautifulSoup(response.content, "html.parser")

    for li in as_tag(as_tag(soup.find(id="jazzy-sidebar")).find("ul")).find_all("li"):
        if "nav-header" in li["class"]:
            current_app = li.text.strip()

        elif "nav-item" in li["class"]:
            href = li.find("a")
            menu[current_app].append(str(href["href"]) if href else None)

    return menu


def parse_topmenu(response: TestResponse) -> list[TopMenuEntry]:
    """
    Convert the top menu to a list of dicts representing menus, items with submenus will have key 'children'
    """
    menu: list[TopMenuEntry] = []
    soup = BeautifulSoup(response.content, "html.parser")

    for li in as_tag(as_tag(soup.find(id="jazzy-navbar")).find("ul")).find_all("li"):
        anchor = as_tag(li.find("a"))

        # Skip brand link and icon-only buttons (sidebar toggle, the narrow-screen menu fold-out)
        if isinstance(anchor.contents[0], Tag) or not anchor.text.strip():
            continue

        item: TopMenuEntry = {"name": anchor.text.strip(), "link": str(anchor["href"])}
        dropdown = li.find("div", class_="dropdown-menu")
        if dropdown:
            item["children"] = [{"name": a.text.strip(), "link": str(a["href"])} for a in dropdown.find_all("a")]

        menu.append(item)

    return menu


def parse_usermenu(response: TestResponse) -> list[UserMenuEntry]:
    """
    Convert the user menu to a list of dicts representing menus
    """
    menu: list[UserMenuEntry] = []
    soup = BeautifulSoup(response.content, "html.parser")

    for link in as_tag(soup.find(id="jazzy-usermenu")).find_all(["a", "form"]):
        target = link.get("href") or link.get("action")
        item: UserMenuEntry = {"name": link.text.strip(), "link": str(target) if target else None}
        menu.append(item)

    return menu


MENU_PARTIALS = {
    "jazzmin/includes/side_menu_item.html",
    "jazzmin/includes/dropdown_items.html",
    "jazzmin/includes/dashboard_rows.html",
}


def templates_used(response: TestResponse) -> set[str]:
    """
    Names of the templates a response rendered, ignoring Django's form widget internals (which vary by Django version)
    and the menu partials every admin page renders
    """
    return {
        t.name
        for t in response.templates
        if t.name is not None and not t.name.startswith("django/forms/") and t.name not in MENU_PARTIALS
    }


def form_data(response: TestResponse, form_id: str) -> dict[str, str | list[str]]:
    """
    The data a browser would submit for the given form, as rendered
    """
    form = as_tag(BeautifulSoup(response.content, "html.parser").find("form", id=form_id))
    data: dict[str, str | list[str]] = {}

    for field in form.find_all(["input", "select", "textarea"]):
        name, kind = field.get("name"), field.get("type")
        if not name or kind in ("submit", "button", "file"):
            continue
        if kind in ("checkbox", "radio") and not field.has_attr("checked"):
            continue

        key = str(name)
        if field.name == "select":
            selected = [str(o.get("value", "")) for o in field.find_all("option") if o.has_attr("selected")]
            data[key] = selected if field.has_attr("multiple") else (selected or [""])[0]
        elif field.name == "textarea":
            data[key] = field.text
        else:
            data[key] = str(field.get("value", ""))

    return data
