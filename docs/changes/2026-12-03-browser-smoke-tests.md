# Browser smoke tests

The Python suite can't see CSS or JavaScript, and every open 3.0.x regression lives there. This adds a small Playwright suite that drives Chromium against the test app. Its first run turned up five bugs, which are fixed here, and confirmed a sixth (#676), which is tracked as an expected failure. It builds on [the CI and test suite changes](2026-12-03-ci-and-test-suite.md).

```mermaid
flowchart LR
    T[pytest -m browser] --> LS[pytest-django live_server]
    T --> PW[pytest-playwright Chromium, reduced motion]
    PW -->|session cookie from admin_client| LS
    PW --> C{console or page error?}
    C -->|yes| F[test fails]
    PW --> A[assert visible behaviour: tabs, modal, avatar, navbar, .hidden, sidebar]
```

## What the first run found

| Issue | Cause | Fix |
|-------|-------|-----|
| No issue (new) | `login.html` had no hidden `next` input, so logging in at `/admin/login/` sent you to `/accounts/profile/` (404) | Add the input, as Django's template has |
| #650, #595 | The Bootstrap 5 migration dropped the iframe sizing CSS, so the related modal showed a 300x150 iframe. AdminLTE's mobile sidebar overlay then covered it and ate clicks. Django's default `X_FRAME_OPTIONS = "DENY"` also blocks the iframe outright | Restore `iframe.related-iframe` sizing, hide `.sidebar-overlay` in popups, and document `SAMEORIGIN` |
| #680 | Avatar used AdminLTE 3's `img-circle`, which AdminLTE 4 dropped | `rounded-circle` |
| #690 | The navbar hard-coded `bg-body`, which beats any `bg-*` from the navbar UI tweak | Move the default background into CSS without `!important` |
| #679 | Django's admin JS toggles `.hidden`, defined in `admin/css/base.css`, which we don't load | Define `.hidden` in `main.css` |
| #676 | AdminLTE 4 re-expands the sidebar on load and on resize at desktop widths unless the body has `sidebar-mini` | Not fixed. It's a strict `xfail`, so the fix will flag itself |

The tab layouts (#660, #666) and the collapsible change form all work on the book form.

## Changes

| File | Change | Reason |
|------|--------|--------|
| `tests/browser/conftest.py` | `admin_page` (cookie login, fails on JS errors), `visit` (waits for AdminLTE), `base_url`, and reduced motion | Shared setup for the browser tests |
| `tests/browser/test_smoke.py` | 12 tests: pages, tabs, collapsible, related modal, sidebar, avatar, navbar, `.hidden` | One per regression we care about |
| `pyproject.toml`, `uv.lock` | Add `pytest-playwright`, a `browser` marker, and leave browser tests out of the default run | Keep `make test` fast |
| `Makefile`, `docs/development.md` | `make test_browser`, and how to run it | One command |
| `.github/workflows/build.yml` | A `browser` job on Python 3.14 that uploads screenshots on failure | Runs on every PR |
| `tests/test_admin_views.py` | `test_login` posts the `next` value as rendered | Covers the login fix without a browser |
| `tests/test_app/library/settings.py` | `X_FRAME_OPTIONS = "SAMEORIGIN"` | So the demo's related modal works |
| `jazzmin/templates/admin/login.html`, `base.html`, `static/jazzmin/css/main.css` | The fixes above | See the table above |
| `docs/configuration.md` | The related modal needs `SAMEORIGIN` | #595 |

## Noticed, not acted on

- A system check that warns when `related_modal_active` is on and `X_FRAME_OPTIONS` is `"DENY"` would save people from finding #595 the hard way.
- `.hidden` is one rule from Django's `admin/css/base.css`. Other admin widgets may rely on more of it, and an audit of the classes Django's JS toggles would be worth doing.
- `dismissModal` calls Bootstrap's `hide()`, which is ignored mid-transition. A person can't click that fast, but the same thing applies to anything that closes the modal from code.
- `body` and the sidebar still hard-code `bg-body-tertiary` and `bg-body-secondary` next to the user's classes, the same pattern as #690.
- The test app's settings name the UI tweaks `AJAZZMIN_UI_TWEAKS`, which looks like a typo. If so, the demo never applies them.
- The CI browser job downloads Chromium every run, and caching `~/.cache/ms-playwright` would save about 30s.
