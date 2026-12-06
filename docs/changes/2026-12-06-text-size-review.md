# Text size review

- Done: Jazzmin now defaults to a 14px root font, row links are normal weight, dashboard timeline titles wrap properly, and the screenshots render in Arial rather than DejaVu Sans. Details are under "What changed" below. The findings that follow describe the state before the change.
- About half of "everything looks huge" comes from how we take the screenshots, not from Jazzmin. Headless Chromium on WSL has no system UI font, so `system-ui` falls back to **DejaVu Sans**. It's wide with a tall x-height and reads about 10% bigger than Segoe UI or San Francisco at the same px.
- Tablet and mobile shots are taken at 2x (1536×2048 and 780×1688). The gallery links straight to the PNGs, so opening one shows the text at double size.
- The real product issue is the **16px base**. Bootstrap 5 and AdminLTE 4 default to it. Django's admin and Jazzmin 2.x/3.x felt like 13–14px. Today 14px is only available through the opt-in `compact_mode`.
- There's also a hierarchy problem: page titles, bold blue row links, table headers and inputs all sit at roughly the same weight and size, so nothing leads.
- I found one real layout bug on the dashboard: the recent-actions titles break letter by letter.

Comparison shots are in `build/ux-review/` (gitignored): `<device>-<page>-<variant>.png`, where the variant is `dejavu16` (as now), `liberation16` (Arial metrics, close to what Windows users see) or `liberation14` (that plus `compact_mode`'s 14px base).

## 1. Screenshot artefacts (fix regardless)

| Issue | Evidence | Fix |
|---|---|---|
| DejaVu Sans fallback | `fc-match system-ui` → DejaVu Sans; compare `desktop-book-dejavu16` with `desktop-book-liberation16` | Pin a font in `tests/screenshots.py`. Either inject `--bs-font-sans-serif` with `add_style_tag`, or install and use the face real users get. One line either way |
| 2x PNGs opened raw | Gallery links to full-size tablet/mobile PNGs | Either shoot at DPR 1, or accept it and link the framed `product_*.png` instead. The thumbnails are fine |

## 2. Product issues

**Base font size (decision needed).** Moving from 16px to 14px (`--bs-body-font-size: .875rem`) is the single biggest win. `desktop-book-liberation14` looks like an admin and `liberation16` looks like a marketing site. The CSS already exists as `.compact-mode`. The question is whether 4.0 makes it the default and adds an opt-out, or keeps it opt-in. It's a visible change for upgraders, but 4.0 is a major release.

**Bold row links on the change list.** The first column renders in a `<th>`, which browsers make bold. Bold blue at body size on every row is louder than the page `h1`. Setting `#result_list tbody th { font-weight: normal }` (or `500`) brings the title back to the top of the hierarchy.

**Recent actions timeline (bug).** `index.html:93` floats `.time` right from `sm` upwards. In the narrow dashboard column that squeezes the `h3.timeline-header` beside it, so "Paper record" wraps as "P / a / per record". The `h3` is bold as well. Fix by subtraction: drop `float-sm-end` so the time always sits on its own line, and let the header be normal weight.

**Navbar search placeholders clipped.** At 1440px the two navbar searches show "Searc". (Fixed by the 14px base alone.)

**Mobile change list.** Even at 14px, the bold link column wraps to 3–5 lines and the `list_editable` input pushes the table off-screen. The toolbar (search, "Show counts", "Add book") stacks with large gaps. That's a layout issue rather than a font one, so it's worth its own pass after the base size is settled.

## What changed

- The base font is 14px by default (`html { font-size: 87.5% }`). Because it scales the root rather than `--bs-body-font-size` (the old 3.x approach, which fought the themes), buttons, inputs and headings shrink with the body text. No Bootswatch theme sets a root size, so themes keep their own proportions. `compact_mode` is now only AdminLTE's denser spacing, and `text-sm` stays a step below the base (12.25px).
- Change-list row links are normal weight.
- Dashboard recent actions: the timestamp always sits on its own line, so titles wrap by word.
- The navbar search placeholders fit at 14px with no change of their own.
- The screenshots pin Arial (Liberation Sans on Linux) for the default theme. The per-theme shots keep each theme's own font. Injecting at document start was tried and doesn't work: the style lands before Bootstrap's `:root` and loses, so it's added at `DOMContentLoaded`.

```mermaid
flowchart LR
    subgraph Before
        A1[html 16px] --> B1[body 16px]
        A1 --> C1[.btn / .form-control 1rem = 16px]
        D1[compact_mode] --> E1[--bs-body-font-size 14px<br>body only]
    end
    subgraph After
        A2[html 87.5% = 14px] --> B2[body 14px]
        A2 --> C2[.btn / .form-control 14px]
        A2 --> F2[.text-sm 12.25px]
        D2[compact_mode] --> E2[AdminLTE spacing only]
    end
```

| File | Change | Reason |
|---|---|---|
| `jazzmin/static/jazzmin/css/main.css` | `html { font-size: 87.5% }` replaces the `.compact-mode` font rule; `.text-sm` .8125rem → .875rem; `#result_list tbody th` normal weight | 14px default in proportion; small text stays about 12px; row links stop outshouting the title |
| `jazzmin/templates/admin/index.html` | Drop `float-sm-end d-sm-inline` from the timeline `.time` | The float squeezed titles into a sliver |
| `jazzmin/settings.py`, `docs/ui_customisation.md` | `compact_mode` comments no longer mention 14px | It's the default now |
| `docs/upgrading.md` | New 4.1 section: 14px root, `rem` in custom CSS shrinks, `compact_mode` is spacing only | 4.0.0 shipped at 16px, so this is a visible change for upgraders |
| `tests/screenshots.py` | Inject `--bs-font-sans-serif: Arial` on the default-theme shots | Headless Linux fell back to DejaVu Sans, which inflated every shot |

Checked with `make test` (167 passed), `make test_browser` (47 passed), `make lint` / `make check`, and a full reshoot into `build/screenshots-new/` (222 PNGs).

Not acted on:

- AdminLTE's timeline uses px sizes (`.timeline-header` 16px, `.time` 12px), so the recent-actions titles don't scale with the root. They're now the loudest text on the dashboard. A one-line override is possible, but it fights upstream.
- The mobile change-list layout (stacked toolbar gaps, `list_editable` input overflow) still needs its own pass.
- Tablet and mobile shots are still taken at 2x, so opening one raw shows double size.
- A fontconfig alias on the screenshot machine would replace the injected style altogether. It's machine setup rather than repo code, so I've left it.
