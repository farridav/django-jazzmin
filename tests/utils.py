from __future__ import annotations

from collections import defaultdict
from typing import TYPE_CHECKING, Any

from bs4 import BeautifulSoup, Tag
from faker import Faker

if TYPE_CHECKING:
    from django.test.client import _MonkeyPatchedWSGIResponse as TestResponse

fake = Faker()


def as_tag(found: object) -> Tag:
    """
    Narrow the result of a BeautifulSoup lookup, failing the test if nothing matched
    """
    assert isinstance(found, Tag)
    return found


def parse_sidemenu(response: TestResponse) -> dict[str, list[Any]]:
    """
    Convert the side menu to a dict keyed on app label, containing a list of links
    """
    menu: dict[str, list[Any]] = defaultdict(list)
    current_app = "Global"
    soup = BeautifulSoup(response.content, "html.parser")

    for li in as_tag(as_tag(soup.find(id="jazzy-sidebar")).find("ul")).find_all("li"):
        if "nav-header" in li["class"]:
            current_app = li.text.strip()

        elif "nav-item" in li["class"]:
            href = li.find("a")
            menu[current_app].append(href["href"] if href else None)

    return menu


def parse_topmenu(response: TestResponse) -> list[dict[str, Any]]:
    """
    Convert the top menu to a list of dicts representing menus, items with submenus will have key 'children'
    """
    menu: list[dict[str, Any]] = []
    soup = BeautifulSoup(response.content, "html.parser")

    for li in as_tag(as_tag(soup.find(id="jazzy-navbar")).find("ul")).find_all("li"):
        anchor = as_tag(li.find("a"))

        # Skip brand link and menu button
        if isinstance(anchor.contents[0], Tag):
            continue

        item: dict[str, Any] = {"name": anchor.text.strip(), "link": anchor["href"]}
        dropdown = li.find("div", class_="dropdown-menu")
        if dropdown:
            item["children"] = [{"name": a.text.strip(), "link": a["href"]} for a in dropdown.find_all("a")]

        menu.append(item)

    return menu


def parse_usermenu(response: TestResponse) -> list[dict[str, Any]]:
    """
    Convert the user menu to a list of dicts representing menus
    """
    menu: list[dict[str, Any]] = []
    soup = BeautifulSoup(response.content, "html.parser")

    for link in as_tag(soup.find(id="jazzy-usermenu")).find_all(["a", "form"]):
        item = {"name": link.text.strip(), "link": link.get("href") or link.get("action")}
        menu.append(item)

    return menu


def templates_used(response: TestResponse) -> set[str]:
    """
    Names of the templates a response rendered, ignoring Django's form widget internals (which vary by Django version)
    """
    return {t.name for t in response.templates if t.name is not None and not t.name.startswith("django/forms/")}


def form_data(response: TestResponse, form_id: str) -> dict[str, Any]:
    """
    The data a browser would submit for the given form, as rendered
    """
    form = as_tag(BeautifulSoup(response.content, "html.parser").find("form", id=form_id))
    data: dict[Any, Any] = {}

    for field in form.find_all(["input", "select", "textarea"]):
        name, kind = field.get("name"), field.get("type")
        if not name or kind in ("submit", "button", "file"):
            continue
        if kind in ("checkbox", "radio") and not field.has_attr("checked"):
            continue

        if field.name == "select":
            selected = [o.get("value", "") for o in field.find_all("option") if o.has_attr("selected")]
            data[name] = selected if field.has_attr("multiple") else (selected or [""])[0]
        elif field.name == "textarea":
            data[name] = field.text
        else:
            data[name] = field.get("value", "")

    return data
