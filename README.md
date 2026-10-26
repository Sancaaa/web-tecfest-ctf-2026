# TecFest CyberSecurity 2026 - Platform CTF & Tema Kustom

Platform kompetisi Capture The Flag (CTF) resmi **TecFest CyberSecurity 2026** yang dikembangkan oleh UKM-KS Technology Artisan (TecArt) divisi Cyber Security Universitas Udayana. Platform ini dibangun di atas CTFd v3.8.8 dengan tema kustom retro pixel art, push notifikasi real-time, sistem pembekuan papan skor, pemutar musik 8-bit chiptune berkelanjutan, serta plugin kustom untuk verifikasi integritas pengerjaan tantangan.

---

## Daftar Isi

1. [Fitur Utama](#fitur-utama)
2. [Prasyarat Sistem](#prasyarat-sistem)
3. [Panduan Menjalankan Platform (Quickstart)](#panduan-menjalankan-platform-quickstart)
4. [Kredensial Akun Bawaan](#kredensial-akun-bawaan)
5. [Panduan Pengujian Fitur Khusus](#panduan-pengujian-fitur-khusus)
   - [Pengujian Notifikasi Real-Time (Toast dan Modal Alert)](#1-pengujian-notifikasi-real-time-toast-dan-modal-alert)
   - [Pengujian Pembekuan Papan Skor (Freeze Leaderboard)](#2-pengujian-pembekuan-papan-skor-freeze-leaderboard)
   - [Pengujian Submission Flag](#3-pengujian-submission-flag)
6. [Panduan Integrasi API untuk Bot dan Monitoring](#panduan-integrasi-api-untuk-bot-dan-monitoring)
7. [Struktur Direktori Proyek](#struktur-direktori-proyek)
8. [Automated Test Suite](#automated-test-suite)
9. [Lisensi dan Hak Cipta](#lisensi-dan-hak-cipta)

---

## Fitur Utama

- **Tema Retro Pixel Art Eksklusif**: Antarmuka retro bergaya pedesaan pixel art dengan palet warna hangat, border pixel tegas, bayangan jatuh solid, serta dukungan penuh Mode Terang (Light) dan Mode Gelap (Dark).
- **Push Notifikasi Real-Time (Server-Sent Events)**: Notifikasi dari admin langsung terdorong ke layar peserta secara live tanpa perlu me-refresh halaman. Dilengkapi mekanisme Smart Deferred Connection untuk menjamin tab peramban tidak berputar (loading) tanpa henti dan navigasi tetap instan.
  - **Toast**: Pop-up ringkas di sudut kanan bawah untuk informasi umum.
  - **Modal Alert**: Dialog pop-up di tengah layar untuk pengumuman darurat.
  - **Lonceng Navbar**: Penghitung angka merah dinamis yang otomatis sinkron.
- **Papan Skor Dua Mode (Progress Tim dan Podium)**: Peserta dapat beralih antara grafik garis interaktif berbasis waktu (Time Series) dan podium juara 3 besar.
- **Spanduk Pembekuan Papan Skor (Freeze Leaderboard)**: Menampilkan spanduk pixel biru di seluruh halaman ketika waktu freeze tiba, mengunci peringkat publik tanpa menghentikan pencatatan submission peserta.
- **Mini Game Mancing Mania (Route XXI)**: Mini game interaktif di halaman beranda yang dilengkapi papan rekor skor tangkapan.
- **Easter Egg Peti Harta (Scoreboard & Challenges)**: Ayam pixel (`rooster.png`) yang melayang acak di halaman Scoreboard dengan animasi peti kandang ayam, serta peti mahkota "Penguasa Challenge" yang otomatis terbuka saat seluruh tantangan pada suatu wave berhasil diselesaikan (`x/x SOLVED`, maksimal 2x klaim untuk 2 wave dan tidak dapat diulang).
- **Sinkronisasi Guidebook TecFest 2026**: Format flag standar `TecFest26{...}`, aturan kompetisi tegas, dan panduan bermain yang terhubung langsung dengan buku panduan resmi.
- **Pemutar Musik 8-Bit Chiptune Berkelanjutan**: Musik latar retro yang terus berputar mulus melintasi perpindahan halaman dengan penyimpanan status di localStorage.
- **Plugin Integritas Submission (`tecart_capture`)**: Mewajibkan peserta menyertakan tautan riwayat obrolan AI dan mengunggah berkas skrip solver saat submit flag tantangan tertentu.
- **Plugin Ekstensi Sistem (`tecart_extras`)**: Context processor untuk mendeteksi pembekuan papan skor dan menyuntikkan variabel dinamis ke template Jinja2.

---

## Prasyarat Sistem

- [Docker Engine & Docker Compose](https://docs.docker.com/get-docker/) v2.20 atau yang lebih baru
- Python 3.10 atau yang lebih baru (opsional, untuk menjalankan automated test suite)
- Peramban web modern (Google Chrome, Mozilla Firefox, Microsoft Edge, atau Safari)

---

## Panduan Menjalankan Platform (Quickstart)

### 1. Menyalakan Container

Web utama CTFd memakai mapping `0.0.0.0:6767:6969`: port 6767 dipublikasikan pada semua interface IPv4 host dan diteruskan ke listener CTFd `0.0.0.0:6969`. Akses dari luar melalui `http://IP_VPS:6767`. Launcher pada `deploy/ctfd/docker-entrypoint.sh` mempertahankan pengecekan dan migrasi database dari image CTFd 3.8.8, lalu menjalankan Gunicorn pada port 6969. Proxy challenge opsional di `deploy/monitoring` memakai port host 6768 agar dapat berjalan pada mesin yang sama.

Buka terminal pada direktori utama proyek, lalu jalankan perintah:

```bash
docker compose up -d
```

Docker Compose akan menginisialisasi 3 layanan utama:

- `ctfd`: Aplikasi CTFd pada port `6767` (port internal container: 6969)
- `db`: Database MariaDB 10.11
- `cache`: Redis 4 sebagai message broker antrian event dan caching

### Menerapkan perubahan port pada VPS yang sudah berjalan

Dari root repo pada branch `monitoring-feature`:

```bash
git pull --ff-only
sudo docker compose -f docker-compose.yml up -d --force-recreate ctfd
sudo docker compose -f docker-compose.yml port ctfd 6969
```

Perintah terakhir harus menampilkan `0.0.0.0:6767`. `restart` saja tidak memperbarui mapping port. Jika firewall VPS atau firewall provider membatasi inbound, izinkan TCP 6767. Label `8000/tcp` masih dapat tampil sebagai metadata `EXPOSE` bawaan image; mapping yang digunakan adalah `0.0.0.0:6767->6969/tcp`.

### 2. Impor Database Awal (Seed Data)

Jika Anda baru pertama kali menjalankan proyek ini, lakukan impor database awal agar seluruh 16 soal tantangan, konfigurasi tema, akun admin, dan akun pengujian langsung terisi:

```bash
docker compose exec -T db mysql -uctfd -pctfd ctfd < db/seed.sql
```

### 3. Membuka Halaman Web

Buka peramban dan kunjungi:

- URL Utama: [http://localhost:6767](http://localhost:6767)
- URL Panel Admin: [http://localhost:6767/admin](http://localhost:6767/admin)

---

## Kredensial Akun Bawaan

| Role             | Username | Password      | Email                |
| ---------------- | -------- | ------------- | -------------------- |
| Administrator    | `admin`  | `admin123`    | `admin@tecart.local` |
| Peserta Uji Coba | `sanca`  | `password123` | `sanca@gmail.com`    |

---

## Panduan Pengujian Fitur Khusus

### 1. Pengujian Notifikasi Real-Time (Toast dan Modal Alert)

Platform mendukung pengiriman pengumuman langsung dari admin ke peserta yang sedang aktif di website:

1. Buka dua jendela peramban yang berbeda:
   - Jendela 1: Login sebagai `admin` lalu buka menu [http://localhost:6767/admin/notifications](http://localhost:6767/admin/notifications).
   - Jendela 2: Login sebagai peserta (`sanca`) lalu buka halaman [http://localhost:6767/challenges](http://localhost:6767/challenges).
2. Di jendela admin, buat pengumuman baru:
   - Masukkan **Title** dan **Content**.
   - Pilih opsi **Toast**: Klik tombol Submit. Di layar peserta akan langsung muncul pop-up animasi di sudut kanan bawah dan angka lonceng bertambah.
   - Pilih opsi **Alert**: Klik tombol Submit. Di layar peserta akan langsung muncul dialog pop-up besar di tengah layar dengan tombol "Got it!".

### 2. Pengujian Pembekuan Papan Skor (Freeze Leaderboard)

Untuk menguji tampilan saat papan skor dibekukan panitia:

- **Melalui Terminal (Cepat):**
  ```powershell
  docker exec -i webtecfest-ctfd-1 python -c "from CTFd import create_app; from CTFd.utils import set_config; import time; app = create_app(); ctx = app.app_context(); ctx.push(); set_config('freeze', int(time.time()) - 60)"
  ```
  Refresh halaman web mana saja. Spanduk biru bertuliskan _Papan skor dibekukan_ dengan ikon keping salju akan muncul di bagian paling atas seluruh halaman.
- **Untuk Mengembalikan (Unfreeze):**
  ```powershell
  docker exec -i webtecfest-ctfd-1 python -c "from CTFd import create_app; from CTFd.utils import set_config; app = create_app(); ctx = app.app_context(); ctx.push(); set_config('freeze', None)"
  ```
- **Melalui Panel Web Admin:**
  Buka menu `/admin/config` -> tab **CTF Time** -> masukkan tanggal dan jam lampau pada kolom **Freeze Time** -> klik **Update**. Untuk unfreeze, kosongkan kolom tersebut lalu simpan kembali.

### 3. Pengujian Submission Flag

Format flag resmi kompetisi adalah:

```text
TecFest26{flag_rahasia_anda}
```

Contoh flag valid untuk challenge `DEMO_demo-encoding`:

```text
TecFest26{d3m0_enc0d1ng_fl4g_s3cr3t_2026}
```

Peserta dapat mengisi input flag, melampirkan link obrolan AI (misal ChatGPT atau Claude), mengunggah berkas solver, dan menekan tombol Kirim Bendera.

---

## Panduan Integrasi API untuk Bot dan Monitoring

Monitoring flag tersedia langsung di **Admin → Submissions** (`/admin/submissions`, termasuk `/correct` dan `/incorrect`), serta lewat **Plugins → Monitoring**:
IP, akun/tim, aktivitas web, dan flag yang dikirim beserta hasilnya. Panel ini
hanya untuk pengamatan dan mengikuti validasi submission versi final.
Submission lama tanpa `user_id` ditampilkan sebagai "Tidak tercatat (data lama)" tanpa mengubah data atau menebak pengirim. Pencarian, pagination, dan kontrol submission bawaan tetap tersedia; **Filter lanjutan / CSV** membuka panel bukti tambahan.
Panduan setup dan collector opsional untuk server soal ada di
[docs/MONITORING.md](docs/MONITORING.md).

Panitia yang mengembangkan bot pengumuman Discord, Telegram, atau dashboard monitoring dapat memanfaatkan REST API bawaan CTFd:

### 1. Autentikasi API

- Buat Access Token di menu: **Admin Profile -> Settings -> Access Tokens**.
- Sertakan header HTTP pada setiap request:
  ```http
  Authorization: Token <access_token_anda>
  Content-Type: application/json
  ```

### 2. Endpoint REST API Utama

- **Data Papan Skor Live**: `GET /api/v1/scoreboard`
- **Riwayat Submission**: `GET /api/v1/submissions`
- **Daftar Tantangan**: `GET /api/v1/challenges`
- **Daftar Peserta dan Tim**:
  - `GET /api/v1/users`
  - `GET /api/v1/teams`
- **Kirim Notifikasi Otomatis**:
  - Endpoint: `POST /api/v1/notifications`
  - Payload:
    ```json
    {
      "title": "Pengumuman Penting",
      "content": "Papan skor telah dibekukan",
      "type": "toast",
      "sound": true
    }
    ```

---

## Struktur Direktori Proyek

```text
WebTecFest/
├── CTFd/
│   ├── plugins/
│   │   ├── tecart_capture/         # Validasi submission, link AI chat, dan unggah berkas solver
│   │   └── tecart_extras/          # Perhitungan freeze scoreboard dan context processor
│   └── themes/
│       └── tecart/                 # Tema kustom retro pixel art TecFest 2026
│           ├── static/
│           │   ├── css/            # tokens.css, fonts.css, theme.css
│           │   ├── js/             # theme.js, fishing-game.js, home-scoreboard.js, easter-*.js
│           │   ├── img/            # Logo, ikon pixel, dekorasi, parallax background
│           │   └── sounds/         # Audio efek notifikasi dan chiptune BGM
│           └── templates/          # Template Jinja2 (navbar, modal, scoreboard, footer)
├── db/
│   └── seed.sql                    # Dump database awal lengkap dengan tantangan dan akun
├── design/                         # Dokumen dan spesifikasi desain Figma
├── docs/                           # Dokumentasi teknis infrastruktur dan panduan pengujian
├── tests/                          # Test suite automated Playwright E2E
├── tools/                          # Skrip otomasi, validator template AST, dan kontrak API
├── docker-compose.yml              # Konfigurasi container pengembangan
├── PROJECT.md                      # Dokumentasi teknis dan arsitektur pengembangan
└── README.md                       # Dokumentasi utama proyek
```

---

## Automated Test Suite

Proyek ini dilengkapi dengan rangkaian pengujian otomatis multi-tier untuk memastikan stabilitas kode:

### Menjalankan Seluruh Pengujian

```bash
python tools/run_all_tests.py --tier all --url http://localhost:6767
```

### Rincian Tingkatan Pengujian

- **Tier 1 (Static AST Validator)**: Memeriksa sintaks Jinja2, keseimbangan tag template, keberadaan file aset statis, dan keberadaan CSRF nonce di seluruh formulir POST.
  ```bash
  python tools/verify_templates_ast.py
  ```
- **Tier 2 (Headless Contract Tests)**: Memvalidasi ketersediaan rute HTTP, integritas header aset statis, token CSRF, kontrak selektor DOM, dan respons REST API.
  ```bash
  python tools/test_theme_contracts.py --url http://localhost:6767
  ```
- **Tier 3 dan Tier 4 (Playwright E2E Journey)**: Menguji interaksi peramban nyata dari pendaftaran akun, pembuatan tim, pembukaan modal challenge, hingga simulasi submission.
  ```bash
  python -m unittest tests/e2e/test_theme_e2e.py
  ```

---

## Lisensi dan Hak Cipta

Hak Cipta (c) Kelompok Studi Technology Artisan (TecArt) Divisi Cyber Security, Universitas Udayana. Seluruh hak cipta dilindungi undang-undang.
