"""Collect an advisory accessibility baseline from the public preview."""

import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright


def main():
    directory = Path("preview").resolve()
    server = ThreadingHTTPServer(
        ("127.0.0.1", 8000), partial(SimpleHTTPRequestHandler, directory=directory)
    )
    Thread(target=server.serve_forever, daemon=True).start()
    results = []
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
                        page.add_script_tag(path=str(directory / "axe-audit.js"))
                        audit = page.evaluate("async () => await axe.run()")
                        results.append({
                            "page": slug or "/", "width": width, "theme": theme,
                            "violations": audit["violations"],
                            "incomplete": audit["incomplete"],
                        })
                    page.close()
            browser.close()
    finally:
        server.shutdown()
        server.server_close()
        Path("accessibility-report.json").write_text(
            json.dumps(results, indent=2), encoding="utf-8"
        )
    assert len(results) == 24, "Incomplete accessibility scenario coverage"
    failures = [
        (result["page"], result["width"], result["theme"], violation["id"])
        for result in results
        for violation in result["violations"]
    ]
    for failure in failures:
        print("Accessibility violation:", *failure)
    assert not failures, f"{len(failures)} accessibility rule violations"
    print(f"Accessibility gate: {len(results)} scenarios passed")


if __name__ == "__main__":
    main()
