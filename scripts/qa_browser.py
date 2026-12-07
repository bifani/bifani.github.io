"""Responsive and interaction tests for the compiled preview."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
from threading import Thread

from playwright.sync_api import expect, sync_playwright


def no_overflow(page):
    size = page.evaluate(
        "({scroll: document.documentElement.scrollWidth,"
        " viewport: document.documentElement.clientWidth})"
    )
    assert size["scroll"] <= size["viewport"] + 1, size


def assert_theme(page, theme):
    expect(page.locator("html")).to_have_class(
        re.compile(r"\btheme--" + theme + r"\b")
    )


def interactions(page, base, width):
    page.emulate_media(color_scheme="light")
    page.goto(base + "/", wait_until="networkidle")
    assert_theme(page, "light")
    nav = page.locator("nav.nav")
    burger = page.locator(".navbar-burger")
    if width < 961:
        expect(nav).to_be_hidden()
        expect(burger).to_have_attribute("aria-expanded", "false")
        burger.focus()
        burger.press("Enter")
        expect(nav).to_be_visible()
        expect(burger).to_have_attribute("aria-expanded", "true")
        no_overflow(page)
        page.keyboard.press("Escape")
        expect(nav).to_be_hidden()
        expect(burger).to_have_attribute("aria-expanded", "false")
        burger.click()
        expect(nav).to_be_visible()
        nav.get_by_role("link", name="Experience", exact=True).click()
        page.wait_for_url("**/experience/")
        expect(nav).to_be_hidden()
        burger.click()
    else:
        expect(nav).to_be_visible()
        expect(burger).to_be_hidden()
        nav.get_by_role("link", name="Experience", exact=True).click()
        page.wait_for_url("**/experience/")
    control = page.get_by_role("button", name="Toggle colour theme")
    expect(control).to_be_visible()
    control.click()
    assert_theme(page, "dark")
    expect(control).to_have_attribute("aria-pressed", "true")
    page.reload(wait_until="networkidle")
    assert_theme(page, "dark")
    if width < 961:
        burger.click()
    control.focus()
    control.press("Enter")
    assert_theme(page, "light")
    expect(control).to_have_attribute("aria-pressed", "false")
    no_overflow(page)
    if width < 961:
        page.keyboard.press("Escape")
        expect(nav).to_be_hidden()
        expect(burger).to_have_attribute("aria-expanded", "false")
    cv_link = page.get_by_role("link", name="Download CV (PDF)", exact=True)
    expect(cv_link).to_be_visible()
    expect(cv_link).to_have_text("Simone Bifani")
    expect(page.locator(".sidebar__list .fa-file-pdf")).to_have_count(0)
    expect(cv_link).to_have_attribute("download", "Simone_Bifani_CV.pdf")
    expect(cv_link).to_have_attribute("rel", "nofollow")
    with page.expect_download() as download:
        cv_link.click()
    assert download.value.suggested_filename == "Simone_Bifani_CV.pdf"
    assert download.value.failure() is None
    assert Path(download.value.path()).read_bytes().startswith(b"%PDF-")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--browser", choices=("chromium", "firefox", "webkit"), default="chromium")
    args = parser.parse_args()
    directory = Path("preview").resolve()
    server = ThreadingHTTPServer(
        ("127.0.0.1", 8000), partial(SimpleHTTPRequestHandler, directory=directory)
    )
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = "http://127.0.0.1:8000"
    try:
        with sync_playwright() as playwright:
            browser = getattr(playwright, args.browser).launch()
            for width in (375, 768, 1024, 1440, 1920):
                page = browser.new_page(viewport={"width": width, "height": 667 if width == 375 else 900})
                for theme in ("light", "dark"):
                    page.emulate_media(color_scheme=theme)
                    for slug in ("", "experience/", "projects/", "expertise/", "qualifications/", "research/"):
                        response = page.goto(f"{base}/{slug}", wait_until="networkidle")
                        assert response and response.ok, slug
                        assert_theme(page, theme)
                        no_overflow(page)
                    response = page.request.get(f"{base}/documents/Simone_Bifani_CV.pdf")
                    assert response.ok and response.body().startswith(b"%PDF-")
                page.close()
                page = browser.new_page(viewport={"width": width, "height": 667 if width == 375 else 900})
                interactions(page, base, width)
                page.close()
            browser.close()
        print(f"{args.browser}: Responsive checks passed: 5 widths, 2 actual themes, 6 pages")
        print("Interaction checks passed: menu, keyboard, theme persistence and CV link at 5 widths")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
