# Signed releases

- Releases are signed, so PyPI can show which commit and workflow built each file. This starts with the first release after this change; earlier versions stay unsigned.
- The release job has no PyPI token. PyPI trusts `release.yml` running in the `pypi` environment instead.
- Every action is pinned to a full commit, and Dependabot proposes updates monthly.
- Test PyPI is no longer used. Pull requests and merges still build the package, but nothing is uploaded until a release.

```mermaid
flowchart LR
    subgraph Before
        A[Publish draft release] --> B[Build, with a pip cache] --> C[uv publish with PYPI_TOKEN] --> D[PyPI, unsigned]
    end
    subgraph After
        E[Publish draft release] --> F[Build job, no cache or publishing rights] --> G[Publish job gets a short-lived identity] --> H[Sign and upload] --> I[PyPI, with provenance]
    end
```

| File | Change | Reason |
| --- | --- | --- |
| `.github/workflows/release.yml` | Build in one job without a cache, then publish from a second with `pypa/gh-action-pypi-publish` in the `pypi` environment | It signs each file and needs no stored token, and the build tools never run with permission to publish |
| `.github/workflows/build.yml`, `pre-release.yml` | Read-only token by default, actions pinned | The repository default is a write token, and a tag can be moved to different code |
| `.github/workflows/pre-release.yml` | Build the package and update the release draft, with no upload | Pull requests were uploading alphas from a step called "Dry Run", and the uploads needed a stored token |
| `.github/dependabot.yml` | Monthly, grouped action updates | Keeps the pins current |
| `Makefile` | Remove `publish`, `publish-test`, `publish-test-only` and `version-prerelease` | Uploading with a token skips the signing, and nothing uses Test PyPI |
| `pyproject.toml` | Remove the Test PyPI index | Nothing uses it |

## Before the next release

1. In the project's publishing settings on PyPI, add a GitHub publisher: owner `farridav`, repository `django-jazzmin`, workflow `release.yml`, environment `pypi`. Without it the upload fails.
2. After the release, check both files are signed. This gives 200 for each, or 404 if it isn't: `curl -s -o /dev/null -w "%{http_code}\n" https://pypi.org/integrity/django-jazzmin/<version>/<filename>/provenance`
3. Then revoke the old token on PyPI, and delete the `PYPI_TOKEN` and `TEST_PYPI_TOKEN` secrets.

## Not acted on

- The build backend, hatchling, isn't pinned. A compromised version couldn't publish by itself, but could still alter the files that get signed.
- `build.yml` installs uv with pip, while the other workflows use `setup-uv`.
