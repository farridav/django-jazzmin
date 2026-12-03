import pytest
from bs4 import BeautifulSoup
from django.test import Client

# import-export's plain export page and filer's listing and new-folder pages leave context unset that their own
# templates read, which Django renders as empty
UPSTREAM_GAPS = {"import-export export", "filer folders", "filer unsorted", "filer new folder"}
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
