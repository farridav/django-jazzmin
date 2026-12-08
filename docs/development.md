# Development

## Installation

This project manages dependencies using [uv](https://docs.astral.sh/uv/)

Ensure you have uv installed (see [uv installation docs](https://docs.astral.sh/uv/getting-started/installation/))

Then get setup:

    git clone git@github.com:farridav/django-jazzmin.git
    cd django-jazzmin
    make deps

## Running the test project

Set up the database tables

    uv run python tests/test_app/manage.py migrate

Generate test data and the test user (`test@test.com` / `test`)

    uv run python tests/test_app/manage.py reset

Run development server (with werkzeug debugger)

    uv run python tests/test_app/manage.py runserver_plus

Or use the Makefile, which runs `migrate` and `runserver_plus` for you:

    make test_app

## The live demo

The demo at <https://django-jazzmin-test.onrender.com> is a Render web service that deploys `main` on every commit.
Render sets `RENDER`, which turns `DEBUG` off in the test app's settings and serves static files through WhiteNoise
with hashed names, so browsers never mix a new page with old CSS. Its settings, with Root Directory left blank:

- Build command: `pip install uv && uv sync --frozen && uv run python tests/test_app/manage.py collectstatic --noinput`
- Start command: `uv run python tests/test_app/manage.py migrate && uv run python tests/test_app/manage.py reset && uv run --with gunicorn gunicorn --chdir tests/test_app library.wsgi --bind 0.0.0.0:$PORT`

The start command reseeds the data, so it resets whenever the free tier wakes the demo up.

## Running the tests

Tests are run via GitHub Actions on any pull request into `main`, and are written for use with the [pytest](https://docs.pytest.org/en/latest/)
framework, we should have good enough tests for you to base your own off of, though where we are lacking, feel free to contribute,
but keep it clean, concise and simple, leave the magic to the wizards.

Run the test suite with `make test` or target an individual test
with `uv run pytest -k my_test_name`

Browser smoke tests live in `tests/browser`. They drive Chromium with [Playwright](https://playwright.dev/python/)
against a live server, and catch the CSS and JavaScript breakage the rest of the suite can't see. They're left out of
`make test`; run them with `make test_browser`, or add `--headed` to watch.

## Screenshots

The docs screenshots live at `https://assets.shipit.ltd/django-jazzmin/<theme>/<size>/<page>.png` (light or dark;
desktop, tablet or mobile), not in the repo. To retake them, run the test app with `related_modal_active` and
`show_ui_builder` on, reseed it with `manage.py reset`, then:

    uv run python tests/screenshots.py http://127.0.0.1:8000 build/screenshots

That writes every page in both themes at all three sizes, plus `product_light.png` and `product_dark.png` showing one
page per device. A maintainer uploads them.

## Contribution guidelines

Pull requests are welcome, but if you've found a bug, [raising an issue](./bugs_and_features.md#reporting-bugs) is
usually quicker: we reproduce, fix and test it as we go. For a pull request:

- Fork the project
- Make a pull request against this repository's `main` branch
- Link the issue it fixes; see [how we handle issues](./bugs_and_features.md#how-we-handle-issues)
- Include tests unless it's a trivial change
- Run `make lint` and `make check` before pushing, CI runs `make check`
- Add a screenshot if you're proposing UI changes
- Demonstrate the change within the `test_app` if possible
- No breaking changes please

## Coding guidelines

- autoformat your code with `make lint` (uses [ruff](https://docs.astral.sh/ruff/)), and type-check with `make check` (also runs mypy)
- When fixing something display related, please bear the following in mind:
  - Try fixing the problem using HTML, else CSS, else JS
  - Try removing code, else changing code, else adding code

## Serving documentation locally

You can serve the docs locally using `mkdocs serve -a localhost:8001` and visiting [http://localhost:8001](http://localhost:8001)

## Translations

Working with translations in jazzmin is a bit unorthodox, as we are overriding Django's templates, so it looks like we have a lot of strings that need translating,
but in fact they already have translation strings in Django, here's the process for dealing with translations, though we recommend not adding new strings that need
translating if possible, and use suitable iconography instead (See [Font Awesome free icons](https://fontawesome.com/search?ic=free)),
or use a string that is already translated upstream in Django.

### Adding a new language

1. `cd jazzmin`
2. Add the desired language directory, e.g. `mkdir -p locale/de/LC_MESSAGES`
3. Run `django-admin makemessages -l de`
4. `cd ..`
5. Run `uv run ./cli.py locales --prune de` to remove the Django provided strings
6. Go through the strings in the locale file, any that are not genuinely new strings introduced by jazzmin, find them in the codebase, and try making them match the ones provided in djangos admin/admin docs translation files
   - [Django admin docs translations example for German language](https://raw.githubusercontent.com/django/django/main/django/contrib/admin/locale/de/LC_MESSAGES/django.po)

Once you have finished, run `makemessages` again, until the file contains ONLY unique strings to jazzmin, there should only be a handful.

Finally, run `make messages` to compile the `.po` files into `.mo` files.
