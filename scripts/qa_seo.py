"""Validate generated HTML page titles and canonical URL consistency."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
import argparse
import json
import xml.etree.ElementTree as ET


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.titles = []
        self.canonicals = []
        self.in_title = False
        self.refresh = []
        self.descriptions = []
        self.social = {}
        self.jsonld = []
        self.in_jsonld = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "script" and attrs.get("type") == "application/ld+json":
            self.jsonld.append("")
            self.in_jsonld = True
        if tag == "meta":
            key = attrs.get("property") or attrs.get("name") or ""
            if key.startswith(("og:", "twitter:")):
                self.social.setdefault(key, []).append(attrs.get("content", ""))
            if attrs.get("http-equiv", "").lower() == "refresh":
                self.refresh.append(attrs.get("content", ""))
            if attrs.get("name", "").lower() == "description":
                self.descriptions.append(attrs.get("content", ""))
        if tag == "title":
            self.titles.append("")
            self.in_title = True
        if tag == "link" and "canonical" in attrs.get("rel", "").lower().split():
            self.canonicals.append(attrs.get("href", ""))

    def handle_endtag(self, tag):
        if tag == "script":
            self.in_jsonld = False
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_jsonld:
            self.jsonld[-1] += data
        if self.in_title:
            self.titles[-1] += data


def inspect(root, base, social=None):
    issues = []
    titles = {}
    pages = sorted(root.rglob("*.html"))
    if not pages:
        raise ValueError("No generated HTML pages")
    for path in pages:
        relative = path.relative_to(root).as_posix()
        if relative == "404.html":
            continue
        page = Page()
        page.feed(path.read_text(encoding="utf-8"))
        if relative == "page/1/index.html" and page.canonicals == [base]:
            if any(value.split(";", 1)[-1].strip().lower() == "url=" + base.lower()
                   for value in page.refresh):
                continue  # Hugo first-page redirect to the homepage
        if social is not None:
            for key in ("og:title", "og:description", "og:url", "og:image", "twitter:card"):
                values = page.social.get(key, [])
                if len(values) != 1 or not values[0].strip():
                    social.append(f"{relative}: missing or duplicate {key}")
        if len(page.descriptions) != 1 or not page.descriptions[0].strip():
            issues.append(f"{relative}: missing or duplicate description")
        if len(page.titles) != 1 or not page.titles[0].strip():
            issues.append(f"{relative}: missing or duplicate title")
        else:
            title = " ".join(page.titles[0].split()).casefold()
            if title in titles:
                issues.append(f"{relative}: duplicate title with {titles[title]}")
            titles[title] = relative
        expected = urljoin(base, relative.removesuffix("index.html"))
        if len(page.canonicals) != 1:
            issues.append(f"{relative}: expected one canonical")
        elif urlsplit(page.canonicals[0]) != urlsplit(expected):
            issues.append(f"{relative}: canonical differs from {expected}")
    return len(pages), issues


def inspect_crawler(root, base):
    issues = []
    sitemap = root / "sitemap.xml"
    robots = root / "robots.txt"
    if not sitemap.is_file():
        issues.append("Missing sitemap.xml")
    else:
        try:
            tree = ET.parse(sitemap)
            ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
            urls = [node.text or "" for node in tree.findall("s:url/s:loc", ns)]
            if not urls:
                issues.append("Sitemap has no URL entries")
            if len(urls) != len(set(urls)):
                issues.append("Sitemap has duplicate URLs")
            for url in urls:
                parsed = urlsplit(url)
                origin = urlsplit(base)
                if (parsed.scheme, parsed.netloc) != (origin.scheme, origin.netloc):
                    issues.append(f"Sitemap external or invalid URL: {url}")
        except ET.ParseError as error:
            issues.append(f"Invalid sitemap XML: {error}")
    if not robots.is_file():
        issues.append("Missing robots.txt")
    else:
        lines = robots.read_text(encoding="utf-8").splitlines()
        if not any(line.strip().lower().startswith("user-agent:") for line in lines):
            issues.append("robots.txt has no user-agent directive")
        if not any(line.strip() == "Sitemap: " + urljoin(base, "sitemap.xml") for line in lines):
            issues.append("robots.txt has no matching sitemap directive")
    return issues


def inspect_jsonld(root, base):
    issues = []
    profiles = []
    for path in sorted(root.rglob("*.html")):
        page = Page()
        page.feed(path.read_text(encoding="utf-8"))
        for raw in page.jsonld:
            try:
                value = json.loads(raw)
            except json.JSONDecodeError:
                issues.append(f"{path.relative_to(root)}: invalid JSON-LD")
                continue
            if path == root / "index.html" and isinstance(value, dict):
                if value.get("@type") == "ProfilePage":
                    profiles.append(value)
    if len(profiles) != 1:
        issues.append("Homepage must contain exactly one ProfilePage")
    else:
        profile = profiles[0]
        person = profile.get("mainEntity")
        if profile.get("@context") != "https://schema.org" or profile.get("url") != base:
            issues.append("Homepage ProfilePage context or URL mismatch")
        if not isinstance(person, dict) or person.get("@type") != "Person":
            issues.append("ProfilePage mainEntity must be Person")
        elif not str(person.get("name") or "").strip() or person.get("url") != base or person.get("@id") != base + "#person":
            issues.append("Person name, URL or identifier invalid")
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--social", action="store_true")
    parser.add_argument("--strict-social", action="store_true")
    parser.add_argument("--crawler", action="store_true")
    parser.add_argument("--strict-crawler", action="store_true")
    parser.add_argument("--jsonld", action="store_true")
    args = parser.parse_args()
    social = [] if args.social or args.strict_social else None
    count, issues = inspect(args.directory, args.base_url, social)
    print(f"SEO baseline: {count} HTML files, {len(issues)} findings")
    for issue in issues:
        print(issue)
    if social is not None:
        print(f"Social metadata baseline: {len(social)} findings")
        for issue in social:
            print(issue)
    crawler = []
    if args.crawler or args.strict_crawler:
        crawler = inspect_crawler(args.directory, args.base_url)
        print(f"Crawler metadata baseline: {len(crawler)} findings")
        for issue in crawler:
            print(issue)
    if args.jsonld:
        structured = inspect_jsonld(args.directory, args.base_url)
        print(f"JSON-LD baseline: {len(structured)} findings")
        for issue in structured:
            print(issue)
    if (args.strict and issues) or (args.strict_social and social) or (args.strict_crawler and crawler):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
