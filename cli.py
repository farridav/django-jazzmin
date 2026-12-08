#!/usr/bin/env python3

import os
import subprocess

import click
import django
import polib

THIS_DIR = os.path.dirname(__file__)
LOCALE_DIR = os.path.join(THIS_DIR, "jazzmin", "locale")
LOCALES = os.listdir(LOCALE_DIR)
DJANGO_PATH = django.__path__[0]


@click.group()
def main():
    pass


@main.command()
@click.option("--prune", type=click.Choice(LOCALES), help="locale to prune", required=True)
def locales(prune: str):
    """
    Remove obsolete strings, and those Django already translates for this language

    e.g - ./cli.py locales --prune de
    """
    our_po = polib.pofile(os.path.join(LOCALE_DIR, prune, "LC_MESSAGES", "django.po"))
    # Only strings Django actually translates for this language; English msgids alone would drop gaps in its catalogues
    django_translated = {
        (x.msgctxt, x.msgid)
        for app in ("admin", "admindocs")
        if os.path.isfile(
            path := os.path.join(DJANGO_PATH, "contrib", app, "locale", prune, "LC_MESSAGES", "django.po")
        )
        for x in polib.pofile(path)
        if x.translated()
    }
    new_po = polib.POFile()
    new_po.metadata = our_po.metadata
    for po in our_po:
        # makemessages marks strings jazzmin no longer uses as obsolete
        if not po.obsolete and (po.msgctxt, po.msgid) not in django_translated:
            new_po.append(po)

    new_po.save(os.path.join(LOCALE_DIR, prune, "LC_MESSAGES", "django.po"))


@main.command()
def templates():
    """
    Generate diffs/patch files for all the templates we override, useful for seeing whats changed

    ./cli.py templates --diff
    """
    diffs = os.path.join(THIS_DIR, "diffs")
    templates = {
        os.path.join(THIS_DIR, "jazzmin", "templates", "admin"): os.path.join(
            DJANGO_PATH, "contrib", "admin", "templates", "admin"
        ),
        os.path.join(THIS_DIR, "jazzmin", "templates", "admin_doc"): os.path.join(
            DJANGO_PATH, "contrib", "admindocs", "templates", "admin_doc"
        ),
    }

    for jazzmin_dir, django_dir in templates.items():
        for template in [os.path.join(dp, f) for dp, dn, filenames in os.walk(jazzmin_dir) for f in filenames]:
            original = template.replace(jazzmin_dir, django_dir)
            if os.path.isfile(original):
                result = subprocess.run(
                    ["diff", "-u", "-w", "--suppress-common-lines", original, template],
                    stdout=subprocess.PIPE,
                )
                out_file = template.replace(jazzmin_dir, diffs) + ".patch"
                os.makedirs(os.path.dirname(out_file), exist_ok=True)

                with open(out_file, "wb+") as fp:
                    fp.write(result.stdout)


if __name__ == "__main__":
    main()
