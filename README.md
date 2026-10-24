# TecFest CyberSecurity — CTFd Custom Platform & Theme

Platform kompetisi Capture The Flag (CTF) resmi **TecFest CyberSecurity** yang dibangun di atas CTFd v3.8.8 dengan tema kustom bergaya retro pixel-art (**TecArt**), pemutar musik latar berkelanjutan (*continuous 8-bit BGM*), dan plugin kustom untuk verifikasi submission (*AI chat source link & solver file upload*).

---

## Prasyarat

- [Docker Engine & Docker Compose](https://docs.docker.com/get-docker/) (v2.20+)
- Python 3.10+ (opsional, untuk menjalankan test suite)

---

## Cara Menjalankan (Quickstart)

### 1. Jalankan Container
Dari direktori utama proyek, jalankan:
```bash
docker compose up -d
```
Container akan menyalakan 3 layanan:
- `ctfd`: Aplikasi CTFd di port `8888` (internal: 8000)
- `db`: MariaDB 10.11 database
- `cache`: Redis 4 cache & event broker

### 2. Impor Database Awal (Seed Data)
Jika Anda baru pertama kali meng-clone repositori ini, impor seed database agar seluruh 16 challenge, konfigurasi tema, dan akun admin langsung siap digunakan:
```bash
docker compose exec -T db mysql -uctfd -pctfd ctfd < db/seed.sql
```

### 3. Akses Web
Buka peramban dan akses:
- **URL**: [http://localhost:8888](http://localhost:8888)
- **Akun Admin**:
  - Username: `admin`
  - Password: `admin123`

---

## Panduan untuk Pengembang Sistem Monitoring Admin

Bagi rekan pengembang yang ingin membuat dashboard atau bot monitoring admin:

### 1. Autentikasi API
- Login via form `/login` menggunakan kredensial admin, atau:
- Buat API Token melalui antarmuka web: **Profil Admin -> Settings -> Access Tokens**. Gunakan header `Authorization: Token <token_anda>`.

### 2. Endpoint REST API CTFd Utama
Semua data live kompetisi dapat diambil melalui REST API bawaan:
- **Papan Skor**: `GET /api/v1/scoreboard` (data live peringkat, skor tim, dan riwayat solve)
- **Daftar Submission**: `GET /api/v1/submissions` (riwayat submit flag dari peserta, status `correct` / `incorrect`)
- **Daftar Tantangan**: `GET /api/v1/challenges` (daftar soal, kategori, dan poin)
- **Daftar Pengguna & Tim**:
  - `GET /api/v1/users`
  - `GET /api/v1/teams`

### 3. Data Tambahan dari Plugin `tecart_capture`
Kompetisi ini mewajibkan peserta menyertakan bukti pengerjaan:
- `ai_source`: Tautan/link riwayat percakapan AI yang digunakan peserta.
- `solver_file`: Berkas script/solver yang diunggah peserta ke sistem (tersimpan di volume `/var/uploads/`).

---

## Struktur Direktori

```text
├── CTFd/
│   ├── plugins/                 # Plugin kustom kompetisi
│   │   ├── tecart_capture/      # Tipe soal kustom, validasi submission, AI link & upload
│   │   └── tecart_extras/       # Freeze scoreboard, context helpers, injection
│   └── themes/
│       └── tecart/              # Tema retro pixel-art TecFest
│           ├── static/          # CSS (tokens.css, theme.css), JS, Fonts, Images, Audio BGM
│           └── templates/       # Template Jinja2 (navbar kayu, modal capture, responsive tables)
├── db/
│   └── seed.sql                 # Dump database awal (16 challenge, admin, config)
├── design/                      # Dokumentasi & aset mentah desain Figma
├── docs/                        # Dokumentasi teknis & infrastruktur pengujian
├── tests/                       # Automated Playwright E2E & CTF user journey test suite
├── tools/                       # Script verifikasi otomatis & helper development
├── docker-compose.yml           # Konfigurasi container development
└── .gitignore                   # Aturan ignore file rahasia (.env) & runtime (.data/)
```

---

## Pengujian Kualitas (Automated Master Suite)

Untuk memastikan seluruh template Jinja2, kontrak DOM/API, dan skenario Playwright E2E valid tanpa error:
```bash
python tools/run_all_tests.py --tier all --url http://localhost:8888
```
- **Tier 1**: Template AST & Syntax Validator (24 templates)
- **Tier 2**: Headless Contract Tests (Status codes, Static assets, CSRF, DOM)
- **Tier 3 & 4**: Playwright E2E Interactive & CTF User Journey

---

## Lisensi & Hak Cipta
© 2026 UKM-KS TecArt — Universitas Udayana. All rights reserved.
