import os
import time
from playwright.sync_api import sync_playwright

artifact_dir = r"C:\Users\luffy\.gemini\antigravity\brain\5797d8c4-9b6d-4b1b-bb9a-f2784939c634"
teams_screenshot = os.path.join(artifact_dir, "teams_page_rev7.png")
teams_crop = os.path.join(artifact_dir, "teams_search_table_crop.png")
users_screenshot = os.path.join(artifact_dir, "users_page_rev7.png")
users_crop = os.path.join(artifact_dir, "users_search_table_crop.png")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 1000})
    page = context.new_page()

    # 1. Login
    print("Logging in...")
    page.goto("http://localhost:8888/login")
    page.fill('input[name="name"]', "admin")
    page.fill('input[name="password"]', "admin123")
    page.click('.auth__submit')
    page.wait_for_load_state("networkidle")
    time.sleep(1)

    # 2. Go to /teams
    print("Visiting /teams...")
    page.goto("http://localhost:8888/teams")
    page.wait_for_load_state("networkidle")
    time.sleep(1.5)

    page.screenshot(path=teams_screenshot)
    print("Saved teams page screenshot to:", teams_screenshot)

    # Crop the roster container (search bar + table)
    roster_el = page.locator(".roster")
    if roster_el.count() > 0:
        roster_el.first.screenshot(path=teams_crop)
        print("Saved teams crop to:", teams_crop)

    # 3. Go to /users
    print("Visiting /users...")
    page.goto("http://localhost:8888/users")
    page.wait_for_load_state("networkidle")
    time.sleep(1.5)

    page.screenshot(path=users_screenshot)
    print("Saved users page screenshot to:", users_screenshot)

    # Crop the roster container (search bar + table)
    roster_el = page.locator(".roster")
    if roster_el.count() > 0:
        roster_el.first.screenshot(path=users_crop)
        print("Saved users crop to:", users_crop)

    browser.close()
    print("Done!")
