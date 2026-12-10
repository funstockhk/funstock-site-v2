#!/usr/bin/env python3
"""Generate the static FUNSTOCK site from scripts/content.py and site.config.json.

Internal links are computed only by rel_dir() / rel_file() so pages work at a
domain root (funstock.org) and under a project path (/funstock-site-v2/).
pathPrefix affects canonical, hreflang, sitemap, Open Graph, and JSON-LD URLs.
It is not baked into href/src of in-site links.
"""

from __future__ import annotations

import html
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from content import LOCALES  # noqa: E402

ROUTE_PATH = {
    "home": "",
    "about": "about",
    "electronics": "products/electronics",
    "hardware": "products/hardware",
    "fpc": "products/fpc",
    "ecommerce": "ecommerce",
    "cases": "cases",
    "contact": "contact",
    "thanks": "thanks",
    "privacy": "privacy",
}

CRUMBS = {
    "home": ["home"],
    "about": ["home", "about"],
    "electronics": ["home", "electronics"],
    "hardware": ["home", "hardware"],
    "fpc": ["home", "fpc"],
    "ecommerce": ["home", "ecommerce"],
    "cases": ["home", "cases"],
    "contact": ["home", "contact"],
    "thanks": ["home", "thanks"],
    "privacy": ["home", "privacy"],
}

PRODUCT_IDS = ("electronics", "hardware", "fpc")
ADDRESS = "香港新界屯門新平街2號"
EMAIL = "Funstockhk@gmail.com"
WHATSAPP_PLACEHOLDERS = {
    "",
    "todo",
    "placeholder",
    "xxx",
    "xxxxxxxx",
    "whatsapp",
    "wa",
    "tbd",
    "none",
    "n/a",
    "na",
}
IMAGES = {
    "electronics": ("assets/img/electronics.webp", 960, 640),
    "hardware": ("assets/img/hardware.webp", 960, 640),
    "fpc": ("assets/img/fpc.webp", 960, 640),
    "ecommerce": ("assets/img/ecommerce.webp", 1024, 572),
    "hero": ("assets/img/hero.webp", 1920, 1080),
}
LOGO = "assets/logo-horizontal.svg"
LOGO_WHITE = "assets/logo-horizontal-white.svg"
OG = IMAGES["hero"][0]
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
# Empty stays valid. A deployed Web App URL is the only non-empty value allowed.
APPS_SCRIPT_EXEC = re.compile(r"^https://script\.google\.com/macros/s/[A-Za-z0-9_-]+/exec$")


def esc(value: object) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def rel_dir(from_dir: str, to_dir: str) -> str:
    src = from_dir or "."
    dst = to_dir or "."
    rel = os.path.relpath(dst, src).replace("\\", "/")
    if rel == ".":
        return "./"
    return rel.rstrip("/") + "/"


def rel_file(from_dir: str, file_rel: str) -> str:
    src = from_dir or "."
    return os.path.relpath(file_rel, src).replace("\\", "/")


def dir_for(locale: dict, page_id: str) -> str:
    # 404.html is generated at the site root. It is not a locale route.
    if page_id == "notfound":
        return ""
    parts = [part for part in (locale["prefix"], ROUTE_PATH[page_id]) if part]
    return "/".join(parts)


def whatsapp_digits(config: dict) -> str:
    """Return digits for a real WhatsApp number, or "" when unset or a placeholder.

    site.config.json key: whatsappE164. Empty, a word such as TODO / placeholder,
    any value containing letters, fewer than 8 digits, more than 15 digits, or
    all zeros is treated as not configured.
    """
    raw = str(config.get("whatsappE164") or "").strip()
    if raw.lower() in WHATSAPP_PLACEHOLDERS:
        return ""
    if re.search(r"[A-Za-z]", raw):
        return ""
    digits = re.sub(r"\D", "", raw)
    if not 8 <= len(digits) <= 15:
        return ""
    if set(digits) == {"0"}:
        return ""
    return digits


def with_email(text: str) -> str:
    link = f'<a href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a>'
    return esc(text).replace("{email}", link)


def whatsapp_slot(ui: dict, config: dict) -> str:
    if not whatsapp_digits(config):
        return ""
    return (
        '<div class="footer-actions" data-whatsapp-slot>'
        f'<button type="button" class="linkish" data-whatsapp data-pending="{esc(ui["whatsapp_pending"])}">WhatsApp</button>'
        '<p data-whatsapp-status role="status" hidden></p>'
        "</div>"
    )


def public_path(locale: dict, page_id: str) -> str:
    folder = dir_for(locale, page_id)
    return "/" + folder + "/" if folder else "/"


def form_endpoint_value(config: dict) -> str:
    """Return a stripped endpoint, or exit when the value is not empty and not a Web App /exec URL."""
    value = config.get("formEndpoint", "")
    if value is None:
        return ""
    if not isinstance(value, str):
        raise SystemExit("formEndpoint must be a string")
    value = value.strip()
    if value and not APPS_SCRIPT_EXEC.fullmatch(value):
        raise SystemExit(
            "formEndpoint must be empty or https://script.google.com/macros/s/<id>/exec"
        )
    return value


def load_config() -> dict:
    config = json.loads((ROOT / "site.config.json").read_text(encoding="utf-8"))
    origin = str(config.get("canonicalOrigin", "")).rstrip("/")
    prefix = str(config.get("pathPrefix", "")).rstrip("/")
    if not origin.startswith("https://"):
        raise SystemExit("canonicalOrigin must be an https URL")
    if prefix and not prefix.startswith("/"):
        raise SystemExit("pathPrefix must be empty or start with /")
    domain = str(config.get("customDomain", "")).strip()
    endpoint = form_endpoint_value(config)
    config["formEndpoint"] = endpoint
    config["canonicalOrigin"] = origin
    config["pathPrefix"] = prefix
    config["customDomain"] = domain
    blob = json.dumps(config)
    for token in FORBIDDEN:
        if token not in blob:
            continue
        if token == "https://script.google.com" and endpoint and blob.count(token) == 1:
            continue
        raise SystemExit(f"Refusing to build; config contains forbidden token {token}")
    return config


def absolute(config: dict, locale: dict, page_id: str) -> str:
    return config["canonicalOrigin"] + config["pathPrefix"] + public_path(locale, page_id)


def asset_url(config: dict, path: str) -> str:
    return config["canonicalOrigin"] + config["pathPrefix"] + "/" + path.lstrip("/")


def json_ld(obj: object) -> str:
    raw = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    raw = raw.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return '<script type="application/ld+json">' + raw + "</script>"


def render_table(caption: str, rows: list, col_item: str, col_status: str) -> str:
    body = []
    for row in rows:
        if not row.get("value"):
            continue
        body.append(
            "<tr>"
            f'<th scope="row">{esc(row["label"])}</th>'
            f"<td>{esc(row['value'])}</td>"
            "</tr>"
        )
    return (
        f'<div class="table-wrap" tabindex="0" role="region" aria-label="{esc(caption)}">'
        "<table>"
        f"<caption>{esc(caption)}</caption>"
        "<thead><tr>"
        f'<th scope="col">{esc(col_item)}</th>'
        f'<th scope="col">{esc(col_status)}</th>'
        "</tr></thead><tbody>"
        + "".join(body)
        + "</tbody></table></div>"
    )


def render_figure(src: str, alt: str, caption: str, width: int, height: int) -> str:
    return (
        '<figure class="figure">'
        f'<img src="{esc(src)}" alt="{esc(alt)}" width="{width}" height="{height}" loading="lazy" decoding="async">'
        f"<figcaption>{esc(caption)}</figcaption>"
        "</figure>"
    )


def render_paragraphs(paragraphs: list[str]) -> str:
    return '<div class="prose">' + "".join(f"<p>{esc(text)}</p>" for text in paragraphs) + "</div>"


def fold(summary: str, body: str) -> str:
    return f'<details class="fold"><summary>{esc(summary)}</summary><div class="fold-body">{body}</div></details>'


def render_expo(page: dict) -> str:
    labels = page["expo_labels"]
    columns = []
    for column in page["expo_columns"]:
        items = []
        for item in column["items"]:
            rows = []
            for key in ("name", "when", "products", "market"):
                if key == "when":
                    value = "<br>".join(esc(line) for line in str(item[key]).split("\n"))
                else:
                    value = esc(item[key])
                rows.append(f"<p><strong>{esc(labels[key])}</strong><span>{value}</span></p>")
            items.append(f'<div class="expo-item">{"".join(rows)}</div>')
        columns.append(
            f'<article class="expo-card"><h3>{esc(column["title"])}</h3>{"".join(items)}</article>'
        )
    return (
        '<section class="section expo-preview">'
        f'<div class="section-head"><p class="kicker">{esc(page["expo_kicker"])}</p>'
        f'<h2>{esc(page["expo_title"])}</h2></div>'
        f'<div class="expo-grid">{"".join(columns)}</div>'
        "</section>"
    )


def render_band(copy: str, href: str, label: str) -> str:
    return (
        '<aside class="band"><div class="wrap cta-row">'
        f"<p>{esc(copy)}</p>"
        f'<a class="btn btn-primary" href="{esc(href)}">{esc(label)}</a>'
        "</div></aside>"
    )


def props_from(rows: list) -> list:
    return [
        {"@type": "PropertyValue", "name": row["label"], "value": row["value"]}
        for row in rows
        if row.get("value")
    ]


class Builder:
    def __init__(self, config: dict):
        self.config = config

    def href(self, locale: dict, from_id: str, to_id: str) -> str:
        return rel_dir(dir_for(locale, from_id), dir_for(locale, to_id))

    def file_href(self, locale: dict, page_id: str, path: str) -> str:
        return rel_file(dir_for(locale, page_id), path)

    def render_nav(self, locale: dict, ui: dict, page_id: str) -> str:
        items = []
        for item in ui["nav"]:
            children = item.get("children")
            if children:
                child_html = []
                active = False
                for child in children:
                    current = child["id"] == page_id
                    active = active or current
                    aria = ' aria-current="page"' if current else ""
                    href = self.href(locale, page_id, child["id"])
                    child_html.append(f'<li><a href="{esc(href)}"{aria}>{esc(child["label"])}</a></li>')
                current = " is-current" if active else ""
                items.append(
                    f'<li><details class="nav-drop{current}">'
                    + f"<summary>{esc(item['label'])}</summary>"
                    + f'<ul class="nav-sub">{"".join(child_html)}</ul></details></li>'
                )
            else:
                aria = ' aria-current="page"' if item["id"] == page_id else ""
                href = self.href(locale, page_id, item["id"])
                items.append(f'<li><a href="{esc(href)}"{aria}>{esc(item["label"])}</a></li>')
        return (
            f'<nav class="site-nav" id="site-nav" aria-label="{esc(ui["nav_label"])}">'
            f'<ul class="nav-list">{"".join(items)}</ul></nav>'
        )

    def render_header(self, locale: dict, ui: dict, page_id: str) -> str:
        home = self.href(locale, page_id, "home")
        locales = []
        for other in LOCALES:
            if page_id == "notfound":
                href = rel_dir("", dir_for(other, "home"))
                current = ""
            else:
                href = rel_dir(dir_for(locale, page_id), dir_for(other, page_id))
                current = ' aria-current="page"' if other["id"] == locale["id"] else ""
            locales.append(
                f'<li><a href="{esc(href)}" hreflang="{esc(other["html_lang"])}" '
                f'lang="{esc(other["html_lang"])}"{current}>{esc(other["switch"])}</a></li>'
            )
        logo = self.file_href(locale, page_id, LOGO)
        contact = self.href(locale, page_id, "contact")
        return (
            '<header class="site-header"><div class="wrap header-bar">'
            f'<a class="brand" href="{esc(home)}"><img class="logo" src="{esc(logo)}" alt="趣倉有限公司 FUNSTOCK LIMITED" width="187" height="64" fetchpriority="high"></a>'
            + self.render_nav(locale, ui, page_id)
            + '<div class="header-end">'
            f'<nav class="locale-nav" aria-label="{esc(ui["locale_label"])}"><ul>{"".join(locales)}</ul></nav>'
            f'<a class="btn btn-amber header-cta" href="{esc(contact)}">{esc(ui["header_cta"])}</a>'
            f'<button type="button" class="nav-btn" data-nav-toggle aria-expanded="false" aria-controls="site-nav" '
            f'data-label-open="{esc(ui["menu_open"])}" data-label-close="{esc(ui["menu_close"])}">'
            f'{esc(ui["menu_open"])}</button>'
            "</div></div></header>"
        )

    def render_footer(self, locale: dict, ui: dict, page_id: str) -> str:
        privacy = self.href(locale, page_id, "privacy")
        contact = self.href(locale, page_id, "contact")
        privacy_current = ' aria-current="page"' if page_id == "privacy" else ""
        contact_current = ' aria-current="page"' if page_id == "contact" else ""
        gloss = f"<p>{esc(ui['address_gloss'])}</p>" if ui.get("address_gloss") else ""
        logo = self.file_href(locale, page_id, LOGO_WHITE)
        return (
            '<footer class="site-footer"><div class="wrap footer-grid">'
            "<div>"
            f'<img class="footer-logo" src="{esc(logo)}" alt="FUNSTOCK LIMITED" width="187" height="64" loading="lazy">'
            f"<p>{esc(ui['footer_blurb'])}</p>"
            "</div><div>"
            f"<p><strong>{esc(ui['address_label'])}</strong><br>{esc(ui.get('address_line') or ADDRESS)}</p>"
            f"{gloss}"
            f"<p><strong>{esc(ui['email_label'])}</strong><br>"
            f'<a href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a></p>'
            + whatsapp_slot(ui, self.config)
            + f'<nav class="footer-nav" aria-label="{esc(ui["footer_label"])}"><ul>'
            f'<li><a href="{esc(contact)}"{contact_current}>{esc(ui["crumb"]["contact"])}</a></li>'
            f'<li><a href="{esc(privacy)}"{privacy_current}>{esc(ui["privacy_label"])}</a></li>'
            "</ul></nav>"
            f"<p>© 2026 {esc(ui['rights'])}</p>"
            "</div></div></footer>"
        )

    def render_crumbs(self, locale: dict, ui: dict, page_id: str) -> str:
        ids = CRUMBS.get(page_id)
        if not ids or len(ids) < 2:
            return ""
        parts = []
        for index, crumb_id in enumerate(ids):
            label = ui["crumb"][crumb_id]
            if index == len(ids) - 1:
                parts.append(f'<li><span aria-current="page">{esc(label)}</span></li>')
            else:
                href = self.href(locale, page_id, crumb_id)
                parts.append(f'<li><a href="{esc(href)}">{esc(label)}</a></li>')
        return (
            f'<nav class="crumbs" aria-label="{esc(ui["crumb_label"])}">'
            f'<ol>{"".join(parts)}</ol></nav>'
        )

    def head(self, locale: dict, ui: dict, page_id: str, page: dict) -> str:
        canonical = absolute(self.config, locale, page_id)
        title = page["title"]
        description = page["description"]
        alternates = []
        for other in LOCALES:
            href = absolute(self.config, other, page_id)
            alternates.append(
                f'<link rel="alternate" hreflang="{esc(other["html_lang"])}" href="{esc(href)}">'
            )
        xdefault = absolute(self.config, LOCALES[0], page_id)
        alternates.append(f'<link rel="alternate" hreflang="x-default" href="{esc(xdefault)}">')
        og_image = asset_url(self.config, OG)
        css = self.file_href(locale, page_id, "assets/css/site.css")
        icon = self.file_href(locale, page_id, "assets/favicon.svg")
        og_alts = []
        for other in LOCALES:
            if other["id"] == locale["id"]:
                continue
            og_alts.append(f'<meta property="og:locale:alternate" content="{esc(other["og"])}">')
        return (
            "<!DOCTYPE html>\n"
            f'<html lang="{esc(locale["html_lang"])}">\n<head>\n'
            '<meta charset="utf-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<meta name="color-scheme" content="light">\n'
            f"<title>{esc(title)}</title>\n"
            f'<meta name="description" content="{esc(description)}">\n'
            f'<link rel="canonical" href="{esc(canonical)}">\n'
            + "\n".join(alternates)
            + "\n"
            '<meta property="og:type" content="website">\n'
            '<meta property="og:site_name" content="FUNSTOCK">\n'
            f'<meta property="og:locale" content="{esc(locale["og"])}">\n'
            + "\n".join(og_alts)
            + "\n"
            f'<meta property="og:title" content="{esc(title)}">\n'
            f'<meta property="og:description" content="{esc(description)}">\n'
            f'<meta property="og:url" content="{esc(canonical)}">\n'
            f'<meta property="og:image" content="{esc(og_image)}">\n'
            f'<meta property="og:image:alt" content="{esc(ui["og_image_alt"])}">\n'
            '<meta property="og:image:width" content="1920">\n'
            '<meta property="og:image:height" content="1080">\n'
            '<meta name="twitter:card" content="summary_large_image">\n'
            f'<meta name="twitter:title" content="{esc(title)}">\n'
            f'<meta name="twitter:description" content="{esc(description)}">\n'
            f'<meta name="twitter:image" content="{esc(og_image)}">\n'
            '<meta name="theme-color" content="#0B2545">\n'
            '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
            '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Noto+Sans+SC:wght@400;500;700&family=Noto+Sans+TC:wght@400;500;700&display=swap">\n'
            f'<link rel="icon" href="{esc(icon)}" type="image/svg+xml">\n'
            f'<link rel="stylesheet" href="{esc(css)}">\n'
            "<!-- Generated by scripts/build.py. Edit scripts/content_*.py and site.config.json, then rebuild. -->\n"
            "<!-- GA4 measurement id lives in assets/js/config.js (G-XXXXXXXXXX). site.js loads gtag only after that id is a real G- id. Events: form_submit, whatsapp_click. -->\n"
            "<noscript><style>@media (max-width: 860px){.site-nav{display:block !important}.nav-btn{display:none !important}}</style></noscript>\n"
            "</head>\n"
        )

    def structured(self, locale: dict, ui: dict, page_id: str, page: dict) -> str:
        canonical = absolute(self.config, locale, page_id)
        site_root = self.config["canonicalOrigin"] + self.config["pathPrefix"] + "/"
        page_type = "WebPage"
        if page_id == "about":
            page_type = "AboutPage"
        elif page_id == "contact":
            page_type = "ContactPage"
        graph = [
            {
                "@type": page_type,
                "@id": canonical + "#webpage",
                "url": canonical,
                "name": page["title"],
                "description": page["description"],
                "inLanguage": locale["html_lang"],
                "isPartOf": {"@type": "WebSite", "name": "FUNSTOCK", "url": site_root},
                "publisher": {
                    "@type": "Organization",
                    "name": "FUNSTOCK LIMITED",
                    "url": site_root,
                },
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {
                        "@type": "ListItem",
                        "position": index,
                        "name": ui["crumb"][crumb_id],
                        "item": absolute(self.config, locale, crumb_id),
                    }
                    for index, crumb_id in enumerate(CRUMBS[page_id], start=1)
                ],
            },
        ]
        if page_id == "home":
            graph.append(
                {
                    "@type": "Organization",
                    "name": "FUNSTOCK LIMITED",
                    "alternateName": ["FUNSTOCK", "趣倉有限公司"],
                    "url": site_root,
                    "email": EMAIL,
                    "address": {
                        "@type": "PostalAddress",
                        "streetAddress": ui.get("address_line") or ADDRESS,
                        "addressLocality": ui.get("address_locality") or "屯門",
                        "addressRegion": "新界",
                        "addressCountry": "HK",
                    },
                }
            )
            graph.append(
                {
                    "@type": "WebSite",
                    "name": "FUNSTOCK",
                    "url": site_root,
                    "inLanguage": ["zh-Hant", "zh-Hans", "en"],
                    "publisher": {"@type": "Organization", "name": "FUNSTOCK LIMITED"},
                }
            )
        if page_id in PRODUCT_IDS:
            graph.append(
                {
                    "@type": "Product",
                    "name": page["h1"],
                    "category": page["category"],
                    "description": page["description"],
                    "image": asset_url(self.config, IMAGES[page_id][0]),
                    "brand": {"@type": "Brand", "name": "FUNSTOCK"},
                    "url": canonical,
                    "additionalProperty": props_from(page["scope_rows"]),
                }
            )
        if page_id == "ecommerce":
            graph.append(
                {
                    "@type": "Service",
                    "name": page["h1"],
                    "serviceType": page["h1"],
                    "description": page["description"],
                    "image": asset_url(self.config, IMAGES["ecommerce"][0]),
                    "url": canonical,
                    "provider": {"@type": "Organization", "name": "FUNSTOCK LIMITED", "url": site_root},
                    "additionalProperty": [
                        {"@type": "PropertyValue", "name": item["title"], "value": item["text"]}
                        for item in page["platforms"]
                    ],
                }
            )
        return json_ld({"@context": "https://schema.org", "@graph": graph})

    def photo(self, locale: dict, page_id: str, key: str, alt: str, eager: bool = False) -> str:
        path, width, height = IMAGES[key]
        src = self.file_href(locale, page_id, path)
        priority = 'fetchpriority="high"' if eager else 'loading="lazy"'
        return (
            f'<img src="{esc(src)}" alt="{esc(alt)}" width="{width}" height="{height}" '
            f'decoding="async" {priority}>'
        )

    def shell(self, locale: dict, ui: dict, page_id: str, page: dict, inner: str, band: str = "", lead: str = "") -> str:
        js_config = self.file_href(locale, page_id, "assets/js/config.js")
        js_site = self.file_href(locale, page_id, "assets/js/site.js")
        return (
            self.head(locale, ui, page_id, page)
            + f'<body class="locale-{esc(locale["id"])} page-{esc(page_id)}">\n'
            + f'<a class="skip" href="#content">{esc(ui["skip"])}</a>\n'
            + self.render_header(locale, ui, page_id)
            + '<main id="content" tabindex="-1">'
            + lead
            + '<div class="wrap">'
            + self.render_crumbs(locale, ui, page_id)
            + f"{inner}</div>{band}</main>"
            + self.render_footer(locale, ui, page_id)
            + self.structured(locale, ui, page_id, page)
            + f'<script src="{esc(js_config)}"></script>'
            + f'<script src="{esc(js_site)}"></script>'
            + "</body></html>\n"
        )

    def home(self, locale: dict, ui: dict, page: dict) -> str:
        contact = self.href(locale, "home", "contact")
        poster = self.file_href(locale, "home", "assets/video/funstock-intro-poster.webp")
        video = self.file_href(locale, "home", "assets/video/funstock-intro.mp4")
        hero_video = (
            f'<video class="hero-video" controls playsinline webkit-playsinline preload="metadata" '
            f'poster="{esc(poster)}" src="{esc(video)}" width="1280" height="720" '
            f'aria-label="{esc(page["hero_alt"])}"></video>'
        )
        cards = []
        for line in page["lines"]:
            href = self.href(locale, "home", line["id"])
            img = self.photo(locale, "home", line["id"], line["title"])
            cards.append(
                f'<a class="tile" href="{esc(href)}">{img}<span><strong>{esc(line["title"])}</strong>'
                f'<small>{esc(line["text"])}</small></span></a>'
            )
        services = "".join(
            f'<article class="info-card"><h3>{esc(item["title"])}</h3><p>{esc(item["text"])}</p></article>'
            for item in page["services"]
        )
        platforms = "".join(
            f'<article class="platform"><h3>{esc(item["title"])}</h3><p>{esc(item["text"])}</p></article>'
            for item in page["platforms"]
        )

        def steps(items: list, detailed: bool) -> str:
            rows = []
            you = page.get("you_label", "")
            us = page.get("us_label", "")
            for index, step in enumerate(items, start=1):
                duty = ""
                if detailed and (step.get("you") or step.get("us")):
                    duty = (
                        f'<p class="duty"><strong>{esc(you)}</strong> {esc(step.get("you", ""))}'
                        f'<br><strong>{esc(us)}</strong> {esc(step.get("us", ""))}</p>'
                    )
                rows.append(
                    f'<li><span class="num">{index}</span><div><h3>{esc(step["title"])}</h3>'
                    f'<p>{esc(step["text"])}</p>{duty}</div></li>'
                )
            return "".join(rows)

        audiences = "".join(
            f'<article class="info-card"><h3>{esc(item["title"])}</h3><p>{esc(item["text"])}</p></article>'
            for item in page["audiences"]
        )
        faqs = "".join(
            f'<div class="faq-static"><h3>{esc(item["q"])}</h3><p>{esc(item["a"])}</p></div>'
            for item in page["faqs"]
        )
        checklist = "".join(f"<li>{esc(item)}</li>" for item in page["checklist"])
        window_html = '<div class="prose">' + "".join(f"<p>{esc(text)}</p>" for text in page["window"]) + "</div>"
        checklist_html = f'<ul class="plain-list">{checklist}</ul>'

        lead = (
            '<section class="hero"><div class="wrap">'
            '<div class="hero-grid"><div>'
            f'<p class="kicker">{esc(page["kicker"])}</p>'
            f'<h1>{esc(page["h1"])}</h1>'
            f'<p class="hero-sub">{esc(page["hero_sub"])}</p>'
            f'<p class="lede">{esc(page["lede"])}</p>'
            '<div class="actions">'
            f'<a class="btn btn-amber" href="{esc(contact)}">{esc(page["primary_cta"])}</a>'
            f'<a class="btn btn-ghost" href="#catalog">{esc(page["secondary_cta"])}</a>'
            "</div></div>"
            f'<div class="hero-photo">{hero_video}</div></div>'
            f'<div class="hero-tiles" id="catalog">{"".join(cards)}</div>'
            f'<p class="hero-note">{esc(page["footnote"])}</p>'
            "</div></section>"
        )
        inner = (
            f'<section class="section"><div class="section-head"><p class="kicker">{esc(page["services_kicker"])}</p>'
            f'<h2>{esc(page["services_title"])}</h2></div><div class="grid-3">{services}</div></section>'
            f'<section class="section band-paper"><div class="section-head"><p class="kicker">{esc(page["platforms_kicker"])}</p>'
            f'<h2>{esc(page["platforms_title"])}</h2></div><div class="grid-4">{platforms}</div></section>'
            f'<section class="section" id="paths"><div class="section-head"><p class="kicker">{esc(page["process_kicker"])}</p>'
            f'<h2>{esc(page["process_title"])}</h2></div><div class="process-grid">'
            f'<div class="process-col"><h3>{esc(page["trade_title"])}</h3><ol class="steps">{steps(page["trade_steps"], False)}</ol>'
            + fold(page["detail_label"], f'<ol class="steps">{steps(page["trade_steps"], True)}</ol>')
            + "</div>"
            f'<div class="process-col"><h3>{esc(page["dtc_title"])}</h3><ol class="steps">{steps(page["dtc_steps"], False)}</ol>'
            + fold(page["detail_label"], f'<ol class="steps">{steps(page["dtc_steps"], True)}</ol>')
            + "</div></div></section>"
            f'<section class="section band-paper"><div class="section-head"><h2>{esc(page["audiences_title"])}</h2></div>'
            f'<div class="grid-4">{audiences}</div></section>'
            + render_expo(page)
            + '<section class="section bottom-rich"><div class="bottom-grid">'
            '<div class="bottom-stack">'
            f'<article class="bottom-card"><h2>{esc(page["window_title"])}</h2>{window_html}</article>'
            f'<article class="bottom-card"><h2>{esc(page["checklist_title"])}</h2>{checklist_html}</article>'
            "</div>"
            f'<article class="bottom-card"><h2>{esc(page["faq_title"])}</h2>{faqs}</article>'
            "</div></section>"
        )
        band = (
            '<section class="cta-band"><div class="wrap"><div>'
            f'<h2>{esc(page["cta_title"])}</h2><p>{esc(page["cta_text"])}</p></div>'
            f'<a class="btn btn-amber" href="{esc(contact)}">{esc(page["cta_label"])}</a>'
            "</div></section>"
        )
        return self.shell(locale, ui, "home", page, inner, band, lead)

    def about(self, locale: dict, ui: dict, page: dict) -> str:
        contact = self.href(locale, "about", "contact")
        photo = self.photo(locale, "about", "hero", page["image_alt"])
        focus = "".join(f"<li>{esc(item)}</li>" for item in page["focus"])
        lines = "".join(
            f'<article class="info-card"><h3>{esc(item["title"])}</h3><p>{esc(item["text"])}</p></article>'
            for item in page["lines"]
        )
        collab = "".join(
            f'<li><span class="num">{index}</span><div><h3>{esc(step["title"])}</h3><p>{esc(step["text"])}</p></div></li>'
            for index, step in enumerate(page["collab"], start=1)
        )
        values = "".join(
            f'<article class="info-card"><h3>{esc(item["title"])}</h3><p>{esc(item["text"])}</p></article>'
            for item in page["values"]
        )
        inner = (
            '<div class="page-hero">'
            f'<p class="kicker">{esc(page["kicker"])}</p>'
            f'<h1>{esc(page["h1"])}</h1>'
            f'<p class="lede">{esc(page["lede"])}</p></div>'
            f'<div class="split">{photo}<div>'
            + render_paragraphs(page["paragraphs"])
            + f'<h2>{esc(page["focus_title"])}</h2><ul class="plain-list">{focus}</ul></div></div>'
            + f'<h2>{esc(page["lines_title"])}</h2><div class="grid-4">{lines}</div>'
            + fold(page["collab_title"], f'<ol class="steps">{collab}</ol>')
            + f'<h2>{esc(page["values_title"])}</h2><div class="grid-3">{values}</div>'
            + render_table(page["facts_caption"], page["facts"], ui["col_item"], ui["col_status"])
        )
        band = (
            '<section class="cta-band"><div class="wrap"><div><h2>'
            + esc(page["cta"])
            + "</h2></div>"
            + f'<a class="btn btn-amber" href="{esc(contact)}">{esc(ui["header_cta"])}</a></div></section>'
        )
        return self.shell(locale, ui, "about", page, inner, band)

    def product(self, locale: dict, ui: dict, page_id: str, page: dict) -> str:
        contact = self.href(locale, page_id, "contact") + "?category=" + page_id
        photo = self.photo(locale, page_id, page_id, page["image_alt"], eager=True)
        highlights = "".join(
            f'<article class="info-card"><h3>{esc(item["title"])}</h3><p>{esc(item["text"])}</p></article>'
            if isinstance(item, dict)
            else f"<li>{esc(item)}</li>"
            for item in page["highlights"]
        )
        highlight_wrap = (
            f'<div class="grid-2">{highlights}</div>'
            if page["highlights"] and isinstance(page["highlights"][0], dict)
            else f'<ul class="plain-list">{highlights}</ul>'
        )
        flow = "".join(
            f'<li><span class="num">{index}</span><div><h3>{esc(step["title"])}</h3><p>{esc(step["text"])}</p></div></li>'
            for index, step in enumerate(page["flow"], start=1)
        )
        checklist = "".join(f"<li>{esc(item)}</li>" for item in page["checklist"])
        others = []
        for other_id in list(PRODUCT_IDS) + ["ecommerce"]:
            if other_id == page_id:
                continue
            href = self.href(locale, page_id, other_id)
            img = self.photo(locale, page_id, other_id, ui["crumb"][other_id])
            others.append(
                f'<a class="photo-card" href="{esc(href)}">{img}<div><h3>{esc(ui["crumb"][other_id])}</h3></div></a>'
            )
        inner = (
            '<div class="page-hero">'
            f'<p class="kicker">{esc(page["kicker"])}</p>'
            f'<h1>{esc(page["h1"])}</h1>'
            f'<p class="lede">{esc(page["lede"])}</p></div>'
            + photo.replace("<img ", '<img class="feature-img" ', 1)
            + '<div class="split"><div>'
            + render_paragraphs(page["paragraphs"])
            + f'<h2>{esc(page["highlights_title"])}</h2>{highlight_wrap}</div><div>'
            + fold(
                page["scope_title"],
                render_table(page["scope_caption"], page["scope_rows"], ui["col_item"], ui["col_status"]),
            )
            + f'<p class="rfq-note">{esc(ui["rfq_note"])}</p></div></div>'
            + f'<h2>{esc(page["flow_title"])}</h2><p class="kicker">{esc(page["flow_kicker"])}</p>'
            + f'<ol class="steps flow-{esc(page["flow_kind"])}">{flow}</ol>'
            + fold(page["checklist_title"], f'<ul class="plain-list">{checklist}</ul>')
            + f'<h2>{esc(ui["other_title"])}</h2><div class="grid-3">{"".join(others)}</div>'
        )
        band = (
            '<section class="cta-band"><div class="wrap"><div><h2>'
            + esc(page["cta"])
            + "</h2></div>"
            + f'<a class="btn btn-amber" href="{esc(contact)}">{esc(ui["header_cta"])}</a></div></section>'
        )
        return self.shell(locale, ui, page_id, page, inner, band)

    def ecommerce(self, locale: dict, ui: dict, page: dict) -> str:
        contact = self.href(locale, "ecommerce", "contact") + "?category=ecommerce"
        photo = self.photo(locale, "ecommerce", "ecommerce", page["image_alt"], eager=True)
        cards = []
        for item in page["platforms"]:
            points = "".join(f"<li>{esc(point)}</li>" for point in item.get("points", []))
            cards.append(
                f'<article class="platform"><h3>{esc(item["title"])}</h3><p>{esc(item["text"])}</p>'
                + fold(page["points_label"], f"<ul>{points}</ul>")
                + "</article>"
            )
        packs = []
        for pack in page["packages"]:
            featured = " featured" if pack.get("featured") else ""
            flag = f'<p class="flag">{esc(pack["flag"])}</p>' if pack.get("flag") else ""
            items = "".join(f"<li>{esc(point)}</li>" for point in pack["items"])
            packs.append(
                f'<article class="pack{featured}">{flag}<h3>{esc(pack["title"])}</h3>'
                f'<p>{esc(pack["fit"])}</p><p><strong>{esc(pack["price"])}</strong></p>'
                + fold(page["include_label"], f"<ul>{items}</ul>")
                + "</article>"
            )
        start = "".join(
            f'<li><span class="num">{index}</span><div><h3>{esc(step["title"])}</h3><p>{esc(step["text"])}</p></div></li>'
            for index, step in enumerate(page["start"], start=1)
        )
        faqs = "".join(
            f'<details class="faq"><summary>{esc(item["q"])}</summary><p>{esc(item["a"])}</p></details>'
            for item in page["faqs"]
        )
        inner = (
            '<div class="page-hero">'
            f'<p class="kicker">{esc(page["kicker"])}</p>'
            f'<h1>{esc(page["h1"])}</h1>'
            f'<p class="lede">{esc(page["lede"])}</p></div>'
            + photo.replace("<img ", '<img class="feature-img" ', 1)
            + render_paragraphs(page["paragraphs"])
            + f'<h2>{esc(page["platforms_title"])}</h2><div class="grid-2">{"".join(cards)}</div>'
            + f'<h2>{esc(page["packages_title"])}</h2><div class="grid-3">{"".join(packs)}</div>'
            + f'<h2>{esc(page["start_title"])}</h2><ol class="steps">{start}</ol>'
            + fold(
                page["split_title"],
                f'<div class="check-grid"><div><h3>{esc(page["we_title"])}</h3><ul class="plain-list">'
                + "".join(f"<li>{esc(item)}</li>" for item in page["we"])
                + f'</ul></div><div><h3>{esc(page["client_title"])}</h3><ul class="plain-list">'
                + "".join(f"<li>{esc(item)}</li>" for item in page["client"])
                + "</ul></div></div>",
            )
            + fold(page["faq_title"], faqs)
            + f'<p class="rfq-note">{esc(ui["rfq_note"])}</p>'
        )
        band = (
            '<section class="cta-band"><div class="wrap"><div><h2>'
            + esc(page["cta"])
            + "</h2></div>"
            + f'<a class="btn btn-amber" href="{esc(contact)}">{esc(ui["header_cta"])}</a></div></section>'
        )
        return self.shell(locale, ui, "ecommerce", page, inner, band)

    def cases(self, locale: dict, ui: dict, page: dict) -> str:
        contact = self.href(locale, "cases", "contact")
        types = "".join(
            f'<article class="info-card"><h2>{esc(item["title"])}</h2><p>{esc(item["text"])}</p></article>'
            for item in page["types"]
        )
        inner = (
            '<div class="page-hero">'
            f'<p class="kicker">{esc(page["kicker"])}</p>'
            f'<h1>{esc(page["h1"])}</h1>'
            f'<p class="lede">{esc(page["lede"])}</p></div>'
            + f'<div class="grid-3">{types}</div>'
            + f'<p class="rfq-note">{esc(page["note"])}</p>'
        )
        band = (
            '<section class="cta-band"><div class="wrap"><div><h2>'
            + esc(page["cta"])
            + "</h2></div>"
            + f'<a class="btn btn-amber" href="{esc(contact)}">{esc(ui["header_cta"])}</a></div></section>'
        )
        return self.shell(locale, ui, "cases", page, inner, band)

    def contact(self, locale: dict, ui: dict, page: dict) -> str:
        thanks = self.href(locale, "contact", "thanks")
        privacy = self.href(locale, "contact", "privacy")
        endpoint = str(self.config.get("formEndpoint", "")).strip()
        note = ui["endpoint_on"] if endpoint else ui["submit_note"]
        cats = [f'<option value="">{esc(ui["choose"])}</option>']
        for value, label in ui["categories"]:
            cats.append(f'<option value="{esc(value)}">{esc(label)}</option>')
        qtys = [f'<option value="">{esc(ui["choose"])}</option>']
        for value, label in ui["quantities"]:
            qtys.append(f'<option value="{esc(value)}">{esc(label)}</option>')
        labels = ui["form"]

        def field(fid: str, name: str, label: str, control: str, span: bool = False) -> str:
            cls = "field field-span" if span else "field"
            return (
                f'<div class="{cls}"><label for="{fid}">{esc(label)}</label>'
                f"{control}<span class=\"field-error\"></span></div>"
            )

        form = (
            f'<form id="rfq-form" method="post" novalidate data-thanks="{esc(thanks)}" '
            f'data-msg-required="{esc(ui["msg_required"])}" data-msg-email="{esc(ui["msg_email"])}" '
            f'data-msg-timestamp="{esc(ui["msg_timestamp"])}" data-msg-generic="{esc(ui["msg_generic"])}" '
            f'data-msg-submitting="{esc(ui["submitting"])}">'
            '<div class="hp" inert>'
            '<label for="rfq-hp">Website</label>'
            '<input id="rfq-hp" name="website" type="text" tabindex="-1" autocomplete="off" autocapitalize="off" spellcheck="false" value="">'
            "</div>"
            '<input type="hidden" name="utm_source" id="rfq-utm" value="">'
            '<input type="hidden" name="landing_page" id="rfq-landing" value="">'
            '<input type="hidden" name="timestamp" id="rfq-timestamp" value="">'
            f'<input type="hidden" name="language" id="rfq-language" value="{esc(locale["html_lang"])}">'
            '<fieldset><legend>' + esc(ui["required_legend"]) + "</legend>"
            '<div class="form-grid">'
            + field(
                "rfq-name",
                "name",
                labels["name"],
                '<input id="rfq-name" name="name" type="text" required aria-required="true" autocomplete="name" maxlength="200">',
            )
            + field(
                "rfq-company",
                "company",
                labels["company"],
                '<input id="rfq-company" name="company" type="text" required aria-required="true" autocomplete="organization" maxlength="200">',
            )
            + field(
                "rfq-country",
                "country",
                labels["country"],
                '<input id="rfq-country" name="country" type="text" required aria-required="true" autocomplete="country-name" maxlength="120">',
            )
            + field(
                "rfq-email",
                "email",
                labels["email"],
                '<input id="rfq-email" name="email" type="email" required aria-required="true" autocomplete="email" inputmode="email" autocapitalize="off" maxlength="200">',
            )
            + field(
                "rfq-category",
                "category",
                labels["category"],
                f'<select id="rfq-category" name="category" required aria-required="true">{"".join(cats)}</select>',
            )
            + field(
                "rfq-quantity",
                "quantity",
                labels["quantity"],
                f'<select id="rfq-quantity" name="quantity_range" required aria-required="true">{"".join(qtys)}</select>',
            )
            + field(
                "rfq-market",
                "market",
                labels["market"],
                '<input id="rfq-market" name="target_market" type="text" required aria-required="true" maxlength="200">',
                True,
            )
            + "</div></fieldset>"
            '<fieldset><legend>' + esc(ui["optional_legend"]) + "</legend>"
            '<div class="form-grid">'
            + field(
                "rfq-whatsapp",
                "whatsapp",
                labels["whatsapp"],
                '<input id="rfq-whatsapp" name="whatsapp" type="text" autocomplete="tel" maxlength="60">',
            )
            + field(
                "rfq-wechat",
                "wechat",
                labels["wechat"],
                '<input id="rfq-wechat" name="wechat" type="text" maxlength="80">',
            )
            + field(
                "rfq-certs",
                "certs",
                labels["certs"],
                '<input id="rfq-certs" name="certifications" type="text" maxlength="400">',
                True,
            )
            + field(
                "rfq-lead",
                "lead",
                labels["lead"],
                '<input id="rfq-lead" name="lead_time" type="text" maxlength="200">',
                True,
            )
            + field(
                "rfq-notes",
                "notes",
                labels["notes"],
                '<textarea id="rfq-notes" name="notes" maxlength="4000"></textarea>',
                True,
            )
            + "</div></fieldset>"
            f'<p class="form-error" data-form-error role="alert"></p>'
            f'<p class="fine"><a href="{esc(privacy)}">{esc(ui["read_privacy"])}</a></p>'
            f'<button type="submit" id="rfq-submit" data-submit disabled>{esc(ui["submit"])}</button>'
            f"<noscript><p>{esc(ui['noscript'])}</p></noscript>"
            "</form>"
        )
        aside = "".join(f"<p>{esc(line)}</p>" for line in page["aside"])
        prep = "".join(
            f'<div><h3>{esc(block["title"])}</h3><ul class="plain-list">'
            + "".join(f"<li>{esc(item)}</li>" for item in block["items"])
            + "</ul></div>"
            for block in page["prep"]
        )
        after = "".join(
            f'<li><span class="num">{index}</span><div><h3>{esc(step["title"])}</h3><p>{esc(step["text"])}</p></div></li>'
            for index, step in enumerate(page["after"], start=1)
        )
        inner = (
            '<div class="page-head">'
            f'<p class="kicker">{esc(page["kicker"])}</p>'
            f'<h1>{esc(page["h1"])}</h1>'
            f'<p class="lede">{esc(page["lede"])}</p></div>'
            f'<p class="note">{esc(note)}</p>'
            f'<h2>{esc(page["after_title"])}</h2><ol class="steps">{after}</ol>'
            + fold(page["prep_title"], f'<div class="check-grid">{prep}</div>')
            + '<div class="page-grid">'
            f'<div class="form-panel">{form}</div>'
            f'<aside class="aside-card"><h2>{esc(page["aside_title"])}</h2>{aside}'
            + whatsapp_slot(ui, self.config)
            + "</aside></div>"
        )
        return self.shell(locale, ui, "contact", page, inner)

    def thanks(self, locale: dict, ui: dict, page: dict) -> str:
        home = self.href(locale, "thanks", "home")
        contact = self.href(locale, "thanks", "contact")
        inner = (
            '<div class="page-hero">'
            f'<p class="kicker">{esc(page["kicker"])}</p>'
            f'<h1 data-thanks-heading data-sent-heading="{esc(page["h1_sent"])}" '
            f'data-sent-title="{esc(page["title_sent"])}">{esc(page["h1"])}</h1></div>'
            f'<p class="note" data-thanks-default>{with_email(page["default_text"])}</p>'
            f'<p class="note" data-thanks-preview hidden>{with_email(page["preview_text"])}</p>'
            f'<p data-thanks-sent hidden>{with_email(page["sent_text"])}</p>'
            '<div class="actions">'
            f'<a class="btn btn-amber" href="mailto:{esc(EMAIL)}">{esc(page["email_cta"])}</a>'
            f'<a class="btn btn-teal" href="{esc(home)}">{esc(page["next_home"])}</a>'
            f'<a class="btn btn-teal" href="{esc(contact)}">{esc(page["next_contact"])}</a>'
            "</div>"
        )
        return self.shell(locale, ui, "thanks", page, inner)

    def render_not_found(self) -> str:
        """GitHub Pages serves /404.html for unknown URLs and keeps the requested path.

        In-site links stay relative. A <base> tag, written from pathPrefix, is in the
        HTML before any of those URLs so the preload scanner resolves them from the
        site root (or the project prefix) no matter how deep the missing path is.
        """
        locale = LOCALES[0]
        ui = locale["ui"]
        css = rel_file("", "assets/css/site.css")
        icon = rel_file("", "assets/favicon.svg")
        js_config = rel_file("", "assets/js/config.js")
        js_site = rel_file("", "assets/js/site.js")
        cards = []
        titles = []
        for loc in LOCALES:
            block = loc["ui"]["not_found"]
            home = rel_dir("", dir_for(loc, "home"))
            contact = rel_dir("", dir_for(loc, "contact"))
            attr = loc["html_lang"].lower()
            titles.append(f'data-title-{esc(attr)}="{esc(block["h1"])}"')
            cards.append(
                f'<section class="info-card not-found-card" lang="{esc(loc["html_lang"])}" '
                f'data-not-found-lang="{esc(loc["html_lang"])}">'
                f'<h2>{esc(block["heading"])}</h2>'
                f"<p>{esc(block['text'])}</p>"
                '<div class="actions">'
                f'<a class="btn btn-teal" href="{esc(home)}">{esc(block["home"])}</a>'
                f'<a class="btn btn-amber" href="{esc(contact)}">{esc(block["contact"])}</a>'
                "</div></section>"
            )
        h1 = ui["not_found"]["h1"]
        title = "找不到頁面｜页面不存在｜Page not found｜FUNSTOCK"
        description = "This address does not match a FUNSTOCK page. Go home or open the enquiry form. 這個網址沒有對應頁面。这个网址没有对应页面。"
        # GitHub Pages keeps the missing URL, so document-relative links break at any depth.
        # A base tag in the HTML (not injected later) is what the preload scanner honors.
        # It follows pathPrefix, same as the canonical host setting. Empty prefix is "/".
        prefix = self.config.get("pathPrefix") or ""
        base_href = f"{prefix}/" if prefix else "/"
        lang_script = (
            "<script>\n"
            "(function () {\n"
            '  var parts = (location.pathname || "").split("/");\n'
            '  var lang = "zh-Hant";\n'
            "  for (var i = 0; i < parts.length; i++) {\n"
            '    if (parts[i] === "zh-hans") lang = "zh-Hans";\n'
            '    else if (parts[i] === "en") lang = "en";\n'
            "  }\n"
            "  document.documentElement.lang = lang;\n"
            '  var heading = document.getElementById("not-found-title");\n'
            "  if (heading) {\n"
            '    var next = heading.getAttribute("data-title-" + lang.toLowerCase());\n'
            "    if (next) heading.textContent = next;\n"
            "  }\n"
            '  var card = document.querySelector(\'[data-not-found-lang="\' + lang + \'"]\');\n'
            "  if (card && card.parentNode) {\n"
            "    card.parentNode.insertBefore(card, card.parentNode.firstChild);\n"
            '    card.classList.add("is-current");\n'
            "  }\n"
            "})();\n"
            "</script>\n"
        )
        return (
            "<!DOCTYPE html>\n"
            f'<html lang="{esc(locale["html_lang"])}">\n<head>\n'
            '<meta charset="utf-8">\n'
            f'<base href="{esc(base_href)}">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<meta name="color-scheme" content="light">\n'
            '<meta name="robots" content="noindex">\n'
            f"<title>{esc(title)}</title>\n"
            f'<meta name="description" content="{esc(description)}">\n'
            '<meta name="theme-color" content="#0B2545">\n'
            '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
            '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
            '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Noto+Sans+SC:wght@400;500;700&family=Noto+Sans+TC:wght@400;500;700&display=swap">\n'
            f'<link rel="icon" href="{esc(icon)}" type="image/svg+xml">\n'
            f'<link rel="stylesheet" href="{esc(css)}">\n'
            "<!-- Generated by scripts/build.py. GitHub Pages uses this file for unknown URLs. -->\n"
            "<noscript><style>@media (max-width: 860px){.site-nav{display:block !important}.nav-btn{display:none !important}}</style></noscript>\n"
            "</head>\n"
            f'<body class="locale-zh-Hant page-notfound">\n'
            f'<a class="skip" href="#content">{esc(ui["skip"])}</a>\n'
            + self.render_header(locale, ui, "notfound")
            + '<main id="content" tabindex="-1"><div class="wrap">'
            + '<div class="page-hero">'
            + '<p class="kicker">404</p>'
            + f'<h1 id="not-found-title" {" ".join(titles)}>{esc(h1)}</h1>'
            + "</div>"
            + f'<div class="not-found-grid">{"".join(cards)}</div>'
            + "</div></main>"
            + self.render_footer(locale, ui, "notfound")
            + f'<script src="{esc(js_config)}"></script>'
            + f'<script src="{esc(js_site)}"></script>'
            + lang_script
            + "</body></html>\n"
        )

    def privacy(self, locale: dict, ui: dict, page: dict) -> str:
        contact = self.href(locale, "privacy", "contact")
        sections = []
        for section in page["sections"]:
            body = "".join(f"<p>{esc(text)}</p>" for text in section["paragraphs"])
            sections.append(f'<section class="section"><h2>{esc(section["h2"])}</h2><div class="prose">{body}</div></section>')
        inner = (
            '<div class="page-head">'
            f'<p class="kicker">{esc(page["kicker"])}</p>'
            f'<h1>{esc(page["h1"])}</h1>'
            f'<p class="lede">{esc(page["lede"])}</p></div>'
            + "".join(sections)
        )
        return self.shell(locale, ui, "privacy", page, inner, render_band(page["lede"], contact, page["cta"]))

    def render_page(self, locale: dict, page_id: str) -> str:
        ui = locale["ui"]
        page = locale["pages"][page_id]
        if page_id == "home":
            return self.home(locale, ui, page)
        if page_id == "about":
            return self.about(locale, ui, page)
        if page_id in PRODUCT_IDS:
            return self.product(locale, ui, page_id, page)
        if page_id == "ecommerce":
            return self.ecommerce(locale, ui, page)
        if page_id == "cases":
            return self.cases(locale, ui, page)
        if page_id == "contact":
            return self.contact(locale, ui, page)
        if page_id == "thanks":
            return self.thanks(locale, ui, page)
        if page_id == "privacy":
            return self.privacy(locale, ui, page)
        raise SystemExit(f"No renderer for {page_id}")


def write_config_js(config: dict) -> None:
    payload = {
        "formEndpoint": config.get("formEndpoint", ""),
        "gaMeasurementId": config.get("gaMeasurementId", "G-XXXXXXXXXX"),
        "whatsappE164": config.get("whatsappE164", ""),
        "canonicalOrigin": config["canonicalOrigin"],
    }
    text = (
        "/* Generated by scripts/build.py from site.config.json. Do not put secrets in this file.\n"
        "   TODO: set formEndpoint when a real intake URL exists. Leave it empty until then.\n"
        "   TODO: replace gaMeasurementId (G-XXXXXXXXXX) before enabling analytics.\n"
        "   TODO: set whatsappE164 to digits only, with country code and no plus sign, or leave it empty.\n"
        "*/\n"
        "window.FUNSTOCK_CONFIG = "
        + json.dumps(payload, ensure_ascii=False, indent=2)
        + ";\n"
    )
    (ROOT / "assets" / "js" / "config.js").write_text(text, encoding="utf-8")


def write_sitemap(config: dict) -> None:
    lastmod = esc(config.get("sitemapLastmod", "2026-12-08"))
    chunks = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">',
    ]
    for locale in LOCALES:
        for page_id in ROUTE_PATH:
            loc = esc(absolute(config, locale, page_id))
            chunks.append("  <url>")
            chunks.append(f"    <loc>{loc}</loc>")
            chunks.append(f"    <lastmod>{lastmod}</lastmod>")
            for other in LOCALES:
                href = esc(absolute(config, other, page_id))
                chunks.append(
                    f'    <xhtml:link rel="alternate" hreflang="{esc(other["html_lang"])}" href="{href}"/>'
                )
            xdefault = esc(absolute(config, LOCALES[0], page_id))
            chunks.append(f'    <xhtml:link rel="alternate" hreflang="x-default" href="{xdefault}"/>')
            chunks.append("  </url>")
    chunks.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(chunks) + "\n", encoding="utf-8")


def write_robots(config: dict) -> None:
    sitemap = config["canonicalOrigin"] + config["pathPrefix"] + "/sitemap.xml"
    origin = config["canonicalOrigin"]
    text = (
        f"# Canonical host: {origin}\n"
        "# GitHub Pages project URL before the custom domain is attached:\n"
        "# https://funstockhk.github.io/funstock-site-v2/\n"
        "# In-site links are relative, so the same files serve both hosts.\n"
        "User-agent: *\n"
        "Allow: /\n"
        "\n"
        f"Sitemap: {sitemap}\n"
    )
    (ROOT / "robots.txt").write_text(text, encoding="utf-8")


# Old root HTML paths. GitHub Pages cannot send a 301, so each file is a static
# stand-in. index.html is not in this list: Pages serves it as the homepage.
LEGACY_REDIRECTS = (
    ("products.html", "/", "catalog"),
    ("services.html", "/", ""),
    ("process.html", "/", "paths"),
    ("about.html", "/about/", ""),
    ("contact.html", "/contact/", ""),
    ("ecommerce.html", "/ecommerce/", ""),
    ("cases.html", "/cases/", ""),
)


def legacy_target(config: dict, path: str, fragment: str) -> str:
    origin = config["canonicalOrigin"] + config["pathPrefix"]
    target = origin + path
    if fragment:
        target += "#" + fragment
    return target


def render_legacy_redirect(target: str) -> str:
    literal = json.dumps(target, ensure_ascii=False)
    return (
        "<!DOCTYPE html>\n"
        '<html lang="zh-Hant">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<meta name="robots" content="noindex">\n'
        f'<link rel="canonical" href="{esc(target)}">\n'
        f'<meta http-equiv="refresh" content="0; url={esc(target)}">\n'
        "<title>趣倉有限公司</title>\n"
        "<script>\n"
        "(function () {\n"
        f"  var target = {literal};\n"
        '  var search = window.location.search || "";\n'
        "  if (search) {\n"
        '    var hashAt = target.indexOf("#");\n'
        "    if (hashAt >= 0) target = target.slice(0, hashAt) + search + target.slice(hashAt);\n"
        "    else target = target + search;\n"
        "  }\n"
        "  window.location.replace(target);\n"
        "})();\n"
        "</script>\n"
        "</head>\n"
        "<body>\n"
        f'<p><a href="{esc(target)}">趣倉有限公司</a></p>\n'
        "</body>\n"
        "</html>\n"
    )


def write_legacy_redirects(config: dict) -> None:
    for filename, path, fragment in LEGACY_REDIRECTS:
        target = legacy_target(config, path, fragment)
        text = render_legacy_redirect(target)
        guard_output(text, filename)
        (ROOT / filename).write_text(text, encoding="utf-8")


def write_cname(config: dict) -> None:
    domain = config.get("customDomain", "").strip()
    path = ROOT / "CNAME"
    if not domain:
        if path.exists():
            path.unlink()
        return
    path.write_text(domain + "\n", encoding="utf-8")


def self_test() -> None:
    assert rel_dir("", "about") == "about/"
    assert rel_dir("about", "") == "../"
    assert rel_dir("products/electronics", "contact") == "../../contact/"
    assert rel_dir("en/products/electronics", "zh-hans/products/electronics") == "../../../zh-hans/products/electronics/"
    assert rel_file("en/contact", "assets/css/site.css") == "../../assets/css/site.css"
    assert rel_file("", "assets/css/site.css") == "assets/css/site.css"
    assert rel_dir("zh-hans", "zh-hans/about") == "about/"
    assert rel_dir("en/about", "en") == "../"
    keys = [set(locale["pages"]) for locale in LOCALES]
    if keys[0] != keys[1] or keys[1] != keys[2]:
        raise SystemExit("Locale page sets differ")
    if keys[0] != set(ROUTE_PATH):
        raise SystemExit(f"Page keys != routes: {keys[0] ^ set(ROUTE_PATH)}")
    titles = []
    descriptions = []
    for locale in LOCALES:
        for page_id, page in locale["pages"].items():
            title = page["title"].strip()
            description = page["description"].strip()
            if not title or not description:
                raise SystemExit(f"Empty title or description: {locale['id']} {page_id}")
            titles.append(title)
            descriptions.append(description)
    if len(titles) != len(set(titles)):
        raise SystemExit("Duplicate titles")
    if len(descriptions) != len(set(descriptions)):
        raise SystemExit("Duplicate descriptions")
    if len(titles) != 30:
        raise SystemExit(f"Expected 30 pages, found {len(titles)}")
    if whatsapp_digits({"whatsappE164": ""}) != "":
        raise SystemExit("empty WhatsApp should stay hidden")
    if whatsapp_digits({"whatsappE164": "TODO"}) != "":
        raise SystemExit("placeholder WhatsApp should stay hidden")
    if whatsapp_digits({"whatsappE164": "85290000000"}) != "85290000000":
        raise SystemExit("real WhatsApp number should be kept")
    if form_endpoint_value({"formEndpoint": ""}) != "":
        raise SystemExit("empty formEndpoint must stay valid")
    sample = "https://script.google.com/macros/s/AKfycbExampleDeploymentId/exec"
    if form_endpoint_value({"formEndpoint": sample}) != sample:
        raise SystemExit("Apps Script /exec URL should be allowed")
    for bad in (
        "https://example.com/hook",
        "https://script.google.com/macros/s/AKfycbExampleDeploymentId/dev",
        "http://script.google.com/macros/s/AKfycbExampleDeploymentId/exec",
    ):
        try:
            form_endpoint_value({"formEndpoint": bad})
        except SystemExit:
            continue
        raise SystemExit(f"formEndpoint should reject {bad}")


def guard_output(text: str, label: str, allow_base: bool = False, allow_form_endpoint: str = "") -> None:
    checked = text
    if allow_base:
        checked = re.sub(r"<base href=\"(?:/|/[^\"]*/)\">", "", checked, count=1)
    if re.search(r'(?:href|src|action)="/', checked):
        raise SystemExit(f"Root-absolute link in {label}")
    for token in FORBIDDEN:
        if token not in text:
            continue
        # Page HTML still rejects an Apps Script URL. config.js may contain the
        # one configured /exec URL and nothing else that matches this token.
        if (
            token == "https://script.google.com"
            and allow_form_endpoint
            and allow_form_endpoint in text
            and text.count(token) == 1
        ):
            continue
        raise SystemExit(f"Forbidden token in {label}")


def main() -> None:
    self_test()
    config = load_config()
    builder = Builder(config)
    count = 0
    for locale in LOCALES:
        for page_id in ROUTE_PATH:
            folder = dir_for(locale, page_id)
            target = ROOT / folder / "index.html" if folder else ROOT / "index.html"
            target.parent.mkdir(parents=True, exist_ok=True)
            html_out = builder.render_page(locale, page_id)
            guard_output(html_out, str(target.relative_to(ROOT)))
            target.write_text(html_out, encoding="utf-8")
            count += 1
    not_found = builder.render_not_found()
    guard_output(not_found, "404.html", allow_base=True)
    (ROOT / "404.html").write_text(not_found, encoding="utf-8")
    write_config_js(config)
    guard_output(
        (ROOT / "assets" / "js" / "config.js").read_text(encoding="utf-8"),
        "config.js",
        allow_form_endpoint=config.get("formEndpoint", ""),
    )
    write_sitemap(config)
    write_robots(config)
    write_cname(config)
    write_legacy_redirects(config)
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Wrote {count} pages, 404.html, sitemap, robots, CNAME, and assets/js/config.js")


def render_configured_home(config: dict, locale: dict) -> str:
    """Homepage whose visible text is the live lines stored in the config."""
    title = locale["title"]
    description = locale["description"]
    body = "\n".join(f"<p>{esc(line)}</p>" for line in locale["visibleLines"])
    origin = config["site"]["canonicalOrigin"].rstrip("/")
    path = locale["path"]
    if not path.startswith("/"):
        path = "/" + path
    canonical = ""
    if config.get("seo", {}).get("canonical", True) is True:
        canonical = f'<link rel="canonical" href="{esc(origin + path)}">\n'
    return (
        "<!DOCTYPE html>\n"
        f'<html lang="{esc(locale["htmlLang"])}">\n'
        "<head>\n"
        '<meta charset="utf-8">\n'
        f"<title>{esc(title)}</title>\n"
        f'<meta name="description" content="{esc(description)}">\n'
        f"{canonical}"
        "</head>\n"
        "<body>\n"
        f"<main>\n{body}\n</main>\n"
        "</body>\n</html>\n"
    )


def build_from_config(config_path: Path) -> None:
    config = json.loads(config_path.read_text(encoding="utf-8"))
    out_root = ROOT / "dist" / str(config["id"])
    if out_root.exists():
        import shutil
        shutil.rmtree(out_root)
    for locale in config["locales"]:
        folder = locale["path"].strip("/")
        target_dir = out_root / folder if folder else out_root
        target_dir.mkdir(parents=True, exist_ok=True)
        (target_dir / "index.html").write_text(render_configured_home(config, locale), encoding="utf-8")
        print(f"Wrote {target_dir.relative_to(ROOT) / 'index.html'}")


if __name__ == "__main__":
    if "--config" in sys.argv:
        index = sys.argv.index("--config")
        if index + 1 >= len(sys.argv):
            raise SystemExit("python3 scripts/build.py --config config/<name>.json")
        build_from_config(Path(sys.argv[index + 1]))
    else:
        main()
