import os
import re
from collections.abc import Callable, Iterator

import pytest
from django.test import Client
from playwright.sync_api import ConsoleMessage, Page, expect
from pytest_django.live_server_helper import LiveServer

# Playwright's sync API runs an event loop in the test thread, which Django would otherwise refuse to touch the DB from
os.environ.setdefault("DJANGO_ALLOW_ASYNC_UNSAFE", "true")

# Raised by Django's own admin JS (RelatedObjectLookups.js and its jQuery) under Chrome's unload deprecation;
# drop once Django stops registering unload handlers
IGNORED_CONSOLE_ERRORS = ("Permissions policy violation: unload is not allowed",)


@pytest.fixture(scope="session")
def browser_context_args(
    browser_context_args: dict[str, str | bool | float | dict[str, int]],
) -> dict[str, str | bool | float | dict[str, int]]:
    # Bootstrap skips its fade transitions, and ignores hide() mid-transition, so clicks never race an animation
    return {**browser_context_args, "reduced_motion": "reduce"}


@pytest.fixture(scope="session")
def base_url(live_server: LiveServer) -> str:
    return live_server.url


@pytest.fixture
def admin_page(page: Page, admin_client: Client, live_server: LiveServer) -> Iterator[Page]:
    """
    A browser page logged in as a superuser, that fails the test on any JavaScript error
    """
    errors: list[str] = []

    def on_console(msg: ConsoleMessage) -> None:
        if msg.type == "error" and not msg.text.startswith(IGNORED_CONSOLE_ERRORS):
            errors.append(msg.text)

    page.on("console", on_console)
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.context.add_cookies(
        [{"name": "sessionid", "value": admin_client.cookies["sessionid"].value, "url": live_server.url}]
    )

    yield page

    assert not errors


@pytest.fixture
def visit(admin_page: Page) -> Callable[[str], Page]:
    """
    Open an admin page and wait for AdminLTE to finish initialising, so clicks hit live widgets
    """

    def _visit(path: str) -> Page:
        admin_page.goto(path)
        expect(admin_page.locator("body")).to_have_class(re.compile(r"\bapp-loaded\b"))
        return admin_page

    return _visit
