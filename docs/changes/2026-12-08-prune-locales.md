# Prune locale files (#202)

- Each locale now holds only jazzmin's own strings: 8-17 per language, down from 14-77.
- Templates use Django's current wording wherever jazzmin had a stale copy, so Django's translations apply. That leaves 55 strings that are jazzmin's alone: the theme switcher, form layouts, UI customiser and a few labels.
- Strings Django already translates for that language are left to Django. Strings jazzmin no longer uses (from the filer and import-export templates it stopped shipping) are gone.
- `./cli.py locales --prune <lang>` now does this properly, and a test stops Django's strings coming back with new translations.

```mermaid
flowchart LR
    subgraph Before
        A[makemessages] --> B["cli.py --prune<br/>drop msgids in Django's English catalogue"]
        B --> C["po keeps obsolete entries,<br/>context ignored"]
    end
    subgraph After
        D[makemessages] --> E["cli.py --prune<br/>drop (msgctxt, msgid) Django translates<br/>for this language, and obsolete entries"]
        E --> F[make messages]
        F --> G[test_no_strings_django_already_translates]
    end
```

| File | Change | Reason |
| --- | --- | --- |
| `jazzmin/locale/*/LC_MESSAGES/django.po`, `.mo` | Removed 258 entries across 10 languages | Django's translations win anyway, and dead strings only cost translators time |
| `cli.py` | Match on context, compare with the same language, drop obsolete entries | Matching English msgids would drop strings Django hasn't translated for that language |
| `tests/test_locale.py` | `test_no_strings_django_already_translates` | Translation PRs (e.g. Arabic, #705) brought Django's strings back in |
| `jazzmin/utils.py` | Log warning no longer wrapped in `gettext` | `.format()` ran inside `gettext()`, so the lookup never matched, and Django doesn't translate logs |

| Admin, registration and admindocs templates | Curly quotes, "Forgotten your login credentials?", Django's add-user hint, its plural error message, its "View function" whitespace | Stale copies of Django's text never matched its translations |
| `actions.html`, `action_button_label` tag | Button says "Go" on Django 5.2 and "Run" on 6.0+, dropped two jazzmin-only tooltips | Django renamed it in 6.0; 5.2 translates "Go" in all our languages, 6.x's "Run" is still catching up |
| `has_errors` filter | Returns a count, not a bool | Tab badges can use Django's pluralised error message |
| `action_message_to_list` | "Deleted {name} “{object}”." | Django's wording, which also names the model |

## Not acted on

- The "Django translates this" set is built in both `cli.py` and the test. Two callers, so left as is.
- "Import" and "Export" on the import-export buttons are covered by django-import-export's own translations, though the prune tool can't tell.
- No test for unused strings. That needs gettext's extractor (the one-off cleanup used Django's `templatize` instead). `makemessages` already marks unused strings obsolete, and the prune tool drops them.
