"""
Screenshot every admin page for the docs, at desktop, tablet and mobile sizes, in light and dark.

Run the demo first (`make test_app`, then `manage.py reset`), with `related_modal_active` and `show_ui_builder` on
so the modal and customiser shots have something to show, then:

    uv run python tests/screenshots.py [base_url] [out_dir]

Images land in `<out_dir>/<theme>/<size>/<name>.png`, plus `product_<theme>.png` showing one shot per device,
`themes/<bootswatch theme>_<mode>.png`, and JPEG thumbnails of them all under `thumbs/`.
"""

import base64
import sys
from collections.abc import Callable
from pathlib import Path

from PIL import Image
from playwright.sync_api import Browser, Page, sync_playwright

from jazzmin.settings import DARK_THEMES
from jazzmin.settings import THEMES as BOOTSWATCH_THEMES

BASE_URL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
OUT_DIR = Path(sys.argv[2] if len(sys.argv) > 2 else "build/screenshots")
USERNAME, PASSWORD = "test@test.com", "test"

SIZES = {
    "desktop": {"viewport": {"width": 1440, "height": 900}, "device_scale_factor": 1},
    "tablet": {
        "viewport": {"width": 768, "height": 1024},
        "device_scale_factor": 2,
        "is_mobile": True,
        "has_touch": True,
    },
    "mobile": {
        "viewport": {"width": 390, "height": 844},
        "device_scale_factor": 2,
        "is_mobile": True,
        "has_touch": True,
    },
}
THEMES = ("light", "dark")

# Headless Linux has no system UI font, so system-ui falls back to DejaVu Sans, which is far wider than what visitors
# see. Arial (Liberation Sans on Linux) is close enough to Segoe UI and Helvetica to show sizes as visitors see them.
SYSTEM_FONT = """document.addEventListener("DOMContentLoaded", () => {
    const style = document.createElement("style")
    style.textContent = ":root { --bs-font-sans-serif: Arial, sans-serif }"
    document.head.append(style)
})"""


def first(view: str = "change", then: Callable[[Page], None] | None = None) -> Callable[[Page], None]:
    """Open the first object in the change list at one of its views (change, history, delete)"""

    def action(page: Page) -> None:
        href = str(page.locator("#result_list tbody a").first.get_attribute("href"))
        page.goto(BASE_URL + href.replace("/change/", f"/{view}/"))
        if then:
            then(page)

    return action


def tab(name: str) -> Callable[[Page], None]:
    return lambda page: page.locator("#jazzy-tabs a", has_text=name).click()


def submit_empty(page: Page) -> None:
    page.locator("[name=_save]").first.click()
    page.wait_for_load_state()


def open_dropdown(selector: str) -> Callable[[Page], None]:
    return lambda page: page.locator(selector).first.click()


def related_modal(page: Page) -> None:
    page.locator("#add_id_library").click()
    page.frame_locator("iframe.related-iframe").locator("#id_name").wait_for()


# name: (path, optional changeform layout cookie, optional action once loaded)
PAGES: dict[str, tuple[str, str | None, Callable[[Page], None] | None]] = {
    "dashboard": ("/en/admin/", None, None),
    "app_index": ("/en/admin/books/", None, None),
    "list_view": ("/en/admin/books/book/", None, None),
    "list_filters": ("/en/admin/loans/bookloan/", None, None),
    "detail_view": ("/en/admin/loans/bookloan/", None, first()),
    "changeform_horizontal_tabs": ("/en/admin/books/book/", "horizontal_tabs", first()),
    "changeform_vertical_tabs": ("/en/admin/books/book/", "vertical_tabs", first()),
    "changeform_collapsible": ("/en/admin/books/book/", "collapsible", first()),
    "changeform_single": ("/en/admin/books/book/", "single", first()),
    "form_errors": ("/en/admin/books/book/add/", None, submit_empty),
    "inline_stacked": ("/en/admin/books/book/", "horizontal_tabs", first(then=tab("Book loans"))),
    "inline_tabular": ("/en/admin/books/author/", "horizontal_tabs", first(then=tab("Books"))),
    "filter_horizontal": ("/en/admin/auth/group/add/", None, None),
    "related_modal_bootstrap": ("/en/admin/books/book/", "horizontal_tabs", first(then=related_modal)),
    "history_page": ("/en/admin/books/book/", None, first("history")),
    "delete_confirmation": ("/en/admin/books/book/", None, first("delete")),
    "password_change": ("/en/admin/password_change/", None, None),
    "ui_customiser": ("/en/admin/", None, open_dropdown("a[href='#jazzy-ui-builder']")),
    "language_chooser": ("/en/admin/", None, open_dropdown("[aria-label='Choose language']")),
    "user_menu": ("/en/admin/", None, open_dropdown(".user-menu > a")),
    "log_entries": ("/en/admin/admin/logentry/", None, None),
    "custom_view": ("/en/admin/loans/bookloan/custom_view", None, None),
    "admin_docs": ("/admin/doc/", None, None),
    "import_export": ("/en/admin/extras/exportablepublisher/import/", None, None),
    "filer": ("/en/admin/filer/folder/", None, None),
    "simple_history": ("/en/admin/extras/shelf/", None, first("history")),
    "reversion_history": ("/en/admin/extras/review/", None, first("history")),
    "sortable2": ("/en/admin/extras/readinglist/", None, None),
    "sortable2_inline": ("/en/admin/extras/readinglist/", "single", first()),
    "nested_admin": ("/en/admin/extras/floor/", "single", first()),
    "mptt": ("/en/admin/extras/category/", None, None),
    "treebeard": ("/en/admin/extras/location/", None, None),
    "polymorphic": ("/en/admin/extras/media/add/", None, None),
    "filer_widget": ("/en/admin/extras/ebook/", None, first()),
    "fsm": ("/en/admin/extras/order/", None, first()),
    "rangefilter": ("/en/admin/extras/order/", None, open_dropdown("#changelist-filters summary")),
    "parler": ("/en/admin/extras/announcement/", None, first()),
    "taggit": ("/en/admin/extras/bookmark/", None, None),
    "advanced_filters": ("/en/admin/extras/bookmark/", None, open_dropdown("a.ajax-popup-link")),
    "rtl_dashboard": ("/ar/admin/", None, None),
}


def log_in(page: Page) -> None:
    page.goto(f"{BASE_URL}/en/admin/login/")
    page.fill("#id_username", USERNAME)
    page.fill("#id_password", PASSWORD)
    page.locator("form [type=submit]").click()
    page.wait_for_url("**/admin/")


def shoot(browser: Browser, theme: str, size: str) -> None:
    out = OUT_DIR / theme / size
    out.mkdir(parents=True, exist_ok=True)
    context = browser.new_context(**SIZES[size], reduced_motion="reduce")  # type: ignore[arg-type]
    context.add_init_script(f"localStorage.setItem('lte-theme', '{theme}')")
    context.add_init_script(SYSTEM_FONT)
    page = context.new_page()

    page.goto(f"{BASE_URL}/en/admin/login/")
    page.screenshot(path=out / "login.png")
    log_in(page)

    for name, (path, layout, action) in PAGES.items():
        if layout:
            context.add_cookies([{"name": "jazzmin_changeform_format", "value": layout, "url": BASE_URL}])
        else:
            context.clear_cookies(name="jazzmin_changeform_format")
        page.goto(BASE_URL + path)
        if action:
            action(page)
        page.wait_for_load_state("networkidle")
        page.screenshot(path=out / f"{name}.png")
    context.close()


# Which shot each device shows in the product image
PRODUCT_SHOTS = {"desktop": "dashboard", "tablet": "changeform_horizontal_tabs", "mobile": "detail_view"}

PRODUCT_HTML = """
<style>
  body { margin: 0; width: 2400px; height: 1400px; position: relative; background: transparent; }
  .device { position: absolute; background: #1c1c1e; box-shadow: 0 30px 60px rgba(0, 0, 0, .35); }
  .device img { display: block; width: 100%%; height: 100%%; object-fit: cover; object-position: top; }
  .desktop { left: 80px; top: 40px; width: 1700px; height: 1062px; padding: 28px; border-radius: 24px; }
  .desktop img { border-radius: 4px; }
  .stand { position: absolute; left: 790px; top: 1158px; width: 340px; height: 150px;
           background: linear-gradient(#b8b8bc, #8e8e93); clip-path: polygon(30%% 0, 70%% 0, 85%% 100%%, 15%% 100%%); }
  .base { position: absolute; left: 700px; top: 1300px; width: 520px; height: 22px; border-radius: 11px;
          background: #8e8e93; box-shadow: 0 20px 40px rgba(0, 0, 0, .3); }
  .tablet { left: 1480px; top: 330px; width: 600px; height: 800px; padding: 30px; border-radius: 48px; }
  .tablet img { border-radius: 18px; }
  .mobile { left: 1990px; top: 640px; width: 320px; height: 693px; padding: 14px; border-radius: 52px; }
  .mobile img { border-radius: 40px; }
</style>
<div class="stand"></div><div class="base"></div>
<div class="device desktop"><img src="%(desktop)s"></div>
<div class="device tablet"><img src="%(tablet)s"></div>
<div class="device mobile"><img src="%(mobile)s"></div>
"""


def product_shot(browser: Browser, theme: str) -> None:
    images = {
        size: "data:image/png;base64,"
        + base64.b64encode((OUT_DIR / theme / size / f"{name}.png").read_bytes()).decode()
        for size, name in PRODUCT_SHOTS.items()
    }
    page = browser.new_page(viewport={"width": 2400, "height": 1400})
    page.set_content(PRODUCT_HTML % images)
    page.screenshot(path=OUT_DIR / f"product_{theme}.png", omit_background=True)
    page.close()


def theme_shots(browser: Browser) -> None:
    """The desktop dashboard in every Bootswatch theme, in light and dark (dark themes are only ever dark)"""
    out = OUT_DIR / "themes"
    out.mkdir(parents=True, exist_ok=True)
    context = browser.new_context(**SIZES["desktop"], reduced_motion="reduce")  # type: ignore[arg-type]
    page = context.new_page()
    log_in(page)
    for theme in BOOTSWATCH_THEMES:
        for mode in ["dark"] if theme in DARK_THEMES else THEMES:
            page.evaluate(
                f"localStorage.setItem('jazzmin-theme', '{theme}'); localStorage.setItem('lte-theme', '{mode}')"
            )
            page.goto(f"{BASE_URL}/en/admin/")
            page.wait_for_load_state("networkidle")
            page.screenshot(path=out / f"{theme}_{mode}.png")
    context.close()


def thumbnails() -> None:
    """Small JPEG copies under `thumbs/` for galleries, so a page of them stays light"""
    for png in OUT_DIR.glob("*/**/*.png"):
        thumb = OUT_DIR / "thumbs" / png.relative_to(OUT_DIR).with_suffix(".jpg")
        thumb.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(png) as image:
            image.thumbnail((640, 640))
            image.convert("RGB").save(thumb, quality=80)


def main() -> None:
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for theme in THEMES:
            for size in SIZES:
                shoot(browser, theme, size)
            product_shot(browser, theme)
        theme_shots(browser)
        browser.close()
    thumbnails()


if __name__ == "__main__":
    main()
