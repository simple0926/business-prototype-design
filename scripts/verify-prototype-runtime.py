#!/usr/bin/env python3
"""
Runtime smoke verifier for offline HTML prototypes with honest degradation.

Exit codes:
  0 -> runtime_status=verified, result=passed
  1 -> runtime_status=failed, result=failed (JS errors, blank page, external requests, missing text)
  2 -> usage/input error
  3 -> runtime_status=unverified_missing_runtime, result=unverified (Playwright or Chromium unavailable)
"""

import argparse
import sys
from pathlib import Path
from urllib.parse import urlparse


def is_allowed_offline_url(url):
    parsed = urlparse(url)
    return parsed.scheme in {"file", "data", "blob", "about"}


def print_missing_runtime(reason):
    print("runtime_status=unverified_missing_runtime")
    print(f"reason={reason}")
    print("install_hint=pip install playwright && python3 -m playwright install chromium")
    print("result=unverified")
    return 3


def main():
    parser = argparse.ArgumentParser(
        description="Run a real headless-browser smoke test on a local HTML prototype (honest degradation when Playwright is missing)."
    )
    parser.add_argument("html", type=Path, help="Path to local HTML file to open via file://")
    parser.add_argument("--require-text", action="append", default=[], help="Visible text that must render on screen (repeatable)")
    parser.add_argument("--click", action="append", default=[], help="CSS selector to click in order after load (repeatable)")
    parser.add_argument("--screenshot", type=Path, help="Optional PNG path to save rendered screenshot evidence")
    parser.add_argument("--viewport", default="1440x900", help="Viewport WxH, default 1440x900")
    parser.add_argument("--timeout-ms", type=int, default=8000, help="Navigation/action timeout in ms")
    args = parser.parse_args()

    html_path = args.html.resolve()
    if not html_path.is_file():
        print(f"ERROR: file not found: {html_path}", file=sys.stderr)
        return 2

    try:
        width_str, height_str = args.viewport.lower().split("x", 1)
        viewport = {"width": int(width_str), "height": int(height_str)}
    except ValueError:
        print(f"ERROR: invalid --viewport '{args.viewport}', expected WxH (e.g. 1440x900)", file=sys.stderr)
        return 2

    try:
        from playwright.sync_api import sync_playwright
    except Exception as exc:
        return print_missing_runtime(f"python playwright unavailable ({exc})")

    console_errors = []
    page_errors = []
    disallowed_requests = []

    try:
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(headless=True)
            except Exception as exc:
                return print_missing_runtime(f"chromium launch unavailable ({exc})")

            context = browser.new_context(viewport=viewport)
            page = context.new_page()
            page.set_default_timeout(args.timeout_ms)

            page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
            page.on("pageerror", lambda err: page_errors.append(str(err)))
            page.on(
                "request",
                lambda req: disallowed_requests.append(req.url) if not is_allowed_offline_url(req.url) else None,
            )

            page.goto(html_path.as_uri(), wait_until="load")
            for selector in args.click:
                page.locator(selector).first.click()

            body_text = (page.inner_text("body") or "").strip()
            overflow_x = page.evaluate("() => document.documentElement.scrollWidth > window.innerWidth + 2")

            if args.screenshot:
                args.screenshot.parent.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(args.screenshot), full_page=True)

            browser.close()
    except Exception as exc:
        print("runtime_status=failed")
        print(f"ERROR: runtime execution failed: {exc}", file=sys.stderr)
        print("result=failed")
        return 1

    errors = []
    if not body_text:
        errors.append("rendered body text is empty (possible blank page)")
    for expected in args.require_text:
        if expected not in body_text:
            errors.append(f"required visible text not found after render: {expected}")
    if console_errors:
        errors.extend(f"console.error: {msg}" for msg in console_errors)
    if page_errors:
        errors.extend(f"pageerror: {msg}" for msg in page_errors)
    if disallowed_requests:
        errors.extend(f"non-offline runtime request: {url}" for url in disallowed_requests)

    print(f"file={html_path}")
    print(f"viewport={viewport['width']}x{viewport['height']}")
    print(f"rendered_chars={len(body_text)}")
    print(f"horizontal_overflow={str(bool(overflow_x)).lower()}")
    print(f"console_errors={len(console_errors)}")
    print(f"page_errors={len(page_errors)}")
    print(f"external_requests={len(disallowed_requests)}")
    if args.screenshot:
        print(f"screenshot={args.screenshot}")

    if errors:
        print("runtime_status=failed")
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        print("result=failed")
        return 1

    print("runtime_status=verified")
    print("result=passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
