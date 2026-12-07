"""Capture reviewable screenshots of the public website."""
import hashlib
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright

from scripts.qa_browser import assert_theme


def main():
    directory = Path("preview").resolve()
    output = Path("visual-reports")
    output.mkdir(exist_ok=True)
    manifest = {}
    server = ThreadingHTTPServer(
        ("127.0.0.1", 8000), partial(SimpleHTTPRequestHandler, directory=directory)
    )
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
            for width in (375, 1440):
                for theme in ("light", "dark"):
                    page = browser.new_page(
                        viewport={"width": width, "height": 900}, color_scheme=theme
                    )
                    for slug in ("", "experience/", "projects/", "expertise/",
                                 "qualifications/", "research/"):
                        response = page.goto(
                            f"http://127.0.0.1:8000/{slug}", wait_until="networkidle"
                        )
                        assert response and response.ok, slug
                        assert_theme(page, theme)
                        page.evaluate("document.fonts.ready")
                        name = slug.strip("/") or "home"
                        first = page.screenshot(
                            path=str(output / f"{name}-{width}-{theme}.png"),
                            animations="disabled",
                            caret="hide",
                            full_page=True,
                        )
                        second = page.screenshot(
                            animations="disabled",
                            caret="hide",
                            full_page=True,
                        )
                        assert first == second, f"Unstable screenshot: {name}-{width}-{theme}"
                        manifest[f"{name}-{width}-{theme}.png"] = hashlib.sha256(first).hexdigest()
                    page.close()
            browser.close()
        assert len(manifest) == 24
        (output / "manifest.json").write_text(
            json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
