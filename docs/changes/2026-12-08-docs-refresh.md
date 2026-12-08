# Docs refresh

- README project status now points people at issues first: we reproduce, fix, review and test as we go. PRs still welcome.
- Dropped the django-admin-interface credit. The modal now uses Django's own `popup_response.js` with a 5-line iframe shim.
- Config examples across the docs use `Settings` / `UITweaks`, with dicts mentioned as the alternative.
- Screenshot links on the docs site open in a lightbox, with arrow keys to step through, instead of leaving the page.

```mermaid
flowchart LR
    A[Click screenshot link] --> B{Modifier or middle click?}
    B -- yes --> C[Browser opens image in new tab]
    B -- no --> D[lightbox.js opens dialog with full-size image]
    D -- Arrow keys --> D
    D -- Esc or click --> E[Back on the page]
```

| File | Change | Reason |
| --- | --- | --- |
| README.md | New project status, config link to `settings.py#L161`, trimmed Thanks | Issues-first message; modal credit no longer true |
| docs/index.md | Trimmed Thanks | "Still patching into that project" no longer true |
| docs/configuration.md | Full example and fragments as `Settings(...)` | Matches the test app and the typed settings class |
| docs/ui_customisation.md | Examples as `UITweaks(...)`; `JAZZMIN_SETTINGS["show_ui_builder"]` fixed | Subscripting a `Settings` instance fails |
| docs/development.md | Issues-first note in contribution guidelines | Consistent with README |
| docs/js/lightbox.js, docs/css/extra.css, mkdocs.yml | Native `<dialog>` lightbox | Screenshots no longer take readers off the page |
| docs/_config.yml | Exclude `js` from Jekyll | Same as `css` |
| jazzmin/settings.py, tests/test_app/library/settings.py | Comment fixes (customiser lives in the navbar, FA 7 icon link, typo) | Comments were wrong |

Not acted on:

- The full example in configuration.md duplicates the test app's settings. `pymdownx.snippets` could include it straight from the test app, but that adds a docs dependency.
- The `#L161` anchor goes stale if anything above that line in the test app's settings changes.
- The Thanks section is duplicated between README.md and docs/index.md (this predates the change).
- The UI builder's "Show code" still prints a dict rather than `UITweaks(...)`.
- GitHub strips scripts, so the README can't have a lightbox. Pointing README thumbnails at the docs screenshot page would get readers to one.
