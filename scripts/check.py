"""Dependency-free checks for the static site's links, metadata, and assets."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
ERRORS = []


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.tags = []
        self.ids = []
        self.refs = []
        self.canonicals = []
        self.descriptions = []
        self.feed(path.read_text())

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        self.tags.append(tag)
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if attrs.get("rel") == "canonical":
            self.canonicals.append(attrs.get("href"))
        if tag == "meta" and attrs.get("name") == "description":
            self.descriptions.append(attrs.get("content"))
        for attr in ("href", "src"):
            if attrs.get(attr):
                self.refs.append(attrs[attr])
        if "style" in attrs or any(key.startswith("on") for key in attrs):
            ERRORS.append(f"{self.path.name}: inline styles/events violate the CSP")
        if tag == "img" and not all(key in attrs for key in ("alt", "width", "height")):
            ERRORS.append(f"{self.path.name}: image missing alt or dimensions")
        if tag == "iframe" and not attrs.get("title"):
            ERRORS.append(f"{self.path.name}: iframe missing title")
        if tag == "a" and attrs.get("href") in ("", "#"):
            ERRORS.append(f"{self.path.name}: placeholder link")


pages = {p: Page(p) for p in sorted(PUBLIC.glob("*.html"))}
for path, page in pages.items():
    for tag in ("h1", "main", "title"):
        if page.tags.count(tag) != 1:
            ERRORS.append(f"{path.name}: expected exactly one {tag}")
    if len(page.canonicals) != 1 or not page.canonicals[0].startswith("https://mackfink.com/"):
        ERRORS.append(f"{path.name}: missing production canonical")
    if len(page.descriptions) != 1 or not page.descriptions[0]:
        ERRORS.append(f"{path.name}: missing description")
    for key, count in Counter(page.ids).items():
        if count > 1:
            ERRORS.append(f"{path.name}: duplicate id {key}")
    for ref in page.refs:
        url = urlsplit(ref)
        if url.scheme or url.netloc:
            continue
        target_path = unquote(url.path)
        if not target_path:
            target = path
        else:
            target = PUBLIC / target_path.lstrip("/")
            if target == PUBLIC:
                target = PUBLIC / "index.html"
            elif not target.suffix:
                target = target.with_suffix(".html")
        if not target.is_file():
            ERRORS.append(f"{path.name}: missing local link/asset {ref}")
        elif url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids:
            ERRORS.append(f"{path.name}: missing anchor {ref}")

config = json.loads((ROOT / "wrangler.jsonc").read_text())
assert config["assets"]["directory"] == "./public"
assert config["assets"]["not_found_handling"] == "404-page"
assert config["assets"]["html_handling"] == "drop-trailing-slash"
assert config["routes"] == [{"pattern": "mackfink.com", "custom_domain": True}]
assert "/contact /connect 301" in (PUBLIC / "_redirects").read_text()
sitemap = ET.parse(PUBLIC / "sitemap.xml")
locations = [el.text for el in sitemap.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
expected = {page.canonicals[0] for path, page in pages.items() if path.name != "404.html" and page.canonicals}
assert len(locations) == len(expected) and set(locations) == expected, "Sitemap must list each main page exactly once"
assert len(pages) == 9, "Expected eight main pages plus a custom 404"
if ERRORS:
    print("\n".join(ERRORS))
    sys.exit(1)
print(f"PASS: {len(pages)} HTML pages; metadata, local links/anchors, image attributes, CSP compatibility, sitemap, and deployment configuration.")
