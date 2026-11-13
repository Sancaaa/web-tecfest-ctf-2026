# Setup Warm-up: 4 node + stress test

Panduan deploy cepat untuk tahap sekarang (bukan desain final 4-node hari-H yang ada di
`Challenge & Competition/ARSITEKTUR_INFRA_DAN_ANCAMAN.md`): host **semua warm-up** di
Homelab 8GB, platform CTFd di Raspi5, dan LB+monitoring di VPS 2GB — lalu kasih
traffic (stress test) buat validasi jalur ujung-ke-ujung sebelum lanjut ke rencana
hari-H yang lebih granular (Proxmox 16GB belum dipakai sekarang).

Jaringan antar node pakai **Tailscale pribadi** (bukan WireGuard manual) — semua node
sudah satu tailnet, tinggal pakai IP tailnet yang sudah ada, tidak perlu generate
keypair/exchange config apa pun.

Akses publik dibungkus domain **`tecfest.site`** lewat Cloudflare:
- `warmup.tecfest.site` — platform CTFd warm-up (proxied Cloudflare, dapat WAF+DDoS shield)
- `competition.tecfest.site` — platform CTFd hari-H (disiapkan sekarang, dipakai nanti)
- `chall.tecfest.site` — satu hostname untuk **semua** soal yang butuh service, format
  `host:port` ala picoCTF (`http://chall.tecfest.site:50111/`, `nc chall.tecfest.site 40111`).
  Port-nya bukan sembarang angka — ikut skema 5 digit tetap (`K CC W I`: kategori,
  slot A-F, warm-up/resmi, instance) yang dipakai juga buat hari-H, lihat bagian 4.
  **DNS only** (bukan proxied) karena Cloudflare tidak bisa meneruskan TCP mentah atau
  port custom lewat proxy-nya.

Yang butuh hosting dari 5 warm-up yang ada: **cuma 2** — `warmup_pwn_mona` (nc, beri
shell) dan `warmup_web_diluc` (web). 3 lainnya (`warmup_crypto_jean`,
`warmup_foren_qiqi`, `warmup_re_keqing`) murni attachment, tidak perlu di-deploy, cukup
upload filenya ke CTFd.

Node dan peran untuk tahap warm-up ini (IP Tailscale — aman dicatat di sini, cuma
kebaca sesama tailnet):

| Node | IP Tailscale | Peran sekarang (warm-up) |
|---|---|---|
| Raspi5 | `100.125.149.124` | CTFd (web platform) + DB + attachment |
| VPS 2GB | `100.110.175.56` | Load balancer (nginx) + monitoring — **ini juga yang pegang IP publik** |
| Homelab 8GB | `100.105.142.39` | Docker host — jalankan `warmup_pwn_mona` + `warmup_web_diluc` |
| Proxmox 16GB | `100.97.230.65` | **Belum dipakai.** Disiapkan khusus hari-H (VM per segmentasi — lihat `ARSITEKTUR_INFRA_DAN_ANCAMAN.md`) |

Urutan: **pastikan Tailscale hidup dulu**, siapkan repo GitHub privat + deploy key
(bagian 0b — ganti `scp` manual), baru deploy soal di Homelab, baru CTFd di Raspi5,
baru LB+monitoring+Cloudflare di VPS 2GB, baru stress test.

---

## 0. Tailscale — pastikan 4 node satu tailnet

Karena jaringannya sudah pakai tailnet pribadi (bukan WireGuard manual), langkah ini
cuma verifikasi, bukan setup dari nol:

```bash
tailscale status   # jalankan di tiap 4 node, pastikan status "active"/"idle", bukan "offline"
```

Dari **VPS 2GB**, pastikan bisa lihat & ping ketiga node lain lewat IP tailnet di atas:

```bash
ping 100.125.149.124   # Raspi5
ping 100.105.142.39    # Homelab 8GB
ping 100.97.230.65     # Proxmox 16GB (sekalian cek walau belum dipakai)
```

Kalau ada yang tidak kebalas, cek ACL tailnet di admin console Tailscale (mungkin
default-deny antar device belum diizinkan) sebelum lanjut — ini satu-satunya hal yang
bisa bikin langkah berikutnya gagal karena jaringan, bukan karena compose/nginx.

---

## 0b. Repo GitHub privat — ganti `scp` dengan `git clone`/`git pull`

Daripada `scp` manual tiap kali ada perubahan folder soal/platform, pakai **repo
privat GitHub** (punya pribadi Sanca, bukan repo bersama tim) + **deploy key
read-only** per node. Lebih bersih: histori perubahan jelas, tidak perlu buka akses
scp/ssh password-based cuma buat transfer file, dan update berikutnya cukup
`git pull` — tidak perlu scp ulang seluruh folder.

**Cuma 2 repo privat total** — satu buat platform, satu buat **semua** soal (satu
folder per soal di dalamnya, bukan satu repo per soal):
- `Sancaaa/web-tecfest-ctf-2026` — isi `WebTecFest/` (kode CTFd custom theme+plugin).
- `Sancaaa/chall-tecfest-ctf-2026` — isi semua folder soal yang perlu di-deploy,
  tiap soal satu subfolder (`warmup_pwn_mona/`, `warmup_web_diluc/`, nanti soal
  A–F hari-H nambah di repo yang sama).

Repo-repo ini **private** tapi murni dokumentasi/deploy pribadi — karena cuma Sanca
yang akses dan jadi author/problem-setter, **tidak perlu** exclude flag/solusi lewat
`.gitignore`, upload saja isi foldernya apa adanya (flag + `solve.py` ikut, boleh
dicommit). Ini kebijakan Sanca sendiri sebagai pemegang tunggal repo — bukan
pengecualian aturan `CLAUDE.md` yang berlaku untuk tempat yang bisa dibaca peserta.
Niatnya repo ini juga jadi arsip yang **diwariskan ke generasi TecArt selanjutnya**
setelah event selesai (referensi desain soal + cara deploy), bukan cuma dipakai
sekali lalu dibuang. Soal resmi hari-H (A–F) nanti nambah sebagai subfolder baru di
`tecfest-challenges` yang sama — bukan repo baru per soal.

Dengan cuma 2 repo, tiap node cuma pernah butuh **satu** repo, bukan dua — jadi
tidak ada node yang butuh lebih dari 1 deploy key:
- **VPS 2GB + Raspi5** → cuma `tecfest-platform` (CTFd + uptime-watch, keduanya
  bagian dari `WebTecFest/`).
- **Homelab 8GB + Proxmox 16GB** → cuma `tecfest-challenges`.

**Penting (beda dari SSH key biasa): satu deploy key GitHub cuma boleh nempel di
SATU repo, titik** — coba daftarkan public key yang sama ke repo kedua bakal kena
error `Key is already in use`. Jadi **satu keypair per node, bukan satu keypair
dipakai ulang lintas repo atau lintas node** — walau 2 node kebetulan butuh repo
yang sama (misal Raspi5 & VPS 2GB, keduanya ke `tecfest-platform`), masing-masing
tetap generate keypair sendiri-sendiri, lalu didaftarkan sebagai 2 entri Deploy Key
yang berbeda di repo itu (GitHub boleh punya banyak deploy key per repo, cuma satu
public key yang sama ini yang tidak boleh dipakai ulang di repo lain):

```bash
# di tiap node (Homelab, Raspi5, VPS 2GB, nanti tiap VM Proxmox) -- sekali saja,
# 1 keypair BARU per node, jangan copy keypair dari node lain
ssh-keygen -t ed25519 -C "<nama-node>-deploy" -f ~/.ssh/tecfest_deploy -N ""
cat ~/.ssh/tecfest_deploy.pub
# copy output-nya, lalu daftarkan sebagai Deploy Key di SATU repo yang node ini
# perlu (tecfest-platform ATAU tecfest-challenges, bukan dua-duanya):
# repo -> Settings -> Deploy keys -> Add deploy key -> paste
# -> JANGAN cek "Allow write access"

cat >> ~/.ssh/config <<'EOF'
Host github.com
  IdentityFile ~/.ssh/tecfest_deploy
  IdentitiesOnly yes
EOF
chmod 600 ~/.ssh/config
```

Clone sekali per node yang butuh. Karena `tecfest-challenges` isinya **semua** soal
jadi satu repo (termasuk flag/solusi semua kategori), node yang cuma perlu
sebagian — terutama **Proxmox 16GB nanti** (VM yang sengaja dikasih lubang
shell/RCE buat soal Pwn/Web) — sebaiknya pakai **sparse + partial checkout**, biar
kalau VM itu ke-pwn beneran, yang kebaca cuma folder soal yang memang ada di situ,
bukan ikut ke-download flag semua soal lain:

```bash
# Homelab (warm-up): cukup 2 folder dulu
git clone --filter=blob:none --no-checkout git@github.com:Sancaaa/chall-tecfest-ctf-2026.git ~/tecfest-challenges
cd ~/tecfest-challenges
git sparse-checkout init --cone
git sparse-checkout set warmup_pwn_mona warmup_web_diluc
git checkout main

# Raspi5 -- platform, repo terpisah, full clone (cuma 1 soal: tidak ada "soal lain" buat diisolasi)
git clone git@github.com:Sancaaa/web-tecfest-ctf-2026.git ~/tecfest-platform
```

Update berikutnya (ganti isi soal/platform): edit lokal → commit → push dari laptop
Sanca, lalu di node yang perlu: `git pull` di folder repo itu, baru
`docker compose up -d --build`. Buat nambah folder baru ke sparse-checkout yang
sudah ada (misal pas hari-H): `git sparse-checkout add <folder_baru>`.

**(Catatan: bagian ini baru dokumentasi pola kerja — belum dieksekusi sekarang, repo
dan commit-nya Sanca yang bikin/jalanin sendiri.)**

---

## 1. Homelab 8GB — `warmup_pwn_mona` + `warmup_web_diluc`

Langsung di OS Homelab (plain Docker, bukan VM):

```bash
curl -fsSL https://get.docker.com | sh   # kalau belum ada
# repo chall sudah di-clone di bagian 0b -> ~/tecfest-challenges
cd ~/tecfest-challenges && git pull
```

Di Homelab, edit `docker-compose.yml` masing-masing — ganti baris port dari
`127.0.0.1:...` jadi **IP Tailscale Homelab sendiri** (bukan `0.0.0.0`, supaya cuma
bisa diakses lewat tailnet/lewat VPS-A, bukan langsung dari LAN rumah/internet):

Port host-side-nya pakai skema 5 digit (bagian 4), **bukan** port asli di compose
soal — port internal container (sisi kanan `:`) tidak perlu diubah, cuma sisi kiri
(host) yang disesuaikan ke skema:

```yaml
# warmup_pwn_mona/docker-compose.yml -- kategori 4 (Pwn), slot 01, digit-4=1 (warm-up) -> 40111
    ports:
      - "100.105.142.39:40111:10110"
```

```yaml
# warmup_web_diluc/docker-compose.yml -- kategori 5 (Web), slot 01, digit-4=1 (warm-up) -> 50111
    ports:
      - "100.105.142.39:50111:80"
```

```bash
cd ~/tecfest-challenges/warmup_pwn_mona   && docker compose up -d --build
cd ~/tecfest-challenges/warmup_web_diluc  && docker compose up -d --build

nc 100.105.142.39 40111        # test dari Homelab sendiri
curl http://100.105.142.39:50111   # harus balas HTML Diluc
```

---

## 2. Raspi5 — CTFd (web competition) + DB + attachment

**Sudah diverifikasi arm64** langsung di Raspi5 (`docker manifest inspect ctfd/ctfd:3.8.8`,
`redis:4`, `mariadb:10.11` — ketiganya punya manifest `arm64`) — tidak perlu ganti image
apa pun, langsung lanjut pakai versi yang ada di `docker-compose.yml`.

```bash
# dokumentasi command yang sudah dijalankan untuk verifikasi (tidak perlu diulang):
docker manifest inspect ctfd/ctfd:3.8.8 | grep -A2 arm64
docker manifest inspect redis:4 | grep -A2 arm64
docker manifest inspect mariadb:10.11 | grep -A2 arm64
```

Lanjut:

```bash
# repo sudah di-clone di bagian 0b -> ~/tecfest-platform
cd ~/tecfest-platform && git pull
cp .env.example .env
```

Edit `.env` — **jangan pakai kredensial default**:

```dotenv
CTFD_REVERSE_PROXY=true
```

`CTFD_REVERSE_PROXY=true` (bukan `false` seperti default dev) karena sekarang CTFd ada
di belakang reverse proxy VPS 2GB — supaya CTFd baca IP peserta yang benar dari header
`X-Forwarded-For`, bukan IP VPS/tailnet untuk semua orang (penting untuk korelasi
anti-cheat).

Edit `docker-compose.yml`:
- `MARIADB_ROOT_PASSWORD` / `MARIADB_PASSWORD` di service `db` → ganti dari `ctfd` ke
  password baru yang kuat.
- `DATABASE_URL` di service `ctfd` → samakan password-nya dengan yang baru:
  `mysql+pymysql://ctfd:<PASSWORD_BARU>@db/ctfd`.
- Port CTFd: `"8888:8000"` → `"100.125.149.124:8888:8000"` (bind ke IP Tailscale saja).

```bash
docker compose up -d
docker compose ps        # pastikan ctfd, db, cache semua healthy
curl http://100.125.149.124:8888   # test dari Raspi5 sendiri
```

Login admin pertama kali via browser di jaringan rumah/tailnet dulu (sebelum publik
lewat `warmup.tecfest.site`) untuk setup akun admin + ganti password default.

Setelah CTFd hidup, upload 3 soal attachment-only warm-up langsung lewat Admin Panel
(tidak perlu deploy container): `warmup_crypto_jean`, `warmup_foren_qiqi`,
`warmup_re_keqing`.

### 2a. Mode registrasi: peserta daftar sendiri, tim sudah dibuat panitia

Alurnya: **peserta registrasi akun sendiri** (standar), tapi **tim sudah dibuat
panitia duluan** — peserta tidak boleh bikin tim baru, cuma join tim yang sudah ada.

Saat setup wizard pertama kali (atau di **Admin Panel → Config → General**), pastikan
**User Mode = Teams**. Lalu di **Admin Panel → Config → Accounts**, set:

```
Team Creation = Disabled
```

Dengan ini, endpoint `/teams/new` otomatis ditolak CTFd (403 "Team creation is
currently disabled. Please join an existing team.") — jadi peserta yang baru
registrasi hanya dapat tombol **Join Team**, tombol **Create Team** tidak akan
berfungsi walau masih tampil di halaman.

Sebelum peserta mulai daftar, panitia bikin tim-tim-nya duluan lewat
**Admin Panel → Teams → New Team** (isi nama tim + password tim) — satu per tim yang
sudah terdaftar dari data pendaftaran. Kalau jumlah timnya banyak dan bikin manual
kerasa lama, bisa di-skrip lewat CTFd REST API (`POST /api/v1/teams`, butuh admin API
token dari **Settings → Access Tokens**) dari daftar nama tim yang sudah ada.

Alur peserta: registrasi akun individu seperti biasa di `/register` → diarahkan ke
halaman "Join or Create Team" → klik **Join Team** → masukkan **nama tim + password
tim** yang panitia bagikan ke tim tersebut lewat jalur privat (WA group/email per tim,
**bukan** dicantumkan di deskripsi soal atau halaman publik manapun — password tim
setara kredensial, perlakukan sama seperti flag: jangan bocor ke peserta lain).

---

## 3. VPS 2GB — Load Balancer (nginx) + Monitoring

VPS 2GB ini yang pegang **IP publik** (satu-satunya titik yang internet bisa tembak
langsung) — nginx-nya listen di IP publik, lalu proxy ke backend lewat IP Tailscale.

Install nginx — **wajib `nginx-full` (atau `nginx-extras`), bukan paket `nginx`
polos**: default `apt install nginx` di Ubuntu/Debian narik `nginx-core`, yang
**tidak** dikompilasi dengan module `stream` (buat proxy TCP mentah, dipakai Mona
dan nanti semua soal Pwn hari-H) — nginx bakal gagal start dengan error
`unknown directive "stream"` kalau pakai `nginx-core`:

```bash
apt install -y nginx-full
```

(apt otomatis ganti dari `nginx-core` kalau itu yang sudah terlanjur terinstall —
dua paket itu saling conflict jadi tidak perlu uninstall manual dulu)

`/etc/nginx/nginx.conf` — blok `stream` (level top, di luar `http`) untuk proxy TCP
`mona`, dan blok `http` buat CTFd (lewat `warmup.tecfest.site`) + diluc (lewat
`chall.tecfest.site:50111`):

```nginx
stream {
    server {
        listen 40111;                      # chall.tecfest.site:40111 (Mona, kategori 4 slot 01, digit-4=1/warm-up)
        proxy_pass 100.105.142.39:40111;
    }
}

http {
    server {
        listen 80;
        server_name warmup.tecfest.site;   # platform CTFd, lewat Cloudflare proxied

        location / {
            proxy_pass http://100.125.149.124:8888;
            proxy_set_header Host $host;
            proxy_set_header X-Forwarded-For $remote_addr;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }

    server {
        listen 50111;
        server_name chall.tecfest.site;    # Diluc, kategori 5 slot 01, digit-4=1/warm-up -> chall.tecfest.site:50111

        location / {
            proxy_pass http://100.105.142.39:50111;
            proxy_set_header Host $host;
            proxy_set_header X-Forwarded-For $remote_addr;
        }
    }
}
```

```bash
nginx -t && systemctl reload nginx
```

Jalankan `uptime-watch` (sudah ada di `tecfest-platform/deploy/uptime-watch`) untuk
pantau ketiga service lewat IP Tailscale (konsisten — ini juga sekaligus validasi
tailnet hidup). VPS 2GB juga butuh repo platform — setup deploy key seperti bagian
0b, lalu:

```bash
git clone git@github.com:Sancaaa/web-tecfest-ctf-2026.git ~/tecfest-platform
cd ~/tecfest-platform/deploy/uptime-watch
cp .env.example .env   # isi DISCORD_WEBHOOK_URL
cp targets.json.example targets.json
```

Isi `targets.json`:

```json
[
  {"name": "CTFd Platform", "kind": "http", "host": "100.125.149.124", "port": 8888},
  {"name": "Diluc (Web warmup)", "kind": "http", "host": "100.105.142.39", "port": 50111},
  {"name": "Mona (Pwn warmup)", "kind": "tcp", "host": "100.105.142.39", "port": 40111}
]
```

```bash
docker compose up -d
```

---

## 4. Cloudflare — 3 DNS record di `tecfest.site`

Semua target record di bawah pakai **IP publik VPS 2GB** (bukan IP Tailscale — IP
Tailscale cuma kebaca sesama tailnet, peserta di internet publik butuh IP publik yang
beneran dipasang di NIC VPS-nya). Cek dulu IP publik VPS-nya kalau belum hafal:

```bash
curl -4 ifconfig.me   # jalankan di VPS 2GB sendiri
```

**Langkah di dashboard Cloudflare** (`dash.cloudflare.com` → pilih zone `tecfest.site`):

1. Buka tab **DNS** → **Records** → klik **Add record**.
2. Record pertama — `warmup`:
   - Type: `A`
   - Name: `warmup`
   - IPv4 address: *(IP publik VPS 2GB dari `curl ifconfig.me` di atas)*
   - Proxy status: **Proxied** (klik ikon awan sampai **oranye**)
   - TTL: `Auto`
   - Klik **Save**.
3. Ulangi **Add record** buat `competition` — sama persis (Type A, IP publik VPS yang
   sama, **Proxied**/oranye), cuma Name-nya `competition`.
4. Ulangi sekali lagi buat `chall` — Type A, IP publik VPS yang sama, tapi Proxy
   status-nya **DNS only** (klik ikon awan sampai **abu-abu**, BUKAN oranye — ini yang
   paling sering kelewat, lihat alasannya di bawah).
5. Hasil akhirnya 3 baris di tabel DNS:

| Record (A) | Target | Proxy status | Kegunaan |
|---|---|---|---|
| `warmup.tecfest.site` | IP publik VPS 2GB | **Proxied** (orange cloud) | platform CTFd warm-up — dapat WAF + DDoS shield Cloudflare |
| `competition.tecfest.site` | IP publik VPS 2GB | **Proxied** (orange cloud) | platform CTFd hari-H — **2 instance CTFd beda port di Raspi5 (8888 warm-up, 8889 kompetisi), diarahkan lewat nginx VPS, bukan lewat record DNS terpisah** (lihat `competition-setup/README.md` bagian 5) |
| `chall.tecfest.site` | IP publik VPS 2GB | **DNS only** (grey cloud) | semua soal yang butuh service, format `host:port` |

6. Verifikasi propagasi (boleh dari laptop mana saja, tunggu 1-2 menit kalau belum
   kebaca):

```bash
dig +short warmup.tecfest.site        # harus balas IP Cloudflare (bukan IP VPS asli, karena proxied)
dig +short chall.tecfest.site         # harus balas IP VPS asli langsung (karena DNS only)
```

**Kenapa `chall.tecfest.site` harus DNS only**: Cloudflare proxy (orange cloud) cuma
meneruskan HTTP(S) di daftar port terbatas (`80/443/8080/...`) dan sama sekali tidak
bisa meneruskan TCP mentah (`nc`) tanpa add-on berbayar (Spectrum). Kalau record ini
ikut di-proxy, `nc chall.tecfest.site 40111` dan `http://chall.tecfest.site:50111/`
bakal ditolak di level Cloudflare, tidak akan sampai ke VPS. DNS only berarti request
langsung ke IP VPS tanpa lewat proxy Cloudflare — port bebas berapa pun, persis pola
soal picoCTF (`chatelaine.cylabacademy.net:34915`).

**Skema port 5 digit (`K CC W I`)** dipakai supaya nomor port tiap soal konsisten dan
tidak bentrok, dari sekarang sampai hari-H:

| Digit | Arti |
|---|---|
| ke-1 (`K`) | Nomor kategori, 1–6, direserve permanen walau kategori itu belum punya service |
| ke-2–3 (`CC`) | Slot soal A–F (`01`–`06`) — slot yang **sama** dipakai baik oleh soal resmi hari-H maupun versi warm-up-nya |
| ke-4 (`W`) | **`0`** = soal resmi hari-H, **`1`** = warm-up/latihan — ini yang membedakan dari soal resmi di slot sama, bukan slot terpisah |
| ke-5 (`I`) | Instance — `1` default, `2` buat mirror/duplicate hari-H (belum dipakai sekarang) |

Kategori 1=Cryptography, 2=Forensic, 3=Reverse Engineering, 4=Binary Exploitation
(Pwn), 5=Web Exploitation, 6=Miscellaneous. Detail +
tabel reservasi penuh ada di `ARSITEKTUR_INFRA_DAN_ANCAMAN.md` bagian 3a. Port yang
sudah terpakai untuk warm-up: Mona = `40111` (kategori 4, slot 01, digit-4=1), Diluc =
`50111` (kategori 5, slot 01, digit-4=1) — slot `01` dipakai sebagai placeholder karena
Mona/Diluc belum terikat ke huruf A–F resmi tertentu. Soal resmi hari-H di slot yang
sama pakai digit-4=`0` (misal Binary Exploitation A/Nilou = `40101`) sehingga tidak
collide walau kategori+slot identik. Port soal hari-H (A–F resmi) lengkap ada di
`WebTecFest/deploy/competition-setup/README.md`.

Konsekuensinya: `chall.tecfest.site` **tidak** dapat WAF/DDoS shield Cloudflare (ini
yang diuji sengaja di serangan #3 `ARSITEKTUR_INFRA_DAN_ANCAMAN.md` bagian 9 — stress
test di dokumen ini juga validasi jalur yang sama, cuma versi belum-di-attack).

Untuk SSL `warmup.tecfest.site` / `competition.tecfest.site`: set **SSL/TLS mode ke
Flexible** di dashboard Cloudflare — Cloudflare yang pegang cert publik di sisi
browser, nginx di VPS 2GB cukup HTTP plain di baliknya (lihat config nginx bagian 3,
`listen 80` tanpa cert). Nol cert management manual untuk tahap warm-up ini.

**Langkahnya**: tab **SSL/TLS** → **Overview** → di bagian "Encryption mode", klik
pilih **Flexible** (bukan Off/Flexible-default-nya mungkin sudah "Full" tergantung
zone baru atau lama — pastikan ke Flexible). Tidak perlu tombol Save terpisah,
langsung aktif begitu dipilih.

`chall.tecfest.site` otomatis tidak dapat cert Cloudflare (karena DNS only) — untuk
warm-up ini dibiarkan HTTP polos saja (sama seperti contoh picoCTF di atas), wajar di
soal CTF jeopardy.

---

## 5. Stress test — kasih traffic lewat domain publik

Pakai `stress_test.py` di folder ini — stdlib Python saja, jalan dari mana saja yang
bisa resolve `tecfest.site` (laptop panitia juga bisa). Ini sekaligus tes jalur
lengkap: Cloudflare/DNS → nginx LB → tailnet → backend.

```bash
cd tecfest-platform/deploy/warmup-setup
cp .env.example .env   # isi sesuai domain (lihat .env.example)
python3 stress_test.py
```

Lihat `stress_test.py` untuk parameter (`-c` concurrency, `-d` durasi). Mulai dari
concurrency kecil (10-20) dulu sebelum naik — tujuan sekarang validasi jalur jalan,
bukan uji batas (itu nanti bagian dari 3 serangan di `ARSITEKTUR_INFRA_DAN_ANCAMAN.md`
bagian 9, yang sengaja uji kondisi *belum di-harden* dulu).

**Yang perlu diperhatikan saat baca hasil:**
- CTFd & Diluc: cek success rate dan latency — kalau success rate anjlok di
  concurrency rendah, cek `nginx error.log` dan resource VM/container (`docker stats`
  di Homelab/Raspi5).
- Mona: compose-nya sudah set `pids_limit: 100` — pantau apakah banyak koneksi
  bersamaan bikin `fork` gagal diam-diam (cek `docker compose logs mona` di Homelab),
  itu tanda limit kena, bukan bug.
