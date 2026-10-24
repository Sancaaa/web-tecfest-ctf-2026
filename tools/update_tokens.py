tokens_path = "CTFd/themes/tecart/static/css/tokens.css"
with open(tokens_path, "r", encoding="utf-8") as f:
    content = f.read()

content = content.replace("\r\n", "\n")

old_block = """  /* Skala font — dari node Figma, dalam px */
  --fs-display: 64px;   /* Heading 1 di hero halaman */
  --fs-h1: 24px;
  --fs-h2: 18px;
  --fs-h3: 13px;        /* label kategori */
  --fs-nav: 11px;       /* menu navbar */
  --fs-btn: 10px;
  --fs-body: 15px;      /* nama challenge */
  --fs-body-sm: 14px;   /* link footer */
  --fs-small: 0.75rem;          /* 12px / font teks pendukung / capture hint */
  --fs-caption: 10px;   /* label kecil, "PROGRESS" */
  --fs-tiny: 8px;       /* badge, "SOLVED" */
  --fs-micro: 7px;      /* "Cybersecurity Competition" */
  --fs-nano: 6px;       /* badge footer WEB/CTF/SEC */"""

new_block = """  /* Skala font — dari node Figma, dalam px */
  --fs-display: 64px;   /* Heading 1 di hero halaman */
  --fs-h1: 24px;
  --fs-h2: 18px;
  --fs-h3: 13px;        /* label kategori */
  --fs-nav: 12px;       /* menu navbar */
  --fs-btn: 12px;       /* tombol aksi */
  --fs-body: 15px;      /* nama challenge */
  --fs-body-sm: 14px;   /* link footer */
  --fs-small: 13px;     /* font teks pendukung / capture hint */
  --fs-caption: 11px;   /* label kecil, "PROGRESS" */
  --fs-tiny: 10px;      /* badge, "SOLVED" */
  --fs-micro: 10px;     /* "Cybersecurity Competition" */
  --fs-nano: 10px;      /* minimum readable font size */"""

if old_block in content:
    content = content.replace(old_block, new_block)
    with open(tokens_path, "w", encoding="utf-8") as f:
        f.write(content)
    print("tokens.css successfully updated!")
else:
    print("Could not find old_block in tokens.css")
