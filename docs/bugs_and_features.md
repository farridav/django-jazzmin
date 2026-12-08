# Bugs & Features

## Asking questions

For "how do I…" questions, ask in [Discussions](https://github.com/farridav/django-jazzmin/discussions) under Q&A.
Ideas you'd like to talk through before raising an issue go there too.

## Reporting bugs

[Raise an issue](https://github.com/farridav/django-jazzmin/issues) with what you expected, what happened, and your
jazzmin, Django and Python versions. A screenshot helps for anything visual. If it involves another package, say which
one and which version.

That's all we need. Reproducing it is our job.

If you need a workaround before the fix is released, `custom_css` and `custom_js` (see [configuration](./configuration.md))
let you patch it in your own project.

## How we handle issues

Every issue ends up one of three ways:

- **Fixed.** Closed with a link to the change that fixed it.
- **Confirmed** (`confirmed`). We've reproduced it on the latest release. It stays open and goes into the next round of
  fixes.
- **Won't fix** (`wontfix`). Closed as not planned, with the reason written on the issue.

We reproduce issues ourselves in the test app against `main`, rather than asking you to re-test. If we can't reproduce
something, we'll say what we tried and ask for whatever's missing. Those issues are labelled `needs-info` and stay open
until we can reproduce them.

`wontfix` is for things that are genuinely out of scope. Mostly that means a fix for a third-party package that would
need heavy changes and add weight for everyone who doesn't use it (see [third-party apps](./third_party_apps.md)). "Nobody has written a fix
yet" isn't a reason to close an issue.

If you think an issue was closed without one of these, say so on it and we'll reopen it.

## Features

We welcome new features, here is a list of guidelines to consider:

1. Avoid writing too much CSS (We have CSS frameworks that we make use of, namely AdminLTE & Bootstrap)
2. Look for components in AdminLTE first, we try to keep in line with that, failing that, bootstrap has a lot to offer
3. Ensure that new features are *off* by default
4. Ensure that new features are well documented
    i) Add a section to [configuration.md](./configuration.md) if necessary
    ii) Add the new feature into the embedded test_app
5. Ensure that all configuration is optional
6. Ensure that any new strings are translated (but ideally try to use icons, or fallback on the comprehensive translations from Django)

When making changes, see if you can achieve your goal by removing code, failing that, try changing code, failing that, add new code

We prefer to use HTML first, failing that, use CSS, failing that, use JavaScript (This approach helps with maintainability)

Some useful links for feature development:

- [https://adminlte.io/themes/v4/](https://adminlte.io/themes/v4/)
- [https://adminlte.io/docs/](https://adminlte.io/docs/)
- [Font Awesome free icons](https://fontawesome.com/search?ic=free)
- [https://getbootstrap.com/docs/5.3/getting-started/introduction/](https://getbootstrap.com/docs/5.3/getting-started/introduction/)
