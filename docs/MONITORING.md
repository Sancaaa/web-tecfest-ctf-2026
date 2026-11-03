# Monitoring sederhana: platform di PC, challenge di server

Monitoring flag ada langsung di **Admin → Submissions** (`/admin/submissions`, `/admin/submissions/correct`, `/admin/submissions/incorrect`). Menu **Plugins → Monitoring** menuju halaman yang sama, dengan tab aktivitas web dan challenge. Unduhan solver memerlukan login admin atau peserta pemilik/anggota timnya, termasuk bila tautannya disalin dari CSV:

- **Submission**: waktu, challenge, pengirim, tim, IP, flag, hasil, link AI, dan solver pada tabel bawaan CTFd. Pencarian, pagination, salin/lihat flag utuh, dan kontrol admin bawaan tetap tersedia. Tombol **Filter lanjutan / CSV** membuka panel `/admin/tecart/captures` untuk filter akun/tim, kelengkapan bukti, serta ekspor. Submission tipe standard juga tampil, dengan bukti tambahan kosong.
- **Aktivitas web**: login, buka detail challenge, unduh berkas, dan percobaan submit pada CTFd; menampilkan akun, tim saat aktivitas terjadi, IP, waktu, status HTTP, serta challenge dan flag bila ada submission baru. Mendukung filter akun/tim/IP, aktivitas, waktu, pencarian, dan pagination. Klik akun atau IP pada tab Submission untuk menelusuri aktivitasnya.
- **Aktivitas challenge**: request HTTP atau sesi TCP dari server soal, dengan filter IP, waktu, server, challenge, dan protokol. Klik IP submission untuk membuka aktivitas web, lalu gunakan tautan Server soal untuk aktivitas server; klik IP aktivitas server untuk membuka submission terkait.

Pencocokan IP memakai observasi login, buka detail soal, download, dan submit pada CTFd dalam **±15 menit** dari kejadian. Semua kandidat ditampilkan; jika tidak ada, tertulis belum teridentifikasi. Hasil ini petunjuk pemeriksaan, bukan kepastian siapa yang memakai IP tersebut. Monitoring hanya menampilkan aktivitas; tidak menambahkan freeze/ban, mengubah skor, atau mengubah aturan lomba. Satu IP dapat dipakai beberapa akun/tim (NAT, Wi-Fi bersama, VPN), sehingga identitas pada log server soal selalu ditampilkan sebagai kandidat.

## 1. Siapkan platform pada PC

Pada challenge `tecart`, kewajiban link AI dan file solver dari versi final tetap berlaku: flag benar tanpa bukti lengkap tetap ditolak. Monitoring menampilkan hasil penilaian CTFd, termasuk percobaan yang ditolak karena bukti kosong; tidak memberi poin atau melonggarkan validasi.

Shipper server soal berada di `deploy/monitoring/shipper.py`; seluruh file runtime collector ada di folder deployment tersebut.

Gunakan Docker Desktop dengan Linux containers. Dari root repo, salin `.env.example` ke `.env` jika belum punya. Untuk memantau aktivitas web dan submission saja, biarkan `TECART_MONITOR_SERVERS={}` dan `CTFD_REVERSE_PROXY=false`, lalu jalankan `docker compose up -d ctfd`. Panel ini tidak memerlukan collector eksternal.

Jika ingin memantau akses HTTP/TCP ke server soal juga, buat secret terpisah untuk tiap server (jangan gunakan contoh placeholder):

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Masukkan hasilnya ke `.env` platform:

```dotenv
TECART_MONITOR_SERVERS={"server-a":"SECRET_GENERATED_UNTUK_SERVER_A","server-b":"SECRET_GENERATED_UNTUK_SERVER_B"}
CTFD_REVERSE_PROXY=false
```

Setiap secret harus minimal 32 karakter. `{}` menonaktifkan akses ingest. Selanjutnya:

```powershell
docker compose up -d
```

Untuk database **baru**, ikuti seed pada README. Di PowerShell:

```powershell
Get-Content -Raw db/seed.sql | docker compose exec -T db mariadb -uctfd -pctfd ctfd
docker compose restart ctfd
```

Seed mengganti isi tabel: jangan impor ulang ke database lomba yang sudah berisi pekerjaan peserta. Untuk database yang sudah ada, cukup restart; tabel monitoring dibuat tanpa menghapus submission.

Untuk web yang sudah berjalan, jalankan `docker compose up -d ctfd` agar konfigurasi environment dan plugin dimuat ulang. Jangan impor seed lagi.

Masuk melalui `http://localhost:8888/login`, lalu buka `/admin/submissions/correct` atau `/admin/submissions`. Kredensial demo dari seed adalah `admin` / `admin123`; ubah sebelum platform dapat diakses dari internet.

Seed lama berisi submission tim dengan `user_id=NULL`. Template asli mencoba membangun tautan profil tanpa ID dan menghasilkan `BuildError` / HTTP 500. Override template pada plugin menangani baris ini sebagai **Tidak tercatat (data lama)**; tim, IP, dan flag yang tersimpan tetap ditampilkan. Pengirim tidak ditebak dari anggota atau kapten tim dan data submission tidak dimodifikasi. Flag atau tanggal kosong juga ditangani. Bukti tambahan dimuat per halaman; bila penyimpanan bukti gagal dibaca, tabel submission inti tetap dapat dibuka.

Server soal harus dapat menghubungi PC. `localhost` pada server soal mengarah ke server itu sendiri, bukan PC. Gunakan domain HTTPS yang diteruskan ke PC, atau IP PC yang terjangkau pada jaringan privat untuk pengujian HTTP. Untuk koneksi lintas internet, pakai HTTPS. Jangan membuka MariaDB/Redis ke jaringan publik.

### IP asli pada platform

Tanpa reverse proxy, biarkan `CTFD_REVERSE_PROXY=false`. Plugin mengambil `REMOTE_ADDR`, bukan mempercayai `X-Forwarded-For` kiriman peserta.

Jika memakai satu reverse proxy/tunnel HTTPS yang mengatur ulang header client, set:

```dotenv
CTFD_REVERSE_PROXY=1,1,0,0,0
```

Lalu recreate service: `docker compose up -d ctfd`. Nilai tersebut mempercayai satu hop untuk IP dan skema. Pastikan port backend hanya dapat diakses proxy tersebut; sesuaikan jumlah hop jika rantainya berbeda. Proxy tepi harus menimpa header IP kiriman klien. Periksa IP yang muncul dengan mengakses dari jaringan lain, bukan hanya dari PC sendiri. Docker Desktop atau tunnel dapat membuat semua koneksi terlihat dari gateway jika forwarding belum benar; pencocokan belum berguna sampai IP asli benar di kedua sisi.

## 2. Jalankan contoh soal dan logger pada server

Salin repo ini ke server Linux yang menjalankan Docker. Contoh tidak memerlukan source CTFd upstream atau instalasi Python di host; Python berjalan di container.

```bash
cd deploy/monitoring
cp .env.example .env
```

Isi `.env` **server soal**:

```dotenv
TECART_MONITOR_URL=https://DOMAIN_PLATFORM/tecart-monitor/ingest
TECART_MONITOR_SERVER=server-a
TECART_MONITOR_KEY=SECRET_YANG_SAMA_DENGAN_SERVER_A_DI_PLATFORM
TECART_MONITOR_ALLOW_HTTP=false
WEB_CHALLENGE_ID=9
TCP_CHALLENGE_ID=13
WEB_PORT=8080
TCP_PORT=31337
```

ID 9 dan 13 cocok dengan seed demo repo ini. Jika memakai database lain, isi ID challenge yang benar-benar ada di CTFd. Token salah membuat antrean tetap tersimpan untuk retry. Event dengan ID tidak dikenal atau metadata tidak valid disimpan terpisah di tabel `rejected` SQLite, supaya event valid berikutnya tetap terkirim. Event dengan timestamp lebih dari 5 menit di masa depan ditunda 60 detik sebelum dicoba lagi, tanpa menghambat event lain. Sinkronkan jam PC/server.

Untuk pengujian **jaringan privat** tanpa HTTPS, URL dapat memakai `http://IP_PC:8888/tecart-monitor/ingest` dan `TECART_MONITOR_ALLOW_HTTP=true`. Saat semua contoh berjalan pada PC yang sama, container shipper dapat memakai `http://host.docker.internal:8888/tecart-monitor/ingest`.

```bash
docker compose -f compose.yml up -d
docker compose -f compose.yml logs --tail=30 shipper
```

Web utama CTFd memakai `8888:8000` pada Compose di root repo. Collector challenge opsional pada bagian ini menyediakan HTTP di port 8080 (`8080:8080`), serta layanan TCP echo pada port 31337. Jika `.env` server challenge pernah memakai port khusus, kembalikan `WEB_PORT=8080`, lalu jalankan ulang `docker compose -f compose.yml up -d` agar port dipasang ulang. Ini layanan uji konektivitas, bukan soal lomba. Pada server kedua gunakan secret berbeda dan `TECART_MONITOR_SERVER=server-b`.

## 3. Uji alur peserta dan admin

1. Login sebagai peserta, buka detail challenge, lalu submit flag salah dengan link AI dan attachment solver. Pastikan nama akun/tim, IP, flag, dan bukti terlihat di tab Submission.
2. Dari koneksi peserta yang sama, akses contoh soal:

   ```bash
   curl http://IP_SERVER:8080/
   curl http://IP_SERVER:8080/missing
   printf 'hello\n' | nc IP_SERVER 31337
   ```

3. Tunggu sampai 30 detik, lalu refresh Aktivitas challenge. HTTP menampilkan metode, path, status, User-Agent, durasi, dan byte. TCP menampilkan metadata setelah koneksi ditutup. Kandidat tim muncul jika IP dan waktu observasi cocok. Jika memakai VPN/proxy berbeda untuk tool, IP dapat tidak cocok.
4. Buka tab Aktivitas web. Periksa login, detail challenge, download, dan submit; klik akun/tim/IP untuk menelusuri riwayat terkait. Aktivitas web bekerja tanpa collector server soal.
5. Untuk memeriksa kegagalan jaringan, hentikan platform sebentar dan akses contoh soal. Setelah platform kembali, shipper mengirim antrean yang tersimpan. Badge server menampilkan heartbeat dan jumlah antrean; berubah abu-abu jika tidak ada heartbeat selama dua menit.

## 4. Pasang pada challenge sebenarnya

Sesuaikan `deploy/monitoring/nginx.conf.template` dan Compose agar `proxy_pass` menuju container challenge. Tambahkan listener/domain, format log dengan `challenge_id` yang sesuai, serta mapping port untuk setiap soal. Backend challenge jangan menerbitkan port lain yang dapat melewati proxy.

Proxy contoh tidak mengubah payload TCP dan tidak menambahkan autentikasi peserta. Untuk challenge web yang memakai WebSocket, HTTPS khusus, virtual host, atau koneksi lama, sesuaikan konfigurasi proxy bersama author dan uji exploit resminya. Log HTTP hanya metadata; log TCP tidak dapat menjelaskan isi exploit. Soal file/offline hanya memiliki jejak download dan submission.

Shipper memakai Python standard library, checkpoint dan outbox SQLite pada `.data/state/`, pengiriman batch maksimal 200 kejadian, serta credential terpisah per server. Tidak perlu Redis, Grafana, Suricata, atau database tambahan. Field body/cookie/Authorization tidak diteruskan. Query string dibuang pada shipper dan penerima; gunakan `$uri`, bukan `$request_uri`, pada Nginx agar query tidak ditulis ke disk sejak awal.

Kontrak ingest: `POST /tecart-monitor/ingest`, header `X-Tecart-Server` dan `X-Tecart-Key`, JSON `{"events":[...],"pending":0}`. Tiap event membawa `event_id`, `timestamp` (Unix atau ISO 8601 berzona), `challenge_id`, `ip`, `kind` (`http`/`tcp`), dan metadata protokol. Endpoint ini hanya menerima metadata server menggunakan secret terpisah. Pengiriman ulang event ID pada server yang sama tidak membuat duplikat.

### Penanganan antrean dan event ditolak

Collector menolak batch yang mengandung event tidak valid sebelum memasukkan event apa pun, dengan HTTP 400 dan `error_code="invalid_events"` beserta boolean `retryable`. Shipper memperkecil batch sampai event penyebab penolakan terpisah. Penolakan permanen memindahkan metadata ke tabel `rejected` dan menghapusnya dari outbox dalam satu transaksi; event valid tetap dikirim. HTTP 413 juga memperkecil batch, lalu menyimpan event terpisah jika satu event saja masih terlalu besar.

Kegagalan jaringan, HTTP 401/403, 429, 5xx, respons tidak valid, dan HTTP 400 yang tidak memiliki penanda tersebut mempertahankan antrean. Timestamp masa depan tetap berada di outbox dengan jadwal retry yang bertahan setelah restart. Nilai `pending` pada panel mencakup event yang ditunda, tetapi tidak mencakup event yang sudah dipisahkan ke `rejected` atau baris log sumber yang belum dibaca.

Dari folder `deploy/monitoring`, periksa jumlah antrean tanpa menghubungi collector:

```bash
docker compose -f compose.yml exec -T shipper python /monitor_shipper.py --status
```

Hasilnya JSON dengan `pending`, `deferred` (bagian dari pending), dan `rejected`. Database berada di `.data/state/shipper.sqlite`; tabel `rejected` menyimpan metadata event, alasan, dan waktu penolakan. Untuk JSON sumber rusak atau metadata yang gagal dibaca, hanya lokasi file dan offset byte yang disimpan agar body/cookie/Authorization mentah tidak ikut tersimpan. Catatan lokasi tersebut tidak bisa diantrekan ulang otomatis; periksa file log sumber sebelum terhapus oleh rotasi.

Setelah penyebab penolakan diperbaiki, misalnya mapping challenge dikembalikan ke ID yang benar, antrekan ulang metadata yang tersimpan:

```bash
docker compose -f compose.yml stop shipper
docker compose -f compose.yml run --rm --no-deps shipper python /monitor_shipper.py --retry-rejected
docker compose -f compose.yml start shipper
```

Perintah mempertahankan `event_id`, sehingga retry event yang sudah diterima tidak membuat duplikat. Event tidak valid akan dipisahkan kembali jika penyebabnya belum diperbaiki. Metadata yang disimpan tidak otomatis diperbarui saat konfigurasi logger berubah. Catatan lokasi sumber tanpa metadata tetap ada di `rejected`.

Untuk menerapkan perbaikan pada deployment yang sudah berjalan, perbarui collector platform terlebih dahulu (`docker compose up -d --force-recreate ctfd` dari root repo), lalu restart shipper pada server soal (`docker compose -f compose.yml restart shipper`). Struktur SQLite lama diperbarui otomatis tanpa menghapus antrean atau checkpoint. Collector lama yang belum mengirim penanda `invalid_events` tetap menyebabkan retry seluruh batch; jangan memperbarui shipper saja.

## 5. Rotasi dan retensi

Pasang `deploy/monitoring/logrotate.conf.example` pada logrotate host, lalu sesuaikan kedua path absolutnya. Gunakan rename + sinyal USR1, bukan `copytruncate`. Biarkan log tanpa kompresi selama masa retry agar shipper dapat membaca file rotasi. Contoh merotasi harian atau pada ukuran 100 MB saat logrotate berjalan dan menyimpan 30 rotasi; jadwalkan logrotate per jam bila traffic besar. Periksa kapasitas disk dan status shipper.

Set waktu akhir lomba di CTFd. Jadwalkan setiap hari pada host platform (Task Scheduler Windows atau cron Linux), dari direktori repo:

```powershell
docker compose exec -T ctfd flask tecart-monitor-cleanup
```

Perintah hanya menghapus log monitoring setelah melewati 30 hari dari waktu akhir lomba. Submission dan attachment tidak dihapus. Bila akhir lomba belum diatur, tidak ada data yang dibersihkan. Setelah periode itu, stop shipper lalu hapus direktori log/state pada masing-masing server sesuai kebijakan retensi; retensi database tidak otomatis menghapus file di server remote.

Tema peserta, halaman Rules/Privacy, aturan AI, dan plugin extras tetap mengikuti web yang sekarang. Monitoring tidak mengubah konten halaman tersebut. Riwayat aktivitas web mulai tercatat setelah plugin diaktifkan; submission lama tetap tampil dari tabel bawaan CTFd. Flag pada tab Submission adalah input peserta, bukan kunci jawaban challenge. Percobaan yang ditolak core (misalnya sudah solved) tampil pada aktivitas web tanpa mengaitkan flag lama.

## Pengujian otomatis

Tes integrasi memakai SQLite dan container sementara tanpa jaringan; database lokal lomba tidak disentuh. Dari root repo, PowerShell:

```powershell
docker run --rm --network none -e PYTHONWARNINGS=ignore -v "${PWD}/CTFd/plugins/tecart_capture:/opt/CTFd/CTFd/plugins/tecart_capture:ro" -v "${PWD}/tests:/opt/CTFd/tests:ro" -v "${PWD}/deploy/monitoring:/opt/CTFd/deploy/monitoring:ro" --entrypoint python ctfd/ctfd:3.8.8 -m unittest discover -s tests -p 'test_monitor*.py' -v
python -m unittest discover -s tests -p test_monitor_shipper.py -v
```

Tes mencakup submission standard/tecart, kewajiban link AI dan solver nonkosong pada versi final, flag benar/salah, identitas API token, login/download/detail soal, identitas tim, otorisasi admin, attachment/CSV, filter/pagination, autentikasi sensor, deduplikasi, IP ambigu, kegagalan monitoring, retensi, rotasi log, restart shipper, retry, serta penghilangan query/field sensitif. Tes antrean juga memeriksa pemisahan event rusak/ID tidak dikenal, batch terlalu besar, penundaan timestamp masa depan, transaksi karantina, migrasi SQLite lama, dan pemulihan event ditolak. Integrasi antrean memakai endpoint Flask dan database CTFd sebenarnya melalui transport test client, tanpa jaringan eksternal.

Untuk smoke test jaringan menyeluruh, jalankan collector CTFd sementara dengan database in-memory dan akun fixture yang hanya ada di jaringan Docker pengujian:

```powershell
$env:TECART_MONITOR_URL='http://collector:8000/tecart-monitor/ingest'
$env:TECART_MONITOR_KEY='smoke-test-only-00000000000000000000000000000000'
$env:WEB_PORT='18080'
$env:TCP_PORT='18137'
docker compose -p tecart-monitor-smoke -f deploy/monitoring/compose.yml -f tests/monitoring.compose.yml up -d
docker compose -p tecart-monitor-smoke -f deploy/monitoring/compose.yml -f tests/monitoring.compose.yml exec -T collector python monitoring_stack_check.py
docker compose -p tecart-monitor-smoke -f deploy/monitoring/compose.yml -f tests/monitoring.compose.yml down
Remove-Item Env:TECART_MONITOR_URL, Env:TECART_MONITOR_KEY, Env:WEB_PORT, Env:TCP_PORT
```

Tunggu collector selesai startup sebelum menjalankan check. Collector memuat tema final dan plugin extras dengan database fixture terpisah. Check memeriksa halaman peserta, penolakan submit tanpa bukti, submit multipart yang lengkap, dan identitas/flag pada panel admin; lalu melakukan 50 request HTTP bersamaan dan koneksi TCP echo. Log harus masuk panel, cocok dengan IP peserta, mengabaikan header IP palsu, dan tidak menyimpan query string. Ini uji konektivitas/concurrency lokal, bukan pengganti rehearsal traffic lomba pada dua server sebenarnya.
