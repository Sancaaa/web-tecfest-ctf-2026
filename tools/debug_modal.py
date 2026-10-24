import os
import sys
import time
from playwright.sync_api import sync_playwright

artifact_dir = r"C:\Users\luffy\.gemini\antigravity\brain\5797d8c4-9b6d-4b1b-bb9a-f2784939c634"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 1100})
    page = context.new_page()

    page.on("console", lambda msg: print(f"[CONSOLE {msg.type}] {msg.text}"))
    page.on("pageerror", lambda err: print(f"[PAGE ERROR] {err}"))

    # 1. Login as admin
    print("Logging in...")
    page.goto("http://localhost:8888/login")
    page.fill('input[name="name"]', "admin")
    page.fill('input[name="password"]', "admin123")
    page.click('.auth__submit')
    page.wait_for_load_state("networkidle")
    time.sleep(1)

    print("Navigating to challenges...")
    page.goto("http://localhost:8888/challenges")
    page.wait_for_load_state("networkidle")
    time.sleep(2)

    page.screenshot(path=os.path.join(artifact_dir, "challenges_before_click.png"))
    print("Cards found:", page.locator(".challenge-card").count())

    first_card = page.locator(".challenge-card").first
    print("Clicking first card...")
    first_card.click()

    time.sleep(3)
    page.screenshot(path=os.path.join(artifact_dir, "challenges_after_click.png"))

    modal_html = page.locator("#challenge-window").inner_html()
    print("Modal inner HTML length:", len(modal_html))
    print("Modal classes:", page.locator("#challenge-window").get_attribute("class"))

    browser.close()
