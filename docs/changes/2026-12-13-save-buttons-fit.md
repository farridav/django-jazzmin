# Save buttons stay inside their card

- Long save button labels now wrap. Between 992px and about 1200px wide, "Save and continue editing" used to push all the buttons past the edge of their card.
- The test for this measured each width before the page had finished resizing, so it missed the problem. It now waits.

```mermaid
flowchart LR
    A[Narrow card beside the form] --> B["Before: labels can't wrap"] --> C[Longest label sets the width of every button]
    A --> D["After: text-wrap"] --> E[Long labels take a second line, buttons fit the card]
```

| File | Change | Reason |
| --- | --- | --- |
| `jazzmin/templates/admin/submit_line.html` | Bootstrap's `text-wrap` on the four submit inputs | Browsers don't wrap an `<input>` button's label by default. The links beside them already wrap |
| `tests/browser/test_smoke.py` | Checks that the buttons stay inside the card, and waits for the layout to settle | |

## Not acted on

- Submit inputs a project adds in the `extra-actions` block need `text-wrap` of their own if their labels are long.
