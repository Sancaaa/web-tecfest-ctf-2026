#!/usr/bin/env python3
"""
Tier 2: Headless Contract Tests for Tecart CTFd Theme.

Validates:
1. Public & Core Route HTTP status codes (200 OK).
2. Static theme asset delivery (CSS, JS, SVG) and MIME content-types.
3. Form CSRF protection (valid hidden nonce inputs in all auth POST forms).
4. DOM contract elements and Alpine.js component attributes.
5. REST API responses (/api/v1/scoreboard, /api/v1/teams, etc.).
6. Global security context (window.init.csrfNonce).
"""

import argparse
import os
import re
import sys
from bs4 import BeautifulSoup
import requests

DEFAULT_BASE_URL = os.environ.get("CTFD_URL", "http://localhost:8000")


class ThemeContractTester:
    def __init__(self, base_url: str = DEFAULT_BASE_URL, verbose: bool = False):
        self.base_url = base_url.rstrip("/")
        self.verbose = verbose
        self.session = requests.Session()
        self.results = []
        self.session.headers.update({
            "User-Agent": "TecartContractTester/1.0",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8"
        })

    def run(self) -> bool:
        print(f"[*] Executing Tier 2 Headless Contract Tests against: {self.base_url}")
        
        # Check server connectivity first
        try:
            resp = self.session.get(f"{self.base_url}/", timeout=5)
            if resp.status_code != 200:
                print(f"[ERROR] Target server responded with status {resp.status_code}")
                return False
        except Exception as e:
            print(f"[ERROR] Cannot connect to {self.base_url}: {e}")
            return False

        all_passed = True

        # Test suites
        all_passed &= self.test_routes()
        all_passed &= self.test_static_assets()
        all_passed &= self.test_csrf_nonces()
        all_passed &= self.test_dom_contracts()
        all_passed &= self.test_api_contracts()
        all_passed &= self.test_security_globals()

        self.print_report()
        return all_passed

    def record(self, category: str, test_name: str, passed: bool, detail: str = ""):
        self.results.append({
            "category": category,
            "test": test_name,
            "passed": passed,
            "detail": detail
        })

    def test_routes(self) -> bool:
        routes = [
            ("/", 200),
            ("/login", 200),
            ("/register", 200),
            ("/reset_password", 200),
            ("/scoreboard", 200),
            ("/users", 200),
            ("/teams", 200),
            ("/notifications", 200),
            ("/teams/1", 200),
        ]
        category = "Route Status Codes"
        all_ok = True

        for path, expected_status in routes:
            url = f"{self.base_url}{path}"
            try:
                r = self.session.get(url, timeout=5)
                passed = (r.status_code == expected_status)
                detail = f"Status: {r.status_code} (expected {expected_status})"
            except Exception as e:
                passed = False
                detail = f"Exception: {e}"

            self.record(category, f"GET {path}", passed, detail)
            if not passed:
                all_ok = False

        return all_ok

    def test_static_assets(self) -> bool:
        assets = [
            ("/themes/tecart/static/css/tokens.css", "text/css"),
            ("/themes/tecart/static/css/theme.css", "text/css"),
            ("/themes/tecart/static/css/fonts.css", "text/css"),
            ("/themes/tecart/static/js/theme.js", "application/javascript"),
            ("/themes/tecart/static/js/scoreboard-pager.js", "application/javascript"),
            ("/themes/tecart/static/js/home-scoreboard.js", "application/javascript"),
            ("/themes/tecart/static/img/logo.svg", "image/svg+xml"),
        ]
        category = "Static Asset Delivery"
        all_ok = True

        for path, mime_prefix in assets:
            url = f"{self.base_url}{path}"
            try:
                r = self.session.get(url, timeout=5)
                status_ok = (r.status_code == 200)
                content_type = r.headers.get("Content-Type", "")
                type_ok = mime_prefix in content_type
                passed = status_ok and type_ok
                detail = f"Status: {r.status_code}, Content-Type: {content_type}"
            except Exception as e:
                passed = False
                detail = f"Exception: {e}"

            self.record(category, path, passed, detail)
            if not passed:
                all_ok = False

        return all_ok

    def test_csrf_nonces(self) -> bool:
        auth_forms = ["/login", "/register", "/reset_password"]
        category = "CSRF Nonce Integrity"
        all_ok = True

        for path in auth_forms:
            url = f"{self.base_url}{path}"
            try:
                r = self.session.get(url, timeout=5)
                soup = BeautifulSoup(r.text, "html.parser")
                post_forms = [f for f in soup.find_all("form") if f.get("method", "").lower() == "post"]
                has_nonce = False
                nonce_val = ""
                for form in post_forms:
                    nonce_input = form.find("input", {"name": "nonce"})
                    if nonce_input and nonce_input.get("value"):
                        has_nonce = True
                        nonce_val = nonce_input.get("value")
                        break

                passed = (r.status_code == 200) and has_nonce
                detail = f"Nonce present: {has_nonce} ({nonce_val[:10]}...)" if has_nonce else "Missing nonce in POST form"
            except Exception as e:
                passed = False
                detail = f"Exception: {e}"

            self.record(category, f"Form CSRF {path}", passed, detail)
            if not passed:
                all_ok = False

        return all_ok

    def test_dom_contracts(self) -> bool:
        category = "DOM & Component Contracts"
        all_ok = True

        checks = [
            ("/", "#base-navbars", "Navbar collapse container"),
            ("/", ".home-hero", "Parallax hero section"),
            ("/", "[x-data='HomeScoreboard']", "Home High Scores Alpine component"),
            ("/scoreboard", "#scoreboard", "Scoreboard root container"),
            ("/scoreboard", "[x-data='ScoreboardPager']", "Scoreboard Pager Alpine component"),
            ("/scoreboard", "#score-graph", "Score graph container (#score-graph)"),
            ("/login", ".auth__form", "Authentication form (.auth__form)"),
            ("/login", "[data-reveal]", "Password reveal toggle button ([data-reveal])"),
            ("/teams", ".pixel-table", "Teams retro table (.pixel-table)"),
            ("/users", ".pixel-table", "Users retro table (.pixel-table)"),
        ]

        # Cache page contents to avoid duplicate requests
        cache = {}
        for path, selector, desc in checks:
            if path not in cache:
                try:
                    r = self.session.get(f"{self.base_url}{path}", timeout=5)
                    cache[path] = BeautifulSoup(r.text, "html.parser")
                except Exception as e:
                    cache[path] = None

            soup = cache[path]
            if soup is None:
                passed = False
                detail = "Could not fetch page"
            else:
                match = soup.select(selector)
                passed = len(match) > 0
                detail = f"Found {len(match)} match(es) for '{selector}'"

            self.record(category, f"{path} -> {desc}", passed, detail)
            if not passed:
                all_ok = False

        return all_ok

    def test_api_contracts(self) -> bool:
        category = "REST API Contracts"
        all_ok = True

        api_endpoints = [
            ("/api/v1/scoreboard", lambda d: d.get("success") is True and isinstance(d.get("data"), list)),
            ("/api/v1/teams", lambda d: d.get("success") is True and isinstance(d.get("data"), list)),
            ("/api/v1/teams/1", lambda d: d.get("success") is True and d.get("data", {}).get("id") == 1),
        ]

        for path, validator in api_endpoints:
            url = f"{self.base_url}{path}"
            try:
                r = self.session.get(url, timeout=5)
                json_data = r.json()
                valid = validator(json_data)
                passed = (r.status_code == 200) and valid
                count = len(json_data.get("data", [])) if isinstance(json_data.get("data"), list) else 1
                detail = f"Status: {r.status_code}, Valid: {valid}, Items: {count}"
            except Exception as e:
                passed = False
                detail = f"Exception: {e}"

            self.record(category, f"GET {path}", passed, detail)
            if not passed:
                all_ok = False

        return all_ok

    def test_security_globals(self) -> bool:
        category = "Security & Context Globals"
        all_ok = True

        try:
            r = self.session.get(f"{self.base_url}/", timeout=5)
            has_window_init = "window.init = {" in r.text
            has_csrf_nonce = "'csrfNonce':" in r.text or '"csrfNonce":' in r.text
            passed = has_window_init and has_csrf_nonce
            detail = f"window.init present: {has_window_init}, csrfNonce present: {has_csrf_nonce}"
        except Exception as e:
            passed = False
            detail = f"Exception: {e}"

        self.record(category, "window.init.csrfNonce in core_base", passed, detail)
        if not passed:
            all_ok = False

        return all_ok

    def print_report(self):
        print("\n" + "=" * 75)
        print(" TIER 2: HEADLESS CONTRACT TESTING REPORT")
        print("=" * 75)

        categories = {}
        for r in self.results:
            cat = r["category"]
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(r)

        total_tests = len(self.results)
        passed_tests = sum(1 for r in self.results if r["passed"])
        failed_tests = total_tests - passed_tests

        for cat, tests in categories.items():
            print(f"\n[{cat}]")
            for t in tests:
                mark = "[PASS]" if t["passed"] else "[FAIL]"
                print(f"  {mark} {t['test']}")
                if not t["passed"] or self.verbose:
                    print(f"         -> {t['detail']}")

        print("\n" + "-" * 75)
        print(f"Total: {total_tests} | Passed: {passed_tests} | Failed: {failed_tests}")
        print("=" * 75)


def main():
    parser = argparse.ArgumentParser(description="Tecart Theme Contract Tests (Tier 2)")
    parser.add_argument("--url", default=DEFAULT_BASE_URL, help=f"Base CTFd URL (default: {DEFAULT_BASE_URL})")
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose test diagnostics")
    args = parser.parse_args()

    tester = ThemeContractTester(base_url=args.url, verbose=args.verbose)
    success = tester.run()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
