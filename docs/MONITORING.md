# Monitoring CTFd dan server soal

**Plugins → Monitoring** membuka tiga tab: Submission (flag, identitas, IP, link AI, solver), Aktivitas web (login/detail soal/download/submit), dan Aktivitas challenge (metadata HTTP/TCP dari server soal). Filter, pagination, CSV, serta kontrol submission bawaan tetap tersedia. Challenge `tecart` tetap memerlukan link AI dan solver nonkosong. Submission lama tanpa pengirim ditampilkan sebagai **Tidak tercatat (data lama)**.

## 1. Platform

Dari root repo, salin `.env.example` ke `.env` jika belum ada. Buat secret per server dengan `python -c "import secrets; print(secrets.token_hex(32))"`, lalu isi:

```dotenv
TECART_MONITOR_SERVERS={"server-a":"SECRET_HASIL_GENERATOR"}
CTFD_REVERSE_PROXY=false
```

Secret minimal 32 karakter; `{}` menonaktifkan ingest. Jalankan `docker compose up -d`, lalu login admin di `http://localhost:8888/login` dan buka `/admin/submissions`. Database baru mengikuti seed pada [README](../README.md); database yang sudah berisi pekerjaan peserta cukup direstart, tanpa impor seed lagi. Ubah kredensial demo sebelum membuka akses internet.

Jika ada satu reverse proxy HTTPS, gunakan `CTFD_REVERSE_PROXY=1,1,0,0,0` dan batasi backend agar hanya dapat diakses proxy. Proxy harus menimpa header IP kiriman klien. Tanpa proxy, pertahankan `false`; monitoring memakai `REMOTE_ADDR`.

## 2. Server soal

Pada server Linux dengan Docker, buka `deploy/monitoring`, salin `.env.example` ke `.env`, lalu isi:

```dotenv
TECART_MONITOR_URL=https://DOMAIN_PLATFORM/tecart-monitor/ingest
TECART_MONITOR_SERVER=server-a
TECART_MONITOR_KEY=SECRET_YANG_SAMA_DI_PLATFORM
TECART_MONITOR_ALLOW_HTTP=false
WEB_CHALLENGE_ID=9
TCP_CHALLENGE_ID=13
```

Gunakan ID challenge yang benar-benar ada di database. Jalankan `docker compose -f compose.yml up -d`. Contoh menyediakan Web di port 8080 dan TCP echo di 31337; backend diakses melalui proxy Nginx. Untuk dua soal pada container terpisah, ikuti [DUA_SOAL_TUMBAL.md](DUA_SOAL_TUMBAL.md).

Server soal harus dapat menjangkau platform. Pengujian privat dapat memakai `http://IP_PC:8888/tecart-monitor/ingest` dengan `TECART_MONITOR_ALLOW_HTTP=true`; pada Docker lokal gunakan `host.docker.internal`. HTTP mengirim secret dalam teks biasa: gunakan secret khusus uji. Gunakan HTTPS untuk lintas internet.

## 3. Cek log masuk

Login peserta dan buka detail challenge, lalu jalankan `curl http://IP_SERVER:8080/` dan `printf 'hello\n' | nc IP_SERVER 31337` dari koneksi yang sama. Submit flag dengan bukti yang diwajibkan. Tunggu sekitar 30 detik, lalu periksa Submission, Aktivitas web, dan `/admin/tecart/activity`. Log TCP baru muncul setelah koneksi ditutup; badge server menunjukkan heartbeat terakhir.

Kandidat akun/tim dicocokkan lewat IP **±15 menit**. NAT, Wi-Fi bersama, dan VPN dapat menghasilkan beberapa kandidat; hasilnya hanya petunjuk. Sinkronkan jam server dan platform. HTTP hanya menyimpan metadata tanpa query/body/cookie/Authorization; TCP tidak menunjukkan isi exploit.

## Pengiriman dan kendala

Shipper membaca maksimal 200 baris per request. File teks `.data/state/<device>-<inode>.offset` menyimpan posisi byte setelah respons 2xx. Kegagalan jaringan atau HTTP selain 400 mempertahankan offset dan dicoba lagi setelah 30 detik. HTTP 400 melewati batch dengan warning; event invalid dilewati endpoint dan dihitung sebagai `skipped`. ID event berasal dari inode dan offset, sehingga retry tidak membuat duplikat. Timestamp masa depan dibatasi ke waktu penerimaan.

Periksa `docker compose -f compose.yml logs --tail=50 shipper`: HTTP 401 berarti ID/secret tidak cocok; 413 berarti payload terlalu besar; tidak ada log berarti cek URL/firewall, port proxy, dan direktori log. Setelah memperbaiki `.env`, jalankan `docker compose -f compose.yml up -d` agar environment diterapkan.

Direktori `.data/logs` dan `.data/state` harus tetap tersimpan saat restart. Untuk rotasi opsional gunakan [contoh logrotate](../deploy/monitoring/logrotate.conf.example) dengan rename dan USR1, serta biarkan file lama tanpa kompresi sampai terkirim. Hindari `copytruncate`: inode/offset yang dipakai ulang dapat berbenturan. Monitoring bersifat best effort; file yang dihapus sebelum terkirim tidak bisa dipulihkan. Setelah lomba, hapus log/state dan data monitoring secara manual sesuai kebutuhan; submission dan attachment dikelola terpisah.

Saat mengganti shipper SQLite lama, file `shipper.sqlite` tidak dibaca lagi. Log sumber yang masih tersedia akan dibaca ulang dan dapat tampil dua kali karena ID versi lama berbeda. Kolom database `pending` lama dipertahankan untuk kompatibilitas; UI hanya menampilkan heartbeat.

## Pengujian otomatis

Dari root repo di PowerShell:

```powershell
docker run --rm --network none -e PYTHONWARNINGS=ignore -v "${PWD}/CTFd/plugins/tecart_capture:/opt/CTFd/CTFd/plugins/tecart_capture:ro" -v "${PWD}/tests:/opt/CTFd/tests:ro" -v "${PWD}/deploy/monitoring:/opt/CTFd/deploy/monitoring:ro" --entrypoint python ctfd/ctfd:3.8.8 -m unittest discover -s tests -p 'test_monitor*.py' -v
```

Tes memakai database sementara dan memeriksa submission final, otorisasi, IP, metadata, deduplikasi, retry, restart, rotasi, dan batch campuran tanpa menyentuh database lomba. Smoke test jaringan tersedia di [tests/MONITORING.md](../tests/MONITORING.md).
