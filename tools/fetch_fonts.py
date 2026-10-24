"""Unduh font Google (Press Start 2P + Nunito) jadi file lokal.

CTF sering dijalankan di jaringan lomba yang tertutup / tanpa akses internet
keluar. Kalau font diambil dari fonts.googleapis.com saat runtime, tampilan
akan jatuh ke fallback dan seluruh karakter pixel-art desain ini hilang.
Jadi font di-vendor ke dalam theme.

Hanya subset `latin` yang diambil — teks CTF praktis selalu ASCII, dan subset
CJK/cyrillic hanya menambah berat tanpa dipakai.

Catatan: Google menyajikan **satu file variable font** untuk Nunito, dikirim
berulang dengan nama berbeda per weight. Kalau tidak dideduplikasi, 4 bobot
Nunito = 4x file identik (~156 KB terbuang). Skrip ini menyimpan tiap file
sekali saja lalu mendeklarasikan satu @font-face rentang bobot.

Hasil:
  static/fonts/*.woff2
  static/css/fonts.css   (di-@import dari tokens.css)

Pakai:  python tools/fetch_fonts.py
"""

import hashlib
import os
import re
import sys
import urllib.request

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

FAMILIES = [
    ("Press Start 2P", "Press+Start+2P:wght@400"),
    ("Nunito", "Nunito:wght@400;600;700;800"),
]

# Subset yang kita simpan. `latin` wajib; `latin-ext` menambah aksen
# (é, ü, ...) yang kadang muncul di nama tim.
KEEP = {"latin", "latin-ext"}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.join(here, "..", "CTFd", "themes", "tecart", "static")
    fdir = os.path.join(root, "fonts")
    os.makedirs(fdir, exist_ok=True)

    # buang woff2 lama supaya sisa dari run sebelumnya tidak menumpuk
    for old in os.listdir(fdir):
        if old.endswith(".woff2"):
            os.remove(os.path.join(fdir, old))

    out = [
        "/* Di-generate oleh tools/fetch_fonts.py — jangan diedit manual.",
        "   Font di-vendor lokal supaya CTF tetap tampil benar tanpa internet. */",
        "",
    ]
    total = 0
    saved = 0

    for family, query in FAMILIES:
        url = f"https://fonts.googleapis.com/css2?family={query}&display=swap"
        try:
            css = get(url).decode("utf-8")
        except Exception as e:
            print(f"  GAGAL ambil CSS {family}: {e}")
            continue

        blocks = re.findall(r"/\*\s*([\w-]+)\s*\*/\s*(@font-face\s*\{[^}]*\})", css)
        if not blocks:
            blocks = [("latin", b) for b in re.findall(r"(@font-face\s*\{[^}]*\})", css)]

        slug = family.lower().replace(" ", "-")
        # sha file -> {fname, weights, block}; dedup lintas-subset maupun
        # lintas-weight. Nunito mengirim file BERBEDA per weight, sedangkan
        # Press Start 2P hanya satu weight, jadi kedua bentuk tertangani.
        files = {}

        for subset, block in blocks:
            if subset not in KEEP:
                continue
            m = re.search(r"src:\s*url\((https://[^)]+\.woff2)\)", block)
            if not m:
                continue
            weight = int((re.search(r"font-weight:\s*(\d+)", block) or [None, "400"])[1])

            try:
                data = get(m.group(1))
            except Exception as e:
                print(f"  GAGAL unduh {family} {weight} {subset}: {e}")
                continue

            sha = hashlib.md5(data).hexdigest()
            if sha in files:
                files[sha]["weights"].add(weight)
                saved += len(data)
                print(f"  (dedup) {family} {weight} {subset:10s} = file yang sama")
                continue

            fname = f"{slug}-{weight}-{subset}.woff2"
            with open(os.path.join(fdir, fname), "wb") as f:
                f.write(data)
            total += len(data)
            files[sha] = {"fname": fname, "weights": {weight}, "block": block}
            print(f"  {fname:34s} {len(data):>8,} B  ({family} {subset})")

        # Emit satu @font-face per file unik.
        for sha, info in files.items():
            ws = sorted(info["weights"])
            rng = (re.search(r"unicode-range:\s*([^;]+);", info["block"]) or [None, ""])[1]
            wdecl = f"{ws[0]}" if len(ws) == 1 else f"{ws[0]} {ws[-1]}"
            out += [
                "@font-face {",
                f"  font-family: '{family}';",
                "  font-style: normal;",
                f"  font-weight: {wdecl};",
                "  font-display: swap;",
                f"  src: url('../fonts/{info['fname']}') format('woff2');",
                f"  unicode-range: {rng};",
                "}",
                "",
            ]

    css_path = os.path.join(root, "css", "fonts.css")
    with open(css_path, "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print(f"\n{total:,} B tersimpan  ({saved:,} B duplikat dibuang)  ->  css/fonts.css")


if __name__ == "__main__":
    main()

