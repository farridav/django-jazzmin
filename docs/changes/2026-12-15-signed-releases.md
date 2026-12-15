# Signed releases

- Releases are signed, so PyPI can show which commit and workflow built each file. This starts with the first release after this change; earlier versions stay unsigned.
- The release job has no PyPI token. PyPI trusts `release.yml` running in the `pypi` environment instead.
- Every action is pinned to a full commit, and Dependabot proposes updates monthly.
- Pull requests build the package but no longer upload it to Test PyPI.

```mermaid
flowchart LR
    subgraph Before
        A[Publish draft release] --> B[Build, with a pip cache] --> C[uv publish with PYPI_TOKEN] --> D[PyPI, unsigned]
    end
    subgraph After
        E[Publish draft release] --> F[Build, no cache] --> G[Short-lived identity from GitHub] --> H[Sign and upload] --> I[PyPI, with provenance]
    end
```

| File | Change | Reason |
| --- | --- | --- |
| `.github/workflows/release.yml` | Publish with `pypa/gh-action-pypi-publish` from the `pypi` environment, build without a cache | It signs each file, needs no stored token, and nothing cached by another workflow can reach a release |
| `.github/workflows/build.yml`, `pre-release.yml` | Read-only token by default, actions pinned | The repository default is a write token, and a tag can be moved to different code |
| `.github/workflows/pre-release.yml` | Only `main` uploads to Test PyPI, a failed upload fails the run, and the release draft waits for the build rather than the upload | The "Dry Run" step on pull requests really uploaded, and `\|\| true` hid failures. The draft still updates if Test PyPI is down |
| `.github/dependabot.yml` | Monthly, grouped action updates | Keeps the pins current |
| `Makefile` | Remove `publish` | Uploading with a token skips the signing |

## Before the next release

1. In the project's publishing settings on PyPI, add a GitHub publisher: owner `farridav`, repository `django-jazzmin`, workflow `release.yml`, environment `pypi`. Without it the upload fails.
2. After the release, check both files are signed. This gives 200 for each, or 404 if it isn't: `curl -s -o /dev/null -w "%{http_code}\n" https://pypi.org/integrity/django-jazzmin/<version>/<filename>/provenance`
3. Then revoke the old token on PyPI and delete the `PYPI_TOKEN` secret.

## Not acted on

- Test PyPI still uses `TEST_PYPI_TOKEN`. Trusted publishing there needs its own publisher on test.pypi.org.
- The release builds and publishes in one job, so the build backend runs with permission to request a publishing identity. Splitting it into a build job and a publish job would close that.
- `build.yml` and `pre-release.yml` install uv with pip, while the release uses `setup-uv`.
