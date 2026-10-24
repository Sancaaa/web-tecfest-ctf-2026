path = "CTFd/themes/tecart/static/css/theme.css"
with open(path, "r", encoding="utf-8") as f:
    css = f.read()

start_marker = "/* ==========================================================================\n   Navbar"
end_marker = "/* ==========================================================================\n   Footer"

if start_marker not in css:
    start_marker = start_marker.replace("\n", "\r\n")
if end_marker not in css:
    end_marker = end_marker.replace("\n", "\r\n")

new_navbar_block = """/* ==========================================================================
   Navbar
   Desain Figma & screenshot: bar tekstur kayu setinggi 80px,
   logo button rounded krem [TECART], menu font Nunito 13.5px, item aktif berlatar cokelat tua + teks gold.
   ========================================================================== */

.navbar {
  background-color: #784017 !important;
  background-image: url('../img/wood-navbar.png') !important;
  background-repeat: repeat-x !important;
  background-position: left top !important;
  background-size: auto 100% !important;
  image-rendering: pixelated;
  border-bottom: 2px solid #2a0a03;
  box-shadow: 0 4px 0 rgba(48, 23, 5, 0.45);
  height: var(--h-navbar);
  padding: 0;
  z-index: 1030;
}

.navbar > .container {
  height: 100%;
  max-width: var(--w-content-max);
  align-items: center;
  flex-wrap: nowrap;
}

.navbar-brand {
  display: flex;
  align-items: center;
  padding: 0;
  margin-right: var(--sp-6);
  flex-shrink: 0;
  text-decoration: none;
}

/* Button Logo Krem Rounded (Figma [60:1008] / [60:1009]) */
.navbar-brand__btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  height: 36px;
  padding: 4px 14px 4px 10px;
  background-color: #f7ebd2;
  border: 2.67px solid #000000;
  border-radius: 10px;
  box-shadow: 2.5px 2.5px 0 #000000;
  transition: transform 0.1s ease, box-shadow 0.1s ease;
  user-select: none;
}

.navbar-brand__btn:hover {
  transform: translate(-1px, -1px);
  box-shadow: 3.5px 3.5px 0 #000000;
}

.navbar-brand__btn:active {
  transform: translate(1.5px, 1.5px);
  box-shadow: 1px 1px 0 #000000;
}

.navbar-brand__mark {
  width: 20px;
  height: 20px;
  flex: 0 0 auto;
  image-rendering: pixelated;
}

.navbar-brand__word {
  font-family: var(--font-display);
  font-size: 10px;
  line-height: 1;
  letter-spacing: 0.08em;
  color: #4d3d33 !important;
  font-weight: 400;
}

.navbar-nav {
  align-items: center;
  gap: var(--sp-2);
}

@media (min-width: 768px) {
  .navbar-collapse {
    display: flex !important;
    flex-basis: auto !important;
    min-width: 0 !important;
    flex: 1 1 auto !important;
  }

  .navbar-nav.me-auto {
    flex: 1 1 auto !important;
    min-width: 0 !important;
    overflow-x: auto !important;
    overflow-y: hidden !important;
    scrollbar-width: none !important;
    -ms-overflow-style: none !important;
    flex-wrap: nowrap !important;
  }

  .navbar-nav.me-auto::-webkit-scrollbar {
    display: none !important;
  }

  .navbar-nav.ms-md-auto {
    flex: 0 0 auto !important;
    flex-shrink: 0 !important;
  }
}

.navbar-nav .nav-link {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  font-family: var(--font-body);
  font-size: 13.5px;
  font-weight: 700;
  line-height: 1;
  white-space: nowrap;
  color: #f6e6cc !important;
  padding: 7px 12px;
  border-radius: 7px;
  border: none;
  transition: background-color 0.15s ease, color 0.15s ease;
}

.navbar-nav .nav-link:hover,
.navbar-nav .nav-link:focus {
  background-color: rgba(48, 23, 5, 0.45);
  color: #ffffff !important;
}

.navbar-nav .nav-link:focus-visible {
  outline: 2px solid var(--c-gold);
  outline-offset: 2px;
}

/* Item aktif: background cokelat tua transparan + teks gold (Figma [60:1007]) */
.navbar-nav .nav-link.active,
.navbar-nav .nav-item.active > .nav-link {
  background-color: rgba(48, 23, 5, 0.85) !important;
  color: #e6a700 !important;
  box-shadow: inset 0 1px 3px rgba(0, 0, 0, 0.6);
}

.navbar-nav .nav-link.active .nav-icon,
.navbar-nav .nav-item.active > .nav-link .nav-icon {
  background-color: #e6a700 !important;
}

.navbar-nav .nav-link i {
  color: inherit;
  font-size: 1.05em;
}

.nav-link__icon {
  opacity: 0.9;
}

/* Tombol Utility Rounded Emas (Theme Switch & Sound) */
.navbar-btn-util {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 24px;
  background: rgba(246, 230, 204, 0.22);
  border: 1px solid rgba(230, 167, 0, 0.4);
  border-radius: 8px;
  box-shadow: 0 2px 0 #e6a700;
  color: #e6a700 !important;
  padding: 0;
  cursor: pointer;
  transition: all 0.15s ease;
  font-size: 12px;
}

.navbar-btn-util:hover {
  background: rgba(246, 230, 204, 0.35);
  box-shadow: 0 2px 0 #ffc107;
  color: #ffc107 !important;
}

.navbar-btn-util:active {
  transform: translateY(1px);
  box-shadow: 0 1px 0 #e6a700;
}

/* Chip profil / notifikasi di kanan */
.navbar-nav .badge-notification {
  background-color: var(--c-danger) !important;
  font-family: var(--font-display);
  font-size: 9.5px;
}

.navbar-toggler {
  border: var(--bw-accent) solid var(--c-border-soft);
  padding: var(--sp-1) var(--sp-3);
}

.navbar-toggler:focus {
  box-shadow: none;
}

/* Menu collapse di layar kecil: latar kayu */
@media (max-width: 767.98px) {
  .navbar {
    height: auto;
    min-height: var(--h-navbar);
  }

  .navbar-collapse {
    background-color: #784017;
    background-image: url('../img/wood-navbar.png');
    background-repeat: repeat;
    background-size: auto 80px;
    border: 2px solid #2a0a03;
    border-radius: 12px;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.65);
    padding: 16px;
    margin-top: 10px;
    margin-bottom: 12px;
  }

  .navbar-nav {
    align-items: stretch;
    gap: 8px;
  }

  .navbar-nav .nav-link {
    justify-content: flex-start;
  }

  .navbar-status {
    margin-left: 0;
    align-self: flex-start;
  }
}

"""

if start_marker in css and end_marker in css:
    idx1 = css.find(start_marker)
    idx2 = css.find(end_marker)
    css = css[:idx1] + new_navbar_block + css[idx2:]
    print("Replaced navbar section successfully!")
    with open(path, "w", encoding="utf-8") as f:
        f.write(css)
    print("Saved theme.css successfully!")
else:
    print("Markers not found:", start_marker in css, end_marker in css)
