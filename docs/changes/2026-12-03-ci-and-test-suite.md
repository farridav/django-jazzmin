# CI and test suite review

Fork PRs were going red on the Coveralls upload, not on the tests. This change fixes that and gives the suite a proper going-over. The suite drops from 497 tests to 70, but coverage goes up from 79% to 91%. Most of the old count was one grep repeated across every template.

## CI, before and after

```mermaid
flowchart LR
    subgraph Before
        A1[Python 3.10-3.13] --> B1[deps + lint + mypy + tests]
        B1 --> C1{3.12?}
        C1 -->|yes| D1[Coveralls upload]
        D1 -->|fork PR: no token| E1[job fails, fail-fast cancels the rest]
    end
    subgraph After
        A2[Python 3.10-3.14 + Django 4.2 on 3.10] --> B2[deps + tests]
        B2 --> F2{3.12?}
        F2 -->|yes| G2[lint + mypy]
        F2 -->|yes, token present| D2[Coveralls upload]
        B2 --> H2[coverage floor 90%]
    end
```

## Changes

| File | Change | Reason |
|------|--------|--------|
| `.github/workflows/build.yml` | Add Python 3.14 and a Django 4.2 job. Turn off fail-fast. Run lint and mypy once. Skip Coveralls when there's no token. | Fork PRs failed on the upload. The lowest supported Django was never tested. Lint ran 4 times for the same result. |
| `pyproject.toml` | Show warnings. Add `fail_under = 90`. | Deprecations were hidden. Coverage could fall without anyone noticing. |
| `Makefile` | Add a `make messages` target. | One command to rebuild `.mo` files when the locale test fails. |
| `jazzmin/compat.py` | Deleted. | Fallback for Django < 2.0. |
| `jazzmin/__init__.py` | One-line version lookup. | The `pkg_resources` branch for Python < 3.8 is dead. |
| `jazzmin/locale/pt_BR/.../django.mo` | Added. | pt_BR had no compiled translations, so it never loaded. |
| `tests/test_admin_views.py` | Assert jazzmin/admin templates only. Add a saving test, plus pagination and list filter tests. | Exact Django widget render counts broke on each Django release. The paginator (#655) and filter tags had no tests. |
| `tests/test_bootstrap5_migration.py` | Collapse about 420 parametrised tests into 6 pattern checks over templates and our JS. Drop the CSS line-count and "contains the word Django" tests. | Same coverage, readable failures, and they no longer swamp the test count. |
| `tests/test_collectstatic.py` | Actually use `ManifestStaticFilesStorage`. Drop the test that only checked Django's own behaviour. | The test settings use the default storage, so the regression test never exercised the manifest. It now catches #674. |
| `tests/test_locale.py` | New. Checks every `.po` would pass msgfmt (#505), uses no unknown placeholders, and has an up to date `.mo`. | Translation work is coming, and broken `.po` files have shipped before. |
| `tests/test_widgets.py` | New. Renders `JazzminSelect` and `JazzminSelectMultiple`. | Public widgets had 0% coverage. |
| `tests/test_templatetags.py` | Stop `test_app_is_installed` mutating `INSTALLED_APPS` in place. Drop the unused `case` param. | The mutation leaked into later tests. |
| `tests/test_customisation.py` | Use the shared `templates_used` helper. | One way of collecting template names. |
| `tests/utils.py` | Add `templates_used` and `form_data` helpers. | Shared by the view tests. `form_data` submits a form as the browser would see it. |
| `tests/test_app/library/factories.py` | `skip_postgeneration_save` and an explicit password hook. | factory_boy deprecation warnings. |
| `tests/test_app/library/settings.py` | Drop `USE_L10N`. | Deprecated since Django 4.0 and warns on 4.2. |
| `tests/test_init.py` | Deleted. | It compared version strings lexically and tested nothing. |

## Noticed, not acted on

- `jazzmin_paginator_number` builds HTML with `str.format` and `mark_safe`. A small template would be clearer, and safer if anything user-supplied ever reaches it.
- `jazzmin/templates/jazzmin/widgets/select.html` initialises Select2 by `#id_{{ widget.name }}`. That breaks with a custom `auto_id`. It should use `widget.attrs.id`. Only relevant if Select2 stays (see #682).
- `test_locale.py` assumes `.mo` files are committed. If #526 (compile at build time) goes ahead, swap the `.mo` check for a build step.
- `test_collectstatic` runs a full manifest collectstatic, which is the slowest test. It's worth it, but it could take a `slow` mark if the suite grows.
