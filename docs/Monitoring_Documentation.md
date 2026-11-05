# Dokumentasi monitoring

## Cara kerja

```text
Peserta -> Server 1: CTFd (login, detail challenge, submission)
Peserta -> Server 2: Nginx -> backend challenge
                       |
                       v
                   log JSONL -> shipper --HTTP--> Server 1: /tecart-monitor/ingest
```

CTFd mencatat IP peserta saat login, membuka challenge, download, dan submit. Nginx mencatat metadata HTTP/TCP; query string, body, cookie, dan Authorization tidak dikirim. Log TCP muncul setelah sesi ditutup.

Shipper mengirim maksimal 200 baris per request. Offset disimpan di `.data/state/<device>-<inode>.offset` setelah respons 2xx. Kegagalan jaringan/status selain 400 dicoba lagi setelah 30 detik; HTTP 400 melewati batch dengan warning. Endpoint memeriksa secret per server, melewati event invalid, mengabaikan duplikat berdasarkan `(server_id, event_id)`, dan mengembalikan `inserted` serta `skipped`. ID event berasal dari device/inode/offset; timestamp masa depan dibatasi ke waktu penerimaan.

Kandidat akun/tim dicocokkan melalui IP dalam ±15 menit. NAT, Wi-Fi bersama, dan VPN membuat hasilnya hanya petunjuk. Sinkronkan jam kedua server.

## Server 1: platform CTFd

Isi `.env` pada root repo platform:

```dotenv
TECART_MONITOR_SERVERS={"server-soal":"GANTI_DENGAN_SECRET_HASIL_GENERATOR"}
CTFD_REVERSE_PROXY=false
```

Buat secret minimal 32 karakter dengan `python -c "import secrets; print(secrets.token_hex(32))"`. Tambahkan server ke objek JSON yang sama jika sudah ada server lain. `false` untuk akses langsung; pertahankan konfigurasi proxy bila sudah digunakan. Satu reverse proxy tepercaya dapat memakai `1,1,0,0,0`, dengan header IP ditimpa proxy dan akses langsung ke backend dibatasi.

Jalankan `docker compose up -d ctfd` dari root repo. Pastikan port HTTP platform (default **8888**) terjangkau dari Server 2. Jangan impor seed ulang ke database yang sudah digunakan.

## Server 2: server soal

Salin seluruh isi [deploy/template](../deploy/template) ke folder server soal, misalnya `/opt/tecart-monitor`. Dari folder tersebut:

```bash
cp .env.example .env
# Edit .env sesuai penjelasan di bawah sebelum menjalankan stack.
```

| Variabel .env | Penyesuaian |
| --- | --- |
| TECART_MONITOR_URL | `http://IP_SERVER_PLATFORM:8888/tecart-monitor/ingest`; bukan localhost Server 2 |
| TECART_MONITOR_SERVER / KEY | ID server dan secret harus sama dengan platform |
| TECART_MONITOR_ALLOW_HTTP | `true` untuk HTTP; jika HTTPS, ganti URL dan set `false` |
| WEB_CHALLENGE_ID / TCP_CHALLENGE_ID | ID challenge sebenarnya dari URL edit challenge CTFd |
| WEB_UPSTREAM / TCP_UPSTREAM | Nama container/alias DNS dan port internal backend, misalnya `chall:80` |
| WEB_PORT / TCP_PORT | Port publik untuk peserta; buka port ini di firewall |
| CHALLENGE_NETWORK | Jaringan Docker bersama proxy dan backend soal |

HTTP mengirim secret tanpa enkripsi. Template menjalankan **proxy dan shipper**; backend soal disediakan oleh deployment soal masing-masing. Semua nilai yang perlu penyesuaian diberi komentar di file template.

Gunakan jaringan Docker backend yang sudah ada, atau buat jaringan lalu hubungkan container challenge yang sudah berjalan (ulangi untuk setiap challenge):

```bash
docker network create challenge-network
docker network connect challenge-network NAMA_CONTAINER_CHALLENGE
```

Untuk penggunaan permanen, deklarasikan jaringan external tersebut juga di Compose masing-masing soal agar tetap terhubung setelah recreate. Jalankan backend sebelum proxy. Arahkan peserta ke port proxy dan batasi akses langsung ke backend agar pencatatan tidak dilewati.

```bash
mkdir -p .data/logs .data/state
docker compose -f compose.yml config --quiet
docker compose -f compose.yml up -d
docker compose -f compose.yml ps
```

Jika mengubah port internal Nginx, samakan `listen` di `nginx.conf.template` dengan angka kanan mapping `ports` di Compose. Untuk satu protokol saja, hapus blok server/log protokol lain dan mapping port terkait; kedua ID tetap diisi angka karena dipakai skrip startup.

## Pemeriksaan dan kendala

Login peserta ke CTFd, buka detail challenge, akses soal lewat IP Server 2 dan port proxy, lalu submit flag. Setelah sekitar 30 detik, buka **Plugins → Monitoring**:

- **Submission:** akun/tim, IP, flag, hasil, link AI, solver.
- **Aktivitas web:** login, detail challenge, download, submit pada platform.
- **Aktivitas challenge:** metadata soal, heartbeat server, kandidat akun/tim.

Challenge `tecart` tetap mewajibkan link AI dan solver nonkosong. Submission lama tanpa user tampil sebagai **Tidak tercatat (data lama)**. Monitoring tidak mengubah skor atau validasi flag.

Periksa `docker compose -f compose.yml logs --tail=50 proxy shipper`:

| Kendala | Pemeriksaan |
| --- | --- |
| 401 | Samakan ID server dan secret kedua server |
| 413 | Payload melebihi batas endpoint 2 MiB |
| Proxy gagal startup/502 | Cek nama backend, port internal, jaringan Docker, backend berjalan |
| Aktivitas kosong | Cek URL/firewall, ID challenge di CTFd, direktori log, akses melewati proxy |
| Kandidat tidak cocok | Cek IP yang terlihat, reverse proxy, NAT/VPN, dan jam server |

Setelah mengubah `.env`, jalankan `docker compose -f compose.yml up -d`. Setelah mengubah template Nginx, restart proxy. Untuk uji retry, hentikan shipper, akses soal, lalu hidupkan kembali: log yang belum terkirim dibaca dari offset terakhir.

Pertahankan `.data/logs` dan `.data/state` saat restart. Jika perlu rotasi, gunakan rename + USR1 ke Nginx, dan simpan file lama tanpa kompresi sampai terkirim; hindari `copytruncate` karena inode/offset dapat dipakai ulang. File yang dihapus sebelum terkirim tidak dapat dipulihkan. Bersihkan data monitoring secara manual setelah lomba; submission dan attachment dikelola terpisah. Shipper SQLite lama tidak dibaca; log lama dapat terkirim ulang saat beralih versi.

## Uptime watch: alert Discord kalau server soal down

Sistem di atas mencatat aktivitas untuk anti-cheat, bukan untuk tahu real-time apakah sebuah server soal masih hidup — heartbeat-nya hanya menandakan proxy+shipper aktif, bukan backend di baliknya, dan tidak ada notifikasi otomatis. Untuk itu ada alat terpisah dan independen: [`deploy/uptime-watch`](../deploy/uptime-watch). Satu container memantau semua port publik soal sekaligus (TCP maupun HTTP) dan kirim alert ke channel Discord privat panitia saat salah satu down atau pulih. Setup lengkap ada di `deploy/uptime-watch/README.md`.
