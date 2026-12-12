# Messages as toasts

- New UI tweak, `message_toasts`, off by default. Django's messages show as Bootstrap toasts.
- `message_toasts_position` picks the corner. The default, `bottom-end`, is bottom right, or bottom left in
  right-to-left languages.
- Success and info go after five seconds. Warnings and errors stay until closed.
- On a touch screen, swipe a toast sideways to dismiss it.
- Close buttons are visible in every theme. Cyborg, Darkly, Solar, Superhero and Sandstone had black on black or white
  on white, on alerts and panels too.

```mermaid
flowchart TD
    M[Django message] --> T{message_toasts?}
    T -- no --> A[Alert above the content]
    T -- yes --> L{Level}
    L -- success, info --> F[Toast: goes after 5s, paused on hover or focus]
    L -- warning, error --> S[Toast: stays]
    F --> D[Close button or sideways swipe]
    S --> D
```

| File | Change | Reason |
| --- | --- | --- |
| `jazzmin/settings.py` | `UITweaks.message_toasts` and `message_toasts_position` | Opt-in, so nobody's admin changes |
| `jazzmin/templates/admin/base.html` | Toast container inside `{% block messages %}` | Projects that override the block are unaffected |
| `jazzmin/templates/jazzmin/includes/toast.html` | One toast | Shared by the four levels |
| `jazzmin/static/jazzmin/js/main.js` | Starts Bootstrap's timer, handles the swipe | Bootstrap's toasts can't be swiped |
| `jazzmin/static/jazzmin/css/main.css` | `touch-action` on toasts | Sideways goes to the swipe, up and down still scrolls |
| `jazzmin/static/jazzmin/css/main.css` | Top padding on toasts in a top corner | Keeps them clear of the navbar |
| `jazzmin/static/jazzmin/css/main.css` | Close icon filter for light and dark | Some Bootswatch themes ship a white icon, which Bootstrap's dark mode turns black |
| `jazzmin/templates/jazzmin/includes/ui_builder_panel.html` | Switch and position in the UI customiser | Applies from the next message |
| `docs/ui_customisation.md` | "Messages as toasts" section, full example and customiser list | Where the other tweaks are documented |
| `tests/test_app/library/settings.py` | Both tweaks, at their defaults | The docs link to it as a working example |

Bootstrap's toast animation is off: its `show()` makes an already visible toast blink on every page load. So toasts
disappear at once rather than fading.

## Not acted on

- The level to colour and icon mapping is now in `base.html` twice, for alerts and for toasts. Worth one include if a
  third use turns up.
- Messages with a custom level aren't shown, as alerts or toasts: `base.html` only knows Django's four visible levels.
- A drag that starts in the gap between two toasts scrolls the page, not a tall stack. Catching it would block clicks
  around every toast.
