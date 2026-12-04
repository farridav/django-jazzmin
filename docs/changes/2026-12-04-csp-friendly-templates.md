# CSP-friendly admin templates

Jazzmin's own pages now load under `default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'` with no violations.

```mermaid
flowchart LR
    A[Inline script / style attr / style block] --> B[Static JS file or main.css class]
    B --> C[Served from 'self']
```

| File | Change | Reason |
| --- | --- | --- |
| `admin/base.html` | Theme chooser script moved to `theme-chooser.js`; `javascript:void(0)` becomes `#`; sidebar colour is a class | Inline script, `javascript:` URL, `style` attribute |
| `jazzmin/widgets.py`, `widgets/select.html`, `select_widget.js` | Select2 init keyed off `data-jazzmin-select2`, loaded via widget media | One inline script per widget |
| `password_change_form.html`, `auth/user/change_password.html`, `required-marker.js` | Shared script for the `*` marker | Two inline scripts, one setting a style |
| `settings.py` | `sidebar_style` replaced by `sidebar_active_class` | Inline CSS variables |
| `main.css` | Sidebar colour classes, docs and change list rules, small layout classes | Replaces `<style>` blocks and `style` attributes |
| `change_list.js` | `cssText` instead of `setAttribute('style')` | CSSOM writes are allowed |
| `tests/browser/test_smoke.py` | Strict-policy test across the main page types | Guards the above |
| `docs/configuration.md` | Content Security Policy subsection | The minimum policy |

Not acted on:

- AdminLTE's `adminlte.min.js` injects a `<style>` for `prefers-reduced-motion` visitors (vendored).
- The admin docs pages are not in the browser test: the test app has no `docutils`.
- A custom sidebar colour outside the UI builder palette now needs its own `.sidebar-active-<name>` rule.
