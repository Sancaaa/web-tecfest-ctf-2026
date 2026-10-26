#!/usr/bin/env python3
"""
Tier 3 & Tier 4: End-to-End Playwright Interactive & Journey Test Suite for Tecart CTFd Theme.

Tier 3 (Interactive Component Tests):
1. test_navbar_active_highlighting: Dynamic active class marking on nav links.
2. test_password_reveal_toggle: Password visibility reveal button toggle and aria states.
3. test_home_high_scores_component: Alpine.js hydration and rendering of top 5 teams from API.
4. test_scoreboard_hall_of_fame_podium: Podium slots (1, 2, 3), crowns, scores, and hidden graph.
5. test_scoreboard_pagination_interactions: ScoreboardPager component 12/page split, Next/Prev navigation.
6. test_zero_console_and_page_errors: Verifies zero uncaught JS runtime exceptions across public routes.

Tier 4 (Real-World Application Scenarios):
7. test_full_ctf_user_journey: Complete user flow (Register -> Create Team -> Explore Challenges
   -> Open Challenge Modal -> Verify Flag Input & Submit Contract -> View Scoreboard -> Team Profile -> Logout).
"""

import os
import unittest
import uuid
from playwright.sync_api import sync_playwright

BASE_URL = os.environ.get("CTFD_URL", "http://localhost:8000").rstrip("/")


class TestThemeE2E(unittest.TestCase):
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

    # =========================================================================
    # TIER 3: Cross-Feature & Interactive Tests
    # =========================================================================

    def test_navbar_active_highlighting(self):
        """Tier 3: Verify navbar nav-link receives .active based on current pathname."""
        routes_to_test = [
            ("/scoreboard", "Scoreboard"),
            ("/teams", "Teams"),
            ("/users", "Users"),
        ]
        for route, expected_text in routes_to_test:
            with self.subTest(route=route):
                self.page.goto(f"{BASE_URL}{route}")
                self.page.wait_for_selector(".navbar-nav", timeout=5000)
                active_link = self.page.locator(".navbar-nav .nav-link.active")
                self.assertGreaterEqual(active_link.count(), 1, f"Expected active link on route {route}")
                self.assertIn(expected_text, active_link.first.inner_text())

    def test_password_reveal_toggle(self):
        """Tier 3: Verify password reveal toggle button changes input type and aria-pressed."""
        self.page.goto(f"{BASE_URL}/login")
        self.page.wait_for_selector(".auth__form", timeout=5000)

        pw_input = self.page.locator(".auth__input-wrap input")
        reveal_btn = self.page.locator(".auth__reveal")

        self.assertEqual(pw_input.get_attribute("type"), "password")
        self.assertEqual(reveal_btn.get_attribute("aria-pressed"), "false")

        # Click reveal button -> should switch to text
        reveal_btn.click()
        self.page.wait_for_timeout(200)
        self.assertEqual(pw_input.get_attribute("type"), "text")
        self.assertEqual(reveal_btn.get_attribute("aria-pressed"), "true")

        # Click again -> should switch back to password
        reveal_btn.click()
        self.page.wait_for_timeout(200)
        self.assertEqual(pw_input.get_attribute("type"), "password")
        self.assertEqual(reveal_btn.get_attribute("aria-pressed"), "false")

    def test_home_high_scores_component(self):
        """Tier 3: Verify Home High Scores Alpine component loads top scores."""
        self.page.goto(f"{BASE_URL}/")
        self.page.wait_for_selector("[x-data='HomeScoreboard']", timeout=5000)
        # Wait for Alpine HomeScoreboard to hydrate rows from API
        self.page.wait_for_selector(".home-board__row", timeout=5000)

        rows = self.page.locator(".home-board__row")
        if rows.count() > 0:
            self.assertLessEqual(rows.count(), 10, "Home High Scores should render at most 10 entries")
            first_row = rows.first
            self.assertTrue(first_row.locator(".home-board__pos").is_visible())
            self.assertTrue(first_row.locator(".home-board__name").is_visible())
            self.assertTrue(first_row.locator(".home-board__score").is_visible())

    def test_scoreboard_hall_of_fame_podium(self):
        """Tier 3: Verify Scoreboard Dual View defaults to Podium and switches between Progress Tim and Hall of Fame."""
        self.page.goto(f"{BASE_URL}/scoreboard")
        self.page.wait_for_selector(".board-switch-pill", timeout=5000)

        # Default mode is now 'podium': .hall is visible immediately
        self.page.wait_for_selector(".hall", timeout=5000)
        slots = self.page.locator(".hall__slot")
        self.assertEqual(slots.count(), 3, "Hall of Fame podium should have 3 slot elements")

        # Check crowns and scores are structured in the podium
        entry = self.page.locator(".hall__entry").first
        self.assertTrue(entry.locator(".hall__crown").count() >= 1)
        self.assertTrue(entry.locator(".hall__name").count() >= 1)
        self.assertTrue(entry.locator(".hall__score").count() >= 1)

        # Switch to 'Progress Tim' tab -> graph becomes visible
        graph_btn = self.page.locator(".board-switch-btn").first
        graph_btn.click()
        self.page.wait_for_selector("#score-graph", timeout=5000)
        graph = self.page.locator("#score-graph")
        self.assertTrue(graph.is_visible())

    def test_scoreboard_pagination_interactions(self):
        """Tier 3: Verify scoreboard pagination controls (12 items/page, Next and Prev navigation)."""
        self.page.goto(f"{BASE_URL}/scoreboard")
        self.page.wait_for_selector(".board-list", timeout=5000)

        rows = self.page.locator(".board-row")
        self.assertLessEqual(rows.count(), 12, "Scoreboard should display at most 12 rows per page")

        # If more than 12 teams exist, test next/prev buttons
        pager = self.page.locator(".board-pager")
        if pager.is_visible():
            first_rank_p1 = rows.first.locator(".board-row__rank").inner_text().strip()
            self.assertEqual(first_rank_p1, "1")

            # Click Next button
            next_btn = pager.locator("button").last
            next_btn.click()
            self.page.wait_for_timeout(300)

            first_rank_p2 = self.page.locator(".board-row").first.locator(".board-row__rank").inner_text().strip()
            self.assertEqual(first_rank_p2, "13", "Page 2 should start at rank 13")

            # Click Prev button
            prev_btn = pager.locator("button").first
            prev_btn.click()
            self.page.wait_for_timeout(300)

            first_rank_reset = self.page.locator(".board-row").first.locator(".board-row__rank").inner_text().strip()
            self.assertEqual(first_rank_reset, "1", "Previous button should return to rank 1")

    def test_zero_console_and_page_errors(self):
        """Tier 3: Verify browsing all public pages causes zero uncaught JS exceptions."""
        public_routes = ["/", "/login", "/register", "/reset_password", "/scoreboard", "/users", "/teams"]
        runtime_errors = []

        self.page.on("pageerror", lambda err: runtime_errors.append(f"PageError: {err}"))

        for route in public_routes:
            self.page.goto(f"{BASE_URL}{route}")
            self.page.wait_for_timeout(500)

        self.assertEqual(len(runtime_errors), 0, f"Uncaught JavaScript exceptions detected: {runtime_errors}")

    # =========================================================================
    # TIER 4: Real-World Application Scenarios (Full CTF User Journey)
    # =========================================================================

    def test_full_ctf_user_journey(self):
        """Tier 4: End-to-end full CTF participant lifecycle."""
        unique_id = uuid.uuid4().hex[:6]
        username = f"challenger_{unique_id}"
        email = f"{username}@tecfest.local"
        password = "TecartSecurePass2026!"
        team_name = f"Squad_{unique_id}"

        # 1. Registration
        self.page.goto(f"{BASE_URL}/register")
        self.page.wait_for_selector(".auth__form", timeout=5000)
        self.page.fill("input[name=name]", username)
        self.page.fill("input[name=email]", email)
        self.page.fill("input[name=password]", password)
        self.page.click(".auth__submit")
        self.page.wait_for_timeout(1000)

        # 2. Team Association (CTFd is in teams mode)
        self.page.goto(f"{BASE_URL}/teams/new")
        self.page.wait_for_selector("input[name=name]", timeout=5000)
        self.page.fill("input[name=name]", team_name)
        self.page.fill("input[name=password]", password)
        self.page.click("input[type=submit], button[type=submit]")
        self.page.wait_for_timeout(1000)

        # 3. Challenges View & Category Grouping
        self.page.goto(f"{BASE_URL}/challenges")
        self.page.wait_for_selector(".challenge-card", timeout=8000)

        card_count = self.page.locator(".challenge-card").count()
        self.assertGreaterEqual(card_count, 1, "At least one challenge card must be rendered")

        # Verify FE category ordering rule: crypto -> foren -> rev -> pwn -> web -> misc
        group_badges = [
            self.page.locator(".challenge-group__badge-text").nth(i).inner_text().strip()
            for i in range(self.page.locator(".challenge-group__badge-text").count())
        ]
        self.assertEqual(group_badges, ["CRYPTO", "FORENSICS", "REV", "PWN", "WEB", "MISC"])

        # 4. Challenge Detail Modal Opening
        first_card = self.page.locator(".challenge-card").first
        challenge_title = first_card.locator(".challenge-card__name").inner_text().strip()
        first_card.click()

        self.page.wait_for_selector("#challenge-window .challenge-modal", timeout=8000)
        modal_name = self.page.locator("#challenge-window .challenge-name").inner_text().strip()
        self.assertEqual(challenge_title, modal_name, "Modal challenge title must match clicked card")

        # 5. Flag Input and Submit Button Contract in Modal
        flag_input = self.page.locator("#challenge-input")
        submit_btn = self.page.locator("#challenge-submit")
        self.assertEqual(flag_input.count(), 1, "Challenge flag input #challenge-input must be present")
        self.assertEqual(submit_btn.count(), 1, "Challenge submit button #challenge-submit must be present")

        # Test entering text into flag field
        flag_input.fill("flag{tecart_test_submission}")
        self.assertEqual(flag_input.input_value(), "flag{tecart_test_submission}")

        # Close modal
        close_btn = self.page.locator("#challenge-window .challenge-modal__close")
        if close_btn.is_visible():
            close_btn.click()
            self.page.wait_for_timeout(500)

        # 6. Scoreboard & Profile Check
        self.page.goto(f"{BASE_URL}/scoreboard")
        self.page.wait_for_selector(".board-list", timeout=5000)
        self.assertIn("/scoreboard", self.page.url)
        self.assertIn("SCOREBOARD", self.page.locator(".page-head__title").inner_text().upper())

        # 7. Graceful Logout & Session Termination
        self.page.goto(f"{BASE_URL}/logout")
        self.page.wait_for_timeout(1000)
        # Navbar should now show login link and no user status
        self.assertEqual(self.page.locator(".navbar-status__name").count(), 0, "User status must disappear on logout")
        self.assertGreaterEqual(self.page.locator("a[href*='login']").count(), 1, "Login link must appear after logout")

    def test_navbar_order_and_notifications_button(self):
        """Tier 3: Verify navbar link ordering (Users -> Teams -> Scoreboard -> Challenges) & direct notification button."""
        self.page.goto(f"{BASE_URL}/")
        self.page.wait_for_selector(".navbar", timeout=5000)

        left_links = self.page.locator(".navbar-nav.me-auto .nav-link")
        link_texts = [left_links.nth(i).inner_text().strip().lower() for i in range(left_links.count())]

        idx_users = -1
        idx_teams = -1
        idx_score = -1
        idx_chall = -1
        for i, t in enumerate(link_texts):
            if "user" in t: idx_users = i
            elif "team" in t: idx_teams = i
            elif "score" in t: idx_score = i
            elif "challenge" in t: idx_chall = i

        self.assertNotEqual(idx_users, -1, "Users link missing")
        self.assertNotEqual(idx_teams, -1, "Teams link missing")
        self.assertNotEqual(idx_score, -1, "Scoreboard link missing")
        self.assertNotEqual(idx_chall, -1, "Challenges link missing")
        self.assertTrue(idx_users < idx_teams < idx_score < idx_chall,
                        f"Expected order Users < Teams < Scoreboard < Challenges, got {link_texts}")

        # Notification button in right utility group
        notif_btn = self.page.locator(".navbar-nav.ms-md-auto .notif-switch")
        theme_btn = self.page.locator(".navbar-nav.ms-md-auto .theme-switch")
        self.assertGreaterEqual(notif_btn.count(), 1, "Notification switch missing in right nav")
        self.assertGreaterEqual(theme_btn.count(), 1, "Theme switch missing in right nav")

        notif_x = notif_btn.bounding_box()["x"]
        theme_x = theme_btn.bounding_box()["x"]
        self.assertLess(notif_x, theme_x, "Notification button must be positioned to the left of theme switch")
        self.assertNotEqual(notif_btn.get_attribute("data-bs-toggle"), "dropdown", "Notification must not be a dropdown")

    def test_theme_toggle_day_night(self):
        """Tier 3: Verify Theme Switcher toggles light/dark mode and persists state."""
        self.page.goto(f"{BASE_URL}/")
        self.page.wait_for_selector(".theme-switch", timeout=5000)

        # Initial state
        initial_theme = self.page.evaluate("() => document.documentElement.getAttribute('data-theme') || 'light'")
        theme_btn = self.page.locator(".navbar-nav.ms-md-auto .theme-switch")

        # Toggle theme
        theme_btn.click()
        self.page.wait_for_timeout(300)
        toggled_theme = self.page.evaluate("() => document.documentElement.getAttribute('data-theme')")
        expected_toggled = "dark" if initial_theme != "dark" else "light"
        self.assertEqual(toggled_theme, expected_toggled, f"Theme must toggle to {expected_toggled}")

        stored = self.page.evaluate("() => localStorage.getItem('tecart-theme')")
        self.assertEqual(stored, expected_toggled, "localStorage must persist theme")

        # Toggle back
        theme_btn.click()
        self.page.wait_for_timeout(300)
        final_theme = self.page.evaluate("() => document.documentElement.getAttribute('data-theme')")
        self.assertEqual(final_theme, initial_theme, "Theme must toggle back to original")

    def test_hero_videos_present(self):
        """Tier 3: Verify background videos are rendered on home, inner pages, and auth pages."""
        # Home: dual video (home.mp4 for light, users.mp4 for dark)
        self.page.goto(f"{BASE_URL}/")
        self.page.wait_for_selector(".home-hero__video--light", timeout=5000)
        home_light_src = self.page.locator(".home-hero__video--light source").first.get_attribute("src")
        home_dark_src = self.page.locator(".home-hero__video--dark source").first.get_attribute("src")
        self.assertIn("home.mp4", home_light_src)
        self.assertIn("users.mp4", home_dark_src)

        # Users & Teams: dual video (home.mp4 for light, users.mp4 for dark)
        for route in ["/users", "/teams"]:
            with self.subTest(route=route):
                self.page.goto(f"{BASE_URL}{route}")
                self.page.wait_for_selector(".page-head__video--light", timeout=5000)
                light_src = self.page.locator(".page-head__video--light source").first.get_attribute("src")
                dark_src = self.page.locator(".page-head__video--dark source").first.get_attribute("src")
                self.assertIn("home.mp4", light_src)
                self.assertIn("users.mp4", dark_src)

        # Single-video inner & auth pages
        test_routes = [
            ("/scoreboard", "scoreboard.mp4"),
            ("/notifications", "notification.mp4"),
            ("/login", "forgot-pass.mp4"),
            ("/register", "forgot-pass.mp4"),
            ("/reset_password", "forgot-pass.mp4"),
            ("/teams/1", "team.mp4"),
        ]
        for route, expected_video in test_routes:
            with self.subTest(route=route):
                self.page.goto(f"{BASE_URL}{route}")
                self.page.wait_for_selector(".page-head__video", timeout=5000)
                v_src = self.page.locator(".page-head__video source").first.get_attribute("src")
                self.assertIn(expected_video, v_src)

    def test_notifications_page_announcements(self):
        """Tier 3: Verify notifications page renders announcement cards and dummy data."""
        self.page.goto(f"{BASE_URL}/notifications")
        self.page.wait_for_selector(".notif-card", timeout=5000)
        cards = self.page.locator(".notif-card")
        self.assertGreaterEqual(cards.count(), 4, "Must render at least 4 notifications")

    def test_scoreboard_rooster_easter_egg(self):
        """Tier 3: Verify floating rooster easter egg on scoreboard opens chest modal repeatedly."""
        self.page.goto(f"{BASE_URL}/scoreboard")
        self.page.wait_for_selector("#eggRooster.is-ready", timeout=5000)
        rooster = self.page.locator("#eggRooster")

        # First click -> opens chest modal and reveals rooster flag
        rooster.dispatch_event("click")
        self.page.wait_for_selector(".egg-modal.active", timeout=5000)
        self.page.locator(".egg-stage").click()
        self.page.wait_for_selector(".egg-modal.show-card", timeout=5000)
        flag_text = self.page.locator(".egg-flag code").inner_text().strip()
        self.assertEqual(flag_text, "TecFest26{aY4M_ay4m_4pA_Y4nG_BeS4r???_Ay4m_5em3St4}")

        # Close modal -> rooster stays visible and can be clicked again
        self.page.locator(".egg-close").click()
        self.page.wait_for_timeout(400)
        self.assertTrue(rooster.is_visible(), "Rooster must remain visible after flag is found")

        rooster.dispatch_event("click")
        self.page.wait_for_selector(".egg-modal.active", timeout=5000)
        self.page.locator(".egg-stage").click()
        self.page.wait_for_selector(".egg-modal.show-card", timeout=5000)
        self.assertEqual(
            self.page.locator(".egg-flag code").inner_text().strip(),
            "TecFest26{aY4M_ay4m_4pA_Y4nG_BeS4r???_Ay4m_5em3St4}",
        )


if __name__ == "__main__":
    unittest.main()
