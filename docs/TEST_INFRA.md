# E2E & Contract Test Infrastructure Specification

## 1. Testing Philosophy
The Tecart CTFd theme test infrastructure follows an **opaque-box, requirement-driven 4-tier methodology**. Tests are derived directly from user specifications (`ORIGINAL_REQUEST.md`) and architectural contracts (`PROJECT.md`). Tests exercise observable outputs, DOM contracts, AST structures, network contracts, and user interactions without coupling to transient implementation internals.

### Key Principles
1. **Opaque-Box Verification**: The test suite observes external behaviors: template AST integrity, HTTP status codes, CSRF token emission, rendered DOM hierarchies, interactive UI state transitions, and client API roundtrips.
2. **Progressive Testability**: Tiers are decoupled so that static syntax and contracts can be verified independently of live browsers, while interactive and end-to-end tiers run against live server instances.
3. **Graceful Fallbacks & High Determinism**: All test tiers are self-contained. The headless contract test suite verifies both live HTTP responses when the server is reachable and fallback contract verifications when offline.
4. **Zero Flakiness & Error Fidelity**: Headless browser automation tracks uncaught runtime exceptions (`pageerror`) and unhandled promise rejections, asserting zero JavaScript crashes across public and authenticated views.

---

## 2. 4-Tier Test Architecture

```
+-------------------------------------------------------------------------------+
| Tier 1: Static AST & Template Syntax Validator                                |
|   tools/verify_templates_ast.py                                               |
|   - Jinja2 AST compilation across all templates                               |
|   - Tag balance validation ({% if %}, {% for %}, {% block %}, {% with %})     |
|   - Contract DOM ID assertions (#challenge-window, #challenge-input, etc.)     |
|   - Static asset reference existence checks in CTFd/themes/tecart/static/     |
|   - Hidden CSRF nonce existence in all POST forms                             |
+-------------------------------------------------------------------------------+
                                        |
+-------------------------------------------------------------------------------+
| Tier 2: Headless Contract Tests                                               |
|   tools/test_theme_contracts.py                                               |
|   - HTTP Route status codes (/, /login, /scoreboard, /users, /teams, etc.)    |
|   - Static assets HTTP delivery (tokens.css, theme.css, theme.js, logo.svg)  |
|   - CSRF hidden input presence in auth forms                                  |
|   - Mandatory DOM selectors & Alpine component attributes                     |
|   - JSON REST API contracts (/api/v1/scoreboard, /api/v1/teams, etc.)         |
|   - Window initialization security globals (window.init.csrfNonce)            |
+-------------------------------------------------------------------------------+
                                        |
+-------------------------------------------------------------------------------+
| Tier 3: Cross-Feature & Interactive Tests (Playwright Chromium)               |
|   tests/e2e/test_theme_e2e.py (TestThemeInteractive)                          |
|   - Dynamic navbar active route highlighting                                  |
|   - Password reveal button toggle (type="password" <-> type="text")           |
|   - Scoreboard dynamic pagination (12 items/page, prev/next transitions)      |
|   - Hall of Fame podium top 3 rendering & hidden #score-graph container       |
|   - Home High Scores widget Alpine hydration from API                         |
|   - Console error auditing (asserting 0 uncaught JS runtime exceptions)       |
+-------------------------------------------------------------------------------+
                                        |
+-------------------------------------------------------------------------------+
| Tier 4: Real-World Application Scenarios (Full CTF User Journey)              |
|   tests/e2e/test_theme_e2e.py (TestThemeUserJourney)                          |
|   - Complete user lifecycle: Registration -> Auth Session Creation            |
|   - Team creation flow: /teams/new -> Team association                        |
|   - Challenge exploration: /challenges grid rendering -> Category grouping    |
|   - Challenge modal interaction: Card click -> #challenge-window opening      |
|   - Flag submission form readiness & ID verification                          |
|   - Scoreboard navigation -> Team profile inspection                          |
|   - Graceful logout & session termination                                     |
+-------------------------------------------------------------------------------+
```

---

## 3. Feature Inventory to Test Tier Mapping

| Feature # | Feature Name | Tier 1 (AST) | Tier 2 (Contract) | Tier 3 (Interactive) | Tier 4 (Journey) |
|---|---|:---:|:---:|:---:|:---:|
| 1 | Asset Extraction & Keying | - | Path HTTP 200 | Image render | - |
| 2 | CSS Design Tokens & Typography | Asset check | tokens.css 200 | Computed styles | Visual verify |
| 3 | Navbar & Navigation Bar | DOM syntax | Route links check | Active highlight | Navigation link |
| 4 | Base Layout & Global Shell | AST parse | Shell DOM elements | No JS errors | Global view |
| 5 | Home / Landing Page | Tag balance | Route 200, widgets | High Scores API | Home CTA flow |
| 6 | Challenges Grid & Category Filter | IDs check | Route 200 | Card interactions | Category browse |
| 7 | Challenge Detail Modal | Modal IDs check | Template check | Modal display | Card click & modal |
| 8 | `tecart_capture` CSRF Nonce Fix | CSRF checks | Nonce contract | Input verification | Modal flag input |
| 9 | Scoreboard & Rankings Podium | Pager check | Route 200, API 200 | Pager & Hall of Fame | Top 5 & Scoreboard |
| 10 | Users & Teams Roster Listings | Table markup | /users & /teams 200 | - | Roster browsing |
| 11 | Dedicated User Profile View | Fallback check | User profile route | Profile render | - |
| 12 | Dedicated Team Profile View | Fallback check | /teams/1 route 200 | - | Team profile view |
| 13 | Dedicated Notifications View | Fallback check | /notifications 200 | - | Feed view |
| 14 | Authentication Pages | Form nonces | Login/Register forms | Password reveal toggle | Register & Login flow |
| 15 | E2E Testing Suite & Hardening | Master runner | Master runner | Master runner | Master runner |

---

## 4. Test Suite Execution & Commands

### Master Test Runner
The master test runner `tools/run_all_tests.py` triggers all four tiers sequentially and produces a unified report:
```bash
python tools/run_all_tests.py
```
Options:
- `--tier {1,2,3,4,all}`: Run specific test tier (default: `all`).
- `--url <URL>`: Set CTFd base URL (default: `http://localhost:8000`).
- `--verbose`: Enable detailed test diagnostics.

### Individual Tier Execution
1. **Tier 1 — Static AST & Syntax Validator**:
   ```bash
   python tools/verify_templates_ast.py
   ```
2. **Tier 2 — Headless Contract Tests**:
   ```bash
   python tools/test_theme_contracts.py
   ```
3. **Tier 3 & Tier 4 — Interactive & Journey E2E Tests**:
   ```bash
   python -m unittest tests/e2e/test_theme_e2e.py
   ```
   Or via pytest:
   ```bash
   pytest tests/e2e/test_theme_e2e.py -v
   ```

---

## 5. Environment Prerequisites
- Python 3.10+ (Current runtime: Python 3.12.10)
- Dependencies: `Jinja2`, `playwright`, `requests`, `beautifulsoup4`
- Headless Browser: Playwright Chromium (`python -m playwright install chromium` if missing)
- Target Server: Running CTFd instance with `tecart` theme (e.g. `http://localhost:8000`)
