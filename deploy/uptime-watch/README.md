# Uptime watch: cek hidup/mati server soal + alert Discord

Alat terpisah dari sistem monitoring aktivitas di [`../template`](../template)
dan dari [`docs/Monitoring_Documentation.md`](../../docs/Monitoring_Documentation.md).
Yang itu mencatat aktivitas peserta untuk keperluan anti-cheat (korelasi IP
antar server). Yang ini cuma mengecek apakah **port publik** tiap soal/server
masih bisa disambungi, lalu kirim notifikasi ke Discord kalau tidak. Tidak
menyentuh CTFd, tidak butuh akses ke database platform, dan tidak mencatat
data peserta sama sekali.

## Cara kerja

Tiap `CHECK_INTERVAL_SECONDS`, skrip mencoba konek ke semua target di
`targets.json`:

- `kind: "tcp"` — coba buka koneksi TCP biasa (cocok untuk soal `nc`/PWN).
- `kind: "http"` — coba GET ke `http://host:port/path` (cocok untuk soal web
  dan CTFd sendiri). Respons HTTP apa pun — termasuk 404/500 — dihitung
  "hidup", karena yang dicek di sini keterjangkauan jaringan, bukan
  kebenaran aplikasi.

Gagal `FAIL_THRESHOLD` kali berturut-turut → dianggap down, kirim alert
sekali (bukan tiap gagal, supaya tidak spam). Kalau masih down setelah
`REMINDER_INTERVAL_SECONDS`, kirim pengingat lagi. Begitu satu kali berhasil
lagi → kirim notifikasi pulih beserta lama downtime-nya.

Status disimpan di memori proses saja; kalau container ini sendiri di-restart,
hitungan mulai dari nol lagi (bukan masalah besar untuk alat kecil seperti ini).

## Setup

1. Buat channel Discord **privat khusus panitia** (bukan channel peserta),
   lalu buat webhook: **Channel Settings → Integrations → Webhooks → New
   Webhook**. Salin URL-nya.
2. `cp .env.example .env`, isi `DISCORD_WEBHOOK_URL` dengan URL tadi. URL ini
   rahasia — siapa pun yang pegang bisa kirim pesan ke channel itu (meski
   tidak bisa membaca isi channel).
3. `cp targets.json.example targets.json`, isi `host`/`port` dengan **alamat
   publik** dan **port yang sama dengan yang dibuka ke peserta** untuk
   setiap soal/server yang mau dipantau — bukan alamat/port internal Docker.
   Mengecek dari luar seperti ini juga menangkap kalau firewall atau port
   forwarding salah, bukan cuma kalau container-nya mati.
4. Jalankan dari server mana pun yang punya akses jaringan ke semua target
   dan akses keluar ke internet (disarankan: VPS yang jadi load balancer,
   karena biasanya paling stabil koneksinya):
   ```bash
   docker compose up -d
   docker compose logs -f
   ```

## Catatan

- Alat ini tidak tahu *mengapa* sebuah soal down (crash, OOM, listener mati,
  jaringan putus) — begitu alert masuk, cek manual lewat `docker compose
  logs` di server soal yang bersangkutan.
- Tidak menggantikan sistem di `../template` (korelasi IP peserta untuk
  anti-cheat); keduanya berjalan independen dan boleh dipakai bersamaan.
- Satu container ini bisa memantau semua target sekaligus — tidak perlu satu
  instance per soal seperti `../template`.
