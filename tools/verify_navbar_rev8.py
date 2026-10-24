from playwright.sync_api import sync_playwright
import os

os.makedirs("C:/Users/luffy/.gemini/antigravity/brain/5797d8c4-9b6d-4b1b-bb9a-f2784939c634", exist_ok=True)
art_dir = "C:/Users/luffy/.gemini/antigravity/brain/5797d8c4-9b6d-4b1b-bb9a-f2784939c634"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 900})

    # 1. Home page (Guest)
    print("Navigating to Home...")
    page.goto("http://localhost:8888/", wait_until="networkidle")
    page.screenshot(path=f"{art_dir}/home_rev8_full.png", full_page=True)

    # Crop navbar
    navbar = page.locator("nav.navbar")
    navbar.screenshot(path=f"{art_dir}/navbar_guest_crop.png")

    # Verify "Memahami TECART" and "Divisi Keamanan" are NOT in the page
    content = page.content()
    assert "Memahami TECART" not in content, "Memahami TECART still found!"
    assert "Divisi Keamanan Siber" not in content, "Divisi Keamanan Siber still found!"
    print("[PASS] Home cards successfully removed!")

    # Verify favicon link in head
    favicon = page.locator("link[rel='icon']").get_attribute("href")
    print("Favicon href:", favicon)
    assert "favicon.png" in favicon, f"Favicon href unexpected: {favicon}"
    print("[PASS] Favicon link verified!")

    # Verify page title
    title = page.title()
    print("Page title:", title)
    assert "TecFest CyberSecurity" in title, f"Page title unexpected: {title}"
    print("[PASS] Page title verified!")

    # 2. Login as admin
    print("Logging in as admin...")
    page.goto("http://localhost:8888/login", wait_until="networkidle")
    page.fill("#name", "admin")
    page.fill("#password", "admin123")
    page.click("#_submit")
    page.wait_for_load_state("networkidle")

    # 3. Scoreboard (Authed)
    page.goto("http://localhost:8888/scoreboard", wait_until="networkidle")
    page.locator("nav.navbar").screenshot(path=f"{art_dir}/navbar_scoreboard_crop.png")
    page.screenshot(path=f"{art_dir}/scoreboard_rev8_full.png")

    # 4. Challenges (Authed)
    page.goto("http://localhost:8888/challenges", wait_until="networkidle")
    page.locator("nav.navbar").screenshot(path=f"{art_dir}/navbar_challenges_crop.png")

    # 5. Mobile Navbar Test (viewport 390x844)
    mobile_page = browser.new_page(viewport={"width": 390, "height": 844})
    mobile_page.goto("http://localhost:8888/", wait_until="networkidle")
    mobile_page.screenshot(path=f"{art_dir}/mobile_home_rev8.png")
    # Click toggler
    mobile_page.click(".navbar-toggler")
    mobile_page.wait_for_timeout(500)
    mobile_page.screenshot(path=f"{art_dir}/mobile_navbar_opened.png")

    browser.close()
    print("All Playwright checks and screenshots completed successfully!")
