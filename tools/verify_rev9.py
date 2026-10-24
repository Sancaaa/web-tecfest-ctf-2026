from playwright.sync_api import sync_playwright
import os

art_dir = "C:/Users/luffy/.gemini/antigravity/brain/5797d8c4-9b6d-4b1b-bb9a-f2784939c634"

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 900})

    # 1. Home page
    print("Navigating to Home...")
    page.goto("http://localhost:8888/", wait_until="networkidle")

    # Evaluate hero position relative to navbar
    pos = page.evaluate('''() => {
        const navbar = document.querySelector('nav.navbar');
        const hero = document.querySelector('.home-hero');
        const main = document.querySelector('main');
        const navRect = navbar.getBoundingClientRect();
        const heroRect = hero.getBoundingClientRect();
        const mainRect = main.getBoundingClientRect();
        return {
            navBottom: navRect.bottom,
            heroTop: heroRect.top,
            mainTop: mainRect.top,
            gap: heroRect.top - navRect.bottom
        };
    }''')
    print("Positions:", pos)
    assert pos['gap'] == 0, f"Gap is not zero! Gap: {pos['gap']}"
    print("[PASS] Hero is completely flush (mepet) to navbar with 0 gap!")

    # Screenshot top hero area
    page.screenshot(path=f"{art_dir}/hero_top_flush.png", clip={"x": 0, "y": 0, "width": 1440, "height": 300})

    # Screenshot navbar brand button
    brand_btn = page.locator(".navbar-brand__btn")
    brand_btn.screenshot(path=f"{art_dir}/navbar_brand_cybersec_logo.png")

    # Screenshot footer
    footer = page.locator("footer.site-footer")
    footer.screenshot(path=f"{art_dir}/footer_ground_text.png")

    # Full page screenshot
    page.screenshot(path=f"{art_dir}/home_rev9_full.png", full_page=True)

    browser.close()
    print("Screenshots taken successfully!")
