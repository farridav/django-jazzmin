"""
Regression tests for #651: Bootswatch CSS files reference sourceMappingURL=bootstrap.min.css.map,
so the .map files must ship too or collectstatic fails with ManifestStaticFilesStorage (e.g. Whitenoise).
"""

from pathlib import Path

import pytest
from django.core.management import call_command
from django.test import Client, override_settings
from django.urls import reverse

import jazzmin
from jazzmin.settings import UserSettings

MANIFEST_STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.ManifestStaticFilesStorage"},
}


@pytest.mark.django_db
def test_collectstatic_succeeds_with_manifest_storage(tmp_path: Path) -> None:
    with override_settings(STATIC_ROOT=str(tmp_path), STORAGES=MANIFEST_STORAGES):
        call_command("collectstatic", "--noinput", verbosity=0)

    assert (tmp_path / "staticfiles.json").exists()


def test_bootswatch_css_map_files_exist_when_referenced() -> None:
    bootswatch_dir = Path(jazzmin.__file__).parent / "static" / "vendor" / "bootswatch"
    themes = list(bootswatch_dir.glob("*/bootstrap.min.css"))
    missing = [
        str(css.relative_to(bootswatch_dir))
        for css in themes
        if "sourceMappingURL=bootstrap.min.css.map" in css.read_text() and not css.with_suffix(".css.map").exists()
    ]

    assert themes
    assert not missing


@pytest.mark.django_db
@pytest.mark.parametrize("show_theme_chooser", [True, False])
def test_admin_renders_with_manifest_storage(
    admin_client: Client, custom_jazzmin_settings: UserSettings, tmp_path: Path, show_theme_chooser: bool
) -> None:
    """
    Regression test for #684: every static URL the admin renders must be a real file, or hashed storages raise
    """
    custom_jazzmin_settings["show_theme_chooser"] = show_theme_chooser
    with override_settings(STATIC_ROOT=str(tmp_path), STORAGES=MANIFEST_STORAGES):
        call_command("collectstatic", "--noinput", verbosity=0)
        response = admin_client.get(reverse("admin:index"))

    assert response.status_code == 200
