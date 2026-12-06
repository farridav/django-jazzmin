# Mobile and breakpoint review

A pass over every admin screen at 375, 576, 768, 991/992, 1280 and 1920px, plus Arabic at 375. The navbar was the worst offender: from 576px to about 1200px (except 900–991px) it ran past the screen edge and pushed the user menu off. Both search boxes were unusable at every width. Most other fixes are Bootstrap classes in markup. Custom CSS is kept for places where Django or AdminLTE ship the styles (breadcrumb line-height, `filter_horizontal`, Tom Select RTL).

The demo seed now gives a breakpoint review something to show: log entries, simple-history and reversion history, a recoverable deleted review, a very long book title and a long unbroken username and email.

```mermaid
flowchart LR
    subgraph Before
        A1[Top links from 576px] --> N1[Navbar overflows 576–1200px]
        A2[Two search forms shrink to fit] --> N1
        A3[Username from 768px] --> N1
    end
    subgraph After
        B1[Top links from 1400px] --> N2[Navbar fits at every width]
        B2[Top links folded into a dropdown, 576–1400px] --> N2
        B3[Search forms 7–14rem, from 768px] --> N2
        B4[Username from 1200px] --> N2
    end
```

```mermaid
flowchart TD
    W{Viewport} -->|under 576| P[Hamburger + icons; sidebar for navigation]
    W -->|576–767| Q[+ top-menu dropdown]
    W -->|768–1199| R[+ search boxes]
    W -->|1200–1399| S[+ username]
    W -->|1400+| T[Top links inline, dropdown hidden]
```

| File | Change | Reason |
| --- | --- | --- |
| `admin/base.html` | Top links from `xxl`, with a fold-out dropdown from `sm` to `xxl`; search from `md`; username from `xl` | Navbar overflowed and hid the user menu between 576 and ~1200px (except 900–991px) |
| `jazzmin/css/main.css` | `.navbar-search` flex basis and min-width | A bare form shrinks to fit and crushed the inputs to 20–40px |
| `jazzmin/css/main.css` | `overflow-wrap: anywhere` on the page title and breadcrumbs | Long unbroken titles pushed the page wider than the phone |
| `jazzmin/css/main.css` | Breadcrumb `line-height: inherit` below `sm` | AdminLTE's 2.5rem line-height left big gaps once breadcrumbs wrap |
| `admin/change_list_results.html`, `main.css` | `text-nowrap` on the header; cell min-width below `md`; input min-width | Headers stacked sort icons; columns collapsed to a word per line; editable inputs were 33px |
| `admin/edit_inline/tabular.html`, `main.css` | `table-responsive position-relative` wrapper; input min-width; no-wrap related widgets | Inputs were crushed; Tom Select's hidden select escaped and widened the page |
| `main.css` | Stack `filter_horizontal` below `md`, with up/down arrows | Django's `responsive.css` does this, but loading it would fight Bootstrap everywhere else |
| `jazzmin/includes/horizontal_tabs.html` | `flex-nowrap flex-sm-wrap overflow-x-auto` | Error badges pushed tabs onto a second row |
| `main.css` | Logical padding and an RTL caret for plain selects; Tom Select RTL padding | Carets overlapped the text in Arabic |
| `registration/base.html` | `img-fluid` on the login logos | 427px logo overflowed at 375 |
| `admin/index.html` | Recent actions time stacks above the title on `xs` | The timestamp squeezed titles to a couple of words per line |
| `tests/utils.py` | Top-menu parser skips icon-only buttons | The fold-out dropdown isn't a menu entry |
| `tests/test_app/.../reset.py` | Seed log entries, history, a deleted review and edge-case records; clear history tables | History pages, Recent actions and overflow cases were empty in the demo |
| `tests/test_app/library/settings.py` | `site_brand="Library"`; corrected comments | Sidebar read "Django administration" |
| `admin/base.html` | Page title and breadcrumbs share a row from `lg`, not `sm` | Both columns squeezed to half width on tablets and phones in landscape |
| `main.css` | Below `lg`: breadcrumb `line-height: inherit` and the last crumb hidden. Below `sm`: a smaller page title, and related-widget selects take a full row with their icons underneath | Detail forms were cramped on phones: the title repeated the last crumb, and selects were crushed beside their icons |
| `main.css` | No bottom margin on Django's date/time `<p>` wrappers | Split date and time fields had uneven gaps |
| `tests/test_app/library/loans/models.py`, `factories.py` | Loan duration counts forward from the start; varied loan starts | Durations were negative in the demo |
| `tests/screenshots.py` | Playwright script: every page at desktop, tablet and mobile in light and dark, plus a device-frame product shot per colour scheme and the dashboard in every theme | Docs screenshots were stale and covered only desktop light |
| `admin_doc/*_index.html` | Library/app/namespace pickers become horizontal tabs above the content (wrap from `sm`, scroll below), without `<h6>` wrappers | The side column crushed content to a few words per line on phones, and labels overlapped |
| `admin_doc/model_detail.html` | `table-responsive` around the field and method tables | Columns were clipped on phones |
| `admin_doc/bookmarklets.html` | Page title | The page had none |
| `admin_doc/template_detail.html` | Extends `admin_doc/base_docs.html` | It extended `admin/base_site.html`, so its content block never rendered and the page was blank |
| `pyproject.toml`, `uv.lock` | `docutils` dev dependency | The admin docs pages only showed "install docutils" in the demo and tests |
| `tests/test_admin_views.py` | Views-detail test uses `AdminSite.index`, the name admindocs actually lists | With docutils installed, the old name redirected |
| `README.md`, `docs/*.md`, `docs/img/` | Images point at `assets.shipit.ltd/django-jazzmin/`; `docs/img/` removed; the theme section is a light/dark table of the dashboard in all 26 themes (46 shots, dark Bootswatch themes are dark only); retake steps in `development.md` | Screenshots now cover every page, size and theme, too many to keep in the repo |

Not changed:
- **Third-party pages** (within-reason policy):
  - simple-history's table has no scroll wrapper.
  - reversion's recover page has no heading and Django-style breadcrumbs.
  - Filer's toolbar is untidy.
- **Related modal:** it has no backdrop, which `related-modal.js` sets deliberately.
- **Recent actions in a narrow desktop column:** titles still break mid-word, as before this change.
- **Desktop search boxes:** at 1440px, with the top menu inline, they shrink to their 7rem minimum and placeholders truncate.
- **Admin docs template page:** its `<h2>` repeats the page title at a similar size, the same as Django's own markup.
- **Tabular inline textareas:** they keep Django's 10-row height, so inline rows are tall at every width.

Screenshots are hosted outside the repo at `assets.shipit.ltd/django-jazzmin/` (a private S3 bucket behind CloudFront in the shipit infrastructure repo, one prefix per project), so the package doesn't carry 25 MB of PNGs. They're cached for a day, so a re-upload at the same paths shows within 24 hours unless CloudFront is invalidated.

## Docs review and gallery

Every docs page was checked against the code after the typed settings and AdminLTE 4 work. The screenshots are shown
as HTML thumbnail tables, which GitHub, GitHub Pages (Jekyll) and Read the Docs (MkDocs) all render the same way, and
a `<picture>` element switches the product shot to dark for readers in dark mode.

```mermaid
flowchart LR
    S[tests/screenshots.py] --> F[Full PNGs]
    S --> T[640px JPEG thumbnails]
    F & T --> B[(assets.shipit.ltd)]
    B --> R[README: product shot + 9 highlights]
    B --> I[docs/index.md: same]
    B --> G[docs/screenshots.md: every page, links to all 6 variants]
    B --> U[ui_customisation.md: 26 themes, light and dark]
```

| File | Change | Reason |
| --- | --- | --- |
| `docs/screenshots.md`, `mkdocs.yml` | New gallery page: every page as a thumbnail linking to light and dark at all three sizes, plus phone rows | 220 images is too many to show inline; one cell per page keeps it browsable |
| `README.md`, `docs/index.md` | Product shot (light/dark via `<picture>`), a 3×3 highlights grid and a link to the gallery | Replaces a long list of full-size images |
| `docs/ui_customisation.md` | Theme table as HTML thumbnails with Bootswatch links; the duplicate theme list is gone; `quartz` removed (not in `THEMES`); `blue` removed from colours; `button_classes` and ignored tweaks documented | Accuracy, and markdown images can't be sized for GitHub |
| `docs/configuration.md` | `side_menu`, W003/W004, Font Awesome 7, a working `submit_line.html` example | Missing or wrong after the typed settings work |
| `docs/menus.md`, `third_party_apps.md`, `upgrading.md` | Menu function gets only the request; import-export and filer templates mentioned; `sidebar_fixed` triggers W002 | Didn't match the code |
| `README.md`, `docs/index.md`, `development.md`, `bugs_and_features.md` | Stale status note removed, demo needs `manage.py reset`, translation steps fixed, AdminLTE 4 links, typos | Wrong or out of date |
| `tests/screenshots.py` | JPEG thumbnails under `thumbs/` | A gallery of full PNGs weighed 4–7 MB per page |
| `README.md`, `docs/index.md` | Light and dark product shots up top, ten feature highlights (thumbnail, one line, link to the docs) and a strip of six themes | People choose on visuals; each highlight leads to the page that explains it |
| `docs/configuration.md`, `menus.md`, `third_party_apps.md` | Full-size images swapped for thumbnails linking to full size; menus and third-party pages get small grids | Lighter pages, and those pages had no pictures |
| `docs/css/extra.css`, `mkdocs.yml`, `docs/_config.yml` | Let table cells wrap on Read the Docs; Jekyll skips the CSS folder | The readthedocs theme keeps cells on one line, which pushed the second column off the page |
| `pyproject.toml` | Description says AdminLTE 4 | Said AdminLTE 3 (shows on PyPI) |

Duplication or extraction candidates noticed but not acted on:
- `#result_list` and `.tabular` now share an input min-width rule. Django's own `forms.css` sizes these per widget, so a shared "table input" class could replace both if a third table appears.
- The `filter_horizontal` stacking block copies Django's `responsive.css`. If jazzmin ever loads Django's responsive styles selectively, it can go.
