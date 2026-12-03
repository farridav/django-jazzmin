# Strict typing with django-stubs

Proper types everywhere: mypy runs with `strict = true` plus `disallow_any_explicit`, against django-stubs, and the settings and menus are `TypedDict`s instead of `dict[str, Any]`. Before, Django was untyped here, so 38% of expressions were `Any`. Now 1%, all of it inside the stubs themselves.

```mermaid
flowchart LR
    subgraph Before
        A1[JAZZMIN_SETTINGS dict] --> B1["get_settings() -> dict[str, Any]"]
        B1 --> C1["make_menu() -> list[dict[str, Any]]"]
        D1[Django: ignore_missing_imports] -.Any.-> B1
    end
    subgraph After
        A2[UserSettings, total=False] --> B2["get_settings() -> ResolvedSettings"]
        B2 --> C2["make_menu() -> list[MenuItem]"]
        D2[django-stubs + mypy plugin] --> B2
    end
```

| File | Change | Reason |
|---|---|---|
| `pyproject.toml`, `uv.lock` | Add `django-stubs`, `types-factory-boy`, `types-polib` (dev only). `strict = true`, `disallow_any_explicit`, Django plugin. Narrow overrides only for untyped third-party packages | Real types for Django; one config flag instead of a hand-maintained list |
| `Makefile` | Drop `--ignore-missing-imports` | It hid Django and everything else |
| `jazzmin/py.typed` | New | Users' type checkers can see our types |
| `jazzmin/settings.py` | `UserSettings`/`ResolvedSettings`, `UserUITweaks`/`UITweaks`, `TemplateUITweaks`, `MenuLink` and friends. Two `cast()`s where runtime-keyed merges meet a TypedDict | No plain dicts. User input shapes are `total=False`; resolved ones are total, so missing defaults are caught |
| `jazzmin/utils.py` | `MenuItem`, `AppModelLink`. `get_admin_url` uses `isinstance` | Typed menus. Models with a custom metaclass now get a real URL instead of `#` |
| `jazzmin/utils.py` | `is_visible` links hide when there's no request | Before, a user's `lambda request: request.user...` would crash on `None`. Fail closed |
| `jazzmin/templatetags/jazzmin.py` | Typed every tag. `get_changeform_template` falls back to the single template when the form has no `ModelAdmin` | Stub types for `Context`, `AdminForm`, `ChangeList`. No production `assert` |
| `jazzmin/widgets.py` | Typed `build_attrs` | No `Any` |
| `tests/**` | Typed fixtures and helpers; factories use `.create()`; `monkeypatch()` in test settings | `ModelAdmin[Book]` needs runtime subscripting in the test app only |
| `tests/test_app/library/books/` | `isbn` `help_text` was a one-element tuple; now a string, with migration 0003 matching | Type error the stubs surfaced: a real (cosmetic) bug |

Any-expression coverage, from `mypy --any-exprs-report`:

| Module | Before | After |
|---|---|---|
| `jazzmin.templatetags.jazzmin` | 57% | 97% |
| `jazzmin.utils` | 66% | 99.6% |
| `jazzmin.settings` | 81% | 100% |
| `jazzmin.widgets` | 67% | 100% |
| Total (with tests) | 62% | 98.9% |

The rest is `Any` that django-stubs itself declares (`Context.get`, `AdminForm.fieldsets`, `BaseModelAdmin[Any]`). `disallow_any_expr` gave 97 errors from those, so it stays off.

## Noticed, not acted on

- `UserSettings`/`ResolvedSettings` and `UserUITweaks`/`UITweaks` each list the same keys twice. Python has no partial `TypedDict`, and merging them loses the check that defaults are complete. A test comparing their keys would stop drift.
- `get_sections` and `has_errors` use `getattr`/`setattr` for `Fieldset.name`, `.is_inline` and `.fields`, which Django sets at runtime but the stubs don't declare. Four sites. A small `Protocol` would be cleaner if it grows.
- `types-django-import-export` exists on PyPI and would remove one `follow_untyped_imports` override.
- `get_settings()` deep-copies the defaults on every call, and it's called from many template tags per request. Not new, but worth caching per request.
