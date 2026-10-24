import re

css_path = "CTFd/themes/tecart/static/css/theme.css"
with open(css_path, "r", encoding="utf-8") as f:
    content = f.read()

# Normalize line endings to \n for consistent matching
content = content.replace("\r\n", "\n")

# Find the section starting at /* ==========================================================================\n   Modal detail challenge
pattern = re.compile(
    r"(\/\* ==========================================================================\n\s+Modal detail challenge[\s\S]*?)(@media \(max-width: 767\.98px\) \{[\s\S]*?\.tecart-capture-fields \{[\s\S]*?\}\s*\})",
    re.MULTILINE
)

new_modal_css = """/* ==========================================================================
   Modal detail challenge (Figma frame [113:347])
   ========================================================================== */

.challenge-modal {
  max-width: 460px;
  margin: 0 auto;
  border: 3.5px solid #4d3d33;
  border-radius: 10px;
  background-color: #fcf8f2;
  color: #4d3d33;
  box-shadow: 0 7px 0 rgba(0, 0, 0, 0.25), 0 0 0 3px #a06a3f;
  position: relative;
}

.challenge-modal .modal-body {
  padding: 24px 28px 32px;
}

.challenge-modal__close {
  position: absolute;
  top: 18px;
  right: 18px;
  width: 26px;
  height: 26px;
  display: grid;
  place-items: center;
  font-family: var(--font-display);
  font-size: 10px;
  color: #ffffff;
  background-color: #c0392b;
  border: 2.5px solid #4d3d33;
  border-radius: 4px;
  box-shadow: 0 2px 0 #7a1d13;
  cursor: pointer;
  z-index: 5;
  transition: transform 0.1s, box-shadow 0.1s;
}

.challenge-modal__close:hover {
  filter: brightness(1.08);
}

.challenge-modal__close:active {
  transform: translate(1px, 1px);
  box-shadow: 0 1px 0 #7a1d13;
}

/* --- Tab: Challenge | Solves | Solution (Figma [113:348]) --------------- */

.challenge-modal__tabs {
  display: flex;
  justify-content: flex-start;
  align-items: center;
  gap: 8px;
  border-bottom: none;
  margin-bottom: 20px;
  padding: 0;
}

.challenge-modal__tabs .nav-link {
  font-family: var(--font-display);
  font-weight: 400;
  font-size: 8px;
  letter-spacing: 0.04em;
  padding: 8px 14px;
  border-radius: 6px;
  border: 2.5px solid #434343;
  background-color: #ebe4cd;
  color: #5d5d5d;
  box-shadow: 0 2px 0 rgba(0, 0, 0, 0.15);
  cursor: pointer;
  transition: none;
}

.challenge-modal__tabs .nav-link.active {
  background-color: #a06a3f;
  color: #f6e6cc;
  box-shadow: 0 3px 0 #6e4424;
}

/* --- Kepala panel utama (Figma [113:353]) ----------------------------- */

.challenge-modal__name {
  font-family: var(--font-body);
  font-weight: 800;
  font-size: 26px;
  color: #2d2d2d;
  text-align: center;
  margin-bottom: 4px;
  line-height: 1.2;
}

.challenge-modal__value {
  display: flex;
  align-items: center;
  justify-content: center;
  font-family: var(--font-body);
  font-weight: 800;
  font-size: 20px;
  color: #2d2d2d;
  margin-bottom: 10px;
}

.challenge-modal__tags {
  display: flex;
  justify-content: center;
  gap: 6px;
  margin-bottom: 12px;
}

.challenge-modal__tags .challenge-tag {
  display: inline-block;
  padding: 3px 14px;
  font-family: var(--font-body);
  font-weight: 800;
  font-size: 12px;
  color: #f6e6cc;
  background-color: #6c94f1;
  border: 1.5px solid #434343;
  border-radius: 40px;
  text-transform: none;
}

.challenge-modal__ratings {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  font-family: var(--font-body);
  font-weight: 700;
  font-size: 13px;
  color: #4d3d33;
  margin-bottom: 14px;
  text-align: center;
}

.challenge-modal__ratings-percentage {
  color: #7d6b5e;
}

/* --- Isi: deskripsi & ilustrasi meme (Figma [118:1123], [118:1295]) --- */

.challenge-modal__desc {
  font-family: var(--font-body);
  font-weight: 600;
  font-size: 13px;
  line-height: 1.55;
  color: #4d3d33;
  margin-bottom: 12px;
  text-align: left;
}

.challenge-modal__desc img,
.challenge-desc__illustration img,
.challenge-illustration-img {
  display: block;
  width: 100%;
  max-width: 100%;
  height: auto;
  border: 2.67px solid #4d3d33;
  border-radius: 8px;
  box-shadow: 0 3px 0 rgba(0, 0, 0, 0.15);
  margin: 10px 0;
}

.challenge-modal__author {
  font-family: var(--font-body);
  font-weight: 600;
  font-size: 13px;
  color: #7d6b5e;
  margin-bottom: 12px;
  text-align: left;
}

.challenge-modal__conn,
.challenge-modal__attempts {
  margin-bottom: 12px;
  text-align: left;
  font-family: var(--font-body);
  color: #4d3d33;
}

.challenge-modal__conn code {
  display: inline-block;
  padding: 4px 8px;
  background-color: #f0e6d6;
  border: 1.5px solid #4d3d33;
  border-radius: 4px;
  color: #4d3d33;
}

.challenge-modal__hints {
  margin-bottom: 12px;
}

.challenge-modal__hints details {
  margin-bottom: 8px;
  padding: 8px 12px;
  background-color: #f0e6d6;
  border: 1.5px solid #4d3d33;
  border-radius: 6px;
}

.challenge-modal__hints summary {
  font-weight: 800;
  cursor: pointer;
}

/* --- Berkas lampiran / Attachment (Figma [118:1040]) -------------------- */

.challenge-modal__files {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 14px;
  justify-content: flex-start;
}

.challenge-file {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 8px 16px;
  font-family: var(--font-body);
  font-weight: 800;
  font-size: 14px;
  color: #ffffff;
  background-color: #4c85ab;
  border: 2.67px solid #4d3d33;
  border-radius: 8px;
  box-shadow: 0 4px 0 #325b77;
  text-decoration: none;
  transition: transform 0.1s, box-shadow 0.1s;
}

.challenge-file:hover {
  color: #ffffff;
  background-color: #44779a;
}

.challenge-file:active {
  transform: translate(1px, 2px);
  box-shadow: 0 2px 0 #325b77;
}

.challenge-file span {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

/* --- Kolom AI Source + Solver/Script (Figma [118:1044], [118:1049]) ---- */

.tecart-capture-fields {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-bottom: 14px;
  text-align: left;
}

.tecart-capture__label {
  font-family: var(--font-display);
  font-size: 8px;
  letter-spacing: 0.04em;
  color: #4d3d33;
  margin-top: 6px;
  margin-bottom: 2px;
  text-transform: uppercase;
}

.tecart-capture__required {
  color: #c0392b;
  font-weight: bold;
}

.tecart-capture__text {
  width: 100%;
  height: 42px;
  padding: 0 14px;
  font-family: var(--font-body);
  font-weight: 600;
  font-size: 13.5px;
  color: #4d3d33;
  background-color: #fcf8f2;
  border: 2.67px solid #4d3d33;
  border-radius: 8px;
  outline: none;
  box-sizing: border-box;
}

.tecart-capture__text:focus {
  border-color: #a06a3f;
  background-color: #ffffff;
}

.tecart-capture__text::placeholder {
  color: #a39589;
  font-size: 13px;
}

.tecart-solver-picker {
  display: flex;
  align-items: center;
  width: 100%;
  height: 42px;
  background-color: #fcf8f2;
  border: 2.67px solid #4d3d33;
  border-radius: 8px;
  overflow: hidden;
  cursor: pointer;
  box-sizing: border-box;
}

.tecart-solver-picker__btn {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 100%;
  padding: 0 14px;
  font-family: var(--font-display);
  font-size: 7.5px;
  letter-spacing: 0.02em;
  color: #4d3d33;
  background-color: #e6c2a1;
  border: none;
  border-right: 1.5px solid #4d3d33;
  cursor: pointer;
  user-select: none;
  white-space: nowrap;
}

.tecart-solver-picker__name {
  padding: 0 12px;
  font-family: var(--font-body);
  font-weight: 600;
  font-size: 13px;
  color: #7d6b5e;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  user-select: none;
}

.tecart-capture__hint {
  font-family: var(--font-body);
  font-weight: 600;
  font-size: 12px;
  color: #7d6b5e;
  margin: 2px 0 0 0;
}

/* --- Baris jawaban: Flag + Submit (Figma [118:1063]) ------------------- */

.challenge-modal__submit {
  display: flex;
  gap: 10px;
  align-items: center;
  margin-top: 10px;
  width: 100%;
}

.challenge-modal__flag {
  flex: 1 1 auto;
  min-width: 0;
  height: 42px;
  padding: 0 14px;
  font-family: var(--font-body);
  font-weight: 600;
  font-size: 14px;
  color: #4d3d33;
  background-color: #fcf8f2;
  border: 2.67px solid #4d3d33;
  border-radius: 8px;
  outline: none;
  box-sizing: border-box;
}

.challenge-modal__flag:focus {
  border-color: #a06a3f;
  background-color: #ffffff;
}

.challenge-modal__go {
  flex: 0 0 auto;
  height: 42px;
  padding: 0 20px;
  min-width: 96px;
  font-family: var(--font-display);
  font-size: 9px;
  letter-spacing: 0.04em;
  color: #ffffff;
  background-color: #c0392b;
  border: 2.67px solid #4d3d33;
  border-radius: 8px;
  box-shadow: 0 4px 0 #7a1d13;
  cursor: pointer;
  transition: transform 0.1s, box-shadow 0.1s;
  user-select: none;
}

.challenge-modal__go:hover {
  background-color: #b53225;
}

.challenge-modal__go:active {
  transform: translate(1px, 2px);
  box-shadow: 0 2px 0 #7a1d13;
}

.challenge-modal__notice .alert {
  margin-top: 14px;
}

/* Tabel di dalam modal (submissions/solves) rata tengah. */
.pixel-table--center > thead > tr > th,
.pixel-table--center > tbody > tr > td {
  text-align: center;
}

@media (max-width: 767.98px) {
  .challenge-modal .modal-body {
    padding: 20px 16px 24px;
  }

  .challenge-modal__submit {
    flex-direction: row;
  }
}"""

start_marker = "/* ==========================================================================\n   Modal detail challenge"
end_marker = "/* ==========================================================================\n   Spanduk papan skor dibekukan"

idx_start = content.find(start_marker)
idx_end = content.find(end_marker)

if idx_start != -1 and idx_end != -1:
    content = content[:idx_start] + new_modal_css + "\n\n" + content[idx_end:]
    with open(css_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("Successfully replaced modal section in theme.css!")
else:
    print("Could not find markers:", idx_start, idx_end)
