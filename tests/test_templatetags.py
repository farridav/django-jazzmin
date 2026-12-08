import json
from unittest.mock import MagicMock, NonCallableMock

import pytest
from django.conf import settings as django_settings
from django.contrib.admin.models import CHANGE, LogEntry
from django.contrib.auth.models import User
from django.test import RequestFactory

from jazzmin.settings import Settings
from jazzmin.templatetags import jazzmin


def test_app_is_installed(monkeypatch: pytest.MonkeyPatch) -> None:
    """
    Returns True if an app is under INSTALLED_APPS, False otherwise
    """
    app = "test_app"

    assert jazzmin.app_is_installed(app) is False

    # Patched directly, as the settings fixture would reload the app registry and try to import our fake app
    monkeypatch.setattr(django_settings, "INSTALLED_APPS", [*django_settings.INSTALLED_APPS, app])

    assert jazzmin.app_is_installed(app) is True


@pytest.mark.django_db
def test_action_message_to_list(admin_user: User) -> None:
    """
    We can generate a list of messages from a log entry object
    """
    message = [
        {"changed": {"fields": ["Owner", "Text", "Pub date", "Active"]}},
        {"added": {"name": "choice", "object": "More random choices"}},
        {"deleted": {"name": "choice", "object": "Person serious choose tea"}},
    ]
    log_entry = LogEntry.objects.create(user=admin_user, action_flag=CHANGE, change_message=json.dumps(message))
    assert jazzmin.action_message_to_list(log_entry) == [
        {"msg": "Changed Owner, Text, Pub date and Active.", "icon": "edit", "colour": "primary"},
        {"msg": "Added choice “More random choices”.", "icon": "plus", "colour": "success"},
        {"msg": "Deleted choice “Person serious choose tea”.", "icon": "trash", "colour": "danger"},
    ]


def test_style_bold_first_word() -> None:
    """
    Adds <strong> HTML element wrapping first word given a sentence
    """
    message = "The bomb has been planted"

    assert jazzmin.style_bold_first_word(message) == "<strong>The</strong> bomb has been planted"


@pytest.mark.django_db
@pytest.mark.parametrize(
    "test_input,field,expected,log",
    [
        (MagicMock(avatar="image.jpg"), "avatar", "image.jpg", None),
        (MagicMock(avatar="image.jpg"), lambda u: u.avatar, "image.jpg", None),
        (MagicMock(avatar=MagicMock(url="image.jpg")), "avatar", "image.jpg", None),
        # Properly set file field but empty (no image uploaded)
        (
            MagicMock(avatar=MagicMock(__bool__=lambda x: False)),
            "avatar",
            "/static/vendor/adminlte/img/user2-160x160.jpg",
            None,
        ),
        # No avatar field set
        (
            MagicMock(
                avatar="image.jpg",
            ),
            None,
            "/static/vendor/adminlte/img/user2-160x160.jpg",
            None,
        ),
        # No proper avatar field set
        (
            MagicMock(avatar=NonCallableMock(spec_set=["__bool__"], __bool__=lambda x: True)),
            "avatar",
            "/static/vendor/adminlte/img/user2-160x160.jpg",
            "Avatar field must be",
        ),
    ],
)
def test_get_user_avatar(
    test_input: MagicMock,
    field: str | None,
    expected: str,
    log: str | None,
    custom_jazzmin_settings: Settings,
    caplog: pytest.LogCaptureFixture,
) -> None:
    """
    We can specify the name of a charfield or imagefield on our user model, or a callable that receives our user
    """
    custom_jazzmin_settings.user_avatar = field
    assert jazzmin.get_user_avatar(test_input) == expected
    if log:
        assert log in caplog.text
    else:
        assert not caplog.text


@pytest.mark.parametrize(
    "url,expected",
    [
        ("/en/admin/", "/admin/"),
        ("/admin/token/", "/admin/token/"),
        ("/en/admin/en/", "/admin/en/"),
        ("/admin/", "/admin/"),
    ],
)
def test_remove_lang(url: str, expected: str) -> None:
    assert jazzmin.remove_lang(url, "en") == expected


@pytest.mark.django_db
@pytest.mark.parametrize(
    "change_message,expected",
    [
        ("[not json", "[not json"),
        # Valid JSON in the wrong shape, as custom log_change() code can write
        ("[1, 2]", "[1, 2]"),
        ('[{"added": "x"}]', '[{"added": "x"}]'),
        ('[{"changed": {}}]', '[{"changed": {}}]'),
        ('[{"deleted": {"name": "a"}}]', '[{"deleted": {"name": "a"}}]'),
        (
            json.dumps([{"changed": {"name": "choice", "object": "Tea", "fields": ["Text"]}}]),
            "Changed Text for choice “Tea”.",
        ),
    ],
)
def test_action_message_to_list_always_gives_messages(admin_user: User, change_message: str, expected: str) -> None:
    """
    Plain text messages and inline changes come back as message dicts the templates can render
    """
    log_entry = LogEntry.objects.create(user=admin_user, action_flag=CHANGE, change_message=change_message)

    assert jazzmin.action_message_to_list(log_entry) == [{"msg": expected, "icon": "edit", "colour": "primary"}]


def test_jazzmin_settings_follow_the_serving_admin_site(rf: RequestFactory, custom_jazzmin_settings: Settings) -> None:
    """
    With several admin sites, branding defaults come from the one serving the request (#461)
    """
    from django.contrib.admin import AdminSite

    other = AdminSite(name="other")
    other.site_header = other.site_title = "Other admin"
    custom_jazzmin_settings.site_header = custom_jazzmin_settings.site_title = custom_jazzmin_settings.site_brand = None
    request = rf.get("/")
    request.current_app = "other"

    settings = jazzmin.get_jazzmin_settings(request)

    assert (settings.site_header, settings.site_title, settings.site_brand) == ("Other admin",) * 3


@pytest.mark.django_db
def test_action_message_to_list_is_empty_when_nothing_changed(admin_user: User) -> None:
    """
    Saving without changing anything logs an empty list, which has no message to show
    """
    log_entry = LogEntry.objects.create(user=admin_user, action_flag=CHANGE, change_message="[]")

    assert jazzmin.action_message_to_list(log_entry) == []


@pytest.mark.parametrize("version, label", [((5, 2), "Go"), ((6, 0), "Run")])
def test_action_button_label_follows_django(
    monkeypatch: pytest.MonkeyPatch, version: tuple[int, int], label: str
) -> None:
    """
    The actions button uses the installed Django's own wording, so Django's translation applies
    """
    monkeypatch.setattr("django.VERSION", version)
    assert jazzmin.action_button_label() == label
