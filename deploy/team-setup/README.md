# Generate kredensial tim + bikin tim di CTFd

Otomatisasi bagian "panitia bikin tim-tim-nya duluan" dari
`warmup-setup/README.md` bagian 2a — daripada klik manual **Admin Panel → Teams →
New Team** satu-satu, generate password + `POST /api/v1/teams` langsung dari CSV
daftar pendaftaran.

## Di mana dijalankan

**Lokal (laptop kamu), bukan di server manapun** — Raspi5/VPS/Homelab/Proxmox
semuanya nggak relevan di sini. Script ini cuma manggil REST API CTFd lewat
domain publik (`https://warmup.tecfest.site/api/v1/teams`), sama persis kayak
browser biasa akses, cuma pakai token admin alih-alih login manual. Jadi cukup
Python 3 + koneksi internet biasa, nggak butuh Tailscale/SSH ke node manapun.

## Pakai

1. **Ambil admin API token** — login `https://warmup.tecfest.site/admin` →
   **Settings → Access Tokens → Generate**. Token cuma ditampilkan sekali,
   langsung copy.

2. **Isi config:**

   ```bash
   cd WebTecFest/deploy/team-setup
   cp .env.example .env
   ```

   Edit `.env`:

   ```dotenv
   CTFD_API_TOKEN=<token dari langkah 1>
   CTFD_URL=https://warmup.tecfest.site
   ```

3. **Siapkan `teams.csv`** — kolom wajib persis `email,nama_tim` (header harus
   sama persis itu, urutan kolom bebas):

   ```bash
   cp teams.csv.example teams.csv
   # edit teams.csv, isi data tim asli
   ```

4. **Cek dulu** (dry-run — generate password + print ke layar/CSV, **tidak**
   manggil API sama sekali, buat review nama tim/email bener dulu sebelum
   beneran kebuat di CTFd):

   ```bash
   python generate_team_creds.py teams.csv --dry-run
   ```

5. **Kalau sudah yakin, jalankan beneran:**

   ```bash
   python generate_team_creds.py teams.csv -o team_credentials.csv
   ```

   Output `team_credentials.csv` isinya `email,nama_tim,password,status` per tim.
   Baris yang gagal kebuat tetap muncul di sini dengan pesan error di kolom
   `status` — aman diulang run (CTFd nolak nama/email yang sudah ada, nggak
   bikin duplikat), tinggal fix dulu baris yang gagal di `teams.csv` baru
   `--dry-run` lagi.

## Troubleshooting

- **`error code: 1010`** — ini **bukan error CTFd**, itu Cloudflare nolak
  request-nya duluan ("banned based on browser signature", karena User-Agent
  script kedeteksi kayak bot). Artinya request **belum sampai ke CTFd sama
  sekali** — aman diulang, nggak ada tim setengah-kebuat. Sudah di-fix di
  script ini (header `User-Agent` dibikin mirip browser biasa); kalau masih
  kena setelah update, cek **Security → Bots → Bot Fight Mode** di dashboard
  Cloudflare, mungkin perlu di-nonaktifkan atau dikecualikan buat `/api/v1/*`.
- **Nama/email sudah dipakai** — CTFd balas error spesifik di kolom `status`
  (`Team name has already been taken` / `Email address has already been used`).
  Biasanya karena run sebelumnya sempat sebagian berhasil sebelum gagal di
  tengah jalan — cek Admin Panel → Teams, kalau ternyata sudah ada ya aman
  dilewati, kalau mau diulang ganti dulu nama/email di `teams.csv`.

## Setelah ini

- **`teams.csv` dan `team_credentials.csv` JANGAN dicommit** (sudah di-`.gitignore`)
  dan jangan dibagikan utuh ke siapa pun — itu kredensial asli semua tim sekaligus.
- Bagikan **satu baris per tim** (nama tim + password) ke tim bersangkutan lewat
  jalur privat (WA/email per tim) — bukan broadcast ke semua tim, bukan di deskripsi
  soal/halaman publik. Password tim setara flag: kalau bocor ke tim lain, tim lain
  bisa submit atas nama tim itu.
- Peserta tetap **registrasi akun individu sendiri** di `/register`, baru **Join
  Team** pakai nama tim + password dari file ini (lihat `warmup-setup/README.md`
  bagian 2a untuk alur lengkapnya) — script ini cuma bikin wadah timnya, bukan
  akun peserta.
- Kalau ada tim yang gagal dibuat (nama/email bentrok, dll.), baris itu tetap
  masuk `team_credentials.csv` dengan `status` berisi pesan error dari CTFd — cek
  dan benerin manual lewat Admin Panel buat tim yang gagal, baru bagikan
  kredensialnya.
