import os
import sys
import time
from playwright.sync_api import sync_playwright

artifact_dir = r"C:\Users\luffy\.gemini\antigravity\brain\5797d8c4-9b6d-4b1b-bb9a-f2784939c634"
screenshot_full = os.path.join(artifact_dir, "challenge_modal_rev6_full.png")
screenshot_modal = os.path.join(artifact_dir, "challenge_modal_rev6_cropped.png")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 1100})
    page = context.new_page()

    # 1. Login as admin
    print("Logging in...")
    page.goto("http://localhost:8888/login")
    page.wait_for_load_state("networkidle")

    # Fill login form
    page.fill('input[name="name"]', "admin")
    page.fill('input[name="password"]', "admin123")
    page.click('.auth__submit')
    page.wait_for_load_state("networkidle")
    time.sleep(1)

    print("Navigating to challenges...")
    page.goto("http://localhost:8888/challenges")
    page.wait_for_load_state("networkidle")
    time.sleep(1.5)

    # Click on the first challenge card
    print("Clicking first challenge card...")
    first_card = page.locator(".challenge-card").first
    first_card.click()

    # Wait for modal to be visible
    print("Waiting for modal...")
    modal = page.locator("#challenge-window.show .challenge-modal")
    modal.wait_for(state="visible", timeout=10000)
    time.sleep(1.5)

    # Screenshot full page
    page.screenshot(path=screenshot_full)
    print("Saved full screenshot to:", screenshot_full)

    # Screenshot modal element specifically
    modal.screenshot(path=screenshot_modal)
    print("Saved modal screenshot to:", screenshot_modal)

    browser.close()
    print("Done!")
