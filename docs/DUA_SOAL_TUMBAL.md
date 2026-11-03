# Dua soal tumbal dalam dua container untuk uji monitoring

Panduan ini menyiapkan dua soal sangat sederhana pada VPS kedua. Setiap soal memiliki container sendiri. CTFd tetap berjalan pada VPS pertama.

| Komponen | Container/service | Akses peserta | Port internal |
| --- | --- | --- | --- |
| Soal Web | `soal-web` | `http://IP_VPS_SOAL:8080` | 8080 |
| Soal TCP | `soal-tcp` | `nc IP_VPS_SOAL 31337` | 1337 |
| Proxy dan pencatat akses | `proxy` | Memegang kedua port publik | 8080 dan 31337 |
| Pengirim log | `shipper` | Menghubungi platform CTFd | Tidak membuka port |

```text
Peserta --> IP_VPS_SOAL:8080  --> proxy --> soal-web:8080
Peserta --> IP_VPS_SOAL:31337 --> proxy --> soal-tcp:1337
                                  |
                                  v
                            file log JSONL
                                  |
                                  v
                               shipper --> VPS_PLATFORM/tecart-monitor/ingest
```

Kedua soal ini sengaja mudah dan flag-nya tercantum dalam panduan. Tujuannya menguji konektivitas, pemisahan log, dan submission; ganti atau hapus setelah pengujian.

## 1. Siapkan dua challenge pada CTFd

Pada VPS platform, buka Admin → Challenges dan buat dua challenge:

| Isian | Soal Web | Soal TCP |
| --- | --- | --- |
| Type | `standard` | `standard` |
| Name | `TUMBAL Web` | `TUMBAL TCP` |
| Category | `Web` | `Misc` |
| Value | 100 | 100 |
| State | Visible | Visible |
| Description | `Buka http://IP_VPS_SOAL:8080 dan cari flag.` | `Hubungkan dengan nc IP_VPS_SOAL 31337, lalu ketik flag.` |
| Static flag | `TecFest26{tumbal_web_ok}` | `TecFest26{tumbal_tcp_ok}` |

Ganti `IP_VPS_SOAL` dengan IP publik VPS kedua. ID challenge terlihat pada URL halaman edit, misalnya `/admin/challenges/9` berarti ID `9`. Catat ID masing-masing; jangan memakai ID contoh jika berbeda dari database kamu.

Tipe `standard` memudahkan uji submission tanpa attachment. Monitoring juga mendukung tipe `tecart`, tetapi tipe tersebut tetap mengikuti kewajiban link AI dan solver.

## 2. Daftarkan server soal pada platform

Buat secret di salah satu mesin yang memiliki Docker:

```bash
docker run --rm python:3.12-alpine python -c 'import secrets; print(secrets.token_hex(32))'
```

Pada `.env` di root repo **VPS platform**, isi hasil generator:

```dotenv
TECART_MONITOR_SERVERS={"server-tumbal":"GANTI_DENGAN_SECRET_HASIL_GENERATOR"}
CTFD_REVERSE_PROXY=false
```

Jika sudah ada server lain, tambahkan `server-tumbal` ke objek JSON yang sama, jangan menghapus konfigurasi server yang masih dipakai. Contoh `CTFD_REVERSE_PROXY=false` berlaku untuk akses langsung ke CTFd; pertahankan konfigurasi proxy yang sesuai jika platform sudah menggunakan reverse proxy.

Terapkan dari root repo platform:

```bash
docker compose up -d ctfd
```

Platform pada repo ini memakai HTTP port `8888`. Menjalankan container saja belum mengaktifkan HTTPS.

## 3. Siapkan folder pada VPS soal

Prasyarat: Docker Engine, Docker Compose, dan checkout repo yang memuat shipper berbasis offset file.

Dari root repo di **VPS soal**:

```bash
mkdir -p ~/ctf-tumbal-dua
cp deploy/monitoring/shipper.py deploy/monitoring/start-nginx.sh ~/ctf-tumbal-dua/
cd ~/ctf-tumbal-dua
```

Folder akhirnya berisi:

```text
ctf-tumbal-dua/
├── .env
├── compose.yml
├── nginx.conf.template
├── start-nginx.sh       # disalin dari repo
├── shipper.py           # disalin dari repo
├── web.py
├── tcp.py
└── .data/              # log dan SQLite, dibuat saat runtime
```

Buat file-file berikut dalam folder tersebut. File shell hasil salinan harus memakai line ending LF; gunakan Git pada VPS Linux untuk menghindari perubahan menjadi CRLF.

## 4. Isi `.env` pada VPS soal

```dotenv
TECART_MONITOR_URL=http://IP_VPS_PLATFORM:8888/tecart-monitor/ingest
TECART_MONITOR_SERVER=server-tumbal
TECART_MONITOR_KEY=GANTI_DENGAN_SECRET_HASIL_GENERATOR
TECART_MONITOR_ALLOW_HTTP=true

# Contoh saja: ganti dengan ID dua challenge yang baru dibuat pada CTFd.
WEB_CHALLENGE_ID=9
TCP_CHALLENGE_ID=13

WEB_PORT=8080
TCP_PORT=31337
WEB_FLAG=TecFest26{tumbal_web_ok}
TCP_FLAG=TecFest26{tumbal_tcp_ok}
```

`IP_VPS_PLATFORM` adalah IP VPS pertama, bukan IP VPS soal dan bukan `localhost`. ID server dan secret harus sama dengan konfigurasi platform. Kedua flag harus cocok dengan static flag di CTFd.

HTTP di atas mengikuti platform yang sekarang untuk pengujian. Secret dikirim tanpa enkripsi pada HTTP, jadi gunakan secret khusus uji. Jika HTTPS platform tersedia, ubah URL menjadi `https://DOMAIN_PLATFORM/tecart-monitor/ingest` dan set `TECART_MONITOR_ALLOW_HTTP=false`.

## 5. Isi `web.py` — hanya untuk container soal Web

```python
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

FLAG = os.environ["FLAG"]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path == "/":
            status, body = 200, "TUMBAL Web: coba buka /flag\n"
        elif path == "/flag":
            status, body = 200, FLAG + "\n"
        else:
            status, body = 404, "Tidak ditemukan\n"
        content = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
```

## 6. Isi `tcp.py` — hanya untuk container soal TCP

```python
import os
import socketserver

FLAG = os.environ["FLAG"]


class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        self.request.settimeout(30)
        self.wfile.write(b"TUMBAL TCP: ketik flag lalu Enter.\n")
        self.wfile.flush()
        try:
            command = self.rfile.readline(128).strip()
            reply = FLAG + "\n" if command == b"flag" else "Perintah tidak dikenal\n"
            self.wfile.write(reply.encode())
            self.wfile.flush()
        except (TimeoutError, ConnectionError, OSError):
            pass


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == "__main__":
    with Server(("0.0.0.0", 1337), Handler) as server:
        server.serve_forever()
```

## 7. Isi `nginx.conf.template`

ID challenge disuntikkan oleh `start-nginx.sh`. HTTP dan TCP menulis file log terpisah, dan setiap event membawa ID challenge yang benar.

```nginx
worker_processes auto;
error_log /dev/stderr warn;
pid /var/run/nginx.pid;
events { worker_connections 1024; }

http {
    log_format tecart escape=json '{"timestamp":$msec,"challenge_id":${WEB_CHALLENGE_ID},"kind":"http","ip":"$remote_addr","method":"$request_method","path":"$uri","status":$status,"user_agent":"$http_user_agent","duration_seconds":$request_time,"bytes_received":$request_length,"bytes_sent":$bytes_sent}';
    access_log /var/log/tecart/http.jsonl tecart;
    server {
        listen 8080;
        location / {
            proxy_pass http://soal-web:8080;
            proxy_set_header Host $http_host;
            proxy_set_header X-Forwarded-For $remote_addr;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_buffering off;
        }
    }
}

stream {
    log_format tecart_tcp escape=json '{"timestamp":$msec,"challenge_id":${TCP_CHALLENGE_ID},"kind":"tcp","ip":"$remote_addr","status":$status,"duration_seconds":$session_time,"bytes_received":$bytes_received,"bytes_sent":$bytes_sent}';
    access_log /var/log/tecart/tcp.jsonl tecart_tcp;
    server {
        listen 31337;
        proxy_pass soal-tcp:1337;
        proxy_timeout 1m;
    }
}
```

## 8. Isi `compose.yml`

Masing-masing soal menggunakan container Python sendiri. Hanya proxy yang memublikasikan port host. Keduanya tergabung dalam jaringan Docker proyek ini agar proxy dapat mengakses backend melalui nama service.

```yaml
name: tecart-tumbal-dua
services:
  soal-web:
    image: python:3.12-alpine
    restart: unless-stopped
    command: ["python", "-u", "/app/web.py"]
    environment:
      FLAG: ${WEB_FLAG:?Isi WEB_FLAG}
    volumes:
      - ./web.py:/app/web.py:ro

  soal-tcp:
    image: python:3.12-alpine
    restart: unless-stopped
    command: ["python", "-u", "/app/tcp.py"]
    environment:
      FLAG: ${TCP_FLAG:?Isi TCP_FLAG}
    volumes:
      - ./tcp.py:/app/tcp.py:ro

  proxy:
    image: nginx:1.28-alpine
    restart: unless-stopped
    entrypoint: ["/bin/sh", "/monitor/start-nginx.sh"]
    environment:
      WEB_CHALLENGE_ID: ${WEB_CHALLENGE_ID:?Isi ID challenge Web}
      TCP_CHALLENGE_ID: ${TCP_CHALLENGE_ID:?Isi ID challenge TCP}
    ports:
      - "${WEB_PORT:-8080}:8080"
      - "${TCP_PORT:-31337}:31337"
    volumes:
      - ./nginx.conf.template:/monitor/nginx.conf.template:ro
      - ./start-nginx.sh:/monitor/start-nginx.sh:ro
      - ./.data/logs:/var/log/tecart
    depends_on:
      - soal-web
      - soal-tcp

  shipper:
    image: python:3.12-alpine
    restart: unless-stopped
    command: ["python", "-u", "/monitor_shipper.py"]
    environment:
      TECART_MONITOR_URL: ${TECART_MONITOR_URL:?Isi URL platform}
      TECART_MONITOR_SERVER: ${TECART_MONITOR_SERVER:?Isi ID server}
      TECART_MONITOR_KEY: ${TECART_MONITOR_KEY:?Isi secret server}
      TECART_MONITOR_ALLOW_HTTP: ${TECART_MONITOR_ALLOW_HTTP:-false}
    volumes:
      - ./shipper.py:/monitor_shipper.py:ro
      - ./.data/logs:/logs:ro
      - ./.data/state:/state
```

## 9. Jalankan dan uji dari luar VPS soal

Dari `~/ctf-tumbal-dua`:

```bash
mkdir -p .data/logs .data/state
docker compose -f compose.yml config --quiet
docker compose -f compose.yml up -d
docker compose -f compose.yml ps
docker compose -f compose.yml logs --tail=30 proxy shipper
```

Harus ada empat service berjalan: `soal-web`, `soal-tcp`, `proxy`, dan `shipper`. Pada firewall host/provider VPS soal, izinkan TCP 8080 dan 31337 dari jaringan penguji. Pada VPS platform, pastikan endpoint ingest dapat dijangkau dari VPS soal.

Login sebagai peserta pada CTFd dan buka detail kedua challenge. Dari jaringan peserta yang sama, uji:

```bash
curl http://IP_VPS_SOAL:8080/
curl http://IP_VPS_SOAL:8080/flag
curl http://IP_VPS_SOAL:8080/tidak-ada
printf 'flag\n' | nc IP_VPS_SOAL 31337
```

Hasilnya: petunjuk Web, flag Web, HTTP 404, dan banner/flag TCP. `nc` diperlukan pada komputer penguji; browser bisa dipakai untuk tiga URL HTTP. Submit masing-masing flag ke challenge yang sesuai di CTFd.

Tunggu sekitar 30 detik, lalu buka **Admin → Monitoring → Aktivitas challenge** (`/admin/tecart/activity`) dan refresh. Hasil yang diharapkan:

- Server tercatat sebagai `server-tumbal`.
- Request Web masuk ke challenge Web; koneksi TCP masuk ke challenge TCP.
- IP publik penguji tercatat. Jika pengujian dilakukan dari VPS sendiri, IP yang tercatat dapat berbeda dari IP peserta.
- Kandidat akun/tim muncul jika IP cocok dengan aktivitas platform dalam rentang ±15 menit. NAT/VPN dapat membuat pencocokan ambigu atau tidak ditemukan.
- Log TCP muncul setelah koneksi berakhir.

## 10. Periksa kendala

Jalankan `docker compose -f compose.yml logs --tail=50 shipper`. HTTP 401 berarti ID/secret kedua VPS perlu disamakan; jika log tidak muncul, cek URL/firewall, ID challenge, port proxy, dan direktori log. Terapkan perubahan `.env` dengan `docker compose -f compose.yml up -d`.

Untuk menguji restart, hentikan shipper (`docker compose -f compose.yml stop shipper`), akses Web/TCP, lalu jalankan kembali (`docker compose -f compose.yml start shipper`). Log yang belum terkirim dibaca dari offset terakhir. Pertahankan `.data` selama pengujian. Event invalid dilewati tanpa karantina; timestamp masa depan dibatasi ke waktu penerimaan.

Setelah selesai, jalankan `docker compose -f compose.yml down`; direktori `.data` tetap tersimpan. Perilaku retry dan batasan pencatatan dijelaskan pada [MONITORING.md](MONITORING.md#pengiriman-dan-kendala).
