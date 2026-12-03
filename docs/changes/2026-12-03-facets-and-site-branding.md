# Facet counts and per-site branding

Django 5's facet counts already flowed into our filter dropdowns (each choice's `display` carries the count), but there was no way to switch them on. Separately, branding defaults always came from the site named `admin`.

```mermaid
flowchart LR
    Q["?_facets=True"] --> CL[ChangeList.add_facets] --> D["choice.display = 'Active (3)'"] --> F[filter dropdown]
    T["Show / Hide counts link"] --> Q
    R["request.current_app"] --> S[serving AdminSite] --> B[site_title / site_header / site_brand defaults]
```

| File | Change | Reason |
| --- | --- | --- |
| `templates/admin/search_form.html` | "Show counts" / "Hide counts" and "Clear all filters" links, as Django's own change list has | Counts were only reachable by editing the URL (#607) |
| `templatetags/jazzmin.py` | Branding defaults come from the admin site serving the request | A second admin site showed the first one's title and header (#461) |

Noticed, not acted on:

- `show_facets = ShowFacets.ALWAYS` on a ModelAdmin already worked and needs nothing from us.
