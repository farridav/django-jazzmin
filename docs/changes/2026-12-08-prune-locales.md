# Prune locale files (#202)

- Each locale now holds only jazzmin's own strings: 10-26 per language, down from 14-77.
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
| `jazzmin/locale/*/LC_MESSAGES/django.po`, `.mo` | Removed 334 entries across 10 languages | Django's translations win anyway, and dead strings only cost translators time |
| `cli.py` | Match on context, compare with the same language, drop obsolete entries | Matching English msgids would drop strings Django hasn't translated for that language |
| `tests/test_locale.py` | `test_no_strings_django_already_translates` | Translation PRs (e.g. Arabic, #705) brought Django's strings back in |
| `jazzmin/utils.py` | Log warning no longer wrapped in `gettext` | `.format()` ran inside `gettext()`, so the lookup never matched, and Django doesn't translate logs |

## Not acted on

- The "Django translates this" set is built in both `cli.py` and the test. Two callers, so left as is.
- No test for unused strings. That needs gettext's extractor (the one-off cleanup used Django's `templatize` instead). `makemessages` already marks unused strings obsolete, and the prune tool drops them.
