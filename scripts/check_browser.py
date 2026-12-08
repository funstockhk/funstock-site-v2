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
        page.set_viewport_size({"width": 390, "height": 844})
        page.screenshot(path="/tmp/funstock-home-mobile.png", full_page=True)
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
        page.wait_for_timeout(1200)
        started = time.time()
        page.evaluate(fill_script(""), "")
        page.wait_for_url("**/thanks/?status=preview", timeout=3000)
        elapsed = time.time() - started
        if elapsed >= 3:
            failures.append(f"thanks navigation took {elapsed:.2f}s")
        preview = page.locator("[data-thanks-preview]")
        if preview.get_attribute("hidden") is not None:
            failures.append("preview thanks message stayed hidden")
        if page.locator("[data-thanks-sent]").get_attribute("hidden") is None:
            failures.append("sent message visible on preview")

        page.goto(origin + "/contact/", wait_until="domcontentloaded")
        page.wait_for_selector("#rfq-submit:enabled")
        page.evaluate("(url) => { window.FUNSTOCK_CONFIG.formEndpoint = url; }", intake_url)
        page.wait_for_timeout(1200)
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
        if POSTS["count"] - before != 1:
            failures.append(f"double submit produced {POSTS['count'] - before} requests")

        page.goto(origin + "/contact/", wait_until="domcontentloaded")
        page.locator("[data-whatsapp]").first.click()
        note = page.locator("[data-whatsapp-status]").first
        if note.get_attribute("hidden") is not None or not (note.inner_text() or "").strip():
            failures.append("whatsapp click did not show a pending message")
        events = page.evaluate("() => (window.dataLayer || []).filter(entry => entry && entry[0] === 'event').map(entry => entry[1])")
        if "whatsapp_click" not in events:
            failures.append(f"whatsapp_click missing from dataLayer: {events}")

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
