from playwright.sync_api import sync_playwright

art_dir = "C:/Users/luffy/.gemini/antigravity/brain/5797d8c4-9b6d-4b1b-bb9a-f2784939c634"

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto("http://localhost:8888/", wait_until="networkidle")

    color = page.evaluate("() => window.getComputedStyle(document.querySelector('.site-footer__org')).color")
    print("Computed color of .site-footer__org:", color)
    assert color == "rgb(255, 255, 255)", f"Unexpected color: {color}"

    footer = page.locator("footer.site-footer")
    footer.screenshot(path=f"{art_dir}/footer_white_org.png")

    browser.close()
    print("Verified and saved footer_white_org.png!")
