# Security hardening

Four tickets from the security review, plus a rewrite of the related modal, rolled into one PR. Google Fonts are off by default, new-window links are hardened, the trusted settings are documented, and jazzmin's own pages load under a strict Content Security Policy (`default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'`) with no violations.

```mermaid
flowchart LR
    subgraph Before
        A1[Inline scripts x4] --> P1[Page]
        B1[style attributes x13, style blocks x3] --> P1
        G1[Google Fonts on by default] --> P1
    end
    subgraph After
        A2[theme-chooser.js, select_widget.js, required-marker.js] --> P2[Page]
        B2[main.css classes, Bootstrap utilities] --> P2
        G2[Google Fonts opt-in, Source Sans 3] -.-> P2
    end
```

| File | Change | Reason |
| --- | --- | --- |
| `settings.py`, `admin/base.html`, `registration/base.html` | `use_google_fonts_cdn` defaults to `False`; when on, loads Source Sans 3 | The link asked for Source Sans Pro, which AdminLTE 4 doesn't use, so it sent every admin's IP to Google for nothing |
| `admin/base.html`, `object_history.html` | `rel="noopener noreferrer"` on `target="_blank"` | Hardening; modern browsers imply `noopener`, but not `noreferrer` |
| `admin/search_form.html` | "Show all" link matches Django's own (`is_popup_var`, keeps `_facets`) | It hard-coded `_popup=1` and dropped facet counts |
| `main.js` | `CSS.escape` on the selector built from the URL | Avoids selector errors from odd paths |
| `docs/configuration.md` | "Security notes" section, plus a CSP subsection | `copyright` is HTML; menu URLs, `custom_js`, `custom_css` and `help_text` are trusted; `SAMEORIGIN` explained; minimum CSP |
| `admin/base.html`, `theme-chooser.js` | Theme chooser script moved to a static file; `javascript:void(0)` becomes `#` | Inline script; `javascript:` URL |
| `widgets.py`, `widgets/select.html`, `select_widget.js` | Select2 is started from `data-jazzmin-select2`, loaded with the widget's media | One inline script per widget |
| `password_change_form.html`, `auth/user/change_password.html`, `required-marker.js` | One shared static script for the `*` marker | Two inline scripts, one setting a style |
| `settings.py`, `admin/base.html`, `main.css` | `sidebar_style` CSS variables become a `sidebar-active-<colour>` class | Inline `style` attribute on every page by default |
| `main.css`, templates | `<style>` blocks and `style` attributes become Bootstrap utilities or `main.css` rules; `no-actions` and `admin-docs` body classes scope the moved rules | No inline styles |
| `change_list.js` | `style.cssText` instead of `setAttribute('style')` | CSSOM writes are allowed under CSP |
| `tests/test_app/library/settings.py` | Django's CSP middleware on 6.0+ | Sends nothing until a test sets `SECURE_CSP` |
| `tests/browser/test_smoke.py` | Strict-policy test across index, change list, all five change form layouts, history, popup, password pages and login | Guards the above; skipped on Django 5.2 |
| `tests/test_*.py` | Fonts off by default, `rel` on new-window links, "Show all" keeps facets | Each fails without its fix |

## Related modal

The modal now opens Django's own popup flow in an iframe instead of reimplementing it. Every modal lives in the top window, and each iframe gets the window that opened it as `opener`, so nested adds (#669) find the right widget.

```mermaid
sequenceDiagram
    participant W as Widget link (any window)
    participant T as Top window
    participant F as Modal iframe
    W->>W: Django fires django:show-related
    W->>T: jazzminShowModal(title, url?_popup=1, name, opener=W)
    T->>F: new Bootstrap modal, iframe.opener = W, iframe.close = hide
    F->>F: save, popup_response.js
    F->>W: opener.dismissAddRelatedObjectPopup(...)
    W->>F: win.close() hides the modal
```

| File | Change | Reason |
| --- | --- | --- |
| `related-modal.js` | Rewritten around Django's events; no random `_modal` param, iframe hunting or handler rebinding | Nested modals updated the wrong widget (#669) |
| `admin/js/popup_response.js` | Django's file plus a three-line shim for the iframe opener | Jazzmin's copy had drifted (no optgroup) |
| `admin/js/cancel.js`, `plugins/bootstrap-show-modal/` | Deleted | Django's `cancel.js` closes the modal through the patched `close`; the plugin is replaced by plain Bootstrap |
| `apps.py` | `jazzmin.W001` check for the modal with `X_FRAME_OPTIONS = "DENY"` | Otherwise the modal is silently blank |
| `tests/browser/test_smoke.py`, `tests/test_checks.py` | Nested add, change, cancel and delete through the modal; W001 | Browser coverage for the flows above |

## Noticed, not acted on

- AdminLTE's `adminlte.min.js` injects a `<style>` for visitors who ask for reduced motion. Only `'unsafe-inline'` allows it, and all they lose is an animation clamp. Documented.
- The mptt filter's `<option style>` is blocked by a strict CSP at parse time; `change_list.js` re-applies it through the CSSOM. mptt is in the "don't support" tier, so it's left as is.
- The admin docs pages aren't in the browser test: the test app has no `docutils`, and `/admin/doc/` gives a 500 there. Worth a look under the test coverage review.
- A custom sidebar colour outside the UI builder palette now needs its own `.sidebar-active-<name>` rule in `custom_css`.
- `LIGHT_COLOURS` in `settings.py` and the dark-text sidebar rule in `main.css` list the same five colours.
- The required marker could be pure CSS (`:has([required]) label::after`), deleting `required-marker.js`, but that moves the asterisk, so it's for the UI/UX review.
- Child items in an app dropdown inherit the app's `new_window`. The audit flagged it, but children have no `new_window` of their own, so it's intended.
