# Sticky save buttons

- The `actions_sticky_top` UI tweak now keeps the save buttons beside the change form in view. It had no effect with the sidebar showing.
- The buttons stick only when the tweak is on. With `show_sidebar` off, they always did.

```mermaid
flowchart TD
    subgraph Before
        A[Window scrolls] --> B[".app-main is a scroll container that never scrolls"] --> C[Buttons stick to it, so they scroll away]
    end
    subgraph After
        D[Window scrolls] --> E{actions_sticky_top?}
        E -- yes --> F[".app-main isn't a scroll container: buttons stick to the window"]
        E -- no --> G[Buttons scroll with the form]
    end
```

| File | Change | Reason |
| --- | --- | --- |
| `jazzmin/static/jazzmin/css/main.css` | `overflow: visible` on `.app-main`, only on pages with sticky save buttons | AdminLTE's fixed layout sets `overflow: auto` there. It still keeps wide tables inside the page everywhere else |
| `jazzmin/static/jazzmin/css/main.css` | `#jazzy-actions` no longer sets `position: sticky` itself | Bootstrap's `sticky-top`, which the tweak adds, does that |
| `docs/ui_customisation.md`, `docs/upgrading.md` | What the tweak does, and an upgrade note | Sites without the sidebar need to turn it on to keep sticky buttons |
| `tests/browser/test_smoke.py` | Tweak on and off, with and without the sidebar | |

## Not acted on

- Between 992px and about 1200px wide, long button labels push the save buttons past the edge of their card, with or without this tweak.
- The buttons stick 4rem from the top. A fixed navbar that wraps onto a second line is taller than that and covers the first button.
