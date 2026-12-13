# Where the save buttons sit

- Django's `ModelAdmin.save_on_top` now works: it adds a row of save buttons above the change form. Jazzmin ignored it.
- New UI tweak, `actions_below_form`, off by default. The form takes the full width and the buttons go underneath.
- Together they give Django's own layout. Beside the form is still the default.

```mermaid
flowchart TD
    F[Change form] --> T{save_on_top?}
    T -- yes --> R[Row of buttons above the fields]
    T -- no --> B
    R --> B{actions_below_form?}
    B -- no --> S[Buttons stacked beside the form]
    B -- yes --> U[Full width form, row of buttons below]
```

| File | Change | Reason |
| --- | --- | --- |
| `jazzmin/templates/admin/change_form.html` | `submit_buttons_top` block, shown with `save_on_top` | Same name and place as Django's, so templates that extend it work |
| `jazzmin/templates/admin/change_form.html` | Column widths depend on `actions_below_form` | Full width form and buttons |
| `jazzmin/templates/admin/submit_line.html` | Buttons in a wrapping row above or below the form | Stacked buttons would stretch across the page |
| `jazzmin/settings.py` | `UITweaks.actions_below_form` | Opt-in, so nobody's layout changes |
| `jazzmin/templates/jazzmin/includes/ui_builder_panel.html`, `ui-builder.js` | Switch in the UI customiser, which reloads the page | The live preview only copies colour and text classes |
| `docs/ui_customisation.md`, `docs/upgrading.md` | "Where the save buttons sit", and an upgrade note | Anyone with `save_on_top` set will see a second row of buttons |
| `tests/` | Both options, every form layout, phone width, the customiser | |

## Not acted on

- The four change form layouts are listed inline in several browser tests. Worth a shared constant if a layout is added.
- The test app's books set `save_on_top`, so the docs' change form screenshots are out of date.
