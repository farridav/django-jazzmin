"""Bootstrap 4 markup that Bootstrap 5 dropped must not creep back into our templates or scripts."""

import re
from pathlib import Path

import pytest

import jazzmin

PACKAGE_DIR = Path(jazzmin.__file__).parent
SOURCES = {
    str(f.relative_to(PACKAGE_DIR)): f.read_text()
    for f in [*(PACKAGE_DIR / "templates").rglob("*.html"), *(PACKAGE_DIR / "static" / "jazzmin").rglob("*.js")]
}

DEPRECATED = {
    "input-group-append/prepend": r"input-group-(append|prepend)",
    "btn-block, use w-100 or d-grid": r"\bbtn-block\b",
    "float-left/right, use float-start/end": r"\bfloat-(left|right)\b(?!-)",
    "close button, use btn-close": r'class="(?:[^"]*\s)?close[\s"]',
    "data-dismiss, use data-bs-dismiss": r"\bdata-dismiss=",
    # django-filer brings its own data-toggle="filer-dropdown" plugin
    "data-toggle, use data-bs-toggle": r'\bdata-toggle="(?!filer-dropdown)',
}


@pytest.mark.parametrize("pattern", DEPRECATED.values(), ids=DEPRECATED.keys())
def test_no_bootstrap4_markup(pattern: str) -> None:
    offenders = sorted(name for name, text in SOURCES.items() if re.search(pattern, text))

    assert not offenders
