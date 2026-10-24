from playwright.sync_api import sync_playwright

art_dir = "C:/Users/luffy/.gemini/antigravity/brain/5797d8c4-9b6d-4b1b-bb9a-f2784939c634"

with sync_playwright() as p:
    browser = p.chromium.launch()
    context = browser.new_context(viewport={"width": 1440, "height": 900})
    page = context.new_page()

    # Step 1: Initial load (Muted by default)
    print("Navigating to Home...")
    page.goto("http://localhost:8888/", wait_until="networkidle")

    sound_btn = page.locator(".sound-switch")
    sound_btn.wait_for()

    # Check classes
    is_muted = page.evaluate("() => document.querySelector('.sound-switch').classList.contains('is-muted')")
    icon_class = page.evaluate("() => document.querySelector('.sound-switch i').className")
    print("Initial state - is_muted:", is_muted, "icon_class:", icon_class)
    assert is_muted, "Sound button should be muted initially"
    assert "fa-volume-mute" in icon_class, "Icon should be volume-mute"

    # Screenshot muted button
    sound_btn.screenshot(path=f"{art_dir}/sound_btn_muted.png")

    # Step 2: Click to toggle ON
    print("Clicking sound button to turn ON...")
    sound_btn.click()
    page.wait_for_timeout(300)

    is_playing = page.evaluate("() => document.querySelector('.sound-switch').classList.contains('is-playing')")
    icon_class_on = page.evaluate("() => document.querySelector('.sound-switch i').className")
    bgm_state = page.evaluate("() => localStorage.getItem('tecart_bgm_enabled')")
    print("After click - is_playing:", is_playing, "icon_class:", icon_class_on, "bgm_state:", bgm_state)
    assert is_playing, "Sound button should be in is-playing state"
    assert "fa-volume-up" in icon_class_on, "Icon should be volume-up"
    assert bgm_state == "true", "localStorage should be 'true'"

    # Screenshot playing button
    sound_btn.screenshot(path=f"{art_dir}/sound_btn_playing.png")

    # Step 3: Navigate to Scoreboard (Continuous playback check)
    print("Navigating to /scoreboard with audio enabled...")
    page.goto("http://localhost:8888/scoreboard", wait_until="networkidle")
    page.wait_for_timeout(300)

    is_playing_nav = page.evaluate("() => document.querySelector('.sound-switch').classList.contains('is-playing')")
    icon_class_nav = page.evaluate("() => document.querySelector('.sound-switch i').className")
    bgm_state_nav = page.evaluate("() => localStorage.getItem('tecart_bgm_enabled')")
    print("On /scoreboard - is_playing:", is_playing_nav, "icon_class:", icon_class_nav, "bgm_state:", bgm_state_nav)
    assert is_playing_nav, "Sound button should remain playing on /scoreboard"
    assert "fa-volume-up" in icon_class_nav, "Icon should remain volume-up"
    assert bgm_state_nav == "true", "localStorage should persist across navigation"

    # Crop navbar showing active sound button and active scoreboard link
    navbar = page.locator("nav.navbar")
    navbar.screenshot(path=f"{art_dir}/navbar_audio_active_continuous.png")

    # Step 4: Click to toggle OFF
    print("Clicking sound button to turn OFF...")
    page.locator(".sound-switch").click()
    page.wait_for_timeout(300)

    is_muted_again = page.evaluate("() => document.querySelector('.sound-switch').classList.contains('is-muted')")
    icon_class_off = page.evaluate("() => document.querySelector('.sound-switch i').className")
    bgm_state_off = page.evaluate("() => localStorage.getItem('tecart_bgm_enabled')")
    print("After turn OFF - is_muted:", is_muted_again, "icon_class:", icon_class_off, "bgm_state:", bgm_state_off)
    assert is_muted_again, "Sound button should return to is-muted state"
    assert "fa-volume-mute" in icon_class_off, "Icon should be volume-mute"
    assert bgm_state_off == "false", "localStorage should be 'false'"

    browser.close()
    print("Audio continuous toggle test completed successfully!")
