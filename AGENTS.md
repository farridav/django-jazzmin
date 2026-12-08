# Agent rules for django-jazzmin

These are commitments made publicly to jazzmin's users (see #691 and
[how we handle issues](docs/bugs_and_features.md#how-we-handle-issues)). Follow them on every issue and pull request.

## Issues

- Reproduce reported problems yourself, in the test app against `main`. Never ask a reporter to re-test or confirm.
- Every issue ends one of three ways, and no other:
  - **Fixed**: closed as completed, with a link to the PR or commit that fixed it.
  - **Confirmed**: reproduced on `main`, labelled `confirmed`, left open for the next round of fixes.
  - **Won't fix**: closed as not planned, labelled `wontfix`, with the reason written on the issue.
- `wontfix` is only for work that is genuinely out of scope, usually a third-party app where a fix needs heavy changes
  that add weight for everyone who doesn't use it. "Nobody has written a fix" or "it's another project's templates" is
  not a reason on its own. Check what jazzmin's own templates and CSS contribute first.
- If you can't reproduce something, say what you tried, ask for what's missing and label it `needs-info`. Leave it open.
- Don't close issues in bulk to cut the count. Each closure needs its own fix link or reason.
- If someone says their issue was closed without one of these outcomes, reopen it.

## Third-party apps

- A third-party app is supported until it proves too hard, not ruled out up front.
- "Too hard" means tried in the test app, with the reason written down on the issue and in
  [third-party apps](docs/third_party_apps.md).
- Prefer small template block overrides or CSS over copying another package's templates into jazzmin.

## Public comments

- Anything posted to GitHub (comments, closures, labels, releases) needs the maintainer's approval first.
