#!/usr/bin/env python3
"""
Tier 1: Static AST & Template Syntax Validator for Tecart CTFd Theme.

Validates:
1. Jinja2 AST compilation syntax across all theme templates.
2. Tag balance for Jinja2 blocks (if/endif, for/endfor, block/endblock, with/endwith, trans/endtrans).
3. Mandatory Contract DOM IDs specified in PROJECT.md.
4. Static asset reference integrity (verifying referenced files exist in CTFd/themes/tecart/static/).
5. CSRF nonce emission in all POST forms.
"""

import os
import re
import sys
from pathlib import Path

try:
    import jinja2
    from jinja2 import Environment
    from jinja2.ext import i18n
except ImportError:
    print("[ERROR] Jinja2 package is required. Install with: pip install Jinja2")
    sys.exit(1)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = PROJECT_ROOT / "CTFd" / "themes" / "tecart" / "templates"
STATIC_DIR = PROJECT_ROOT / "CTFd" / "themes" / "tecart" / "static"

# Mandatory DOM IDs per template path (relative to TEMPLATES_DIR)
MANDATORY_DOM_IDS = {
    "challenges.html": ["challenge-window"],
    "challenge.html": ["challenge-input", "challenge-submit", "challenge-id"],
    "scoreboard.html": ["scoreboard", "score-graph"],
    "components/navbar.html": ["base-navbars"],
}

# Regex patterns
RE_THEMES_BETA_PATH = re.compile(r"url_for\(\s*['\"]views\.themes_beta['\"]\s*,\s*(?:theme=['\"][^'\"]+['\"]\s*,\s*)?path=['\"]([^'\"]+)['\"]")
RE_STATIC_PATH = re.compile(r"['\"]/themes/tecart/static/([^'\"]+)['\"]")
RE_POST_FORM = re.compile(r"<form[^>]+method=[\"']post[\"'][^>]*>", re.IGNORECASE)
RE_NONCE = re.compile(r"(form\.nonce\(\)|Session\.nonce|csrf_nonce|window\.init\.csrfNonce|name=[\"']nonce[\"'])")


class TemplateASTValidator:
    def __init__(self, templates_dir: Path, static_dir: Path, verbose: bool = False):
        self.templates_dir = templates_dir
        self.static_dir = static_dir
        self.verbose = verbose
        self.env = Environment(extensions=[i18n])
        self.results = []
        self.errors = []

    def run(self) -> bool:
        if not self.templates_dir.exists():
            self.errors.append(f"Templates directory not found: {self.templates_dir}")
            return False

        template_files = sorted(self.templates_dir.rglob("*.html"))
        if not template_files:
            self.errors.append(f"No HTML templates found in {self.templates_dir}")
            return False

        print(f"[*] Scanning {len(template_files)} templates in {self.templates_dir}...")
        all_passed = True

        for tmpl_path in template_files:
            rel_path = tmpl_path.relative_to(self.templates_dir).as_posix()
            tmpl_passed, tmpl_issues = self.validate_template(tmpl_path, rel_path)
            self.results.append({
                "path": rel_path,
                "passed": tmpl_passed,
                "issues": tmpl_issues
            })
            if not tmpl_passed:
                all_passed = False

        self.print_report()
        return all_passed

    def validate_template(self, tmpl_path: Path, rel_path: str):
        issues = []
        content = tmpl_path.read_text(encoding="utf-8")

        # 1. Jinja2 AST Syntax Compilation
        try:
            self.env.parse(content)
        except Exception as e:
            issues.append(f"Jinja2 Parse Error: {e}")

        # Strip comments for tag-matching and DOM inspection
        stripped_content = re.sub(r"{#.*?#}", "", content, flags=re.DOTALL)

        # 2. Tag Balance Checks
        tag_pairs = [
            (r"{%\s*if\b[^%]*%}", r"{%\s*endif\b[^%]*%}", "if"),
            (r"{%\s*for\b[^%]*%}", r"{%\s*endfor\b[^%]*%}", "for"),
            (r"{%\s*block\b[^%]*%}", r"{%\s*endblock\b[^%]*%}", "block"),
            (r"{%\s*with\b[^%]*%}", r"{%\s*endwith\b[^%]*%}", "with"),
            (r"{%\s*trans\b[^%]*%}", r"{%\s*endtrans\b[^%]*%}", "trans"),
        ]
        for open_re, close_re, tag_name in tag_pairs:
            opens = len(re.findall(open_re, stripped_content))
            closes = len(re.findall(close_re, stripped_content))
            if opens != closes:
                issues.append(f"Tag mismatch for '{tag_name}': {opens} open tag(s) vs {closes} close tag(s)")

        # 3. Mandatory DOM IDs
        if rel_path in MANDATORY_DOM_IDS:
            expected_ids = MANDATORY_DOM_IDS[rel_path]
            for dom_id in expected_ids:
                id_pattern = rf'id=["\']{re.escape(dom_id)}["\']'
                if not re.search(id_pattern, stripped_content):
                    issues.append(f"Missing mandatory contract DOM ID: #{dom_id}")

        # 4. Static Asset References
        asset_refs = RE_THEMES_BETA_PATH.findall(stripped_content) + RE_STATIC_PATH.findall(stripped_content)
        for ref in asset_refs:
            # Strip query string if any
            clean_ref = ref.split("?")[0]
            target_asset = self.static_dir / clean_ref
            if not target_asset.exists():
                issues.append(f"Referenced static asset does not exist: static/{clean_ref}")

        # 5. CSRF Nonce Validation in POST Forms
        post_forms = RE_POST_FORM.findall(stripped_content)
        if post_forms:
            # If template has a post form, ensure nonce is referenced
            if not RE_NONCE.search(stripped_content):
                issues.append(f"POST form detected without CSRF nonce reference")

        passed = len(issues) == 0
        return passed, issues

    def print_report(self):
        print("\n" + "=" * 70)
        print(" TIER 1: TEMPLATE AST & CONTRACT SYNTAX VALIDATION REPORT")
        print("=" * 70)

        passed_count = sum(1 for r in self.results if r["passed"])
        failed_count = len(self.results) - passed_count

        for r in self.results:
            status = "[PASS]" if r["passed"] else "[FAIL]"
            print(f" {status} {r['path']}")
            if not r["passed"] or self.verbose:
                for issue in r["issues"]:
                    print(f"        -> {issue}")

        print("-" * 70)
        print(f"Total: {len(self.results)} | Passed: {passed_count} | Failed: {failed_count}")
        print("=" * 70)


def main():
    verbose = "--verbose" in sys.argv or "-v" in sys.argv
    validator = TemplateASTValidator(TEMPLATES_DIR, STATIC_DIR, verbose=verbose)
    success = validator.run()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
