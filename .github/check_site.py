"""Check internal links, anchors, hreflang, sitemap and JSON-LD of the static pages."""
import json
import posixpath
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://isit-europe.org"


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.links, self.ids, self.alternates, self.canonical = [], set(), {}, None
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.ids.add(a.get("id"))
        self.links += [a[k] for k in ("href", "src", "srcset") if a.get(k)]
        if (a.get("property") or a.get("name")) in ("og:image", "twitter:image"):
            self.links.append(a["content"])
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical = a["href"]
        if tag == "link" and a.get("hreflang"):
            self.alternates[a["hreflang"]] = a["href"]


def target(page, url):
    """Repository path and anchor of an internal URL, None for an external one."""
    if url.startswith(SITE + "/"):
        url = url[len(SITE):]
    if re.match(r"[a-z][a-z0-9+.-]*:|//", url):
        return None
    path, _, anchor = url.partition("#")
    path = path.split("?")[0]
    if not path:
        return page, anchor
    full = posixpath.normpath(posixpath.join("/", posixpath.dirname(page), path)).lstrip("/")
    if not full or path.endswith("/"):
        full = posixpath.join(full, "index.html")
    return full, anchor


texts = {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8")
         for d in (".", "fr", "de", "it", "es") for p in (ROOT / d).glob("*.html")}
pages = {name: Page(text) for name, text in texts.items()}
errors = [] if pages else ["no page found"]

for name, page in pages.items():
    for url in page.links:
        found = target(name, url)
        if not found:
            continue
        path, anchor = found
        if not (ROOT / path).is_file():
            errors.append(f"{name}: broken link {url}")
        elif anchor and path in pages and anchor not in pages[path].ids:
            errors.append(f"{name}: missing anchor {url}")
    if not page.canonical or target(name, page.canonical)[0] != name:
        errors.append(f"{name}: wrong canonical {page.canonical}")
    if page.canonical not in page.alternates.values():
        errors.append(f"{name}: hreflang does not list the page itself")
    for url in page.alternates.values():
        other = pages.get((target(name, url) or [None])[0])
        if other and other.alternates != page.alternates:
            errors.append(f"{name}: hreflang differs from {url}")
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', texts[name], re.S):
        try:
            json.loads(block)
        except ValueError as error:
            errors.append(f"{name}: invalid JSON-LD, {error}")

sitemap = set(re.findall(r"<loc>(.*?)</loc>", (ROOT / "sitemap.xml").read_text(encoding="utf-8")))
for url in sitemap ^ {page.canonical for page in pages.values()}:
    errors.append(f"sitemap.xml and pages disagree on {url}")

print("\n".join(errors) or f"{len(pages)} pages OK")
sys.exit(bool(errors))
