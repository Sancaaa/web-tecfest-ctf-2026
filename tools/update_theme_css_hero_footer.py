path = "CTFd/themes/tecart/static/css/theme.css"
with open(path, "r", encoding="utf-8") as f:
    css = f.read()

# 1. Update main
old_main = """main {
  flex: 1 0 auto;
}"""
new_main = """main {
  flex: 1 0 auto;
  padding-top: 0 !important;
}"""

if old_main in css:
    css = css.replace(old_main, new_main)
    print("Updated main styling")
elif old_main.replace("\n", "\r\n") in css:
    css = css.replace(old_main.replace("\n", "\r\n"), new_main.replace("\n", "\r\n"))
    print("Updated main styling (CRLF)")
else:
    print("old_main not found")

# 2. Update .navbar-brand__mark
old_mark = """.navbar-brand__mark {
  width: 20px;
  height: 20px;
  flex: 0 0 auto;
  image-rendering: pixelated;
}"""
new_mark = """.navbar-brand__mark {
  width: 22px;
  height: 22px;
  flex: 0 0 auto;
  object-fit: contain;
}"""

if old_mark in css:
    css = css.replace(old_mark, new_mark)
    print("Updated navbar-brand__mark")
elif old_mark.replace("\n", "\r\n") in css:
    css = css.replace(old_mark.replace("\n", "\r\n"), new_mark.replace("\n", "\r\n"))
    print("Updated navbar-brand__mark (CRLF)")
else:
    print("old_mark not found")

# 3. Update footer section
old_footer_start = ".site-footer {"
old_footer_end = "/* ==========================================================================\n   Halaman autentikasi"

new_footer_block = """.site-footer {
  position: relative;
  width: 100%;
  margin-top: var(--sp-12);
  padding: 0;
  background-color: transparent;
  border-top: none;
  overflow: hidden;
}

.site-footer__ground {
  position: relative;
  width: 100%;
  min-height: 222px;
  background-repeat: repeat-x;
  background-position: center bottom;
  background-size: 909px 222px;
  image-rendering: pixelated;
  display: flex;
  flex-direction: column;
  justify-content: flex-end;
  align-items: center;
  padding-bottom: 16px;
}

.site-footer__container {
  display: flex;
  justify-content: center;
  align-items: center;
}

.site-footer__credits {
  display: inline-flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 6px;
  text-align: center;
  padding: 8px 24px;
  border-radius: 8px;
  background: rgba(36, 15, 5, 0.22);
  backdrop-filter: blur(1.5px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.site-footer__org {
  font-family: var(--font-display);
  font-size: 11px;
  letter-spacing: 0.12em;
  color: #ffe699;
  text-shadow:
    -1.5px -1.5px 0 #2a0a03,
     1.5px -1.5px 0 #2a0a03,
    -1.5px  1.5px 0 #2a0a03,
     1.5px  1.5px 0 #2a0a03,
     2px    2px   0 #000000;
  margin: 0;
  text-transform: uppercase;
  line-height: 1.4;
}

.site-footer__powered {
  font-family: var(--font-body);
  font-weight: 800;
  font-size: 13px;
  color: #240d04;
  text-shadow: 0 1px 0 rgba(255, 255, 255, 0.75);
  margin: 0;
  line-height: 1.4;
}

.site-footer__powered a {
  color: #8c3b00;
  font-weight: 900;
  text-decoration: underline;
  text-underline-offset: 3px;
  transition: color 0.15s ease;
}

.site-footer__powered a:hover,
.site-footer__powered a:focus-visible {
  color: #000000;
}

"""

if old_footer_start in css and old_footer_end in css:
    idx1 = css.find(old_footer_start)
    idx2 = css.find(old_footer_end)
    css = css[:idx1] + new_footer_block + css[idx2:]
    print("Updated footer section successfully!")
elif old_footer_start in css and old_footer_end.replace("\n", "\r\n") in css:
    idx1 = css.find(old_footer_start)
    idx2 = css.find(old_footer_end.replace("\n", "\r\n"))
    css = css[:idx1] + new_footer_block + css[idx2:]
    print("Updated footer section successfully (CRLF)!")
else:
    print("Footer markers not found")

with open(path, "w", encoding="utf-8") as f:
    f.write(css)

print("Saved theme.css successfully!")
