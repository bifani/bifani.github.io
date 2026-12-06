"""Check internal resources, public PDF contents and output privacy."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import unquote, urljoin, urlsplit
import argparse
import re
import subprocess
import unicodedata

from scripts.validate_profile import load_profile
from scripts.qa_privacy import check_sensitive, check_tree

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


def check_pdf_urls(report, profile):
    """Compare PDF URI annotations with the explicitly public profile links."""
    expected = {profile["personal"]["links"][key]
                for key in ("linkedin", "website", "scholar")}
    expected.update(cert["url"] for cert in profile["certifications"])
    expected.update("https://doi.org/" + item["doi"] if "doi" in item else item["url"]
                    for item in profile["research"]["publications"])

    # Poppler reports: Page  Type  URL. Decode percent-encoded DOI parentheses.
    def canonical(url):
        return unquote(url)

    allowed = {canonical(url) for url in expected}
    actual = set()
    for line in report.splitlines():
        if not line.strip() or re.fullmatch(r"\s*Page\s+Type\s+URL\s*", line):
            continue
        match = re.fullmatch(r"\s*\d+\s+\S+\s+(\S+)\s*", line)
        if not match:
            raise ValueError("Unexpected PDF URL report format")
        url = match.group(1)
        parsed = urlsplit(url)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError("Unexpected PDF link scheme or credentials")
        value = canonical(url)
        if value not in allowed:
            raise ValueError("Unapproved PDF URL annotation")
        actual.add(value)
    if actual != allowed:
        raise ValueError("Missing expected public PDF URL annotation")


def pdf_check(path, profile):
    text = subprocess.check_output(["pdftotext", str(path), "-"], text=True)
    metadata = subprocess.check_output(["pdfinfo", str(path)], text=True)
    if not re.search(r"^Pages:\s+3$", metadata, re.M):
        raise ValueError("Unexpected CV page count")
    xmp = subprocess.check_output(["pdfinfo", "-meta", str(path)], text=True)
    check_sensitive(text + "\n" + metadata + "\n" + xmp)
    attachments = subprocess.check_output(["pdfdetach", "-list", str(path)], text=True)
    if not re.match(r"^0 embedded files\b", attachments):
        raise ValueError("Public PDF contains embedded attachments")
    javascript = subprocess.check_output(["pdfinfo", "-js", str(path)], text=True)
    if javascript.strip():
        raise ValueError("Unexpected PDF JavaScript")
    fields = dict(line.split(":", 1) for line in metadata.splitlines() if ":" in line)
    if fields.get("Author", "").strip() != profile["personal"]["name"]:
        raise ValueError("Unexpected PDF author metadata")
    if fields.get("Title", "").strip() != profile["personal"]["name"] + " - CV":
        raise ValueError("Unexpected PDF title metadata")
    if fields.get("Form", "").strip() != "none":
        raise ValueError("Unexpected interactive PDF form")
    normalized = normalize(text.replace("-\n", ""))
    expected = ["Professional Summary", "Professional Experience", "Research Experience",
                "Technical Skills", "Education", "Certifications", "Languages"]
    expected += [c["name"] for c in profile["certifications"]]
    for value in expected:
        # The existing certificate name may use 'and' rather than '&'.
        if normalize(value).replace("&", "and") not in normalized.replace("&", "and"):
            raise ValueError(f"Missing CV content: {value}")
    urls = subprocess.check_output(["pdfinfo", "-url", str(path)], text=True)
    check_pdf_urls(urls, profile)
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
    check_tree(args.directory)


if __name__ == "__main__":
    main()
