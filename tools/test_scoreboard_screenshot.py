import os
import time
from playwright.sync_api import sync_playwright

artifact_dir = r"C:\Users\luffy\.gemini\antigravity\brain\5797d8c4-9b6d-4b1b-bb9a-f2784939c634"
scoreboard_screenshot = os.path.join(artifact_dir, "scoreboard_page_rev7.png")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 1100})
    page = context.new_page()

    # 1. Login
    page.goto("http://localhost:8888/login")
    page.fill('input[name="name"]', "admin")
    page.fill('input[name="password"]', "admin123")
    page.click('.auth__submit')
    page.wait_for_load_state("networkidle")
    time.sleep(1)

    # 2. Scoreboard
    print("Visiting /scoreboard...")
    page.goto("http://localhost:8888/scoreboard")
    page.wait_for_load_state("networkidle")
    time.sleep(2)

    page.screenshot(path=scoreboard_screenshot)
    print("Saved scoreboard screenshot to:", scoreboard_screenshot)
    browser.close()
