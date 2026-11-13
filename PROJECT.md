# Project: TecFest CyberSecurity 2026 CTFd Platform Architecture

## 1. Architectural Overview
Platform kompetisi Capture The Flag (CTF) **TecFest CyberSecurity 2026** dibangun di atas mesin CTFd v3.8.8 dengan tema kustom retro pixel art (**TecArt**). Desain visual mengacu pada spesifikasi Figma TecFest dengan penyesuaian fungsional tingkat lanjut.

### Model Pewarisan Template (Template Inheritance)
Untuk mencegah rekursi ChoiceLoader pada CTFd dengan `THEME_FALLBACK=true`, arsitektur template Jinja2 menggunakan model 4 lapis satu arah:
1. `base.html`: Titik masuk utama CTFd yang melakukan extends ke `layout.html`.
2. `layout.html` (atau `auth_layout.html`): Memuat aset CSS (`tokens.css`, `theme.css`) dan skrip runtime (`page.js`, `theme.js`). Melakukan extends ke `core_base.html`.
3. `core_base.html`: Struktur pondasi HTML (head, meta, switcher tema, navbar, spanduk pembekuan skor, kontainer snackbar, modal notifikasi, dan wrapper SSE).
4. Template Halaman Spesifik (`challenges.html`, `scoreboard.html`, `components/home.html`, dll.): Me-render konten unik ke dalam blok Jinja2 (`{% block content %}`).

### Arsitektur Push Notifikasi Real-Time (Smart Deferred SSE)
Untuk mengatasi kendala bawaan peramban (Chrome, Edge, Firefox) di mana koneksi streaming SSE membuat tab peramban berputar (*loading spinner*) tanpa henti dan berpotensi menyebabkan hang saat navigasi:
- **Proxy `DeferredEventSource`**: Objek `window.EventSource` dibungkus dengan wrapper cerdas di `<head>`.
- **Penundaan Koneksi**: Koneksi jaringan aktual ke endpoint `/events` baru dieksekusi 500ms setelah event `window.onload` selesai sempurna. Tab peramban tetap idle dan tidak pernah loading berputar.
- **Isolasi Pengguna Tamu**: Pengguna yang belum login (`!window.init.userId`) dicegah membuka koneksi ke `/events`, menghindari perulangan error 302 redirect.
- **Pembersihan Bersih Saat Navigasi**: Event listener `beforeunload` dan `pagehide` secara otomatis memutus koneksi streaming sebelum proses navigasi dimulai, memastikan perpindahan halaman berlangsung sekejap (0.16 detik).

---

## 2. Inventaris Fitur dan Status Milestone

| # | Fitur | Deskripsi | Milestone | Status |
|---|---|---|:---:|:---:|
| 1 | Asset Extraction & Keying | Ekstraksi aset grafis SVG/PNG pixel art (tombol, ikon, maskot, tileset pedesaan). | M1 | SELESAI |
| 2 | CSS Design Tokens & Typography | Palet warna retro, bayangan jatuh solid pixel (`3px 3px 0`), font lokal Silkscreen dan Nunito. | M1 | SELESAI |
| 3 | Navbar & Navigation Header | Navbar kayu retro responsif, logo TECFEST, tombol audio BGM, saklar tema siang/malam, counter notifikasi. | M1 | SELESAI |
| 4 | Base Layout & Global Shell | Fondasi `core_base.html`, `layout.html`, `components/footer.html`, spanduk pembekuan papan skor. | M1 | SELESAI |
| 5 | Home / Landing Page | Parallax hero section, Route XXI mini game mancing mania, panduan bermain, dan peraturan kompetisi. | M2 | SELESAI |
| 6 | Challenges Grid & Category Filter | Kartu tantangan pixel, filter kategori, status solve, indikator poin. | M3 | SELESAI |
| 7 | Challenge Detail Modal & Submission | Modal rilis tantangan retro, input flag, deskripsi soal, dan attachment berkas. | M3 | SELESAI |
| 8 | Submission Integrity (`tecart_capture`) | Validasi submission dengan tautan obrolan AI (`ai_source`) dan unggah skrip solver (`solver_file`). | M3 | SELESAI |
| 9 | Scoreboard Dua Mode | Grafik garis interaktif time-series (**Progress Tim**) dan podium juara (**Podium**). | M4 | SELESAI |
| 10 | Users & Teams Roster | Tabel retro daftar peserta dan tim dengan pagination dan fitur pencarian. | M5 | SELESAI |
| 11 | Dedicated User & Team Profiles | Halaman profil individu dan tim lengkap dengan rincian perolehan bendera. | M5 | SELESAI |
| 12 | Dedicated Notifications Feed | Halaman `/notifications` dengan kartu retro perkamen, stempel waktu, dan ikon pengeras suara. | M5 | SELESAI |
| 13 | Authentication Views | Halaman Login, Register, dan Reset Password dengan toggle intip kata sandi. | M6 | SELESAI |
| 14 | E2E Testing Suite & Hardening | Master test runner (Tier 1 AST, Tier 2 Kontrak HTTP/DOM, Tier 3 & 4 Playwright E2E). | M7 | SELESAI |
| 15 | Real-Time Push Notifikasi (SSE) | Push notifikasi Toast dan Modal Alert live dengan Smart Deferred EventSource. | M8 | SELESAI |
| 16 | Freeze Leaderboard System | Spanduk pixel biru dan penguncian skor publik saat waktu freeze tiba. | M8 | SELESAI |
| 17 | Pemutar Audio BGM Berkelanjutan | Musik latar 8-bit chiptune yang terus berputar mulus melintasi navigasi halaman. | M8 | SELESAI |
| 18 | Easter Egg Scoreboard & Challenges | Ayam melayang (`rooster.png`) di Scoreboard & klaim flag `x/x` Penguasa Challenge (maks 2 wave) dengan animasi peti harta kustom. | M9 | SELESAI |

---

## 3. Kontrak Antarmuka (Interface Contracts)

### Kontrak Token Desain Global
- Variabel Font Judul: `var(--font-pixel, 'Silkscreen', monospace)`
- Variabel Font Konten: `var(--font-body, system-ui, sans-serif)`
- Border Pixel: `border: 3px solid var(--border-dark, #2b1f1d)`
- Bayangan Jatuh Pixel: `box-shadow: 4px 4px 0 rgba(0, 0, 0, 0.35)`

### Kontrak Push Notifikasi Real-Time
- Endpoint Streaming: `GET /events` (MIME: `text/event-stream`)
- Event Router di Klien:
  - Event `notification` dengan `type="toast"`: Menampilkan toast di pojok kanan bawah (`[x-ref="toast"]`).
  - Event `notification` dengan `type="alert"`: Menampilkan modal dialog di tengah layar (`[x-ref="modal"]`).
  - Event `notification` dengan `type="background"`: Memperbarui counter badge lonceng tanpa menampilkan pop-up visual.
- Audio Notifikasi: `/themes/core/static/sounds/notification.mp3`.

### Kontrak Papan Skor (Dual View)
- Kontainer Tombol Pengalih: `.board-switch-pill`
  - Tombol Progress Tim: `.board-switch-btn` dengan teks `Progress Tim` (menampilkan `#score-graph`).
  - Tombol Podium: `.board-switch-btn` dengan teks `Podium` (menampilkan kontainer podium juara).
- State Alpine.js: Mengatur visibilitas via variabel reaktif `showGraph` (`true` untuk Progress Tim, `false` untuk Podium).

### Kontrak Pembekuan Skor (Freeze Banner)
- Kondisi: Dihitung di sisi server oleh plugin `tecart_extras` melalui context processor `scoreboard_frozen`.
- Spanduk: Elemen `.freeze-banner` disuntikkan langsung di bawah navbar pada `core_base.html` sehingga aktif otomatis di seluruh halaman.

### Kontrak Submission Tantangan (`tecart_capture`)
- ID Jendela Modal: `#challenge-window`
- ID Input Flag: `#challenge-input`
- ID Tombol Submit: `#challenge-submit`
- Header CSRF Wajib: `CSRF-Token` dan nilai nonce formulir.
- Payload Tambahan: Field teks `ai_source` dan file binary `solver_file`.

### Kontrak Scoring Snapshot (`tecart_capture`)
- Dipilih per challenge di form **New** (kolom Scoring: Snapshot default / Static) atau di form Edit, lewat `challenges.function = "snapshot"` (kolom bawaan CTFd, tanpa migrasi). Parameter memakai kolom bawaan `initial`, `decay`, `minimum` (default form admin 500 / 50 / 100).
- Solver ke-`n` mendapat `max(minimum, initial - decay * (n - 1))`, dikunci saat solve. Urutan dihitung dari `id` solve (tahan terhadap submit bersamaan), akun `hidden`/`banned` tidak dihitung.
- Poin disimpan sebagai `Awards` (kategori `snapshot`, nama `Solve: <challenge>`), sedangkan `challenges.value` bernilai 0 supaya tidak terhitung ganda. Tabel `tecart_snapshots` menghubungkan solve ke award-nya; award dihapus otomatis saat solve dihapus/ditandai salah atau challenge dihapus.
- Nilai di papan challenge dan detail adalah poin untuk solver berikutnya (disuntikkan oleh `read()` dan hook `after_request`). Modal challenge dirender server-side dari objek database mentah (`challenge=chal`), jadi `read()` tidak cukup: template tema memakai fungsi Jinja `tecart_points(challenge)` (modal) dan `tecart_solve_points(solve)` (daftar solve di profil user/tim publik, menampilkan poin yang dikunci). Template baru yang menampilkan poin challenge harus memakai keduanya, bukan `challenge.value`. Tabel admin masih menampilkan `value` 0 untuk challenge snapshot; poin sebenarnya ada di Awards.
- Mode tidak bisa diganti (snapshot ↔ lainnya) setelah challenge punya solve. Static dipakai untuk sanity check (100 poin).
- Test: `python tests/test_tecart_snapshot.py` (container CTFd sementara dengan SQLite in-memory, tidak menyentuh database lomba).

### Kontrak Easter Egg Tambahan (Scoreboard Rooster & Penguasa Challenge)
- **Scoreboard Rooster (`#eggRooster`)**: Ayam pixel-art transparan (`img/decorations/rooster.png`) melayang acak di halaman `/scoreboard`. Tetap muncul meskipun sudah pernah diklik, dan setiap klik membuka animasi peti `rooster` (`TecartChest.open`) berisi flag `TecFest26{aY4M_ay4m_4pA_Y4nG_BeS4r???_Ay4m_5em3St4}`.
- **Penguasa Challenge (`POST /api/v1/tecart/easter/penguasa`)**: Saat progres tantangan peserta pada halaman `/challenges` mencapai penuh (`x/x` dari tantangan yang tersedia saat itu), klien memanggil endpoint server untuk memverifikasi penyelesaian seluruh tantangan. Maksimal diklaim **2 kali per akun/tim** (1x per Wave, disimpan pada tabel `tecart_easter_claims` berdasarkan tanda tangan himpunan challenge) dan menampilkan animasi peti `ruler` (`TecartChest.open`) dengan flag `Tecfest26{P3nGu45A_FL4G_T3cF3st}`.

---

## 4. Tata Letak Berkas Kode Utama

```text
CTFd/
├── plugins/
│   ├── tecart_capture/
│   │   ├── __init__.py             # Definisi model database submission kustom
│   │   └── assets/js/view.js       # Handler submit multipart di sisi klien
│   └── tecart_extras/
│       └── __init__.py             # Context processor Jinja2, freeze skor, & API easter egg
└── themes/
    └── tecart/
        ├── static/
        │   ├── css/
        │   │   ├── tokens.css      # Variabel warna, tipografi, dan spasi
        │   │   ├── fonts.css       # Definisi font lokal Silkscreen dan Nunito
        │   │   └── theme.css       # Gaya komponen spesifik tema retro
        │   ├── js/
        │   │   ├── theme.js        # Utilitas umum navbar, tema, dan audio
        │   │   ├── fishing-game.js # Mesin mini game mancing mania
        │   │   ├── easter-chest.js # Mesin animasi peti harta karun easter egg kustom
        │   │   ├── easter-rooster.js # Ayam melayang interaktif di halaman scoreboard
        │   │   ├── easter-penguasa.js # Detektor x/x solved di halaman challenges
        │   │   └── home-scoreboard.js # Komponen leaderboard beranda
        │   └── sounds/             # Berkas audio efek suara dan musik 8-bit
        └── templates/
            ├── core_base.html      # Pondasi dokumen HTML dan wrapper SSE
            ├── layout.html         # Penghubung CSS dan skrip utama
            ├── challenges.html     # Kisi-kisi daftar tantangan
            ├── scoreboard.html     # Papan skor dua mode (Progress Tim & Podium)
            ├── notifications.html  # Halaman arsip notifikasi retro
            └── components/
                ├── navbar.html     # Bar navigasi kayu
                ├── footer.html     # Footer dua kolom
                ├── home.html       # Konten beranda dan mini game
                └── freeze_banner.html # Spanduk status pembekuan skor
```
