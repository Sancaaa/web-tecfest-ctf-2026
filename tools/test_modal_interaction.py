import os
import sys
import time
from playwright.sync_api import sync_playwright

artifact_dir = r"C:\Users\luffy\.gemini\antigravity\brain\5797d8c4-9b6d-4b1b-bb9a-f2784939c634"
screenshot_file_selected = os.path.join(artifact_dir, "challenge_modal_file_selected.png")
screenshot_submitted = os.path.join(artifact_dir, "challenge_modal_submitted.png")

# Create a dummy solver script to upload
dummy_solver = os.path.join(artifact_dir, "my_solver.py")
with open(dummy_solver, "w") as f:
    f.write("#!/usr/bin/env python3\nprint('hello world solver')\n")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1440, "height": 1100})
    page = context.new_page()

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
    time.sleep(1.5)

    # Click on the first challenge card
    print("Opening challenge modal...")
    page.locator(".challenge-card").first.click()

    modal = page.locator("#challenge-window.show .challenge-modal")
    modal.wait_for(state="visible", timeout=10000)
    time.sleep(1)

    # Verify elements are present
    ai_input = page.locator("#tecart-ai-source")
    solver_picker = page.locator(".tecart-solver-picker")
    file_input = page.locator("#tecart-solver-file")
    picker_name = page.locator(".tecart-solver-picker__name")

    print("Initial picker text:", picker_name.inner_text())

    # Set file on the hidden file input
    print("Selecting file...")
    file_input.set_input_files(dummy_solver)
    time.sleep(0.5)

    updated_name = picker_name.inner_text()
    print("Updated picker text:", updated_name)
    assert "my_solver.py" in updated_name, f"Expected 'my_solver.py' in label, got {updated_name}"

    # Fill AI source link
    print("Filling AI source...")
    ai_input.fill("https://chatgpt.com/share/6700abcd")

    # Fill flag
    flag_input = page.locator("#challenge-input")
    flag_input.fill("FLAG{wrong_test_flag}")

    modal.screenshot(path=screenshot_file_selected)
    print("Saved file selected screenshot to:", screenshot_file_selected)

    # Click submit
    print("Submitting...")
    page.locator("#challenge-submit").click()
    time.sleep(2)

    modal.screenshot(path=screenshot_submitted)
    print("Saved submitted screenshot to:", screenshot_submitted)

    browser.close()
    print("Interaction test completed successfully!")
