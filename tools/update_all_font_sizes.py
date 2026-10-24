import re

css_path = "CTFd/themes/tecart/static/css/theme.css"
with open(css_path, "r", encoding="utf-8") as f:
    content = f.read()

content = content.replace("\r\n", "\n")

replacements = [
    # 1. Roster submit search button (was var(--fs-nano) = 6px -> 12px)
    (
        """.roster__submit {
  flex: 0 0 auto;
  min-width: 108px;
  min-height: 44px;
  padding: 0 var(--sp-6);
  font-family: var(--font-display);
  font-size: var(--fs-nano);""",
        """.roster__submit {
  flex: 0 0 auto;
  min-width: 118px;
  min-height: 48px;
  padding: 0 20px;
  font-family: var(--font-display);
  font-size: 12px; /* Figma [111:287] CARI/SEARCH */"""
    ),
    # 2. Pixel table header (was var(--fs-nano) = 6px -> Press Start 2P 10.5px)
    (
        """table.pixel-table > thead > tr > th {
  padding: var(--sp-4) var(--sp-5);
  font-family: var(--font-body);
  font-weight: 800;
  font-size: var(--fs-nano);""",
        """table.pixel-table > thead > tr > th {
  padding: 14px 18px;
  font-family: var(--font-display);
  font-weight: 400;
  font-size: 10.5px; /* Figma [111:222] TEAM, WEBSITE, AFFILIATION, COUNTRY */"""
    ),
    # 3. Pixel table body padding & text
    (
        """table.pixel-table > tbody > tr > td {
  padding: var(--sp-4) var(--sp-5);
  border: 0;""",
        """table.pixel-table > tbody > tr > td {
  padding: 12px 18px;
  font-size: 15px; /* Figma [111:232] 15px */
  border: 0;"""
    ),
    # 4. Pixel badge (was var(--fs-nano) = 6px -> 10px)
    (
        """.pixel-badge {
  display: inline-block;
  margin-left: var(--sp-3);
  padding: 2px var(--sp-3);
  font-size: var(--fs-nano);""",
        """.pixel-badge {
  display: inline-block;
  margin-left: var(--sp-3);
  padding: 3px 8px;
  font-family: var(--font-display);
  font-size: 10px;"""
    ),
    # 5. Scoreboard board-brackets__btn (was var(--fs-nano) -> 11px)
    (
        """.board-brackets__btn {
  font-family: var(--font-display);
  font-size: var(--fs-nano);""",
        """.board-brackets__btn {
  font-family: var(--font-display);
  font-size: 11px;"""
    ),
    # 6. Scoreboard hall title & list title (was var(--fs-nano) -> 12px)
    (
        """.hall__title,
.board-list__title {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--sp-5);
  font-family: var(--font-display);
  font-size: var(--fs-nano);""",
        """.hall__title,
.board-list__title {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--sp-5);
  font-family: var(--font-display);
  font-size: 12px;"""
    ),
    # 7. Scoreboard hall score (was var(--fs-nano) -> 13px)
    (
        """.hall__score {
  font-family: var(--font-body);
  font-weight: 800;
  font-size: var(--fs-nano);""",
        """.hall__score {
  font-family: var(--font-body);
  font-weight: 800;
  font-size: 13px;"""
    ),
    # 8. Scoreboard board row rank (was var(--fs-nano) -> 13px)
    (
        """.board-row__rank {
  flex: 0 0 24px;
  font-family: var(--font-body);
  font-weight: 800;
  font-size: var(--fs-nano);""",
        """.board-row__rank {
  flex: 0 0 24px;
  font-family: var(--font-body);
  font-weight: 800;
  font-size: 13px;"""
    ),
    # 9. Scoreboard score small (was var(--fs-nano) -> 11px)
    (
        """.board-row__score small {
  font-size: var(--fs-nano);""",
        """.board-row__score small {
  font-size: 11px;"""
    ),
    # 10. Board pager buttons & state
    (
        """.board-pager__btn {
  font-family: var(--font-body);
  font-weight: 800;
  font-size: var(--fs-caption);
  color: var(--c-text-on-wood);
  background-color: var(--c-wood);
  border: var(--bw) solid var(--c-border);
  border-radius: var(--r-md);
  box-shadow: var(--shadow-hard);
  padding: var(--sp-4) var(--sp-6);
  cursor: pointer;
}""",
        """.board-pager__btn {
  font-family: var(--font-display);
  font-weight: 400;
  font-size: 11px; /* Figma [111:300] Prev/Next */
  letter-spacing: 0.04em;
  color: var(--c-text-on-wood);
  background-color: var(--c-wood);
  border: var(--bw) solid var(--c-border);
  border-radius: var(--r-md);
  box-shadow: var(--shadow-hard);
  padding: 10px 18px;
  cursor: pointer;
}"""
    ),
    (
        """.board-pager__state {
  font-family: var(--font-body);
  font-weight: 800;
  font-size: var(--fs-caption);
  color: var(--c-text);
}""",
        """.board-pager__state {
  font-family: var(--font-display);
  font-weight: 400;
  font-size: 11px; /* Figma [111:302] 1 / 10 */
  letter-spacing: 0.04em;
  color: var(--c-text);
}"""
    ),
    # 11. Navbar status meta (was var(--fs-nano) -> 11px)
    (
        """.navbar-status__meta {
  font-family: var(--font-body);
  font-weight: 700;
  font-size: var(--fs-nano);""",
        """.navbar-status__meta {
  font-family: var(--font-body);
  font-weight: 700;
  font-size: 11px; /* Figma [60:1058] */"""
    ),
    # 12. Navbar badge notification (was var(--fs-nano) -> 9.5px)
    (
        """.navbar-nav .badge-notification {
  background-color: var(--c-danger) !important;
  font-family: var(--font-display);
  font-size: var(--fs-nano);""",
        """.navbar-nav .badge-notification {
  background-color: var(--c-danger) !important;
  font-family: var(--font-display);
  font-size: 9.5px;"""
    ),
    # 13. Auth eyebrow & notes
    (
        """.auth__eyebrow {
  display: inline-block;
  font-family: var(--font-display);
  font-size: var(--fs-nano);""",
        """.auth__eyebrow {
  display: inline-block;
  font-family: var(--font-display);
  font-size: 11px;"""
    ),
    (
        """.auth__note-title {
  font-family: var(--font-display);
  font-size: var(--fs-nano);""",
        """.auth__note-title {
  font-family: var(--font-display);
  font-size: 11px;"""
    ),
    (
        """.auth__note-by {
  font-size: var(--fs-nano);""",
        """.auth__note-by {
  font-size: 11px;"""
    ),
    (
        """.auth__welcome {
  font-family: var(--font-display);
  font-size: var(--fs-nano);""",
        """.auth__welcome {
  font-family: var(--font-display);
  font-size: 11px;"""
    ),
    (
        """.auth__tos {
  font-size: var(--fs-caption);
  color: var(--c-text-muted);
}

.auth__tos a {
  color: var(--c-score);
  text-decoration: underline;
}""",
        """.auth__tos {
  font-size: 12px;
  color: var(--c-text-muted);
}

.auth__tos a {
  color: var(--c-score);
  text-decoration: underline;
}"""
    ),
    # 14. Freeze banner title (was var(--fs-tiny) = 8px -> 11px)
    (
        """.freeze-banner__title {
  font-family: var(--font-display);
  font-size: var(--fs-tiny);""",
        """.freeze-banner__title {
  font-family: var(--font-display);
  font-size: 11px;"""
    ),
    # 15. Challenge modal tabs & labels
    (
        """.challenge-modal__tabs .nav-link {
  font-family: var(--font-display);
  font-weight: 400;
  font-size: 8px;""",
        """.challenge-modal__tabs .nav-link {
  font-family: var(--font-display);
  font-weight: 400;
  font-size: 9.5px;"""
    ),
    (
        """.tecart-capture__label {
  font-family: var(--font-display);
  font-size: 8px;""",
        """.tecart-capture__label {
  font-family: var(--font-display);
  font-size: 9.5px;"""
    ),
    (
        """.tecart-solver-picker__btn {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  padding: 0 14px;
  font-family: var(--font-display);
  font-size: 7.5px;""",
        """.tecart-solver-picker__btn {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  padding: 0 14px;
  font-family: var(--font-display);
  font-size: 9px;"""
    ),
    (
        """.challenge-modal__go {
  flex: 0 0 auto;
  height: 42px;
  padding: 0 20px;
  min-width: 96px;
  font-family: var(--font-display);
  font-size: 9px;""",
        """.challenge-modal__go {
  flex: 0 0 auto;
  height: 42px;
  padding: 0 20px;
  min-width: 96px;
  font-family: var(--font-display);
  font-size: 10px;"""
    ),
    # 16. Profile card stat label (was 8px -> 11px)
    (
        """.profile-card__stat-label {
  font-family: var(--font-display);
  font-size: 8px;""",
        """.profile-card__stat-label {
  font-family: var(--font-display);
  font-size: 11px;"""
    )
]

applied = 0
for old, new in replacements:
    if old in content:
        content = content.replace(old, new)
        applied += 1
    else:
        print("MISSING PATTERN:\n" + old[:60] + "...")

with open(css_path, "w", encoding="utf-8") as f:
    f.write(content)

print(f"Applied {applied}/{len(replacements)} font size replacements in theme.css!")
