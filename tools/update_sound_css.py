path = "CTFd/themes/tecart/static/css/theme.css"
with open(path, "r", encoding="utf-8") as f:
    css = f.read()

sound_css = """/* Sound Switch Button States */
.navbar-btn-util.sound-switch {
  position: relative;
  transition: all 0.2s ease;
}

/* State: MUTED / OFF */
.navbar-btn-util.sound-switch.is-muted {
  background: rgba(30, 15, 5, 0.45) !important;
  border: 1px solid rgba(135, 74, 27, 0.5) !important;
  color: #a88a6d !important;
  box-shadow: none !important;
  opacity: 0.75;
}

.navbar-btn-util.sound-switch.is-muted:hover {
  opacity: 1;
  color: #f6e6cc !important;
  border-color: rgba(230, 167, 0, 0.5) !important;
  box-shadow: 0 1px 0 rgba(230, 167, 0, 0.3) !important;
}

/* State: PLAYING / ON */
.navbar-btn-util.sound-switch.is-playing {
  background: rgba(230, 167, 0, 0.28) !important;
  border: 1px solid #e6a700 !important;
  color: #ffc107 !important;
  box-shadow: 0 0 8px rgba(230, 167, 0, 0.6), 0 2px 0 #e6a700 !important;
  opacity: 1;
}

.navbar-btn-util.sound-switch.is-playing:hover {
  background: rgba(230, 167, 0, 0.42) !important;
  box-shadow: 0 0 12px rgba(255, 193, 7, 0.8), 0 2px 0 #ffc107 !important;
}

.navbar-btn-util.sound-switch.is-playing i {
  animation: audioPulse 1.2s infinite ease-in-out;
}

@keyframes audioPulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.18); }
}

"""

target = ".navbar-btn-util:active {\n  transform: translateY(1px);\n  box-shadow: 0 1px 0 #e6a700;\n}"
if target in css:
    css = css.replace(target, target + "\n\n" + sound_css)
    print("Injected sound CSS")
elif target.replace("\n", "\r\n") in css:
    css = css.replace(target.replace("\n", "\r\n"), (target + "\n\n" + sound_css).replace("\n", "\r\n"))
    print("Injected sound CSS (CRLF)")
else:
    print("Target not found")

with open(path, "w", encoding="utf-8") as f:
    f.write(css)

print("Saved theme.css")
