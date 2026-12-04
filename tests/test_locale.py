import re
from collections.abc import Iterable
from pathlib import Path

import polib
import pytest

import jazzmin

PO_FILES = sorted((Path(jazzmin.__file__).parent / "locale").glob("*/LC_MESSAGES/django.po"))
PLACEHOLDER = re.compile(r"%\(\w+\)[sd]|%[sd]")


def newline_ends(text: str) -> tuple[bool, bool]:
    return text.startswith("\n"), text.endswith("\n")


def translations(entries: Iterable[polib.POEntry | polib.MOEntry]) -> dict[tuple[str | None, str], str]:
    return {(e.msgctxt, e.msgid): e.msgstr for e in entries if not e.msgid_plural}


@pytest.mark.parametrize("po_path", PO_FILES, ids=lambda p: p.parts[-3])
def test_translations_compile(po_path: Path) -> None:
    """
    Each translation would pass msgfmt, and ships an up to date .mo file (Django only reads the .mo)
    """
    po = polib.pofile(str(po_path))
    translated = po.translated_entries()
    problems = []

    for entry in translated:
        known_placeholders = set(PLACEHOLDER.findall(entry.msgid + entry.msgid_plural))
        for msgstr in list(entry.msgstr_plural.values()) or [entry.msgstr]:
            # msgfmt rejects entries whose msgid and msgstr disagree on leading/trailing newlines (#505)
            if newline_ends(entry.msgid) != newline_ends(msgstr):
                problems.append(f"newlines differ: {entry.msgid!r}")
            # A placeholder the source string doesn't provide raises KeyError when rendered
            if "python-format" in entry.flags and not set(PLACEHOLDER.findall(msgstr)) <= known_placeholders:
                problems.append(f"unknown placeholder: {entry.msgid!r}")

    mo_path = po_path.with_suffix(".mo")
    if not mo_path.exists():
        problems.append("no .mo file, run make messages")
    elif translations(polib.mofile(str(mo_path))) != translations(translated):
        problems.append(".mo is out of date with .po, run make messages")

    assert not problems
