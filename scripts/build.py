#!/usr/bin/env python3
"""Generate the static FUNSTOCK site from scripts/content.py and site.config.json.

Internal links are computed only by rel_dir() / rel_file() so pages work at a
domain root (v2.funstock.org) and under a project path (/funstock-site-v2/).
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
WIDE = ("assets/img/placeholder-wide.webp", 1600, 900)
CARD = ("assets/img/placeholder-card.webp", 800, 520)
OG = "assets/img/og-default.webp"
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
    parts = [part for part in (locale["prefix"], ROUTE_PATH[page_id]) if part]
    return "/".join(parts)


def public_path(locale: dict, page_id: str) -> str:
    folder = dir_for(locale, page_id)
    return "/" + folder + "/" if folder else "/"


def load_config() -> dict:
    config = json.loads((ROOT / "site.config.json").read_text(encoding="utf-8"))
    origin = str(config.get("canonicalOrigin", "")).rstrip("/")
    prefix = str(config.get("pathPrefix", "")).rstrip("/")
    if not origin.startswith("https://"):
        raise SystemExit("canonicalOrigin must be an https URL")
    if prefix and not prefix.startswith("/"):
        raise SystemExit("pathPrefix must be empty or start with /")
    domain = str(config.get("customDomain", "")).strip()
    blob = json.dumps(config)
    for token in FORBIDDEN:
        if token in blob:
            raise SystemExit(f"Refusing to build; config contains forbidden token {token}")
    config["canonicalOrigin"] = origin
    config["pathPrefix"] = prefix
    config["customDomain"] = domain
    return config


def absolute(config: dict, locale: dict, page_id: str) -> str:
    return config["canonicalOrigin"] + config["pathPrefix"] + public_path(locale, page_id)


def asset_url(config: dict, path: str) -> str:
    return config["canonicalOrigin"] + config["pathPrefix"] + "/" + path.lstrip("/")


def json_ld(obj: object) -> str:
    raw = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    raw = raw.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return '<script type="application/ld+json">' + raw + "</script>"


def cell(value: object, confirm: str) -> str:
    if value is None:
        return f'<span class="pending">{esc(confirm)}</span>'
    return esc(value)


def render_table(caption: str, rows: list, confirm: str, col_item: str, col_status: str) -> str:
    body = []
    for row in rows:
        body.append(
            "<tr>"
            f'<th scope="row">{esc(row["label"])}</th>'
            f"<td>{cell(row['value'], confirm)}</td>"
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


def render_band(copy: str, href: str, label: str) -> str:
    return (
        '<aside class="band"><div class="wrap cta-row">'
        f"<p>{esc(copy)}</p>"
        f'<a class="btn btn-primary" href="{esc(href)}">{esc(label)}</a>'
        "</div></aside>"
    )


def props_from(rows: list, confirm: str) -> list:
    return [
        {
            "@type": "PropertyValue",
            "name": row["label"],
            "value": confirm if row["value"] is None else row["value"],
        }
        for row in rows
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
            href = rel_dir(dir_for(locale, page_id), dir_for(other, page_id))
            current = ' aria-current="page"' if other["id"] == locale["id"] else ""
            locales.append(
                f'<li><a href="{esc(href)}" hreflang="{esc(other["html_lang"])}" '
                f'lang="{esc(other["html_lang"])}"{current}>{esc(other["switch"])}</a></li>'
            )
        return (
            '<header class="site-header"><div class="wrap header-bar">'
            f'<a class="brand" href="{esc(home)}"><span class="brand-mark">FUNSTOCK</span>'
            '<span class="brand-sub">LIMITED · 趣倉</span></a>'
            '<div class="header-end">'
            f'<a class="header-mail" href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a>'
            f'<nav class="locale-nav" aria-label="{esc(ui["locale_label"])}"><ul>{"".join(locales)}</ul></nav>'
            f'<button type="button" class="nav-btn" data-nav-toggle aria-expanded="false" aria-controls="site-nav" '
            f'data-label-open="{esc(ui["menu_open"])}" data-label-close="{esc(ui["menu_close"])}">'
            f'{esc(ui["menu_open"])}</button>'
            "</div></div>"
            + self.render_nav(locale, ui, page_id)
            + "</header>"
        )

    def render_footer(self, locale: dict, ui: dict, page_id: str) -> str:
        privacy = self.href(locale, page_id, "privacy")
        contact = self.href(locale, page_id, "contact")
        privacy_current = ' aria-current="page"' if page_id == "privacy" else ""
        contact_current = ' aria-current="page"' if page_id == "contact" else ""
        gloss = f"<p>{esc(ui['address_gloss'])}</p>" if ui.get("address_gloss") else ""
        return (
            '<footer class="site-footer"><div class="wrap footer-grid">'
            "<div>"
            "<p class=\"brand-mark\">FUNSTOCK</p>"
            f"<p>{esc(ui['footer_blurb'])}</p>"
            "</div><div>"
            f"<p><strong>{esc(ui['address_label'])}</strong><br>{esc(ADDRESS)}</p>"
            f"{gloss}"
            f"<p><strong>{esc(ui['email_label'])}</strong><br>"
            f'<a href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a></p>'
            '<div class="footer-actions">'
            f'<button type="button" class="linkish" data-whatsapp data-pending="{esc(ui["whatsapp_pending"])}">WhatsApp</button>'
            '<p data-whatsapp-status role="status" hidden></p>'
            "</div>"
            f'<nav class="footer-nav" aria-label="{esc(ui["footer_label"])}"><ul>'
            f'<li><a href="{esc(contact)}"{contact_current}>{esc(ui["crumb"]["contact"])}</a></li>'
            f'<li><a href="{esc(privacy)}"{privacy_current}>{esc(ui["privacy_label"])}</a></li>'
            "</ul></nav>"
            f"<p>© 2026 {esc(ui['rights'])}</p>"
            "</div></div></footer>"
        )

    def render_crumbs(self, locale: dict, ui: dict, page_id: str) -> str:
        ids = CRUMBS[page_id]
        if len(ids) < 2:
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
            '<meta property="og:image:width" content="1200">\n'
            '<meta property="og:image:height" content="630">\n'
            '<meta name="twitter:card" content="summary_large_image">\n'
            f'<meta name="twitter:title" content="{esc(title)}">\n'
            f'<meta name="twitter:description" content="{esc(description)}">\n'
            f'<meta name="twitter:image" content="{esc(og_image)}">\n'
            '<meta name="theme-color" content="#1a3c32">\n'
            f'<link rel="icon" href="{esc(icon)}" type="image/svg+xml">\n'
            f'<link rel="stylesheet" href="{esc(css)}">\n'
            "<!-- Generated by scripts/build.py. Edit scripts/content_*.py and site.config.json, then rebuild. -->\n"
            "<!-- GA4 placeholder ID lives in assets/js/config.js (G-XXXXXXXXXX). site.js loads gtag only after that placeholder is replaced. Events: form_submit, whatsapp_click. -->\n"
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
                        "streetAddress": ADDRESS,
                        "addressLocality": "屯門",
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
            rows = page["confirm_rows"] + page["capability_rows"]
            graph.append(
                {
                    "@type": "Product",
                    "name": page["h1"],
                    "category": page["category"],
                    "description": page["description"],
                    "brand": {"@type": "Brand", "name": "FUNSTOCK"},
                    "url": canonical,
                    "additionalProperty": props_from(rows, ui["confirm"]),
                }
            )
        if page_id == "ecommerce":
            graph.append(
                {
                    "@type": "Service",
                    "name": page["h1"],
                    "serviceType": page["h1"],
                    "description": page["description"],
                    "url": canonical,
                    "provider": {"@type": "Organization", "name": "FUNSTOCK LIMITED", "url": site_root},
                    "additionalProperty": props_from(page["scope_rows"], ui["confirm"]),
                }
            )
        return json_ld({"@context": "https://schema.org", "@graph": graph})

    def shell(self, locale: dict, ui: dict, page_id: str, page: dict, inner: str, band: str = "") -> str:
        js_config = self.file_href(locale, page_id, "assets/js/config.js")
        js_site = self.file_href(locale, page_id, "assets/js/site.js")
        return (
            self.head(locale, ui, page_id, page)
            + f'<body class="locale-{esc(locale["id"])} page-{esc(page_id)}">\n'
            + f'<a class="skip" href="#content">{esc(ui["skip"])}</a>\n'
            + self.render_header(locale, ui, page_id)
            + '<main id="content" tabindex="-1"><div class="wrap">'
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
        lines = []
        cards = []
        for index, line in enumerate(page["lines"], start=1):
            href = self.href(locale, "home", line["id"])
            lines.append(
                "<li>"
                f'<a href="{esc(href)}">{index:02d} {esc(line["title"])}</a>'
                f'<span class="pending">{esc(ui["terms_confirm"])}</span>'
                "</li>"
            )
            cards.append(
                '<article class="card">'
                f'<h3><a href="{esc(href)}">{esc(line["title"])}</a></h3>'
                f'<p>{esc(line["text"])}</p></article>'
            )
        steps = []
        for index, step in enumerate(page["steps"], start=1):
            steps.append(
                "<li>"
                f'<span class="num">{index:02d}</span>'
                f'<h3>{esc(step["title"])}</h3>'
                f'<p>{esc(step["text"])}</p></li>'
            )
        ecom = self.href(locale, "home", "ecommerce")
        cases = self.href(locale, "home", "cases")
        inner = (
            '<section class="hero"><div class="hero-grid"><div>'
            f'<p class="kicker">{esc(page["kicker"])}</p>'
            f'<h1>{esc(page["h1"])}</h1>'
            f'<p class="lede">{esc(page["lede"])}</p>'
            '<div class="actions">'
            f'<a class="btn btn-primary" href="{esc(contact)}">{esc(page["primary_cta"])}</a>'
            f'<a class="btn btn-ghost" href="#lines">{esc(page["secondary_cta"])}</a>'
            "</div>"
            f'<p class="fine">{esc(ADDRESS)} · <a href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a></p>'
            "</div>"
            f'<aside class="spec-sheet" aria-label="{esc(page["sheet_kicker"])}">'
            '<div class="spec-top">'
            f'<p class="spec-kicker">{esc(page["sheet_kicker"])}</p>'
            f'<p class="stamp">{esc(ui["stamp"])}</p></div>'
            f'<ol>{"".join(lines)}</ol>'
            f'<p class="fine">{esc(page["sheet_note"])}</p>'
            "</aside></div></section>"
            f'<section class="section" id="lines"><h2>{esc(page["lines_title"])}</h2>'
            f'<div class="grid-4">{"".join(cards)}</div></section>'
            f'<section class="section"><h2>{esc(page["steps_title"])}</h2>'
            f'<ol class="steps">{"".join(steps)}</ol></section>'
        )
        band = (
            '<section class="band"><div class="wrap">'
            f'<h2>{esc(page["ecom_title"])}</h2>'
            f'<p>{esc(page["ecom_text"])}</p>'
            f'<a class="btn btn-primary" href="{esc(ecom)}">{esc(page["ecom_cta"])}</a>'
            "</div></section>"
            '<section class="section"><div class="wrap">'
            f'<h2>{esc(page["cases_title"])}</h2>'
            f'<p>{esc(page["cases_text"])}</p>'
            f'<a class="btn btn-ghost" href="{esc(cases)}">{esc(page["cases_cta"])}</a>'
            "</div></section>"
        )
        return self.shell(locale, ui, "home", page, inner, band)

    def about(self, locale: dict, ui: dict, page: dict) -> str:
        src = self.file_href(locale, "about", WIDE[0])
        contact = self.href(locale, "about", "contact")
        slots = "".join(f"<li>{esc(item)}</li>" for item in page["slots"])
        inner = (
            '<div class="page-head">'
            f'<p class="kicker">{esc(page["kicker"])}</p>'
            f'<h1>{esc(page["h1"])}</h1>'
            f'<p class="lede">{esc(page["lede"])}</p></div>'
            + render_paragraphs(page["paragraphs"])
            + render_table(page["facts_caption"], page["facts"], ui["confirm"], ui["col_item"], ui["col_status"])
            + render_figure(src, page["figure_alt"], page["figure_caption"] + " " + ui["pending_media"], WIDE[1], WIDE[2])
            + f'<h2>{esc(page["slots_title"])}</h2><ul class="prose">{slots}</ul>'
        )
        return self.shell(locale, ui, "about", page, inner, render_band(page["lede"], contact, page["cta"]))

    def product(self, locale: dict, ui: dict, page_id: str, page: dict) -> str:
        src = self.file_href(locale, page_id, WIDE[0])
        contact = self.href(locale, page_id, "contact") + "?category=" + page_id
        steps = "".join(f"<li>{esc(item)}</li>" for item in page["steps"])
        others = []
        for other_id in list(PRODUCT_IDS) + ["ecommerce"]:
            if other_id == page_id:
                continue
            href = self.href(locale, page_id, other_id)
            others.append(
                f'<article class="card"><h3><a href="{esc(href)}">{esc(ui["crumb"][other_id])}</a></h3></article>'
            )
        inner = (
            '<div class="page-head">'
            f'<p class="kicker">{esc(page["kicker"])}</p>'
            f'<h1>{esc(page["h1"])}</h1>'
            f'<p class="lede">{esc(page["lede"])}</p></div>'
            + render_figure(src, page["figure_alt"], page["figure_caption"] + " " + ui["pending_media"], WIDE[1], WIDE[2])
            + render_paragraphs(page["paragraphs"])
            + f'<h2>{esc(page["confirm_title"])}</h2>'
            + render_table(page["confirm_caption"], page["confirm_rows"], ui["confirm"], ui["col_item"], ui["col_status"])
            + f'<h2>{esc(page["capability_title"])}</h2>'
            + render_table(
                page["capability_caption"],
                page["capability_rows"],
                ui["confirm"],
                ui["col_item"],
                ui["col_status"],
            )
            + f'<h2>{esc(page["steps_title"])}</h2><ol class="prose">{steps}</ol>'
            + f'<h2>{esc(ui["other_title"])}</h2><div class="grid-3">{"".join(others)}</div>'
        )
        return self.shell(locale, ui, page_id, page, inner, render_band(page["lede"], contact, page["cta"]))

    def ecommerce(self, locale: dict, ui: dict, page: dict) -> str:
        src = self.file_href(locale, "ecommerce", WIDE[0])
        contact = self.href(locale, "ecommerce", "contact") + "?category=ecommerce"
        inner = (
            '<div class="page-head">'
            f'<p class="kicker">{esc(page["kicker"])}</p>'
            f'<h1>{esc(page["h1"])}</h1>'
            f'<p class="lede">{esc(page["lede"])}</p></div>'
            + render_figure(src, page["figure_alt"], page["figure_caption"] + " " + ui["pending_media"], WIDE[1], WIDE[2])
            + render_paragraphs(page["paragraphs"])
            + f'<h2>{esc(page["scope_title"])}</h2>'
            + render_table(page["scope_caption"], page["scope_rows"], ui["confirm"], ui["col_item"], ui["col_status"])
            + f'<h2>{esc(page["note_title"])}</h2><p class="prose">{esc(page["note"])}</p>'
        )
        return self.shell(locale, ui, "ecommerce", page, inner, render_band(page["lede"], contact, page["cta"]))

    def cases(self, locale: dict, ui: dict, page: dict) -> str:
        cards = []
        src = self.file_href(locale, "cases", CARD[0])
        for card in page["cards"]:
            rows = "".join(
                f'<div><dt>{esc(row["label"])}</dt><dd>{esc(row["value"])}</dd></div>' for row in card["rows"]
            )
            cards.append(
                '<article class="case-card">'
                f'<p class="pending">{esc(ui["pending_media"])}</p>'
                f'<img src="{esc(src)}" alt="{esc(card["alt"])}" width="{CARD[1]}" height="{CARD[2]}" loading="lazy" decoding="async">'
                f'<h3>{esc(card["title"])}</h3><dl class="meta">{rows}</dl></article>'
            )
        contact = self.href(locale, "cases", "contact")
        inner = (
            '<div class="page-head">'
            f'<p class="kicker">{esc(page["kicker"])}</p>'
            f'<h1>{esc(page["h1"])}</h1>'
            f'<p class="lede">{esc(page["lede"])}</p></div>'
            f'<h2>{esc(page["grid_title"])}</h2><div class="grid-3">{"".join(cards)}</div>'
        )
        return self.shell(locale, ui, "cases", page, inner, render_band(page["lede"], contact, page["cta"]))

    def contact(self, locale: dict, ui: dict, page: dict) -> str:
        thanks = self.href(locale, "contact", "thanks")
        privacy = self.href(locale, "contact", "privacy")
        endpoint = str(self.config.get("formEndpoint", "")).strip()
        note = ui["endpoint_on"] if endpoint else ui["endpoint_off"]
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
        inner = (
            '<div class="page-head">'
            f'<p class="kicker">{esc(page["kicker"])}</p>'
            f'<h1>{esc(page["h1"])}</h1>'
            f'<p class="lede">{esc(page["lede"])}</p></div>'
            f'<p class="note">{esc(note)}</p>'
            '<div class="page-grid">'
            f'<div class="form-panel">{form}</div>'
            f'<aside class="aside-card"><h2>{esc(page["aside_title"])}</h2>{aside}'
            f'<p><button type="button" class="linkish" data-whatsapp data-pending="{esc(ui["whatsapp_pending"])}">WhatsApp</button></p>'
            '<p data-whatsapp-status role="status" hidden></p>'
            "</aside></div>"
        )
        return self.shell(locale, ui, "contact", page, inner)

    def thanks(self, locale: dict, ui: dict, page: dict) -> str:
        home = self.href(locale, "thanks", "home")
        contact = self.href(locale, "thanks", "contact")
        inner = (
            '<div class="page-head">'
            f'<p class="kicker">{esc(page["kicker"])}</p>'
            f'<h1>{esc(page["h1"])}</h1></div>'
            f'<p data-thanks-default>{esc(page["default_text"])}</p>'
            f'<p data-thanks-preview hidden>{esc(page["preview_text"])}</p>'
            f'<p data-thanks-sent hidden>{esc(page["sent_text"])}</p>'
            '<div class="actions">'
            f'<a class="btn btn-primary" href="{esc(home)}">{esc(page["next_home"])}</a>'
            f'<a class="btn btn-ghost" href="{esc(contact)}">{esc(page["next_contact"])}</a>'
            "</div>"
        )
        return self.shell(locale, ui, "thanks", page, inner)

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
        "   TODO: replace gaMeasurementId (placeholder G-XXXXXXXXXX) before enabling analytics.\n"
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
    text = (
        "# Canonical host assumption: https://v2.funstock.org\n"
        "# GitHub Pages project URL before the custom domain is attached:\n"
        "# https://funstockhk.github.io/funstock-site-v2/\n"
        "# In-site links are relative, so the same files serve both hosts.\n"
        "User-agent: *\n"
        "Allow: /\n"
        "\n"
        f"Sitemap: {sitemap}\n"
    )
    (ROOT / "robots.txt").write_text(text, encoding="utf-8")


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


def guard_output(text: str, label: str) -> None:
    if re.search(r'(?:href|src|action)="/', text):
        raise SystemExit(f"Root-absolute link in {label}")
    for token in FORBIDDEN:
        if token in text:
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
    write_config_js(config)
    guard_output((ROOT / "assets" / "js" / "config.js").read_text(encoding="utf-8"), "config.js")
    write_sitemap(config)
    write_robots(config)
    write_cname(config)
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Wrote {count} pages, sitemap, robots, CNAME, and assets/js/config.js")


if __name__ == "__main__":
    main()
