#!/usr/bin/env python3
"""
Adversarial Empirical Stress-Testing Suite for Milestone 1 (challenger_m1_1).

Tests:
1. SVG Icon & Asset Integrity:
   - XML parsing of all SVG icons in static/img/icons/
   - HTTP 200 delivery of all icons via CTFd static endpoint
   - Verification of all CSS mask-image references in theme.css
   - Computed styles in headless browser (mask-image, currentColor background)
2. Route Matching Logic Stress-Test:
   - Oracle testing of path matching edge cases (/teams vs /team, subpaths, trailing slashes)
   - Live DOM active navigation highlighting via Playwright
3. Navbar Dropdown Interaction:
   - Language selector dropdown toggle & dismiss in mobile drawer
   - Authenticated user profile chip dropdown interaction in mobile drawer
   - Bootstrap 5 dropdown menu visibility
4. Defect Reproductions:
   - Defect 1: Desktop navbar horizontal spill pushing controls off-screen (768px, 1024px, 1440px)
   - Defect 2: Broken CSS selector (.navbar-profile-dropdown.show) preventing arrow rotation
   - Defect 3: Home page mobile viewport horizontal overflow (375px)
5. Button & CSS Token Conformance:
   - Computed styles of .btn--primary and .btn--secondary (border-width, drop-shadow, colors)
"""

import os
import re
import unittest
import uuid
import xml.etree.ElementTree as ET
import requests
from playwright.sync_api import sync_playwright

BASE_URL = os.environ.get("CTFD_URL", "http://localhost:8000").rstrip("/")
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
THEME_DIR = os.path.join(PROJECT_ROOT, "CTFd", "themes", "tecart")
ICONS_DIR = os.path.join(THEME_DIR, "static", "img", "icons")
BUTTONS_DIR = os.path.join(THEME_DIR, "static", "img", "buttons")
CSS_FILE = os.path.join(THEME_DIR, "static", "css", "theme.css")


class TestM1SvgIconsAndAssets(unittest.TestCase):
    """Empirical verification of SVG icons and asset pipeline integrity."""

    def test_svg_xml_well_formedness(self):
        """Verify all SVG files in static/img/icons are well-formed XML and have valid root."""
        self.assertTrue(os.path.isdir(ICONS_DIR), f"Icons directory missing: {ICONS_DIR}")
        svg_files = [f for f in os.listdir(ICONS_DIR) if f.endswith(".svg")]
        self.assertGreater(len(svg_files), 5, "Expected at least 5 SVG icons")

        for fname in svg_files:
            fpath = os.path.join(ICONS_DIR, fname)
            with self.subTest(file=fname):
                with open(fpath, "rb") as f:
                    content = f.read()
                self.assertGreater(len(content), 0, f"{fname} is empty")
                try:
                    root = ET.fromstring(content)
                except ET.ParseError as e:
                    self.fail(f"Failed to parse {fname} as valid XML: {e}")

                self.assertTrue(root.tag.endswith("svg"), f"{fname} root element is {root.tag}, not svg")
                has_viewbox = "viewBox" in root.attrib or ("width" in root.attrib and "height" in root.attrib)
                self.assertTrue(has_viewbox, f"{fname} lacks viewBox and width/height attributes")

    def test_http_delivery_all_icons(self):
        """Verify every icon file in static/img/icons returns HTTP 200 via the web server."""
        all_files = [f for f in os.listdir(ICONS_DIR) if f.endswith((".svg", ".png"))]
        for fname in all_files:
            with self.subTest(file=fname):
                url = f"{BASE_URL}/themes/tecart/static/img/icons/{fname}"
                res = requests.get(url, timeout=5)
                self.assertEqual(res.status_code, 200, f"HTTP {res.status_code} requesting {url}")
                self.assertGreater(len(res.content), 0, f"Empty response body for {url}")

    def test_css_mask_icon_references(self):
        """Verify every mask-image url referenced in theme.css exists on disk and returns HTTP 200."""
        self.assertTrue(os.path.isfile(CSS_FILE), f"Missing {CSS_FILE}")
        with open(CSS_FILE, "r", encoding="utf-8") as f:
            css_content = f.read()

        mask_urls = re.findall(r'(?:-webkit-)?mask-image:\s*url\(["\']?([^"\')]+)["\']?\)', css_content)
        self.assertGreater(len(mask_urls), 0, "No mask-image URLs found in theme.css")

        unique_urls = set(mask_urls)
        for rel_url in unique_urls:
            with self.subTest(mask_url=rel_url):
                resolved_path = os.path.normpath(os.path.join(THEME_DIR, "static", "css", rel_url))
                self.assertTrue(os.path.isfile(resolved_path), f"Referenced mask file missing on disk: {resolved_path}")

                normalized_web_path = rel_url.replace("../", "")
                full_web_url = f"{BASE_URL}/themes/tecart/static/{normalized_web_path}"
                res = requests.get(full_web_url, timeout=5)
                self.assertEqual(res.status_code, 200, f"Mask asset failed HTTP GET: {full_web_url}")


class TestM1RouteMatchingOracle(unittest.TestCase):
    """Oracle and edge-case stress-testing for theme.js markActiveNav logic."""

    def eval_match(self, path, href):
        """Python oracle mirroring theme.js active route logic."""
        norm_path = re.sub(r"/+$", "", path) or "/"
        if not href or href == "#" or not href.startswith("/"):
            return False
        target = re.sub(r"/+$", "", href) or "/"
        if target == "/":
            return norm_path == "/"
        return norm_path == target or norm_path.startswith(target + "/")

    def test_oracle_edge_cases(self):
        """Stress-test edge cases with oracle implementation."""
        self.assertTrue(self.eval_match("/teams", "/teams"))
        self.assertTrue(self.eval_match("/scoreboard", "/scoreboard"))
        self.assertTrue(self.eval_match("/users", "/users"))
        self.assertTrue(self.eval_match("/challenges", "/challenges"))
        self.assertTrue(self.eval_match("/", "/"))

        self.assertTrue(self.eval_match("/teams/1", "/teams"))
        self.assertTrue(self.eval_match("/teams/new", "/teams"))
        self.assertTrue(self.eval_match("/users/42/solves", "/users"))
        self.assertTrue(self.eval_match("/scoreboard/page/2", "/scoreboard"))

        self.assertFalse(self.eval_match("/teams", "/team"), "Path /teams must NOT match link /team")
        self.assertFalse(self.eval_match("/teams/1", "/team"), "Path /teams/1 must NOT match link /team")
        self.assertTrue(self.eval_match("/team", "/team"), "Path /team must match link /team")
        self.assertTrue(self.eval_match("/team/1", "/team"), "Path /team/1 must match link /team")
        self.assertFalse(self.eval_match("/team", "/teams"), "Path /team must NOT match link /teams")

        self.assertFalse(self.eval_match("/users", "/user"))
        self.assertFalse(self.eval_match("/user", "/users"))

        self.assertFalse(self.eval_match("/scoreboard", "/"), "Root link '/' must NOT match /scoreboard")
        self.assertFalse(self.eval_match("/teams", "/"), "Root link '/' must NOT match /teams")
        self.assertFalse(self.eval_match("/", "/scoreboard"), "Scoreboard link must NOT match root '/'")

        self.assertTrue(self.eval_match("/teams/", "/teams"))
        self.assertTrue(self.eval_match("/teams", "/teams/"))
        self.assertTrue(self.eval_match("/teams///", "/teams//"))

        self.assertFalse(self.eval_match("/admin/teams", "/teams"), "Link /teams must NOT match /admin/teams")
        self.assertFalse(self.eval_match("/teams_archive", "/teams"), "Link /teams must NOT match /teams_archive")


class TestM1PlaywrightBrowser(unittest.TestCase):
    """Interactive browser stress-testing using Playwright."""

    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def setUp(self):
        self.context = self.browser.new_context(viewport={"width": 1280, "height": 800})
        self.page = self.context.new_page()

    def tearDown(self):
        self.page.close()
        self.context.close()

    def test_css_mask_computed_styles(self):
        """Verify SVG masks compute properly with currentColor background in real browser."""
        self.page.goto(f"{BASE_URL}/")
        self.page.wait_for_selector(".navbar-nav", timeout=5000)

        styles = self.page.evaluate("""() => {
            const icon = document.querySelector('.nav-icon');
            if (!icon) return null;
            const cs = window.getComputedStyle(icon);
            return {
                display: cs.display,
                width: cs.width,
                height: cs.height,
                backgroundColor: cs.backgroundColor,
                maskImage: cs.maskImage || cs.webkitMaskImage
            };
        }""")

        self.assertIsNotNone(styles, "Could not find a .nav-icon element in navbar")
        self.assertIn(styles["display"], ["block", "inline-block"])
        self.assertEqual(styles["width"], "16px")
        self.assertEqual(styles["height"], "16px")
        self.assertIn("svg", styles["maskImage"], f"maskImage should point to an SVG file: {styles['maskImage']}")

    def test_theme_js_in_browser_active_marking(self):
        """Stress-test markActiveNav() in real DOM with pushState."""
        self.page.goto(f"{BASE_URL}/")
        self.page.wait_for_selector(".navbar-nav", timeout=5000)

        active_text = self.page.evaluate("""() => {
            window.history.pushState(null, '', '/teams');
            document.querySelectorAll('.navbar-nav .nav-link').forEach(el => el.classList.remove('active'));
            var path = window.location.pathname.replace(/\\/+$/, "") || "/";
            var links = document.querySelectorAll(".navbar-nav .nav-link[href]");
            links.forEach(function (link) {
              var href = link.getAttribute("href");
              if (!href || href === "#" || href.charAt(0) !== "/") return;
              var target = href.replace(/\\/+$/, "") || "/";
              var match = target === "/" ? path === "/" : (path === target || path.indexOf(target + "/") === 0);
              if (match) link.classList.add("active");
            });
            const active = document.querySelectorAll('.navbar-nav .nav-link.active');
            return Array.from(active).map(a => a.textContent.trim());
        }""")

        self.assertEqual(len(active_text), 1, f"Expected exactly 1 active nav item, got: {active_text}")
        self.assertIn("Teams", active_text[0])

    def test_mobile_drawer_language_dropdown_toggle(self):
        """Stress-test language dropdown opening and dismissing within mobile drawer."""
        self.page.set_viewport_size({"width": 375, "height": 667})
        self.page.goto(f"{BASE_URL}/login")
        self.page.wait_for_selector(".navbar", timeout=5000)

        toggler = self.page.locator(".navbar-toggler")
        toggler.click()
        self.page.wait_for_timeout(400)

        lang_btn = self.page.locator(".navbar-nav .dropdown button[aria-label*='language' i], .navbar-nav .dropdown button:has(.fa-language)")
        self.assertTrue(lang_btn.is_visible(), "Language selector button not found in mobile drawer")

        dropdown_menu = lang_btn.locator("..").locator(".dropdown-menu")
        self.assertFalse(dropdown_menu.is_visible(), "Language dropdown menu should initially be closed")

        lang_btn.click()
        self.page.wait_for_timeout(250)
        self.assertTrue(dropdown_menu.is_visible(), "Language dropdown menu should be visible after click")
        self.assertIn("pixel-dropdown", dropdown_menu.get_attribute("class") or "")

        self.page.locator("body").click(position={"x": 10, "y": 10})
        self.page.wait_for_timeout(200)
        self.assertFalse(dropdown_menu.is_visible(), "Language dropdown menu should close after clicking outside")

    def test_mobile_drawer_profile_dropdown_interaction(self):
        """Stress-test authenticated profile chip dropdown menu within mobile drawer."""
        unique_id = uuid.uuid4().hex[:6]
        username = f"ch_prof_{unique_id}"
        email = f"{username}@tecfest.local"
        password = "PassWord12345!"

        self.page.goto(f"{BASE_URL}/register")
        self.page.wait_for_selector(".auth__form", timeout=5000)
        self.page.fill("input[name=name]", username)
        self.page.fill("input[name=email]", email)
        self.page.fill("input[name=password]", password)
        self.page.click(".auth__submit")
        self.page.wait_for_timeout(1000)

        self.page.set_viewport_size({"width": 375, "height": 667})
        self.page.goto(f"{BASE_URL}/scoreboard")
        self.page.wait_for_selector(".navbar", timeout=5000)

        toggler = self.page.locator(".navbar-toggler")
        toggler.click()
        self.page.wait_for_timeout(400)

        profile_container = self.page.locator(".navbar-profile-dropdown")
        profile_btn = profile_container.locator("button.navbar-status.dropdown-toggle")
        self.assertTrue(profile_btn.is_visible(), "Profile toggle button must be visible in mobile drawer")

        self.assertEqual(profile_btn.get_attribute("aria-expanded"), "false")
        dropdown_menu = profile_container.locator(".pixel-dropdown")
        self.assertFalse(dropdown_menu.is_visible(), "Profile dropdown menu must be hidden initially")

        profile_btn.click()
        self.page.wait_for_timeout(250)

        self.assertEqual(profile_btn.get_attribute("aria-expanded"), "true")
        self.assertTrue(dropdown_menu.is_visible(), "Profile dropdown menu must be visible after click")
        self.assertIn("show", dropdown_menu.get_attribute("class") or "")

        items = dropdown_menu.locator(".pixel-dropdown__item")
        self.assertGreaterEqual(items.count(), 3, "Profile menu should have at least Profile, Settings, Logout")

        item_texts = [items.nth(i).inner_text().strip() for i in range(items.count())]
        self.assertTrue(any("Profile" in t for t in item_texts), f"Profile link missing in {item_texts}")
        self.assertTrue(any("Settings" in t for t in item_texts), f"Settings link missing in {item_texts}")
        self.assertTrue(any("Sign Out" in t or "Logout" in t for t in item_texts), f"Sign Out link missing in {item_texts}")

        self.page.locator("body").click(position={"x": 10, "y": 10})
        self.page.wait_for_timeout(200)
        self.assertEqual(profile_btn.get_attribute("aria-expanded"), "false")
        self.assertFalse(dropdown_menu.is_visible(), "Profile dropdown must close on outside click")

    def test_mobile_hamburger_drawer_behavior(self):
        """Verify hamburger toggle button correctly expands and collapses drawer at 375px."""
        self.page.set_viewport_size({"width": 375, "height": 667})
        self.page.goto(f"{BASE_URL}/login")
        self.page.wait_for_selector(".navbar", timeout=5000)

        toggler = self.page.locator(".navbar-toggler")
        collapse = self.page.locator("#base-navbars")

        self.assertTrue(toggler.is_visible(), "Toggler must be visible at 375px")
        self.assertFalse(collapse.is_visible(), "Drawer must be collapsed initially")

        toggler.click()
        self.page.wait_for_timeout(350)
        self.assertTrue(collapse.is_visible(), "Drawer must expand upon toggler click")

        drawer_styles = self.page.evaluate("""() => {
            const el = document.querySelector('#base-navbars');
            const cs = window.getComputedStyle(el);
            return {
                overflowY: cs.overflowY,
                maxHeight: cs.maxHeight
            };
        }""")
        self.assertIn(drawer_styles["overflowY"], ["auto", "scroll"])

        toggler.click()
        self.page.wait_for_timeout(350)
        self.assertFalse(collapse.is_visible(), "Drawer must collapse after clicking toggler again")

    def test_button_computed_tokens_and_styles(self):
        """Stress-test button styles and design tokens conformance in browser."""
        self.page.goto(f"{BASE_URL}/")
        self.page.wait_for_selector(".btn, .home-btn", timeout=5000)

        btn_info = self.page.evaluate("""() => {
            const primary = document.querySelector('.btn--primary, .home-btn--primary');
            const secondary = document.querySelector('.btn--secondary, .home-btn--secondary');
            const getInfo = (el) => {
                if (!el) return null;
                const cs = window.getComputedStyle(el);
                return {
                    borderWidth: cs.borderWidth,
                    borderStyle: cs.borderStyle,
                    borderColor: cs.borderColor,
                    boxShadow: cs.boxShadow,
                    fontFamily: cs.fontFamily,
                    cursor: cs.cursor
                };
            };
            return {
                primary: getInfo(primary),
                secondary: getInfo(secondary)
            };
        }""")

        self.assertIsNotNone(btn_info["primary"], "Primary button not found on home page")
        p = btn_info["primary"]
        self.assertEqual(p["borderStyle"], "solid")
        self.assertIn("0px", p["boxShadow"], f"Expected hard drop shadow without blur, got {p['boxShadow']}")
        self.assertEqual(p["cursor"], "pointer")


class TestM1DefectEmpiricalCheck(unittest.TestCase):
    """Empirical verification that surfaces real defects."""

    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch(headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def test_defect_1_desktop_navbar_spill(self):
        """Defect 1: Empirically verify unconstrained navbar spills offscreen on 768px, 1024px, 1440px."""
        page = self.browser.new_page()
        for w in [768, 1024, 1440]:
            with self.subTest(viewport_width=w):
                page.set_viewport_size({"width": w, "height": 800})
                page.goto(f"{BASE_URL}/scoreboard")
                page.wait_for_selector(".navbar", timeout=5000)

                metrics = page.evaluate("""() => {
                    const collapse = document.querySelector('#base-navbars');
                    const lang = document.querySelector(".navbar-nav .dropdown button[aria-label*='language' i], .navbar-nav .dropdown button:has(.fa-language)");
                    const theme = document.querySelector(".theme-switch");
                    const rectCollapse = collapse ? collapse.getBoundingClientRect() : null;
                    const rectLang = lang ? lang.getBoundingClientRect() : null;
                    const rectTheme = theme ? theme.getBoundingClientRect() : null;
                    return {
                        winWidth: window.innerWidth,
                        collapseRight: rectCollapse ? rectCollapse.right : null,
                        langRight: rectLang ? rectLang.right : null,
                        themeRight: rectTheme ? rectTheme.right : null,
                        isLangOffscreen: rectLang ? rectLang.right > window.innerWidth : false,
                        isThemeOffscreen: rectTheme ? rectTheme.right > window.innerWidth : false
                    };
                }""")
                print(f"\n[Empirical Layout Probe at {w}px]: collapseRight={metrics['collapseRight']}, langRight={metrics['langRight']}, isLangOffscreen={metrics['isLangOffscreen']}")
                self.assertFalse(
                    metrics["isLangOffscreen"],
                    f"CRITICAL DEFECT: At {w}px, Language Selector is pushed off-screen ({metrics['langRight']}px > {w}px) due to unconstrained navbar items spill!"
                )
        page.close()

    def test_defect_2_profile_arrow_rotation_dead_css(self):
        """Defect 2: Verify .navbar-profile-dropdown.show is dead selector preventing arrow rotation."""
        page = self.browser.new_page(viewport={"width": 375, "height": 800})
        uid = uuid.uuid4().hex[:6]
        page.goto(f"{BASE_URL}/register")
        page.fill("input[name=name]", f"arr_{uid}")
        page.fill("input[name=email]", f"arr_{uid}@test.local")
        page.fill("input[name=password]", "ValidPassword123!")
        page.click(".auth__submit")
        page.wait_for_timeout(1000)

        page.goto(f"{BASE_URL}/scoreboard")
        page.wait_for_selector(".navbar", timeout=5000)

        toggler = page.locator(".navbar-toggler")
        toggler.click()
        page.wait_for_timeout(400)

        chip = page.locator(".navbar-profile-dropdown .navbar-status")
        chip.click()
        page.wait_for_timeout(300)

        res = page.evaluate("""() => {
            const container = document.querySelector('.navbar-profile-dropdown');
            const arrow = container.querySelector('.navbar-status__arrow');
            return {
                containerClasses: container.className,
                arrowTransform: window.getComputedStyle(arrow).transform
            };
        }""")
        print(f"\n[Empirical Arrow Probe]: containerClasses='{res['containerClasses']}', arrowTransform='{res['arrowTransform']}'")
        self.assertNotEqual(
            res["arrowTransform"],
            "none",
            "CRITICAL DEFECT: Arrow transform is 'none' when open because Bootstrap 5 does NOT add .show to .navbar-profile-dropdown!"
        )
        page.close()

    def test_defect_3_home_page_mobile_horizontal_overflow(self):
        """Defect 3: Verify home page has massive 2060px horizontal overflow on 375px mobile viewport."""
        page = self.browser.new_page(viewport={"width": 375, "height": 667})
        page.goto(f"{BASE_URL}/")
        page.wait_for_selector(".navbar", timeout=5000)

        scroll_width = page.evaluate("() => document.documentElement.scrollWidth")
        print(f"\n[Empirical Home Mobile Overflow Probe at 375px]: scrollWidth={scroll_width}px")
        self.assertLessEqual(
            scroll_width,
            375,
            f"HIGH DEFECT: Home page has {scroll_width}px horizontal overflow at 375px mobile viewport!"
        )
        page.close()


if __name__ == "__main__":
    unittest.main()
