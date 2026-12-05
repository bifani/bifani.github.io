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

    def handle_starttag(self, tag, attrs):
        if tag == "a":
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
                 "research", "qualifications", "cv"):
        html(root / slug / "index.html")
    pdf = root / PDF_PATH
    if not pdf.is_file() or pdf.stat().st_size < 1000:
        raise ValueError(f"Missing or incomplete public CV: {pdf}")
    with pdf.open("rb") as file:
        if file.read(5) != b"%PDF-":
            raise ValueError("Published CV is not a PDF")
    for slug in ("", "cv"):
        paths = {urlparse(href).path for href in links(html(root / slug / "index.html"))}
        if "/" + PDF_PATH not in paths:
            raise ValueError(f"Missing download link in {slug or 'homepage'}")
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
