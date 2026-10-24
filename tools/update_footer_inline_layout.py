path = "CTFd/themes/tecart/static/css/theme.css"
with open(path, "r", encoding="utf-8") as f:
    css = f.read()

old_footer_block = """.site-footer {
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
}"""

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
  padding-bottom: 20px;
}

.site-footer__container {
  width: 100%;
  max-width: var(--w-content-max);
  padding-left: var(--sp-5);
  padding-right: var(--sp-5);
}

.site-footer__credits {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
  gap: var(--sp-4);
  padding: 0;
  background: transparent !important;
  box-shadow: none !important;
  border-radius: 0 !important;
  backdrop-filter: none !important;
}

.site-footer__org {
  font-family: var(--font-display);
  font-size: 11px;
  letter-spacing: 0.1em;
  color: #ffe699;
  text-shadow:
    -1.5px -1.5px 0 #2a0a03,
     1.5px -1.5px 0 #2a0a03,
    -1.5px  1.5px 0 #2a0a03,
     1.5px  1.5px 0 #2a0a03,
     2px    2px   0 #000000;
  margin: 0;
  text-transform: uppercase;
  line-height: 1.2;
  text-align: left;
}

.site-footer__powered {
  font-family: var(--font-body);
  font-weight: 800;
  font-size: 13px;
  color: #240d04;
  text-shadow: 0 1px 0 rgba(255, 255, 255, 0.75), 0 0 4px rgba(255, 230, 160, 0.9);
  margin: 0;
  line-height: 1.2;
  text-align: right;
  white-space: nowrap;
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

@media (max-width: 767.98px) {
  .site-footer__ground {
    min-height: 230px;
    padding-bottom: 14px;
  }

  .site-footer__credits {
    flex-direction: column;
    justify-content: center;
    gap: 8px;
    text-align: center;
  }

  .site-footer__org,
  .site-footer__powered {
    text-align: center;
    white-space: normal;
  }
}"""

if old_footer_block in css:
    css = css.replace(old_footer_block, new_footer_block)
    print("Replaced footer block successfully!")
elif old_footer_block.replace("\n", "\r\n") in css:
    css = css.replace(old_footer_block.replace("\n", "\r\n"), new_footer_block.replace("\n", "\r\n"))
    print("Replaced footer block successfully (CRLF)!")
else:
    print("old_footer_block not found!")

with open(path, "w", encoding="utf-8") as f:
    f.write(css)

print("Saved theme.css")
