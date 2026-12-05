"""Check internal resources, public PDF contents and output privacy."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit
import argparse
import re
import subprocess
import unicodedata

from scripts.validate_profile import load_profile

PDF = "documents/Simone_Bifani_CV.pdf"
EMAIL = re.compile(r"\b[\w.+%-]+@[\w.-]+\.[A-Za-z]{2,}\b")
PHONE = re.compile(r"(?<!\w)\+\d[\d ()-]{7,}\d")


class Resources(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []

    def handle_starttag(self, tag, attrs):
        for key, value in attrs:
            if key in {"href", "src", "poster"} and value:
                self.refs.append(value)


def check_links(root, site):
    missing = set()
    count = 0
    base = urlsplit(site)
    for path in root.rglob("*.html"):
        relative = path.relative_to(root).as_posix()
        page = urljoin(site, relative)
        parser = Resources()
        parser.feed(path.read_text(encoding="utf-8"))
        for ref in parser.refs:
            if ref.startswith("#"):
                continue
            url = urlsplit(urljoin(page, ref))
            if url.scheme not in {"http", "https"} or url.netloc != base.netloc:
                continue
            if url.path.startswith("/photogallery/"):
                continue  # separate repository
            target = root / unquote(url.path).lstrip("/")
            count += 1
            if target.is_dir():
                target = target / "index.html"
            if not target.is_file():
                missing.add(url.path)
    if missing:
        raise ValueError(f"Missing internal resources: {sorted(missing)}")
    print(f"Checked {count} internal references")


def normalize(value):
    return " ".join(unicodedata.normalize("NFKC", value).split()).casefold()


def pdf_check(path, profile):
    text = subprocess.check_output(["pdftotext", str(path), "-"], text=True)
    metadata = subprocess.check_output(["pdfinfo", str(path)], text=True)
    if not re.search(r"^Pages:\s+3$", metadata, re.M):
        raise ValueError("Unexpected CV page count")
    combined = text + metadata
    if EMAIL.search(combined) or PHONE.search(combined) or "PRIVATEPHONEFIXTURE" in combined:
        raise ValueError("Public PDF contains private contact information")
    normalized = normalize(text.replace("-\n", ""))
    expected = ["Professional Summary", "Professional Experience", "Research Experience",
                "Technical Skills", "Education", "Certifications", "Languages"]
    expected += [c["name"] for c in profile["certifications"]]
    for value in expected:
        # The existing certificate name may use 'and' rather than '&'.
        if normalize(value).replace("&", "and") not in normalized.replace("&", "and"):
            raise ValueError(f"Missing CV content: {value}")
    urls = subprocess.check_output(["pdfinfo", "-url", str(path)], text=True)
    for cert in profile["certifications"]:
        if cert["url"] not in urls:
            raise ValueError(f"Missing PDF credential link: {cert['name']}")
    print("Public PDF: 3 pages, required sections and credential annotations verified")


def check_privacy(root):
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        name = path.name.lower()
        if ("private" in name and name.endswith(".pdf")) or name.startswith("personal.local"):
            raise ValueError(f"Private output in publication tree: {path.name}")
        if path.suffix.lower() in {".html", ".xml", ".json", ".txt"}:
            content = path.read_text(encoding="utf-8")
            if EMAIL.search(content) or PHONE.search(content) or "PRIVATEPHONEFIXTURE" in content:
                raise ValueError(f"Possible private contact in {path.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--base-url", required=True)
    args = parser.parse_args()
    check_links(args.directory, args.base_url)
    pdf_check(args.directory / PDF, load_profile())
    check_privacy(args.directory)


if __name__ == "__main__":
    main()
