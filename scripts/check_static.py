#!/usr/bin/env python3
"""Static acceptance checks. No server and no network."""

from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ADDRESS = {
    "zh-Hant": "香港新界屯門新平街2號",
    "zh-Hans": "香港新界屯门新平街2号",
    "en": "2 San Ping Circuit, Tuen Mun, New Territories, Hong Kong",
}
EMAIL = "Funstockhk@gmail.com"
EXPECTED = {
    "": "zh-Hant",
    "about": "zh-Hant",
    "products/electronics": "zh-Hant",
    "products/hardware": "zh-Hant",
    "products/fpc": "zh-Hant",
    "ecommerce": "zh-Hant",
    "cases": "zh-Hant",
    "contact": "zh-Hant",
    "thanks": "zh-Hant",
    "privacy": "zh-Hant",
}
LOCALES = [("", "zh-Hant"), ("zh-hans", "zh-Hans"), ("en", "en")]
ROUTES = list(EXPECTED)
PRODUCTS = {"products/electronics", "products/hardware", "products/fpc"}
FORM_NAMES = [
    "name",
    "company",
    "country",
    "email",
    "category",
    "quantity_range",
    "target_market",
    "whatsapp",
    "wechat",
    "certifications",
    "lead_time",
    "notes",
    "utm_source",
    "landing_page",
    "timestamp",
    "language",
    "website",
]
# Same rule as scripts/build.py: empty is valid, and the only non-empty value
# is one https Apps Script web app /exec URL. Other secrets stay forbidden.
APPS_SCRIPT_EXEC = re.compile(r"^https://script\.google\.com/macros/s/[A-Za-z0-9_-]+/exec$")
FORBIDDEN = (
    "https://script.google.com",
    "AIza",
    "hooks.slack.com",
    "ghp_",
    "sk_live",
    "xoxb-",
    "BEGIN PRIVATE KEY",
    "AKIA",
)


def page_paths():
    found = []
    for prefix, lang in LOCALES:
        for route in ROUTES:
            parts = [part for part in (prefix, route) if part]
            folder = "/".join(parts)
            path = ROOT / folder / "index.html" if folder else ROOT / "index.html"
            public = "/" + folder + "/" if folder else "/"
            found.append((public, path, lang, route))
    return found


class Parser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.lang = ""
        self.title_parts = []
        self.in_title = False
        self.metas = []
        self.links = []
        self.images = []
        self.anchors = []
        self.scripts = []
        self.ids = []
        self.h1 = 0
        self.case_cards = 0
        self.form_names = []
        self.form_attrs = {}
        self.in_form = False
        self.text = []

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == "html":
            self.lang = attr.get("lang", "")
        elif tag == "title":
            self.in_title = True
        elif tag == "meta":
            self.metas.append(attr)
        elif tag == "link":
            self.links.append(attr)
        elif tag == "img":
            self.images.append(attr)
        elif tag == "a":
            self.anchors.append(attr.get("href", ""))
        elif tag == "script" and attr.get("src"):
            self.scripts.append(attr.get("src", ""))
        elif tag == "h1":
            self.h1 += 1
        if "id" in attr:
            self.ids.append(attr["id"])
        classes = set((attr.get("class") or "").split())
        if "case-card" in classes:
            self.case_cards += 1
        if tag == "form":
            self.in_form = True
            self.form_attrs = attr
        if self.in_form and tag in {"input", "select", "textarea"} and attr.get("name"):
            self.form_names.append(attr["name"])

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        elif tag == "form":
            self.in_form = False

    def handle_data(self, data):
        if self.in_title:
            self.title_parts.append(data)
        self.text.append(data)


def meta_content(page: Parser, name=None, prop=None):
    found = []
    for item in page.metas:
        if name and item.get("name") == name:
            found.append(item.get("content", ""))
        if prop and item.get("property") == prop:
            found.append(item.get("content", ""))
    return found


def fail(errors, message):
    errors.append(message)


def configured_host() -> tuple[str, str]:
    """Return (absolute host prefix, custom domain) from site.config.json."""
    config = json.loads((ROOT / "site.config.json").read_text(encoding="utf-8"))
    origin = str(config.get("canonicalOrigin", "")).rstrip("/")
    prefix = str(config.get("pathPrefix", "")).rstrip("/")
    domain = str(config.get("customDomain", "")).strip()
    return origin + prefix, domain


def legacy_with_query(target: str, search: str) -> str:
    """Same join the legacy redirect script uses. The hash stays after the query."""
    if not search:
        return target
    hash_at = target.find("#")
    if hash_at >= 0:
        return target[:hash_at] + search + target[hash_at:]
    return target + search


def endpoint_allowed(value) -> bool:
    if value is None:
        return True
    if not isinstance(value, str):
        return False
    value = value.strip()
    return value == "" or APPS_SCRIPT_EXEC.fullmatch(value) is not None


def read_config_js(text: str) -> dict:
    marker = "window.FUNSTOCK_CONFIG ="
    start = text.find(marker)
    if start < 0:
        raise ValueError("config.js is missing FUNSTOCK_CONFIG")
    blob = text[start + len(marker) :].strip()
    if blob.endswith(";"):
        blob = blob[:-1].strip()
    return json.loads(blob)


def main() -> int:
    errors = []
    if not endpoint_allowed(""):
        fail(errors, "empty formEndpoint must stay valid")
    sample = "https://script.google.com/macros/s/AKfycbExampleDeploymentId/exec"
    if not endpoint_allowed(sample):
        fail(errors, "Apps Script /exec URL should be allowed")
    for bad in (
        "https://example.com/hook",
        "https://hooks.slack.com/services/T00/B00/secret",
        "https://script.google.com/macros/s/AKfycbExampleDeploymentId/dev",
        "http://script.google.com/macros/s/AKfycbExampleDeploymentId/exec",
    ):
        if endpoint_allowed(bad):
            fail(errors, f"formEndpoint should reject {bad}")
    host, custom_domain = configured_host()
    if not host.startswith("https://"):
        fail(errors, f"canonical host {host!r} is not https")
    pages = page_paths()
    if len(pages) != 30:
        fail(errors, f"expected 30 pages, found {len(pages)}")

    parsed = {}
    titles = {}
    descriptions = {}
    for public, path, lang, route in pages:
        if not path.is_file():
            fail(errors, f"missing file for {public}")
            continue
        text = path.read_text(encoding="utf-8")
        for token in FORBIDDEN:
            if token in text:
                fail(errors, f"forbidden token in {public}")
        if re.search(r'(?:href|src|action)="/', text):
            fail(errors, f"root-absolute link in {public}")
        parser = Parser()
        parser.feed(text)
        parsed[public] = (parser, lang, route, text)
        title = "".join(parser.title_parts).strip()
        desc = meta_content(parser, name="description")
        if parser.lang != lang:
            fail(errors, f"{public} lang={parser.lang!r} expected {lang}")
        if not title:
            fail(errors, f"{public} empty title")
        elif title in titles:
            fail(errors, f"duplicate title {title!r} on {public} and {titles[title]}")
        else:
            titles[public] = title
            titles[title] = public
        if len(desc) != 1 or not desc[0].strip():
            fail(errors, f"{public} needs one non-empty description")
        elif desc[0] in descriptions:
            fail(errors, f"duplicate description on {public}")
        else:
            descriptions[desc[0]] = public
        if parser.h1 != 1:
            fail(errors, f"{public} has {parser.h1} h1 elements")
        ogs = {
            "og:title": meta_content(parser, prop="og:title"),
            "og:description": meta_content(parser, prop="og:description"),
            "og:image": meta_content(parser, prop="og:image"),
        }
        for key, values in ogs.items():
            if len(values) != 1 or not values[0].strip():
                fail(errors, f"{public} missing {key}")
        if ogs["og:image"] and not ogs["og:image"][0].endswith("/assets/img/hero.webp"):
            fail(errors, f"{public} unexpected og:image")
        canonical = [item.get("href", "") for item in parser.links if item.get("rel") == "canonical"]
        if len(canonical) != 1 or not canonical[0].startswith(host):
            fail(errors, f"{public} canonical {canonical}")
        if "v2.funstock.org" in text:
            fail(errors, f"{public} still names v2.funstock.org")
        hreflang = {}
        for item in parser.links:
            if item.get("rel") == "alternate" and item.get("hreflang"):
                hreflang[item["hreflang"]] = item.get("href", "")
        if set(hreflang) != {"zh-Hant", "zh-Hans", "en", "x-default"}:
            fail(errors, f"{public} hreflang set {sorted(hreflang)}")
        page_text = "".join(parser.text)
        if ADDRESS[lang] not in page_text or EMAIL not in page_text:
            fail(errors, f"{public} missing localized footer address or email")
        if lang == "zh-Hans" and "香港新界屯門新平街2號" in page_text:
            fail(errors, f"{public} still uses the Traditional address line")
        if lang == "en" and "香港新界屯門新平街2號" in page_text and ADDRESS["en"] not in page_text:
            fail(errors, f"{public} English address line missing")
        for image in parser.images:
            alt = image.get("alt", "")
            src = image.get("src", "")
            if not alt.strip():
                fail(errors, f"{public} image missing alt: {src}")
            if not (src.endswith(".webp") or src.endswith(".svg")):
                fail(errors, f"{public} image is not webp or svg: {src}")
            if image.get("loading") != "lazy" and image.get("fetchpriority") != "high":
                fail(errors, f"{public} image missing lazy or high priority: {src}")
        if 'class="pending"' in text or "case-card" in text:
            fail(errors, f"{public} still has placeholder stamps or empty case cards")
        if route in PRODUCTS and "rfq-note" not in text:
            fail(errors, f"{public} missing the single RFQ footnote")
        if route == "cases" and parser.case_cards != 0:
            fail(errors, f"{public} has {parser.case_cards} case cards")
        if route in ("", "cases") and any(token in text for token in ("案例位", "案例位置", "Case slot", "素材待客戶提供", "Content pending client")):
            fail(errors, f"{public} still advertises empty case slots")
        if route == "":
            if "<video" not in text or "funstock-intro.mp4" not in text or "funstock-intro-poster.webp" not in text:
                fail(errors, f"{public} home is missing the company intro video")
            if 'playsinline' not in text or 'preload="metadata"' not in text or "controls" not in text:
                fail(errors, f"{public} intro video is missing controls, playsinline, or metadata preload")
        if route == "contact":
            if set(parser.form_names) != set(FORM_NAMES) or len(parser.form_names) != len(FORM_NAMES):
                fail(errors, f"{public} form names {parser.form_names}")
            if "data-thanks" not in parser.form_attrs:
                fail(errors, f"{public} form missing data-thanks")
        elif parser.form_names:
            fail(errors, f"{public} unexpected form")
        dupes = {item for item in parser.ids if parser.ids.count(item) > 1}
        if dupes:
            fail(errors, f"{public} duplicate ids {sorted(dupes)}")

    for public, (parser, lang, route, _text) in parsed.items():
        hreflang = {
            item["hreflang"]: item.get("href", "")
            for item in parser.links
            if item.get("rel") == "alternate" and item.get("hreflang")
        }
        canonical = [item.get("href", "") for item in parser.links if item.get("rel") == "canonical"][0]
        expected = {}
        for prefix, loc_lang in LOCALES:
            parts = [part for part in (prefix, route) if part]
            folder = "/".join(parts)
            url = host + "/" + (folder + "/" if folder else "")
            expected[loc_lang] = url
        expected["x-default"] = expected["zh-Hant"]
        if hreflang != expected:
            fail(errors, f"{public} hreflang mismatch {hreflang} != {expected}")
        if canonical != expected[lang]:
            fail(errors, f"{public} canonical {canonical} != {expected[lang]}")

    config_js = (ROOT / "assets" / "js" / "config.js").read_text(encoding="utf-8")
    if "G-XXXXXXXXXX" not in config_js:
        fail(errors, "GA placeholder missing")
    if '"whatsappE164": ""' not in config_js:
        fail(errors, "whatsapp number should stay empty")
    site_config = json.loads((ROOT / "site.config.json").read_text(encoding="utf-8"))
    configured = site_config.get("formEndpoint", "")
    if not endpoint_allowed(configured):
        fail(errors, "site.config.json formEndpoint must be empty or an https Apps Script /exec URL")
    try:
        generated = read_config_js(config_js)
    except (ValueError, json.JSONDecodeError) as exc:
        generated = {}
        fail(errors, f"config.js could not be read: {exc}")
    if generated.get("formEndpoint", None) != ("" if configured is None else str(configured).strip()):
        fail(errors, "config.js formEndpoint does not match site.config.json")
    if "https://script.google.com" in config_js and not str(configured or "").strip():
        fail(errors, "config.js contains an Apps Script URL while formEndpoint is empty")
    if site_config.get("gaMeasurementId") != "G-XXXXXXXXXX":
        fail(errors, "site.config.json GA id is not the placeholder")
    cname = (ROOT / "CNAME").read_text(encoding="utf-8").strip()
    if cname != custom_domain:
        fail(errors, f"CNAME is {cname!r}, expected {custom_domain!r}")
    if not (ROOT / ".nojekyll").is_file():
        fail(errors, "missing .nojekyll")
    robots = (ROOT / "robots.txt").read_text(encoding="utf-8")
    if f"Sitemap: {host}/sitemap.xml" not in robots:
        fail(errors, "robots.txt sitemap missing")
    if "v2.funstock.org" in robots or "v2.funstock.org" in config_js:
        fail(errors, "robots.txt or config.js still names v2.funstock.org")
    sitemap = (ROOT / "sitemap.xml").read_text(encoding="utf-8")
    if "v2.funstock.org" in sitemap:
        fail(errors, "sitemap.xml still names v2.funstock.org")
    locs = re.findall(r"<loc>(.*?)</loc>", sitemap)
    if len(locs) != 30:
        fail(errors, f"sitemap has {len(locs)} urls")
    legacy = {
        "products.html": f"{host}/#catalog",
        "services.html": f"{host}/",
        "process.html": f"{host}/#paths",
        "about.html": f"{host}/about/",
        "contact.html": f"{host}/contact/",
        "ecommerce.html": f"{host}/ecommerce/",
        "cases.html": f"{host}/cases/",
    }
    for filename, target in legacy.items():
        page = ROOT / filename
        if not page.is_file():
            fail(errors, f"missing legacy redirect {filename}")
            continue
        html_text = page.read_text(encoding="utf-8")
        if target not in html_text:
            fail(errors, f"{filename} does not name {target}")
        if f'rel="canonical" href="{target}"' not in html_text:
            fail(errors, f"{filename} canonical is not {target}")
        if 'name="robots" content="noindex"' not in html_text:
            fail(errors, f"{filename} missing noindex")
        if f'http-equiv="refresh" content="0; url={target}"' not in html_text:
            fail(errors, f"{filename} missing meta refresh")
        if "window.location.replace" not in html_text or "window.location.search" not in html_text:
            fail(errors, f"{filename} does not keep the query string")
        if 'target.slice(0, hashAt) + search + target.slice(hashAt)' not in html_text:
            fail(errors, f"{filename} would drop the query string in front of a hash")
    for filename in legacy:
        if any(loc.endswith("/" + filename) or loc.endswith(filename) for loc in locs):
            fail(errors, f"sitemap loc includes {filename}")
    home_html = (ROOT / "index.html").read_text(encoding="utf-8")
    if 'http-equiv="refresh"' in home_html:
        fail(errors, "index.html is a redirect; it must stay the homepage")
    if 'id="catalog"' not in home_html:
        fail(errors, "homepage is missing id=catalog")
    if 'id="paths"' not in home_html:
        fail(errors, "homepage is missing id=paths on the two delivery paths")
    if legacy_with_query(f"{host}/#catalog", "?keep=1") != f"{host}/?keep=1#catalog":
        fail(errors, "query string would not stay in front of #catalog")
    if legacy_with_query(f"{host}/about/", "?keep=1") != f"{host}/about/?keep=1":
        fail(errors, "query string would not stay on /about/")
    if sitemap.count('hreflang="zh-Hant"') != 30 or sitemap.count('hreflang="x-default"') != 30:
        fail(errors, "sitemap hreflang alternates incomplete")
    for _public, path, _lang, _route in pages:
        if path.is_file():
            folder = path.parent
            for match in re.findall(r'(?:href|src|poster)="([^"]+)"', path.read_text(encoding="utf-8")):
                if match.startswith(("mailto:", "#", "https:", "http:", "javascript:")):
                    continue
                target = (folder / match.split("#", 1)[0].split("?", 1)[0]).resolve()
                if target.is_dir():
                    target = target / "index.html"
                if not target.is_file():
                    fail(errors, f"broken relative target {match} from {path.relative_to(ROOT)}")

    if errors:
        print(f"FAIL {len(errors)}")
        for item in errors:
            print(" -", item)
        return 1
    print(f"PASS static checks: {len(parsed)} pages")
    print(f"unique titles: {sum(1 for key in titles if str(key).startswith('/'))}")
    print(f"unique descriptions: {len(descriptions)}")
    print("hreflang, canonical, footer, images, form fields, sitemap, CNAME: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
