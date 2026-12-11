#!/usr/bin/env python3
"""Local form checks against a mock intake. Does not call Google and does not deploy Apps Script.

A 200 from the mock stands in for a Sheet append. There is no live Sheet row.
"""

from __future__ import annotations

import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ROWS = []
LATE = {"count": 0}

FAIL_TEXT = {
    "/contact/": "送出失敗，請重試或電郵 Funstockhk@gmail.com",
    "/zh-hans/contact/": "送出失败，请重试或电邮 Funstockhk@gmail.com",
    "/en/contact/": "Could not send. Please try again or email Funstockhk@gmail.com",
}
LANG = {
    "/contact/": "zh-Hant",
    "/zh-hans/contact/": "zh-Hans",
    "/en/contact/": "en",
}
SENT_HEADING = {
    "zh-Hant": "已收到",
    "zh-Hans": "已收到",
    "en": "Received",
}
PREVIEW_KICKER = {
    "zh-Hant": "未送出",
    "zh-Hans": "未提交",
    "en": "Not sent",
}
THANKS = {
    "zh-Hant": "/thanks/",
    "zh-Hans": "/zh-hans/thanks/",
    "en": "/en/thanks/",
}


class Intake(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Accept")

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        if self.path.startswith("/hang"):
            time.sleep(12)
            LATE["count"] += 1
            try:
                self.send_response(200)
                self._cors()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"ok":true}')
            except (BrokenPipeError, ConnectionResetError):
                return
            return
        if self.path.startswith("/fail"):
            self.send_response(500)
            self._cors()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"ok":false}')
            return
        time.sleep(0.35)
        try:
            ROWS.append(json.loads(raw.decode("utf-8")))
        except json.JSONDecodeError:
            ROWS.append({"_raw": raw.decode("utf-8", "replace")})
        self.send_response(200)
        self._cors()
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"ok":true}')


def start(handler, directory=None):
    if directory is None:
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    else:
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def fill_js() -> str:
    return """
      () => {
        const form = document.getElementById('rfq-form');
        const set = (name, value) => { form.querySelector('[name="' + name + '"]').value = value; };
        set('name', 'Ada Chan');
        set('company', 'Example Co');
        set('country', 'Hong Kong');
        set('email', 'ada@example.com');
        set('category', 'electronics');
        set('quantity_range', 'small');
        set('target_market', 'DE');
        set('website', '');
        form.requestSubmit();
        const button = form.querySelector('[data-submit]');
        return {
          busy: button.getAttribute('aria-busy'),
          disabled: button.disabled,
          lang: form.querySelector('[name="language"]').value
        };
      }
    """


def main() -> int:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("FAIL playwright is not installed")
        return 2

    from http.server import SimpleHTTPRequestHandler

    class Quiet(SimpleHTTPRequestHandler):
        def log_message(self, fmt, *args):
            return

    static = ThreadingHTTPServer(("127.0.0.1", 0), lambda *args, **kwargs: Quiet(*args, directory=str(ROOT), **kwargs))
    threading.Thread(target=static.serve_forever, daemon=True).start()
    intake = start(Intake)
    origin = f"http://127.0.0.1:{static.server_address[1]}"
    mock = f"http://127.0.0.1:{intake.server_address[1]}"
    failures = []

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome", args=["--no-sandbox", "--disable-dev-shm-usage"])
        page = browser.new_page()

        for path, lang in LANG.items():
            page.goto(origin + path, wait_until="domcontentloaded")
            page.wait_for_selector("#rfq-submit:enabled")
            html_lang = page.locator("#rfq-language").input_value()
            if html_lang != lang:
                failures.append(f"{path} language field {html_lang}")
            page.evaluate("(url) => { window.FUNSTOCK_CONFIG.formEndpoint = url; }", mock + "/ok")
            page.wait_for_timeout(3200)
            before = len(ROWS)
            state = page.evaluate(fill_js())
            if state.get("busy") != "true" or not state.get("disabled"):
                failures.append(f"{path} button did not enter loading: {state}")
            if state.get("lang") != lang:
                failures.append(f"{path} submitted language {state}")
            page.wait_for_url("**/thanks/?status=sent", timeout=5000)
            if "status=sent" not in page.url:
                failures.append(f"{path} url {page.url}")
            heading = page.locator("h1").inner_text()
            kicker = page.locator("[data-thanks-kicker]").evaluate("el => (el.textContent || '').trim()")
            if heading != SENT_HEADING[lang]:
                failures.append(f"{path} sent heading {heading}")
            if kicker != heading:
                failures.append(f"{path} kicker {kicker!r} does not match heading {heading!r}")
            if page.locator("[data-thanks-sent]").get_attribute("hidden") is not None:
                failures.append(f"{path} sent copy stayed hidden")
            if len(ROWS) != before + 1:
                failures.append(f"{path} sheet rows {len(ROWS) - before}")
            else:
                row = ROWS[-1]
                if row.get("language") != lang:
                    failures.append(f"{path} posted language {row.get('language')}")
                if row.get("ip") or row.get("ip_hash"):
                    failures.append(f"{path} posted an IP field")
                if "example.com" not in str(row.get("email", "")):
                    failures.append(f"{path} posted email {row.get('email')}")

        page.goto(origin + "/contact/", wait_until="domcontentloaded")
        page.wait_for_selector("#rfq-submit:enabled")
        page.evaluate("(url) => { window.FUNSTOCK_CONFIG.formEndpoint = url; }", mock + "/fail")
        page.wait_for_timeout(3200)
        before = len(ROWS)
        page.evaluate(fill_js())
        page.wait_for_timeout(500)
        if "status=sent" in page.url or "/thanks/" in page.url:
            failures.append(f"failure navigated to {page.url}")
        banner = page.locator("[data-form-error]").inner_text()
        if banner != FAIL_TEXT["/contact/"]:
            failures.append(f"failure copy {banner!r}")
        if len(ROWS) != before:
            failures.append("failure wrote a sheet row")
        if page.locator("#rfq-submit").is_disabled():
            failures.append("failure left the button disabled")

        for path, expected in FAIL_TEXT.items():
            if path == "/contact/":
                continue
            page.goto(origin + path, wait_until="domcontentloaded")
            page.wait_for_selector("#rfq-submit:enabled")
            page.evaluate("(url) => { window.FUNSTOCK_CONFIG.formEndpoint = url; }", mock + "/fail")
            page.wait_for_timeout(3200)
            page.evaluate(fill_js())
            page.wait_for_timeout(500)
            if "status=sent" in page.url:
                failures.append(f"{path} failure jumped to sent")
            got = page.locator("[data-form-error]").inner_text()
            if got != expected:
                failures.append(f"{path} failure copy {got!r}")

        page.goto(origin + "/en/contact/", wait_until="domcontentloaded")
        page.wait_for_selector("#rfq-submit:enabled")
        page.evaluate("(url) => { window.FUNSTOCK_CONFIG.formEndpoint = url; }", mock + "/hang")
        page.wait_for_timeout(3200)
        before = len(ROWS)
        started = time.time()
        page.evaluate(fill_js())
        page.wait_for_function(
            "() => document.querySelector('[data-form-error]').textContent.length > 0",
            timeout=10000,
        )
        elapsed = time.time() - started
        if elapsed > 9.5:
            failures.append(f"timeout took {elapsed:.2f}s")
        if "status=sent" in page.url:
            failures.append("timeout jumped to sent")
        if page.locator("[data-form-error]").inner_text() != FAIL_TEXT["/en/contact/"]:
            failures.append("timeout copy mismatch")
        if len(ROWS) != before:
            failures.append("timeout wrote a sheet row before the client gave up")

        page.goto(origin + "/contact/", wait_until="domcontentloaded")
        page.wait_for_selector("#rfq-submit:enabled")
        page.wait_for_timeout(3200)
        before = len(ROWS)
        page.evaluate(fill_js())
        page.wait_for_timeout(400)
        if "/thanks/" in page.url or "status=sent" in page.url:
            failures.append(f"empty endpoint navigated to {page.url}")
        if page.locator("[data-form-error]").inner_text() != FAIL_TEXT["/contact/"]:
            failures.append("empty endpoint did not show the failure line")
        if len(ROWS) != before:
            failures.append("empty endpoint wrote a sheet row")

        for path, lang in LANG.items():
            page.goto(origin + path, wait_until="domcontentloaded")
            page.wait_for_selector("#rfq-submit:enabled")
            page.evaluate("(url) => { window.FUNSTOCK_CONFIG.formEndpoint = url; }", mock + "/ok")
            page.wait_for_timeout(3200)
            page.context.set_offline(True)
            page.evaluate(fill_js())
            page.wait_for_timeout(500)
            page.context.set_offline(False)
            if "/thanks/" in page.url:
                failures.append(f"{path} offline navigated to {page.url}")
            if page.locator("[data-form-error]").inner_text() != FAIL_TEXT[path]:
                failures.append(f"{path} offline failure copy mismatch")

        manual = browser.new_context()
        manual_page = manual.new_page()
        for lang, path in THANKS.items():
            manual_page.goto(origin + path + "?status=sent", wait_until="domcontentloaded")
            visible = manual_page.locator("main").inner_text()
            if "已送出" in visible or "Enquiry sent" in visible:
                failures.append(f"{path} manual sent still says it was sent: {visible[:80]}")
            if manual_page.locator("[data-thanks-kicker]").evaluate("el => (el.textContent || '').trim()") != PREVIEW_KICKER[lang]:
                failures.append(f"{path} manual sent kicker is not the preview kicker")
            if manual_page.locator("[data-thanks-preview]").get_attribute("hidden") is not None:
                failures.append(f"{path} manual sent did not show the preview message")
            if manual_page.locator("h1").inner_text() == SENT_HEADING[lang]:
                failures.append(f"{path} manual sent used the success heading")
        manual.close()

        browser.close()

    static.shutdown()
    intake.shutdown()
    print(json.dumps({"failures": failures, "rows": len(ROWS), "late_hang_responses": LATE["count"]}, ensure_ascii=False, indent=2))
    if failures:
        return 1
    print("PASS local form mock: 3 languages stored, empty endpoint and offline stay on the page, manual ?status=sent does not show the success heading")
    print("Live Sheet was not written. Apps Script was not deployed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
