"""Responsive browser smoke tests for the compiled preview."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright


def main():
    directory = Path("preview").resolve()
    server = ThreadingHTTPServer(("127.0.0.1", 8000),
                                 partial(SimpleHTTPRequestHandler, directory=directory))
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = "http://127.0.0.1:8000"
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            for width in (375, 768, 1024, 1440, 1920):
                page = browser.new_page(viewport={"width": width, "height": 900})
                for theme in ("light", "dark"):
                    page.emulate_media(color_scheme=theme)
                    for slug in ("", "experience/", "projects/", "expertise/", "qualifications/", "cv/"):
                        response = page.goto(f"{base}/{slug}", wait_until="networkidle")
                        assert response and response.ok, slug
                        size = page.evaluate("({scroll: document.documentElement.scrollWidth, viewport: document.documentElement.clientWidth})")
                        assert size["scroll"] <= size["viewport"] + 1, (width, theme, slug, size)
                    response = page.request.get(f"{base}/documents/Simone_Bifani_CV.pdf")
                    assert response.ok and response.body().startswith(b"%PDF-")
                page.close()
            browser.close()
        print("Responsive checks passed: 5 widths, 2 colour preferences, 6 pages")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
