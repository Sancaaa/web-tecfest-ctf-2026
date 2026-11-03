# Saran penyederhanaan monitoring

Dokumen ini berisi masukan agar monitoring lebih simpel. Isinya berdasarkan pembacaan [MONITORING.md](MONITORING.md), [DUA_SOAL_TUMBAL.md](DUA_SOAL_TUMBAL.md), [`deploy/monitoring/shipper.py`](../deploy/monitoring/shipper.py), dan [`CTFd/plugins/tecart_capture/monitoring.py`](../CTFd/plugins/tecart_capture/monitoring.py).

## Kesimpulan

- Arsitektur dasarnya sudah tepat dan **tidak perlu diganti**: Nginx mencatat log JSONL, lalu sebuah pengirim kecil mengirimnya ke endpoint ingest di CTFd.
- Yang berlebihan adalah **cara menjamin tidak ada event yang hilang atau salah**. Ini menambah kode dan dokumentasi, padahal manfaatnya kecil untuk lomba CTF.
- Yang dibutuhkan admin hanyalah petunjuk: "IP ini mengakses soal X sekitar jam sekian". Itu bukan audit yang harus 100% lengkap.

## Yang dipertahankan

| Bagian | Alasan |
| --- | --- |
| Nginx sebagai proxy dan pencatat (`nginx.conf.template`) | Soal tidak perlu diubah. HTTP dan TCP tercatat dengan format yang sama. |
| Whitelist field, query string dibuang (`$uri`) | Murah dan menjaga data sensitif tidak tersimpan. |
| Secret per server dan `hmac.compare_digest` | Singkat dan aman. |
| `IPObservation` dan pencocokan IP ±15 menit | Inilah inti fitur monitoring. |
| Tab Submission, Aktivitas web, dan Aktivitas challenge | Ini yang dipakai panitia saat lomba. |
| `UniqueConstraint(server_id, event_id)` | Cukup untuk dedup di sisi platform, selama `event_id` stabil (lihat poin 1). |

## Yang disarankan dipangkas

### 1. `shipper.py` (±210 baris, bisa jadi ±40–60 baris)

Sekarang shipper punya outbox SQLite, tabel `cursors`, tabel `rejected`, migrasi kolom `next_attempt`, pemecahan batch, dan mode `--status` serta `--retry-rejected`.

Gantilah dengan alur ini:

1. Baca `/logs/*.jsonl` dari offset terakhir. Offset disimpan di **satu file teks kecil** per log (misalnya `.data/state/http.offset`), bukan SQLite.
2. Kirim paling banyak 200 baris per request.
3. Kalau berhasil, tulis offset baru. Kalau gagal karena jaringan atau status bukan 2xx, **jangan majukan offset**, tunggu 30 detik, lalu ulangi.
4. Kalau platform menjawab 400, cukup `LOG.warning` lalu **lewati batch itu** dan majukan offset. Tidak perlu karantina.

Dua hal kecil yang perlu diperhatikan:

- **`event_id` harus stabil.** Sekarang `uuid4()` dibuat saat baris dibaca. Pakai `sha1(f"{file_inode}:{byte_offset}")` agar kirim ulang setelah crash tidak membuat duplikat. Dengan begitu outbox tidak perlu ada.
- **Penanganan rotasi log.** Simpan inode bersama offset. Kalau inode berubah, baca file lama sampai habis lalu mulai file baru dari offset 0. Boleh juga langsung pakai `copytruncate` dan terima kemungkinan kehilangan beberapa baris.

Yang bisa dihapus dari shipper:

- Tabel `outbox` dan `rejected`.
- Kolom `next_attempt` beserta migrasi `ALTER TABLE`.
- Pemecahan batch saat HTTP 400 atau 413.
- Argumen `--status` dan `--retry-rejected`.
- Batas `max_pending` dan `max_lines`.
- Pengecekan ukuran payload 480 KiB. Batch 200 baris pasti jauh di bawahnya.
- `NoRedirect`. Boleh dipertahankan kalau mau, karena hanya 4 baris.

### 2. Endpoint ingest (`monitoring.py`)

Sekarang ada `RetryableEventError`, `error_code="invalid_events"`, `retryable`, validasi atomik satu batch, savepoint per event, dan penundaan timestamp masa depan.

Sederhanakan menjadi:

- Cek key. Kalau salah, kembalikan 401.
- Untuk tiap event: validasi ringan (`ip`, `challenge_id`, `kind`, `timestamp`). Kalau tidak valid, **lewati event itu** dan hitung sebagai `skipped`.
- Masukkan sisanya dengan `INSERT` yang mengabaikan duplikat, lalu kembalikan `{"inserted": n, "skipped": m}`.
- Hapus `RetryableEventError` dan aturan "timestamp >5 menit di masa depan". Pakai batas yang lebih longgar, atau terima saja dan gunakan `min(timestamp, now)`.
- Pindahkan validasi angka yang berlebihan (`bytes_*`, `duration_ms`, `status`) menjadi konversi `int()` dengan `try/except` per event.

Perkiraan hasilnya: `normalize_event` dan `ingest` turun dari ±100 baris menjadi ±40 baris.

### 3. Heartbeat dan antrean di UI (opsional)

- Tabel `MonitorServer.pending` dan badge "abu-abu setelah 2 menit" berguna, tapi tidak wajib.
- Kalau mau ringkas, simpan `last_seen` saja dan hapus kolom `pending`. Tanpa outbox, jumlah antrean memang tidak ada lagi.

### 4. Dokumentasi

`MONITORING.md` saat ini 189 baris yang mencampur panduan setup, kontrak API, troubleshooting, dan tes. Usulan:

- `MONITORING.md` berisi **setup 1 halaman**: apa yang dijalankan di PC platform, apa yang dijalankan di server soal, dan cara cek bahwa log masuk. Cukup ±50 baris.
- Detail ingest, cara pasang di soal sebenarnya, dan troubleshooting dipisah ke bawah atau ke file lain.
- Hapus bagian yang hanya relevan untuk shipper lama: penanganan antrean/rejected, `--retry-rejected`, dan urutan update collector dulu baru shipper.
- Ringkas bagian "Pengujian otomatis" menjadi satu perintah dan satu kalimat penjelasan.
- `DUA_SOAL_TUMBAL.md` bisa dipangkas pada bagian 10 (tabel troubleshooting dan uji retry), karena pemulihan event ditolak tidak ada lagi.

### 5. Retensi dan rotasi

- Hapus CLI `tecart-monitor-cleanup` dan aturan "30 hari setelah akhir lomba". Cukup `DELETE` manual atau hapus database setelah lomba.
- Hapus `logrotate.conf.example` kalau lomba hanya berlangsung beberapa hari. Kalau tetap diperlukan, cukup `copytruncate` harian.

## Ringkasan perubahan di folder `deploy/monitoring`

| File | Tindakan |
| --- | --- |
| `shipper.py` | Tulis ulang ±50 baris: tail + kirim + offset file. Tanpa SQLite. |
| `compose.yml` | Hapus volume `.data/state` untuk SQLite. Ganti dengan file offset kecil. |
| `nginx.conf.template`, `start-nginx.sh` | Tidak berubah. |
| `.env.example` | Tidak berubah. |
| `logrotate.conf.example` | Opsional. Boleh dihapus atau diganti `copytruncate`. |
| `demo.py` | Tinjau ulang kalau memakai fitur shipper yang dihapus. |

Perubahan terkait di platform (`CTFd/plugins/tecart_capture/monitoring.py`):

- Sederhanakan `normalize_event` dan `ingest`.
- Hapus `RetryableEventError` dan `cleanup`.
- Opsional: hapus kolom `MonitorServer.pending`.
- Update tes di `tests/test_monitor*.py` yang memeriksa karantina, batch terlalu besar, timestamp masa depan, dan migrasi SQLite lama.

## Urutan pengerjaan yang disarankan

1. Pertahankan versi sekarang sampai simulasi lomba selesai. Perubahan ini tidak mendesak.
2. Tulis shipper baru berdampingan sebagai `shipper_simple.py`, lalu uji dengan `DUA_SOAL_TUMBAL.md`.
3. Kalau hasilnya sama di panel Aktivitas challenge, ganti `shipper.py` dan sederhanakan endpoint ingest.
4. Terakhir, pangkas dokumentasi dan tes agar sesuai.

## Batasan yang tetap harus ditulis di dokumentasi

- Pencocokan IP hanya **petunjuk**. NAT, Wi-Fi bersama, dan VPN membuat satu IP dipakai banyak peserta.
- Log TCP tidak menjelaskan isi exploit. Log HTTP hanya metadata.
- Pada pengujian tanpa HTTPS, secret dikirim dalam bentuk teks biasa. Pakai secret khusus uji.
- Jam server soal dan platform harus sinkron, supaya pencocokan ±15 menit akurat.

