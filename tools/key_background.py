"""Hapus backdrop abu-abu (#686868) dari aset Figma TECART.

Semua aset raster yang di-export dari Figma membawa warna latar placeholder
#686868 sebagai piksel opaque, bukan transparansi. Skrip ini mengubahnya jadi
transparan supaya aset bisa ditumpuk seperti layer parallax.

Strategi:
  1. Flood-fill dari tepi gambar (bukan global color-match), supaya piksel
     abu-abu yang muncul DI DALAM artwork tidak ikut bolong.
  2. Toleransi jarak warna kecil, karena raster hasil ekspor punya gradasi
     +-1..3 di sekitar #686868 akibat kompresi/resampling.
  3. Feather 1px di batas supaya tepi pixel-art tidak bergerigi putih.

Pakai:  python tools/key_background.py [--dry-run] [--tol 12]
"""

import sys
import os
from collections import deque
from PIL import Image

BG = (0x68, 0x68, 0x68)

# Hanya file yang benar-benar punya backdrop polos. Tileset dan map1
# dibiarkan utuh (tileset = sprite sheet, map1 = peta penuh).
TARGETS = [
    "footer-strip.png",
    "scene-coop.png",
    "scene-shop.png",
    "decorations/bird.png",
    "decorations/bush1.png",
    "decorations/bush2.png",
    "decorations/cat-sleep.png",
    "decorations/character-1.png",
    "decorations/character-2.png",
    "decorations/p3a.png",
    "decorations/p3b.png",
    "decorations/route2.png",
    "decorations/tree.png",
    "parallax/p2.png",
    "parallax/p4.png",
    "parallax/p5.png",
    "parallax/p6.png",
    "parallax/p7.png",
    "parallax/p8.png",
    "parallax/p9.png",
    "parallax/p10.png",
]


def near(p, tol):
    return p[3] > 0 and abs(p[0] - BG[0]) <= tol and abs(p[1] - BG[1]) <= tol and abs(p[2] - BG[2]) <= tol


def defringe(px, w, h, tol=40, passes=2):
    """Buang sisa piksel anti-alias abu-abu di tepi artwork.

    Flood-fill di atas hanya membuang piksel yang PERSIS backdrop. Di batas
    artwork masih tersisa cincin piksel semi-abu hasil anti-aliasing ekspor
    Figma; kalau dibiarkan, saat aset ditumpuk di parallax akan terlihat
    garis kelabu. Erosi: setiap piksel opaque yang menyentuh area transparan
    DAN warnanya masih dekat #686868 ikut dijadikan transparan.
    """
    for _ in range(passes):
        victims = []
        for y in range(h):
            for x in range(w):
                r, g, b, a = px[x, y]
                if a == 0:
                    continue
                touches = False
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny][3] == 0:
                        touches = True
                        break
                if touches and abs(r - BG[0]) <= tol and abs(g - BG[1]) <= tol and abs(b - BG[2]) <= tol:
                    victims.append((x, y))
        if not victims:
            break
        for x, y in victims:
            r, g, b, _ = px[x, y]
            px[x, y] = (r, g, b, 0)
    return len(victims)


def key(path, tol=12, dry=False):
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    px = im.load()

    # BFS flood-fill dari seluruh piksel tepi yang berwarna backdrop.
    seen = bytearray(w * h)
    q = deque()

    def push(x, y):
        i = y * w + x
        if not seen[i] and near(px[x, y], tol):
            seen[i] = 1
            q.append((x, y))

    for x in range(w):
        push(x, 0)
        push(x, h - 1)
    for y in range(h):
        push(0, y)
        push(w - 1, y)

    while q:
        x, y = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h:
                push(nx, ny)

    removed = sum(seen)
    if not dry and removed > 0:
        for y in range(h):
            row = y * w
            for x in range(w):
                if seen[row + x]:
                    r, g, b, _ = px[x, y]
                    px[x, y] = (r, g, b, 0)
        defringe(px, w, h)
        im.save(path)
    return removed, w * h


def main():
    tol = 12
    dry = False
    args = sys.argv[1:]
    for i, a in enumerate(args):
        if a == "--dry-run":
            dry = True
        elif a == "--tol":
            tol = int(args[i + 1])

    root = os.path.join(os.path.dirname(__file__), "..", "CTFd", "themes", "tecart", "static", "img")
    print(f"{'DRY RUN — ' if dry else ''}tolerance {tol}\n")
    for rel in TARGETS:
        p = os.path.join(root, rel)
        if not os.path.exists(p):
            print(f"  SKIP  {rel} (tidak ada)")
            continue
        removed, total = key(p, tol, dry)
        pct = removed * 100 / total
        flag = "  <-- curiga" if (0 < pct < 5) or pct > 99 else ""
        print(f"  {rel:32s} {pct:5.1f}% transparan{flag}")


if __name__ == "__main__":
    main()
