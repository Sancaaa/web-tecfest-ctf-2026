from playwright.sync_api import sync_playwright

art_dir = "C:/Users/luffy/.gemini/antigravity/brain/5797d8c4-9b6d-4b1b-bb9a-f2784939c634"

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1440, "height": 900})
    page.goto("http://localhost:8888/", wait_until="networkidle")

    # Evaluate footer layout
    res = page.evaluate('''() => {
        const credits = document.querySelector('.site-footer__credits');
        const org = document.querySelector('.site-footer__org');
        const powered = document.querySelector('.site-footer__powered');
        const ground = document.querySelector('.site-footer__ground');

        const creditsRect = credits.getBoundingClientRect();
        const orgRect = org.getBoundingClientRect();
        const poweredRect = powered.getBoundingClientRect();
        const groundRect = ground.getBoundingClientRect();

        return {
            creditsBackground: window.getComputedStyle(credits).backgroundColor,
            creditsBoxShadow: window.getComputedStyle(credits).boxShadow,
            orgLeft: orgRect.left,
            poweredLeft: poweredRect.left,
            orgTop: orgRect.top,
            poweredTop: poweredRect.top,
            creditsHeight: creditsRect.height,
            isSameRow: Math.abs(orgRect.top - poweredRect.top) < 15,
            isOrgOnLeft: orgRect.left < poweredRect.left
        };
    }''')
    print("Footer evaluation:", res)
    assert res['isOrgOnLeft'], "Organized by is not on the left!"
    assert res['isSameRow'], f"Not in same row! Org top: {res['orgTop']}, Powered top: {res['poweredTop']}"
    assert 'rgba(0, 0, 0, 0)' in res['creditsBackground'], f"Box background not transparent: {res['creditsBackground']}"

    # Screenshot footer
    footer = page.locator("footer.site-footer")
    footer.screenshot(path=f"{art_dir}/footer_inline_rev10.png")

    # Also test on tablet / laptop viewport 1280
    page.set_viewport_size({"width": 1280, "height": 800})
    footer.screenshot(path=f"{art_dir}/footer_inline_1280.png")

    # Also test on mobile
    page.set_viewport_size({"width": 390, "height": 844})
    footer.screenshot(path=f"{art_dir}/footer_inline_mobile.png")

    browser.close()
    print("Verification and screenshots completed successfully!")
