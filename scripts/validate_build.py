"""Verify the generated site, including the public CV and credential links."""
from __future__ import annotations

import argparse
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

from scripts.validate_profile import load_profile

PDF_PATH = "documents/Simone_Bifani_CV.pdf"


class Links(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.hrefs = []
        self.anchors = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.anchors.append(dict(attrs))
            href = dict(attrs).get("href")
            if href:
                self.hrefs.append(href)


def html(path):
    if not path.is_file() or not path.stat().st_size:
        raise ValueError(f"Missing generated page: {path}")
    return path.read_text(encoding="utf-8")


def links(text):
    parser = Links()
    parser.feed(text)
    return parser.hrefs


def validate_site(root, profile):
    for slug in ("", "about", "experience", "projects", "expertise",
                 "research", "qualifications"):
        html(root / slug / "index.html")
    pdf = root / PDF_PATH
    if not pdf.is_file() or pdf.stat().st_size < 1000:
        raise ValueError(f"Missing or incomplete public CV: {pdf}")
    with pdf.open("rb") as file:
        if file.read(5) != b"%PDF-":
            raise ValueError("Published CV is not a PDF")
    if (root / "cv/index.html").exists():
        raise ValueError("Dedicated CV page must not be published")
    for slug in ("", "about", "experience", "projects", "expertise",
                 "research", "qualifications"):
        parser = Links()
        parser.feed(html(root / slug / "index.html"))
        downloads = [anchor for anchor in parser.anchors
                     if urlparse(anchor.get("href", "")).path == "/" + PDF_PATH]
        if len(downloads) != 1:
            raise ValueError(f"Expected one CV name link in {slug or 'homepage'}")
        anchor = downloads[0]
        if "download" not in anchor or "nofollow" not in anchor.get("rel", "").split():
            raise ValueError("CV name link must carry download and nofollow")
        if anchor.get("aria-label") != "Download CV (PDF)":
            raise ValueError("Missing accessible CV name link label")
        if any(urlparse(href).path == "/cv/" for href in parser.hrefs):
            raise ValueError("Obsolete CV navigation link")
    robots = html(root / "robots.txt")
    if "Disallow: /documents/" not in robots:
        raise ValueError("Missing CV crawler exclusion")
    for bot in ("GPTBot", "ClaudeBot", "Google-Extended", "CCBot", "Bytespider"):
        if f"User-agent: {bot}" not in robots:
            raise ValueError(f"Missing crawler policy: {bot}")
    sitemap = html(root / "sitemap.xml")
    if "/cv/" in sitemap or PDF_PATH in sitemap:
        raise ValueError("CV page or PDF exposed in sitemap")
    # External content links must open separately, without access to the opener.
    # The photography gallery is a separate site on the same host.
    for slug in ("qualifications", "research", "privacy", "about", "experience", "projects", ""):
        parser = Links()
        parser.feed(html(root / slug / "index.html"))
        for anchor in parser.anchors:
            href = anchor.get("href", "")
            url = urlparse(href)
            if url.scheme in ("http", "https") and (
                url.netloc != "bifani.github.io" or url.path.startswith("/photogallery/")
            ) and url.netloc not in ("localhost:8000", "127.0.0.1:8000"):
                if anchor.get("target") != "_blank":
                    raise ValueError(f"External link does not open a new tab: {href}")
                if not {"noopener", "noreferrer"} & set(anchor.get("rel", "").split()):
                    raise ValueError(f"External link lacks opener protection: {href}")
    credential_links = set(links(html(root / "qualifications/index.html")))
    for cert in profile["certifications"]:
        if cert["url"] not in credential_links:
            raise ValueError(f"Missing certificate URL: {cert['name']}")
    project_links = {
        urlparse(href).path for href in links(html(root / "projects/index.html"))
    }
    for project in profile["projects"]:
        if project["featured"]:
            slug = project["id"]
            html(root / "projects" / slug / "index.html")
            if f"/projects/{slug}/" not in project_links:
                raise ValueError(f"Project not listed in portfolio: {slug}")
    if list(root.rglob("*private*.pdf")) or list(root.rglob("personal.local.tex")):
        raise ValueError("Private files present in public site output")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    validate_site(args.directory, load_profile())
    print(f"Validated website and public CV in {args.directory}")


if __name__ == "__main__":
    main()
