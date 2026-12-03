# Fixes from the issue sweep and code audit

Bugs confirmed while triaging the needs-repro backlog, plus low-severity hardening from a security review of main. Nothing here was exploitable with Django's own widgets and trusted settings; the hardening stops it becoming so.

```mermaid
flowchart LR
    subgraph before[Before]
        CL1[change_list.html] --> F1[inline copy of search form<br/>stray quote in input]
        SF1[search_form.html] -.unused.-> X1[ ]
        P1[pagination.html] --> T1[jazzmin_paginator_number<br/>f-strings + mark_safe]
        H1[location.hash] --> S1[built into selector<br/>encoded, never matches unicode ids]
    end
    subgraph after[After]
        CL2[change_list.html] --> SF2["{% search_form cl %}"]
        P2[pagination.html<br/>Bootstrap markup] --> T2[jazzmin_page_url]
        H2[location.hash] --> D2[currentHash: decode + CSS.escape] --> S2[selector]
    end
```

| File | Change | Reason |
| --- | --- | --- |
| `templates/admin/change_list.html`, `search_form.html` | Use Django's `{% search_form cl %}`; drop the inline copy | Two copies of one form; the live one had a missing quote |
| `templatetags/jazzmin.py` | `get_jazzmin_ui_tweaks` reads `context.request` too | Inclusion tags get a fresh context that keeps request only as an attribute |
| `templates/admin/change_list.html`, `js/change_list.js` | `filter_input_length` via `json_script`, only when set | DEBUG noise when unset (#580); values were written raw into a script |
| `utils.py` | `get_view_permissions` matches `view_`/`change_` prefixes exactly | Change-only users got no top/user menu links |
| `utils.py`, `settings.py` | `capfirst` instead of `.title()` for menu names | Respect `verbose_name_plural` (#609), as Django does |
| `templates/admin/base.html` | Side menu links honour `new_window` | Top and user menus already did (#421) |
| `templates/admin/edit_inline/{stacked,tabular}.html` | Strip `collapse` from inline classes | Bootstrap hid inlines with `classes = ["collapse"]` (#370); fieldsets already strip it |
| `js/change_form.js` | Decode and escape the URL hash once; carousel reads `data-bs-target` | Non-ASCII tab names never reopened from the URL (#357); a crafted hash broke the tabs; carousel still read the Bootstrap 4 attribute |
| `js/change_form.js` | Add-row link uses `btn-outline-secondary`, not `btn-default float-end` | `btn-default` doesn't exist in Bootstrap 5 (#462) |
| `js/main.js` | Sidebar cookie uses `max-age`; drop the `pushmenu` selector | Expiry maths multiplied a string (NaN); pushmenu is AdminLTE 3 |
| `js/related-modal.js` | Build the iframe and title as elements; drop an always-true branch and an unused variable | Link attributes were concatenated into HTML |
| `templatetags/jazzmin.py`, `templates/admin/pagination.html` | Pagination markup moves into the template; the tag only builds the query string | f-string HTML and `mark_safe` in Python |
| `templatetags/jazzmin.py` | `action_message_to_list` returns message dicts for plain text; shows the inline name on changes | Plain-text history messages rendered blank |
| `templates/jazzmin/widgets/select.html` | `escapejs` the widget id | Template value inside a script |
| `templates/admin/popup_response.html`, `jazzmin/includes/related_modal.html` | Deleted | Django's own is identical bar a JSON fallback for old Django; the include was unused |
| `docs/upgrading.md` | Menu name casing, moved templates | Visible changes for people who override templates |

Noticed, not acted on:

- `action_message_to_list` re-implements `LogEntry.get_change_message()` to add icons; a slimmer version could wrap Django's for the text.
- `|cut:"collapse"` is now in three templates. A shared rule would do if a fourth appears.
- `copyright` is rendered with autoescape off. Settings are trusted and people put links in it, so it stays, but it is worth documenting as HTML.
- The audit's dead-code list (AdminLTE 3 classes, unreachable top-level tags in child templates, the filer and import-export template copies, the `debug` filter) is a separate cleanup.
