# Project: Tecart CTFd Theme Visual Overhaul & Harmonization

## Architecture
The "tecart" theme for CTFd 3.8.8 implements a retro pixel-art aesthetic based on Figma file `mK7R7Z0Ip9t0sQgidwWsUn` (Main Page `0:1`, Assets Canvas `37:1239`).
It uses a 4-tier Jinja2 template inheritance model to avoid ChoiceLoader recursion:
`page templates -> layout.html (or auth_layout.html) -> core_base.html -> HTML document`.
Design tokens are centralized in `tokens.css` with local fonts in `fonts.css` (`Press Start 2P` for retro headings/accents and `Nunito` for content).
Client-side interactivity is handled by Alpine.js 3, Bootstrap 5, and custom theme scripts (`theme.js`, `scoreboard-pager.js`, `home-scoreboard.js`).

## Feature Inventory
| # | Feature | Description | Milestone | Source |
|---|---------|-------------|-----------|--------|
| 1 | Asset Extraction & Keying | Extract discrete SVG/PNG assets from canvas `37:1239` (buttons `37:1247`/`37:1249`, icons `37:1252`, mascots, tilesets) and key solid `#686868` backdrops | M1 | Figma Canvas `37:1239`, R2 |
| 2 | CSS Design Tokens & Typography | Harmonize palette (`#FAE995`, `#E6A700`, `#825633`, `#4D3D33`, `#A06A3F`, `#93E281`), hard pixel drop shadows (`3px 3px 0 #4D3D33` / `#000000`), border weights (`2.67px`), fonts (`Press Start 2P`, `Nunito`) | M1 | Figma `39:1307`, R1, R2 |
| 3 | Navbar & Navigation Bar | Responsive fixed-top navbar (`[49:626]`, `[60:132]`), logo, custom Figma menu icons (`[37:1252]`), status indicator, profile menu dropdown (`[60:128]`, `[37:1183]`) | M1 | Figma `49:626`, `60:128`, R1 |
| 4 | Base Layout & Global Shell | `core_base.html`, `layout.html`, `base.html`, `components/footer.html`, footer strip, notification snackbar, freeze banner | M1 | R1, R3, Codebase Survey |
| 5 | Home / Landing Page | Hero section (`[3:3]`), CTA buttons, 8-layer parallax backgrounds, mascot characters (`character-1.png`, `character-2.png`), featured top 5 rankings (`home-scoreboard.js`) | M2 | Figma `3:3`, R1 |
| 6 | Challenges Grid & Category Filter | Category tabs, search and filter container (`[113:361]`), challenge cards, solve status indicators, points badge | M3 | Figma `86:102`, `113:361`, R1 |
| 7 | Challenge Detail Modal | Interactive challenge modal (`[113:347]`), modal top header banner image, description, hints, flag input, submit button | M3 | Figma `113:347`, R1, R3 |
| 8 | `tecart_capture` CSRF Nonce Fix | Add `nonce` and `CSRF-Token` header in `tecart_capture/assets/js/view.js` to prevent HTTP 403 on flag submissions | M3 | R3, Functional Survey Defect |
| 9 | Scoreboard & Rankings Podium | Hall of fame podium top 3 (`[78:493]`), score table, pagination controls (`scoreboard-pager.js`, 12/page), graph mount container, footer strip (`[104:224]`) | M4 | Figma `78:493`, `104:224`, R1 |
| 10 | Users & Teams Roster Listings | Roster tables in `users/users.html` and `teams/teams.html`, search inputs, pagination, retro wood borders | M5 | Figma `60:137`, `108:2710`, R1 |
| 11 | Dedicated User Profile View | New `users/public.html` template matching Figma `[60:137]` (retro user card, solves table, award badges, radar chart container) | M5 | Figma `60:137`, R1 |
| 12 | Dedicated Team Profile View | New `teams/public.html` template matching Figma `[108:2710]` (team card, member list, captain indicator, solves breakdown) | M5 | Figma `108:2710`, R1 |
| 13 | Dedicated Notifications View | New `templates/notifications.html` template matching Figma `[106:1721]` (parchment feed, bell icon, timestamps) | M5 | Figma `106:1721`, R1 |
| 14 | Authentication Pages | Centered retro parchment cards (`[122:115]`, `[118:1299]`, `[122:118]`) for Login, Register, and Reset Password, inputs, password reveal toggle, CSRF nonce integrity | M6 | Figma `122:115`, `118:1299`, R1, R3 |
| 15 | E2E Testing Suite & Hardening | Requirement-driven test suite (Tiers 1-4: AST, contract, Playwright E2E) + Tier 5 adversarial coverage hardening | M7 & Test Track | R1, R2, R3, Testing Track |

## Milestones
| # | Name | Scope | Dependencies | Status |
|---|------|-------|-------------|--------|
| M1 | Design Tokens, Asset Pipeline & Global Shell | Features 1, 2, 3, 4 | none | PLANNED |
| M2 | Home / Landing Page | Feature 5 | M1 | PLANNED |
| M3 | Challenges, Detail Modal & CSRF Fix | Features 6, 7, 8 | M1 | PLANNED |
| M4 | Scoreboard & Rankings | Feature 9 | M1 | PLANNED |
| M5 | Users, Teams & Notifications Views | Features 10, 11, 12, 13 | M1 | PLANNED |
| M6 | Authentication Pages | Feature 14 | M1 | PLANNED |
| M7 | Final E2E Theme Verification & Hardening | Feature 15 (Phase 1: 100% E2E test pass; Phase 2: Tier 5 hardening) | M1-M6, TEST_READY.md | PLANNED |

## Interface Contracts
### Global Design Tokens & Typography ↔ Templates
- Stylesheet URL helper: `{{ url_for('views.themes_beta', theme='tecart', path='css/tokens.css') }}`
- Display font family: `var(--font-display)` -> `"Press Start 2P", monospace`
- Body font family: `var(--font-body)` -> `"Nunito", sans-serif`
- Pixel border token: `border: var(--bw, 3px) solid var(--c-border, #4d3d33)`
- Hard drop shadow token: `box-shadow: 3px 3px 0 var(--c-shadow, #4d3d33)` (or `#000000`)
- Primary button class: `.btn--primary` (Fill `#4C85AB`, stroke `#000000 wt=2.67px`, drop shadow `3px 3px 0 #000000`)
- Secondary button class: `.btn--secondary` (Fill `#F6E6CC`, stroke `#7D6B5E wt=2.67px`, drop shadow `3px 3px 0 #4D3D33`)

### Template Inheritance & Context Variables
- `layout.html` extends `core_base.html`
- Base pages extend `layout.html`
- Auth pages extend `auth_layout.html` (which extends `layout.html`)
- All POST forms must render `{{ form.nonce() }}` or `<input type="hidden" name="nonce" value="{{ Session.nonce }}">`
- Scripts requiring `alpine:init` (`scoreboard-pager.js`, `home-scoreboard.js`) must be included as synchronous scripts before Vite's `{{ Assets.js(...) }}`

### Challenges & `tecart_capture` Submission Contract
- Modal container ID: `#challenge-window`
- Flag input ID: `#challenge-input`
- Submit button ID: `#challenge-submit`
- Submission endpoint: `POST /api/v1/challenges/attempt`
- For multipart submissions in `tecart_capture/assets/js/view.js`, `form.append("nonce", window.init.csrfNonce)` and header `CSRF-Token` are mandatory.

## Code Layout
- Templates: `CTFd/themes/tecart/templates/`
  - `base.html`, `layout.html`, `core_base.html`, `core_page.html`, `page.html`, `auth_layout.html`
  - `login.html`, `register.html`, `reset_password.html`
  - `challenges.html`, `challenge.html`
  - `scoreboard.html`
  - `notifications.html` (new)
  - `components/`: `navbar.html`, `footer.html`, `home.html`, `page_head.html`, `freeze_banner.html`
  - `users/`: `users.html`, `public.html` (new)
  - `teams/`: `teams.html`, `public.html` (new)
- Stylesheets: `CTFd/themes/tecart/static/css/`
  - `tokens.css`, `fonts.css`, `theme.css`
- Scripts: `CTFd/themes/tecart/static/js/`
  - `theme.js`, `scoreboard-pager.js`, `home-scoreboard.js`
- Graphic Assets: `CTFd/themes/tecart/static/img/`
  - `buttons/`, `icons/`, `decorations/`, `parallax/`
- Tooling: `tools/`
  - `figma_client.py`, `key_background.py`
- Plugins: `.ctfd-upstream/CTFd/plugins/tecart_capture/assets/js/view.js`
- Tests: `tests/`
  - `tests/e2e/test_theme_e2e.py`, `tools/verify_templates_ast.py`, `tools/test_theme_contracts.py`
