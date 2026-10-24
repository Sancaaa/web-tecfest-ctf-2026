import re

css_path = "CTFd/themes/tecart/static/css/theme.css"
with open(css_path, "r", encoding="utf-8") as f:
    lines = f.readlines()

print("Auditing theme.css for small font-size rules...")
small_font_rules = []
for idx, line in enumerate(lines):
    if "font-size:" in line:
        # Match tokens or small px/rem
        m = re.search(r"font-size:\s*([^;]+);", line)
        if m:
            val = m.group(1).strip()
            # check if it uses nano, micro, tiny, or small px
            is_small = False
            for token in ["--fs-nano", "--fs-micro", "--fs-tiny", "6px", "7px", "8px", "9px"]:
                if token in val:
                    is_small = True
                    break
            if is_small:
                # get context selector
                context = []
                for back in range(max(0, idx - 15), idx):
                    context.append(lines[back].rstrip())
                selector = [l for l in context if "{" in l or ":" in l][-3:]
                print(f"Line {idx+1}: {val}")
                print("   Context:", " | ".join(l.strip() for l in selector))
                print()
