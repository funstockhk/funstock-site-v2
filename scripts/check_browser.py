#!/usr/bin/env python3
"""Browser checks: console errors, RFQ validation, honeypot, and thanks navigation."""

from __future__ import annotations

import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
POSTS = {"count": 0}


class Intake(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Accept")

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_POST(self):
        POSTS["count"] += 1
        length = int(self.headers.get("Content-Length", "0"))
        self.rfile.read(length)
        time.sleep(0.4)
        self.send_response(200)
        self._cors()
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"ok":true}')


def start_static():
    from http.server import SimpleHTTPRequestHandler

    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, fmt, *args):
            return

    handler = lambda *args, **kwargs: Quiet(*args, directory=str(ROOT), **kwargs)  # noqa: E731
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def start_intake():
    server = ThreadingHTTPServer(("127.0.0.1", 0), Intake)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def fill_script(honeypot: str = "") -> str:
    return """
      (honeypot) => {
        const form = document.getElementById('rfq-form');
        const set = (name, value) => { form.querySelector('[name="' + name + '"]').value = value; };
        set('name', 'Ada Chan');
        set('company', 'Example Co');
        set('country', '香港');
        set('email', 'ada@example.com');
        set('category', 'electronics');
        set('quantity_range', 'small');
        set('target_market', '德國');
        set('website', honeypot || '');
        form.requestSubmit();
      }
    """


def main() -> int:
    static = start_static()
    intake = start_intake()
    origin = f"http://127.0.0.1:{static.server_address[1]}"
    intake_url = f"http://127.0.0.1:{intake.server_address[1]}/submit"
    failures = []
    console_errors = []

    def watch(page, label):
        page.on("pageerror", lambda err: console_errors.append(f"{label} pageerror: {err}"))
        page.on(
            "console",
            lambda msg: console_errors.append(f"{label} console {msg.type}: {msg.text}")
            if msg.type == "error"
            else None,
        )

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", args=["--no-sandbox", "--disable-dev-shm-usage"])
        page = browser.new_page(viewport={"width": 390, "height": 844})
        key_pages = [
            "/",
            "/about/",
            "/products/electronics/",
            "/products/hardware/",
            "/products/fpc/",
            "/ecommerce/",
            "/cases/",
            "/contact/",
            "/thanks/",
            "/privacy/",
            "/zh-hans/",
            "/zh-hans/contact/",
            "/en/",
            "/en/contact/",
            "/en/cases/",
            "/404.html",
        ]
        for path in key_pages:
            watch(page, path)
            response = page.goto(origin + path, wait_until="networkidle")
            if response is None or response.status != 200:
                failures.append(f"{path} status {None if response is None else response.status}")
            page.wait_for_timeout(150)

        page.set_viewport_size({"width": 1280, "height": 800})
        page.goto(origin + "/", wait_until="networkidle")
        page.screenshot(path="/tmp/funstock-home-desktop.png", full_page=True)
        if not page.locator(".header-cta").is_visible():
            failures.append("desktop header enquiry CTA is hidden")
        page.set_viewport_size({"width": 390, "height": 844})
        page.screenshot(path="/tmp/funstock-home-mobile.png", full_page=True)
        for path, contact in (("/", "/contact/"), ("/zh-hans/", "/zh-hans/contact/"), ("/en/", "/en/contact/")):
            page.goto(origin + path, wait_until="domcontentloaded")
            cta = page.locator(".header-cta")
            box = cta.bounding_box()
            if not cta.is_visible() or not box or box["width"] < 120 or box["height"] < 36:
                failures.append(f"mobile header enquiry CTA missing on {path}: {box}")
            cta.click()
            page.wait_for_load_state("domcontentloaded")
            if not page.url.rstrip("/").endswith(contact.rstrip("/")):
                failures.append(f"mobile header CTA from {path} landed on {page.url}")
        page.goto(origin + "/contact/", wait_until="networkidle")
        page.screenshot(path="/tmp/funstock-contact-mobile.png", full_page=True)
        page.goto(origin + "/en/products/hardware/", wait_until="networkidle")
        page.screenshot(path="/tmp/funstock-hardware-mobile.png", full_page=True)

        page.goto(origin + "/contact/", wait_until="networkidle")
        page.wait_for_selector("#rfq-submit:enabled")
        page.locator("#rfq-submit").click()
        invalid = page.locator("[aria-invalid='true']").count()
        if invalid < 7:
            failures.append(f"required fields not blocked, aria-invalid count {invalid}")
        if page.url.split("?")[0].rstrip("/") != (origin + "/contact").rstrip("/"):
            failures.append("required-field submit navigated")

        page.goto(origin + "/contact/?category=hardware", wait_until="domcontentloaded")
        page.wait_for_selector("#rfq-submit:enabled")
        selected = page.locator("#rfq-category").input_value()
        if selected != "hardware":
            failures.append(f"category query did not preselect: {selected}")

        page.goto(origin + "/contact/", wait_until="domcontentloaded")
        page.wait_for_selector("#rfq-submit:enabled")
        page.evaluate(fill_script("http://bot.example"), "http://bot.example")
        page.wait_for_timeout(200)
        if "thanks" in page.url:
            failures.append("honeypot submit navigated")
        blocked = page.locator("#rfq-form").get_attribute("data-blocked")
        if blocked != "honeypot":
            failures.append(f"honeypot blocked={blocked}")

        page.goto(origin + "/contact/", wait_until="domcontentloaded")
        page.wait_for_selector("#rfq-submit:enabled")
        page.evaluate(fill_script(""), "")
        page.wait_for_timeout(200)
        blocked = page.locator("#rfq-form").get_attribute("data-blocked")
        if blocked != "timestamp":
            failures.append(f"fast submit blocked={blocked} url={page.url}")
        if "thanks" in page.url:
            failures.append("fast submit navigated")

        page.goto(origin + "/en/contact/", wait_until="domcontentloaded")
        page.wait_for_selector("#rfq-submit:enabled")
        page.wait_for_timeout(3200)
        page.evaluate(fill_script(""), "")
        page.wait_for_timeout(400)
        if "thanks" in page.url:
            failures.append(f"empty endpoint navigated to {page.url}")
        empty_error = page.locator("[data-form-error]").inner_text()
        if empty_error != "Could not send. Please try again or email Funstockhk@gmail.com":
            failures.append(f"empty endpoint failure copy: {empty_error}")

        page.goto(origin + "/en/thanks/?status=preview", wait_until="domcontentloaded")
        preview = page.locator("[data-thanks-preview]")
        if preview.get_attribute("hidden") is not None:
            failures.append("preview thanks message stayed hidden")
        if page.locator("[data-thanks-sent]").get_attribute("hidden") is None:
            failures.append("sent message visible on preview")
        preview_text = preview.inner_text()
        if "Funstockhk@gmail.com" not in preview_text or "was not sent" not in preview_text.lower():
            failures.append(f"preview thanks message still implies delivery: {preview_text}")
        heading = page.locator("h1").inner_text().lower()
        if "received" in heading or "confirmation" in heading or heading == "enquiry sent":
            failures.append(f"thanks heading implies receipt: {heading}")
        if page.locator("[data-thanks-kicker]").evaluate("el => (el.textContent || '').trim()") != "Not sent":
            failures.append("preview kicker is not Not sent")

        page.goto(origin + "/thanks/?status=sent", wait_until="domcontentloaded")
        manual = page.locator("main").inner_text()
        if "已送出" in manual:
            failures.append("manual status=sent shows 已送出")
        if page.locator("[data-thanks-kicker]").evaluate("el => (el.textContent || '').trim()") != "未送出":
            failures.append("manual status=sent kicker is not 未送出")
        if page.locator("h1").inner_text() == "已收到":
            failures.append("manual status=sent used the success heading")

        page.goto(origin + "/contact/", wait_until="domcontentloaded")
        page.wait_for_selector("#rfq-submit:enabled")
        page.evaluate("(url) => { window.FUNSTOCK_CONFIG.formEndpoint = url; }", intake_url)
        page.wait_for_timeout(3200)
        before = POSTS["count"]
        page.evaluate(
            """
            () => {
              const form = document.getElementById('rfq-form');
              const set = (name, value) => { form.querySelector('[name="' + name + '"]').value = value; };
              set('name', 'Ada Chan');
              set('company', 'Example Co');
              set('country', '香港');
              set('email', 'ada@example.com');
              set('category', 'fpc');
              set('quantity_range', 'sample');
              set('target_market', '日本');
              set('website', '');
              form.requestSubmit();
              form.requestSubmit();
            }
            """
        )
        page.wait_for_url("**/thanks/?status=sent", timeout=3000)
        page.wait_for_timeout(500)
        if page.locator("h1").inner_text() != "已收到" or page.locator("[data-thanks-kicker]").evaluate("el => (el.textContent || '').trim()") != "已收到":
            failures.append("successful submit kicker and heading are not both 已收到")
        if POSTS["count"] - before != 1:
            failures.append(f"double submit produced {POSTS['count'] - before} requests")

        for path in ("/", "/contact/", "/zh-hans/", "/zh-hans/contact/", "/en/", "/en/contact/"):
            page.goto(origin + path, wait_until="domcontentloaded")
            visible = page.locator("[data-whatsapp]:visible").count()
            if page.locator("[data-whatsapp]").count() or visible:
                failures.append(f"empty WhatsApp control still present on {path}")

        for path, banned in (
            ("/thanks/", "已收到"),
            ("/zh-hans/thanks/", "已收到"),
            ("/en/thanks/", "Received"),
        ):
            page.goto(origin + path, wait_until="domcontentloaded")
            crumb = page.locator(".crumbs [aria-current='page']").inner_text()
            h1 = page.locator("h1").inner_text()
            if banned in crumb or banned in h1:
                failures.append(f"{path} still says the enquiry was received: {crumb} / {h1}")
            if "Funstockhk@gmail.com" not in page.locator("[data-thanks-default]").inner_text():
                failures.append(f"{path} default thanks message missing email")

        routed = []

        def show_missing(url_path: str):
            pattern = "**" + url_path

            def handler(route):
                # GitHub Pages returns this file with status 404. The check uses 200
                # so Chrome does not log the document itself as a failed resource.
                # The address stays on the missing path, which is what link resolution uses.
                route.fulfill(
                    status=200,
                    content_type="text/html; charset=utf-8",
                    body=(ROOT / "404.html").read_text(encoding="utf-8"),
                )

            page.route(pattern, handler)
            routed.append((pattern, handler))
            page.goto(origin + url_path, wait_until="domcontentloaded")

        show_missing("/products/missing-page")
        deep = page.evaluate(
            """() => {
              const home = document.querySelector('[data-not-found-lang="zh-Hant"] a.btn-teal');
              const enquiry = document.querySelector('[data-not-found-lang="en"] a.btn-amber');
              const header = document.querySelector('.site-header');
              return {
                home: home ? home.href : '',
                enquiry: enquiry ? enquiry.href : '',
                sticky: header ? getComputedStyle(header).position : '',
                lang: document.documentElement.lang
              };
            }"""
        )
        if str(deep.get("home", "")).rstrip("/") != origin.rstrip("/"):
            failures.append(f"deep 404 home link resolved wrong: {deep}")
        enquiry_url = str(deep.get("enquiry", "")).rstrip("/")
        if not enquiry_url.endswith("/en/contact"):
            failures.append(f"deep 404 enquiry link resolved wrong: {deep}")
        if deep.get("sticky") != "sticky":
            failures.append(f"deep 404 did not load site chrome: {deep}")
        if deep.get("lang") != "zh-Hant":
            failures.append(f"deep 404 language: {deep}")

        show_missing("/funstock-site-v2/en/missing")
        prefixed = page.evaluate(
            """() => {
              const enquiry = document.querySelector('[data-not-found-lang="en"] a.btn-amber');
              const header = document.querySelector('.site-header');
              return {
                enquiry: enquiry ? enquiry.href : '',
                lang: document.documentElement.lang,
                h1: document.querySelector('h1') ? document.querySelector('h1').textContent : '',
                sticky: header ? getComputedStyle(header).position : ''
              };
            }"""
        )
        if prefixed.get("sticky") != "sticky":
            failures.append(f"project-path 404 did not load site chrome: {prefixed}")
        # 404.html's <base> follows pathPrefix (empty on the public host), so a missing
        # project-path URL still resolves enquiry links and assets at the site root.
        if not str(prefixed.get("enquiry", "")).rstrip("/").endswith("/en/contact"):
            failures.append(f"project-path 404 enquiry link: {prefixed}")
        if prefixed.get("lang") != "en" or prefixed.get("h1") != "Page not found":
            failures.append(f"project-path 404 language: {prefixed}")
        for pattern, handler in routed:
            page.unroute(pattern, handler)

        browser.close()

    static.shutdown()
    intake.shutdown()
    report = {
        "console_errors": console_errors,
        "failures": failures,
        "posts_total": POSTS["count"],
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if console_errors or failures:
        return 1
    print("PASS browser checks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
