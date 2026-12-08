#!/usr/bin/env python3
"""Serve the site and crawl it at / and under /funstock-site-v2/."""

from __future__ import annotations

import sys
import tempfile
import threading
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlparse
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs = []

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == "a" and attr.get("href"):
            self.hrefs.append(attr["href"])
        elif tag == "img" and attr.get("src"):
            self.hrefs.append(attr["src"])
        elif tag == "video":
            if attr.get("src"):
                self.hrefs.append(attr["src"])
            if attr.get("poster"):
                self.hrefs.append(attr["poster"])
        elif tag == "script" and attr.get("src"):
            self.hrefs.append(attr["src"])
        elif tag == "link" and attr.get("href") and attr.get("rel") in {"stylesheet", "icon"}:
            self.hrefs.append(attr["href"])


class Handler(SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return


def serve(directory: Path):
    handler = lambda *args, **kwargs: Handler(*args, directory=str(directory), **kwargs)  # noqa: E731
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def crawl(origin: str, seeds: list[str]) -> list[str]:
    errors = []
    seen = set()
    queue = list(seeds)
    html_pages = 0
    while queue:
        path = queue.pop(0)
        if path in seen:
            continue
        seen.add(path)
        url = origin + path
        try:
            with urlopen(url, timeout=10) as response:
                final = urlparse(response.geturl())
                status = response.status
                body = response.read()
                ctype = response.headers.get("Content-Type", "")
        except HTTPError as exc:
            errors.append(f"{path} -> HTTP {exc.code}")
            continue
        except URLError as exc:
            errors.append(f"{path} -> {exc}")
            continue
        if status != 200:
            errors.append(f"{path} -> HTTP {status}")
            continue
        if "text/html" not in ctype:
            continue
        html_pages += 1
        parser = LinkParser()
        parser.feed(body.decode("utf-8", errors="replace"))
        base = final.geturl()
        for href in parser.hrefs:
            if href.startswith(("mailto:", "tel:", "javascript:")):
                continue
            joined = urlparse(urljoin(base, href))
            if joined.scheme not in {"http", "https"}:
                continue
            if joined.netloc != urlparse(origin).netloc:
                continue
            target = joined.path or "/"
            if not target.startswith("/"):
                target = "/" + target
            queue.append(target)
    if html_pages < 30:
        errors.append(f"only saw {html_pages} HTML pages")
    print(f"{origin} crawled {len(seen)} URLs, {html_pages} HTML, errors {len(errors)}")
    return errors


ROUTES = [
    "",
    "about/",
    "products/electronics/",
    "products/hardware/",
    "products/fpc/",
    "ecommerce/",
    "cases/",
    "contact/",
    "thanks/",
    "privacy/",
]


def seeds_for(prefix: str) -> list[str]:
    base = prefix.rstrip("/")
    paths = []
    for locale in ("", "zh-hans/", "en/"):
        for route in ROUTES:
            path = f"{base}/{locale}{route}" if base else f"/{locale}{route}"
            path = path.replace("//", "/")
            if not path.startswith("/"):
                path = "/" + path
            paths.append(path if path.endswith("/") else path + "/")
    if not base:
        paths.extend(["/robots.txt", "/sitemap.xml", "/assets/css/site.css", "/assets/js/site.js", "/assets/js/config.js"])
    return paths


def main() -> int:
    errors = []
    root_server = serve(ROOT)
    root_origin = f"http://127.0.0.1:{root_server.server_address[1]}"
    errors.extend(crawl(root_origin, seeds_for("")))
    root_server.shutdown()

    with tempfile.TemporaryDirectory() as tmp:
        link = Path(tmp) / "funstock-site-v2"
        link.symlink_to(ROOT)
        prefix_server = serve(Path(tmp))
        prefix_origin = f"http://127.0.0.1:{prefix_server.server_address[1]}"
        errors.extend(crawl(prefix_origin, seeds_for("/funstock-site-v2")))
        prefix_server.shutdown()

    if errors:
        print(f"FAIL {len(errors)}")
        for item in errors[:40]:
            print(" -", item)
        return 1
    print("PASS crawl at / and /funstock-site-v2/ with 0 broken links")
    return 0


if __name__ == "__main__":
    sys.exit(main())
