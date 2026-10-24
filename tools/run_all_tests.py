#!/usr/bin/env python3
"""
Master Test Runner for Tecart CTFd Theme.

Orchestrates and executes:
- Tier 1: Static AST & Syntax Validator (tools/verify_templates_ast.py)
- Tier 2: Headless Contract Tests (tools/test_theme_contracts.py)
- Tier 3: Cross-Feature & Interactive Tests (tests/e2e/test_theme_e2e.py:TestThemeInteractive)
- Tier 4: Real-World Application Scenarios (tests/e2e/test_theme_e2e.py:TestThemeUserJourney)

Outputs a unified structured report and exits with 0 on all pass, 1 on any failure.
"""

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def run_command(cmd, env=None, desc=""):
    print(f"\n{'='*75}")
    print(f" [*] EXECUTING: {desc}")
    print(f"     Command: {' '.join(cmd)}")
    print(f"{'='*75}\n")
    
    start_time = time.time()
    res = subprocess.run(cmd, cwd=str(PROJECT_ROOT), env=env)
    elapsed = time.time() - start_time
    
    passed = (res.returncode == 0)
    return passed, elapsed


def main():
    parser = argparse.ArgumentParser(description="Master Test Runner for Tecart CTFd Theme")
    parser.add_argument(
        "--tier",
        choices=["1", "2", "3", "4", "all"],
        default="all",
        help="Test tier to execute (default: all)"
    )
    parser.add_argument(
        "--url",
        default=os.environ.get("CTFD_URL", "http://localhost:8000"),
        help="Target CTFd instance URL (default: http://localhost:8000)"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Enable verbose output"
    )
    args = parser.parse_args()

    env = os.environ.copy()
    env["CTFD_URL"] = args.url

    tiers_to_run = ["1", "2", "3", "4"] if args.tier == "all" else [args.tier]
    results = {}

    print("\n" + "#" * 75)
    print(" TECART CTFD THEME — 4-TIER MASTER TEST RUNNER")
    print(f" Target URL: {args.url}")
    print(f" Tiers to execute: {', '.join(tiers_to_run)}")
    print("#" * 75)

    # Tier 1: AST Validator
    if "1" in tiers_to_run:
        cmd = [sys.executable, "tools/verify_templates_ast.py"]
        if args.verbose:
            cmd.append("--verbose")
        passed, elapsed = run_command(cmd, env=env, desc="Tier 1: Static AST & Syntax Validator")
        results["Tier 1 (Static AST & Syntax Validator)"] = (passed, elapsed)

    # Tier 2: Headless Contract Tests
    if "2" in tiers_to_run:
        cmd = [sys.executable, "tools/test_theme_contracts.py", "--url", args.url]
        if args.verbose:
            cmd.append("--verbose")
        passed, elapsed = run_command(cmd, env=env, desc="Tier 2: Headless Contract Tests")
        results["Tier 2 (Headless Contract Tests)"] = (passed, elapsed)

    # Tier 3 & Tier 4: Playwright E2E Tests
    # If only Tier 3 is selected:
    if "3" in tiers_to_run and "4" not in tiers_to_run:
        tier3_tests = [
            "tests.e2e.test_theme_e2e.TestThemeE2E.test_navbar_active_highlighting",
            "tests.e2e.test_theme_e2e.TestThemeE2E.test_password_reveal_toggle",
            "tests.e2e.test_theme_e2e.TestThemeE2E.test_home_high_scores_component",
            "tests.e2e.test_theme_e2e.TestThemeE2E.test_scoreboard_hall_of_fame_podium",
            "tests.e2e.test_theme_e2e.TestThemeE2E.test_scoreboard_pagination_interactions",
            "tests.e2e.test_theme_e2e.TestThemeE2E.test_zero_console_and_page_errors",
        ]
        cmd = [sys.executable, "-m", "unittest"] + tier3_tests + (["-v"] if args.verbose else [])
        passed, elapsed = run_command(cmd, env=env, desc="Tier 3: Cross-Feature & Interactive Tests")
        results["Tier 3 (Cross-Feature & Interactive Tests)"] = (passed, elapsed)

    # If only Tier 4 is selected:
    elif "4" in tiers_to_run and "3" not in tiers_to_run:
        tier4_tests = [
            "tests.e2e.test_theme_e2e.TestThemeE2E.test_full_ctf_user_journey"
        ]
        cmd = [sys.executable, "-m", "unittest"] + tier4_tests + (["-v"] if args.verbose else [])
        passed, elapsed = run_command(cmd, env=env, desc="Tier 4: Real-World Application Scenarios")
        results["Tier 4 (Real-World Application Scenarios)"] = (passed, elapsed)

    # If both Tier 3 and 4 are selected (or all):
    elif "3" in tiers_to_run and "4" in tiers_to_run:
        cmd = [sys.executable, "-m", "unittest", "tests/e2e/test_theme_e2e.py"] + (["-v"] if args.verbose else [])
        passed, elapsed = run_command(cmd, env=env, desc="Tier 3 & 4: Playwright E2E & User Journey Suite")
        results["Tier 3 & 4 (Interactive & CTF User Journey)"] = (passed, elapsed)

    # Master Summary
    print("\n" + "=" * 75)
    print(" MASTER TEST EXECUTION SUMMARY")
    print("=" * 75)
    
    all_passed = True
    total_time = 0.0

    for tier_name, (passed, elapsed) in results.items():
        total_time += elapsed
        status_str = "[PASS]" if passed else "[FAIL]"
        print(f"  {status_str}  {tier_name:<50} ({elapsed:.2f}s)")
        if not passed:
            all_passed = False

    print("-" * 75)
    overall_status = "ALL TIERS PASSED" if all_passed else "ONE OR MORE TIERS FAILED"
    print(f" OVERALL RESULT : {overall_status} (Total duration: {total_time:.2f}s)")
    print("=" * 75 + "\n")

    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
