# Dua soal tumbal

Paket ini menjalankan dua challenge paling sederhana untuk menguji jalur peserta
dan monitoring ke platform CTFd. Backend tidak membuka port host; peserta hanya
mengakses Nginx proxy pada port yang ditentukan di `.env`.

| Challenge | Akses | Flag bawaan |
| --- | --- | --- |
| `TUMBAL Web` | `http://IP_SERVER:8080/flag` | `TecFest26{tumbal_web_koneksi_ok}` |
| `TUMBAL TCP` | `printf 'flag\n' \| nc IP_SERVER 31337` | `TecFest26{tumbal_tcp_koneksi_ok}` |

## Menjalankan

1. Buat dua challenge `standard` di CTFd dengan ID berbeda, masing-masing
   kategori `Web` dan `Misc`, lalu pakai static flag yang sama dengan tabel di
   atas. Masukkan ID tersebut ke `.env`.
2. Daftarkan `TECART_MONITOR_SERVER` dan `TECART_MONITOR_KEY` yang sama pada
   `TECART_MONITOR_SERVERS` di platform.
3. Salin `.env.example` menjadi `.env`, isi URL platform dan secret.
4. Dari folder ini jalankan:

   ```sh
   mkdir -p .data/logs .data/state
   docker compose config --quiet
   docker compose up -d
   ```

5. Uji dari jaringan peserta dan periksa `/admin/tecart/activity` setelah
   sekitar 30 detik. Log TCP baru dikirim setelah koneksi ditutup.

Untuk tes jaringan privat, `TECART_MONITOR_ALLOW_HTTP=true` diperbolehkan.
Jangan pakai HTTP untuk server publik karena secret monitoring terkirim tanpa
enkripsi.
