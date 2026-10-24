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
        """Tier 3: Verify Home High Scores Alpine component loads top scores from /api/v1/scoreboard."""
        self.page.goto(f"{BASE_URL}/")
        self.page.wait_for_selector("[x-data='HomeScoreboard']", timeout=5000)
        # Wait for Alpine HomeScoreboard to hydrate rows from API
        self.page.wait_for_selector(".home-board__row", timeout=5000)

        rows = self.page.locator(".home-board__row")
        if rows.count() > 0:
            self.assertLessEqual(rows.count(), 5, "Home High Scores should render at most 5 entries")
            first_row = rows.first
            self.assertTrue(first_row.locator(".home-board__pos").is_visible())
            self.assertTrue(first_row.locator(".home-board__name").is_visible())
            self.assertTrue(first_row.locator(".home-board__score").is_visible())
            self.assertIn("EXP", first_row.locator(".home-board__unit").inner_text())

    def test_scoreboard_hall_of_fame_podium(self):
        """Tier 3: Verify Hall of Fame podium displays top 3 entries and graph container is hidden."""
        self.page.goto(f"{BASE_URL}/scoreboard")
        self.page.wait_for_selector(".hall", timeout=5000)

        slots = self.page.locator(".hall__slot")
        self.assertEqual(slots.count(), 3, "Hall of Fame podium should have 3 slot elements")

        # Check crowns and scores are structured in the podium
        entry = self.page.locator(".hall__entry").first
        self.assertTrue(entry.locator(".hall__crown").count() >= 1)
        self.assertTrue(entry.locator(".hall__name").count() >= 1)
        self.assertTrue(entry.locator(".hall__score").count() >= 1)

        # Graph container #score-graph must exist but stay hidden with d-none
        graph = self.page.locator("#score-graph")
        self.assertEqual(graph.count(), 1)
        self.assertIn("d-none", graph.get_attribute("class") or "")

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
        self.page.wait_for_selector(".hall", timeout=5000)
        self.assertIn("/scoreboard", self.page.url)
        self.assertIn("SCOREBOARD", self.page.locator(".page-head__title").inner_text().upper())

        # 7. Graceful Logout & Session Termination
        self.page.goto(f"{BASE_URL}/logout")
        self.page.wait_for_timeout(1000)
        # Navbar should now show login link and no user status
        self.assertEqual(self.page.locator(".navbar-status__name").count(), 0, "User status must disappear on logout")
        self.assertGreaterEqual(self.page.locator("a[href*='login']").count(), 1, "Login link must appear after logout")


if __name__ == "__main__":
    unittest.main()
