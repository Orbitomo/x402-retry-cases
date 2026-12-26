"""Optional check that published x402 exercises match this checkout."""
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.parse import urljoin
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET


HOST = "https://after402.pages.dev"
PAGES = {"en": "/retry-timeout", "ja": "/retry-timeout-ja",
         "es": "/retry-timeout-es", "zh-Hans": "/retry-timeout-zh"}
TRACES = [("X1", "before"), ("X1", "current"), ("X2", "current"), ("X7", "current")]


def fetch(path):
    url = HOST + path
    # Cloudflare Pages rejects Python's generic urllib identifier (error 1010).
    request = Request(url, headers={
        "User-Agent": "Orbitomo-Guide-Check/1.0 (+https://github.com/Orbitomo/x402-retry-cases)"
    })
    with urlopen(request, timeout=15) as res:
        body = res.read(1024 * 1024 + 1)
        print(f"GET {path} {res.status} {res.headers.get_content_type()} {len(body)} bytes")
        if res.status != 200 or res.url != url or len(body) > 1024 * 1024:
            raise ValueError(f"Unexpected response to {path}")
    return body


class Guide(HTMLParser):
    def __init__(self, page):
        super().__init__()
        self.lang = None
        self.page = page
        self.canonical = []
        self.versions = {}
        self.links = set()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical.append(a.get("href"))
        if tag == "link" and a.get("rel") == "alternate" and "hreflang" in a:
            self.versions[a["hreflang"]] = a.get("href")
        if tag == "a" and "href" in a:
            self.links.add(urljoin(self.page, a["href"]))


def main():
    cases = json.loads((Path(__file__).resolve().parent.parent / "cases.json").read_text("utf-8"))
    paths = {}
    for name, phase in TRACES:
        path = f"/trace-{name.lower()}-{phase}.jsonl"
        paths[HOST + path] = cases[name][phase]
    xml = ET.fromstring(fetch("/sitemap.xml"))
    listed = [node.text for node in xml.iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    versions = {locale: HOST + path for locale, path in PAGES.items()}
    versions["x-default"] = versions["en"]
    for locale, path in PAGES.items():
        expected = HOST + path
        page = Guide(expected)
        page.feed(fetch(path).decode("utf-8"))
        page.close()
        if listed.count(expected) != 1 or page.canonical != [expected] or page.lang != locale:
            raise ValueError(f"Check the published address for {locale}")
        if page.versions != versions or not paths.keys() <= page.links:
            raise ValueError(f"Check language and download links for {locale}")
    for url, expected in paths.items():
        data = fetch(url.removeprefix(HOST))
        if [json.loads(row) for row in data.splitlines()] != expected:
            raise ValueError(f"Check fixture content for {url}")
    print("All four guides and their downloadable snapshots match.")


if __name__ == "__main__":
    main()
