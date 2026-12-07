import pytest
from bs4 import BeautifulSoup
from django.test import Client
from django.urls import reverse

# Pages whose views leave context unset that templates read, which Django renders as empty: import-export's plain
# export page, filer's listing and new-folder pages, polymorphic's type picker (no inline_admin_formsets, which
# Django's own change form reads too) and rangefilter's filters (request.csp_nonce without CSP middleware)
UPSTREAM_GAPS = {
    "import-export export",
    "filer folders",
    "filer unsorted",
    "filer new folder",
    "polymorphic type picker",
    "rangefilter changelist",
}
PAGES = [
    "import-export changelist",
    "import-export import",
    "import-export export",
    "import-export change",
    "simple-history history",
    "reversion history",
    "reversion recover",
    "solo change",
    "solo history",
    "filer folders",
    "filer unsorted",
    "filer new folder",
    "sortable2 changelist",
    "sortable2 inline",
    "nested-admin change",
    "mptt changelist",
    "treebeard changelist",
    "polymorphic type picker",
    "polymorphic change",
    "fsm change",
    "rangefilter changelist",
    "parler add",
    "taggit changelist",
]


@pytest.mark.parametrize(
    "page", [pytest.param(p, marks=pytest.mark.ignore_template_errors) if p in UPSTREAM_GAPS else p for p in PAGES]
)
def test_third_party_pages_render_inside_jazzmin(
    admin_client: Client, third_party_urls: dict[str, str], page: str
) -> None:
    """
    Each third-party app's admin pages render with jazzmin's sidebar
    """
    response = admin_client.get(third_party_urls[page], follow=True)

    assert response.status_code == 200
    assert BeautifulSoup(response.content, "html.parser").find(id="jazzy-sidebar")


@pytest.mark.django_db
@pytest.mark.ignore_template_errors  # the export page leaves export_url unset, as in UPSTREAM_GAPS
def test_import_export_buttons_on_changelist(admin_client: Client) -> None:
    """
    A changelist with import and export enabled shows both buttons, and the export page loads
    """
    soup = BeautifulSoup(
        admin_client.get(reverse("admin:extras_exportablepublisher_changelist")).content, "html.parser"
    )
    links = {str(a["href"]) for a in soup.select(".object-tools a") if a.get("href")}

    assert reverse("admin:extras_exportablepublisher_import") in links
    assert any(href.startswith(reverse("admin:extras_exportablepublisher_export")) for href in links)

    response = admin_client.get(reverse("admin:extras_exportablepublisher_export"))

    assert response.status_code == 200
    assert BeautifulSoup(response.content, "html.parser").find(id="jazzy-sidebar")
