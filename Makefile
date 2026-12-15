CYAN ?= \033[0;36m
COFF ?= \033[0m

.PHONY: deps lint check messages test test_browser help test_app test_user build version
.EXPORT_ALL_VARIABLES:

.DEFAULT: help
help: ## Display help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "$(CYAN)%-30s$(COFF) %s\n", $$1, $$2}'

deps: ## Install dependencies
	@printf "$(CYAN)Updating python deps$(COFF)\n"
	pip3 install -U pip uv
	uv sync --all-groups

lint: ## Lint the code
	@printf "$(CYAN)Auto-formatting with ruff$(COFF)\n"
	uv run ruff format jazzmin tests
	uv run ruff check jazzmin tests --fix

check: ## Check code quality
	@printf "$(CYAN)Running static code analysis$(COFF)\n"
	uv run ruff format --check jazzmin tests
	uv run ruff check jazzmin tests
	uv run mypy jazzmin tests

messages: ## Compile translations (.po to .mo)
	uv run python -c "import pathlib, polib; [polib.pofile(str(p)).save_as_mofile(str(p.with_suffix('.mo'))) for p in pathlib.Path('jazzmin/locale').glob('*/LC_MESSAGES/django.po')]"

test: ## Run the test suite
	@printf "$(CYAN)Running test suite$(COFF)\n"
	uv run pytest

test_browser: ## Run the browser smoke tests (installs Chromium on first run)
	@printf "$(CYAN)Running browser tests$(COFF)\n"
	uv run playwright install chromium
	uv run pytest -m browser --no-cov

test_app: ## Run the test app
	@printf "$(CYAN)Running test app$(COFF)\n"
	uv run python tests/test_app/manage.py migrate
	uv run python tests/test_app/manage.py runserver_plus

test_user: ## Make the test user
	uv run python tests/test_app/manage.py shell -c "from django.contrib.auth.models import User; User.objects.create_superuser('test@test.com', password='test')"

build: ## Build the package
	uv build --no-sources

version: ## Set version (e.g. make version VERSION=3.0.3)
	@if [ -z "$(VERSION)" ]; then echo "Usage: make version VERSION=x.y.z"; exit 1; fi
	uv version $(VERSION) --frozen

download_bootswatch_css: ## Download the Bootswatch CSS and source map files
	for theme in brite cerulean cosmo cyborg darkly flatly journal litera lumen lux materia minty morph pulse quartz sandstone simplex sketchy slate solar spacelab superhero united vapor yeti zephyr; do \
		mkdir -p jazzmin/static/vendor/bootswatch/$${theme}; \
		curl -s https://bootswatch.com/5/$${theme}/bootstrap.min.css -o jazzmin/static/vendor/bootswatch/$${theme}/bootstrap.min.css; \
		curl -s https://bootswatch.com/5/$${theme}/bootstrap.min.css.map -o jazzmin/static/vendor/bootswatch/$${theme}/bootstrap.min.css.map; \
		curl -s https://bootswatch.com/5/$${theme}/bootstrap.rtl.min.css -o jazzmin/static/vendor/bootswatch/$${theme}/bootstrap.rtl.min.css; \
		curl -s https://bootswatch.com/5/$${theme}/bootstrap.rtl.min.css.map -o jazzmin/static/vendor/bootswatch/$${theme}/bootstrap.rtl.min.css.map; \
	done