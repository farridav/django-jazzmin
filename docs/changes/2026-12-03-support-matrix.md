# Python and Django support

This aligns the supported versions with the upstream schedules as of December 2026. It builds on [the CI and test suite changes](2026-12-03-ci-and-test-suite.md).

| | Before | After | Why |
|---|---|---|---|
| Python | 3.10+ (3.10-3.13 classified) | 3.11+ (3.11-3.15 classified) | 3.10 reached end of life on 1 October 2026. 3.15 shipped on 9 October 2026. |
| Django | 4.2+ (4.2-6.0 classified) | 5.2+ (5.2, 6.0, 6.1) | 4.2, 5.0 and 5.1 are end of life. 6.1 shipped in August 2026. |

```mermaid
flowchart LR
    subgraph CI matrix
        P311[Python 3.11] --> D52[Django 5.2 LTS, from the lock]
        P313[Python 3.13] --> D60[Django 6.0, pinned]
        P312[Python 3.12, 3.14, 3.15] --> D61[Django 6.1, from the lock]
    end
```

| File | Change | Reason |
|------|--------|--------|
| `pyproject.toml` | `requires-python >=3.11`, `django>=5.2`, classifiers, ruff `py311` + pyupgrade, mypy `3.11` | Match what we support and test |
| `uv.lock` | Django 5.2.20 / 6.1.4, mypy 2.4 | Current releases. mypy's old `librt` couldn't build on Python 3.15 |
| `.github/workflows/build.yml` | Python 3.11-3.15, with a Django 6.0 job on 3.13 | Every supported Django gets tested |
| `tests/test_app/library/settings.py` | `MAILERS` on Django 6.1+ | `EMAIL_BACKEND` is deprecated in 6.1 |
| `README.md`, `docs/installation.md` | Version badges and a support statement | Users can see what's supported |
| `jazzmin/**`, `tests/**` | pyupgrade autofixes: builtin generics, `X \| None`, f-strings | Possible now that 3.10 is gone. Ruff keeps it that way |

## Noticed, not acted on

- Django 6.1's `ActionLocation` (#687) is a feature, not a support fix, so it's left for its own PR.
- Django announced a move to year-based versions (Django 2028). Worth a look at the support policy once it's confirmed, but there's nothing to change yet.
