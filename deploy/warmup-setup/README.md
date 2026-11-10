# Setup Warm-up: 4 node + stress test

Panduan deploy cepat untuk tahap sekarang (bukan desain final 5-node yang ada di
`Challenge & Competition/ARSITEKTUR_INFRA_DAN_ANCAMAN.md`): host **semua warm-up** di
1 VM Proxmox + 1 Homelab, platform CTFd di Raspi5, dan LB+monitoring di VPS 2GB — lalu
kasih traffic (stress test) buat validasi jalur ujung-ke-ujung sebelum lanjut ke
rencana per-kategori yang lebih granular.

Yang butuh hosting dari 5 warm-up yang ada: **cuma 2** — `warmup_pwn_mona` (nc, beri
shell) dan `warmup_web_diluc` (web). 3 lainnya (`warmup_crypto_jean`,
`warmup_foren_qiqi`, `warmup_re_keqing`) murni attachment, tidak perlu di-deploy, cukup
upload filenya ke CTFd.

Urutan: **WireGuard dulu**, baru deploy soal (biar langsung bind ke IP tunnel, bukan
`127.0.0.1` atau `0.0.0.0`), baru CTFd, baru LB+monitoring, baru stress test.

Skema IP tunnel yang dipakai di panduan ini (ganti kalau mau, asal konsisten):

| Node | IP WireGuard |
|---|---|
| VPS-A (server wg) | `10.10.0.1` |
| Proxmox VM (mona) | `10.10.0.2` |
| Homelab (diluc) | `10.10.0.3` |
| Raspi5 (CTFd) | `10.10.0.4` |

---

## 0. WireGuard — 3 tunnel ke VPS-A

Di **VPS-A**, install WireGuard lalu generate key server dan simpan private key-nya
(`wg genkey | tee privatekey | wg pubkey > publickey`). Buat `/etc/wireguard/wg0.conf`:

```ini
[Interface]
PrivateKey = <PRIVATE_KEY_VPS_A>
Address = 10.10.0.1/24
ListenPort = 51820

[Peer]  # Proxmox VM (mona)
PublicKey = <PUBLIC_KEY_PROXMOX_VM>
AllowedIPs = 10.10.0.2/32

[Peer]  # Homelab (diluc)
PublicKey = <PUBLIC_KEY_HOMELAB>
AllowedIPs = 10.10.0.3/32

[Peer]  # Raspi5 (CTFd)
PublicKey = <PUBLIC_KEY_RASPI5>
AllowedIPs = 10.10.0.4/32
```

`wg-quick up wg0` lalu `systemctl enable wg-quick@wg0`.

Di **tiap 3 node lain** (Proxmox VM, Homelab, Raspi5), install WireGuard, generate
keypair sendiri, buat `wg0.conf` versi klien, contoh untuk Proxmox VM:

```ini
[Interface]
PrivateKey = <PRIVATE_KEY_PROXMOX_VM>
Address = 10.10.0.2/24

[Peer]  # VPS-A
PublicKey = <PUBLIC_KEY_VPS_A>
Endpoint = <IP_PUBLIK_VPS_A>:51820
AllowedIPs = 10.10.0.1/32
PersistentKeepalive = 25
```

Ulangi pola yang sama untuk Homelab (`Address = 10.10.0.3/24`) dan Raspi5
(`Address = 10.10.0.4/24`), tempel public key masing-masing ke `wg0.conf` VPS-A di atas.

Test: dari tiap node, `ping 10.10.0.1` harus kebalas. Dari VPS-A, `ping 10.10.0.2`,
`10.10.0.3`, `10.10.0.4` juga harus kebalas.

---

## 1. Proxmox — 1 VM untuk `warmup_pwn_mona`

Buat 1 VM (Ubuntu Server 22.04, misal 4 vCPU/4GB dari alokasi 16GB/16-core — sisanya
nganggur dulu sampai VM lain dibuat sesuai rencana final):

```bash
# Dari shell Proxmox host (ganti VMID, storage, bridge sesuai setup-mu)
qm create 201 --name warmup-pwn-mona --memory 4096 --cores 4 \
  --net0 virtio,bridge=vmbr0 --ostype l26
qm importdisk 201 ubuntu-22.04-server-cloudimg-amd64.img local-lvm
qm set 201 --scsihw virtio-scsi-pci --scsi0 local-lvm:vm-201-disk-0
qm set 201 --boot order=scsi0 --ide2 local-lvm:cloudinit
qm set 201 --ciuser ubuntu --sshkey ~/.ssh/id_rsa.pub
qm resize 201 scsi0 +10G
qm start 201
```

(Kalau belum punya template cloud-init, lebih gampang pakai Proxmox web UI: Create VM
→ pilih ISO Ubuntu Server 22.04 → alokasikan 4GB/4 core/10GB disk → install manual.)

Di dalam VM: install Docker, setup WireGuard (bagian 0), lalu:

```bash
# install docker
curl -fsSL https://get.docker.com | sh

# copy folder soal (dari laptop panitia, scp ke VM lewat IP sementara/console dulu
# sebelum WireGuard aktif, atau lewat IP WireGuard 10.10.0.2 setelah tunnel hidup)
scp -r "warmup_pwn_mona" ubuntu@<ip-vm>:~/
cd ~/warmup_pwn_mona
```

Edit `docker-compose.yml`: ganti baris port dari `127.0.0.1:10110:10110` menjadi
**IP WireGuard VM ini**, bukan `0.0.0.0` (supaya cuma bisa diakses lewat tunnel, bukan
dari LAN rumah/internet langsung):

```yaml
    ports:
      - "10.10.0.2:10110:10110"
```

```bash
docker compose up -d --build
docker compose logs -f   # pastikan socat listen tanpa error
nc 10.10.0.2 10110       # test dari VM sendiri
```

---

## 2. Homelab 8GB — `warmup_web_diluc`

Langsung di OS Homelab (bukan VM — sesuai keputusan "pure Docker host"):

```bash
curl -fsSL https://get.docker.com | sh   # kalau belum ada
# setup WireGuard (bagian 0) dulu, dapat IP 10.10.0.3
scp -r "warmup_web_diluc" <user>@<ip-homelab>:~/
cd ~/warmup_web_diluc
```

Edit `docker-compose.yml` sama seperti di atas:

```yaml
    ports:
      - "10.10.0.3:8090:80"
```

```bash
docker compose up -d --build
curl http://10.10.0.3:8090   # test dari Homelab sendiri, harus balas HTML Diluc
```

---

## 3. Raspi5 — CTFd (web competition) + DB + attachment

**Cek dulu kompatibilitas image ARM64 sebelum lanjut** — jangan asumsi:

```bash
docker manifest inspect ctfd/ctfd:3.8.8 | grep -A2 arm64
docker manifest inspect redis:4 | grep -A2 arm64
docker manifest inspect mariadb:10.11 | grep -A2 arm64
```

`redis:4` kemungkinan besar **tidak** punya build arm64 (tag itu sudah lama, pre
multi-arch). Kalau kosong, ganti image Redis di compose ke tag yang multi-arch, misal
`redis:7-alpine`. `mariadb` dan image resmi `ctfd/ctfd` versi baru biasanya sudah
multi-arch, tapi tetap cek — kalau `ctfd/ctfd:3.8.8` ternyata tidak ada arm64, build
image dari source CTFd langsung di Pi (`git clone` upstream CTFd lalu `docker build .`)
sebagai fallback.

Setelah dipastikan jalan:

```bash
# copy WebTecFest (atau minimal CTFd/, docker-compose.yml, .env.example)
scp -r WebTecFest <user>@<ip-raspi>:~/
cd ~/WebTecFest
cp .env.example .env
```

Edit `.env` — **jangan pakai kredensial default**:

```dotenv
CTFD_REVERSE_PROXY=true
```

`CTFD_REVERSE_PROXY=true` (bukan `false` seperti default dev) karena sekarang CTFd ada
di belakang reverse proxy VPS-A — supaya CTFd baca IP peserta yang benar dari header
`X-Forwarded-For`, bukan IP tunnel/VPS-A untuk semua orang (penting untuk korelasi
anti-cheat).

Edit `docker-compose.yml`:
- `MARIADB_ROOT_PASSWORD` / `MARIADB_PASSWORD` di service `db` → ganti dari `ctfd` ke
  password baru yang kuat.
- `DATABASE_URL` di service `ctfd` → samakan password-nya dengan yang baru:
  `mysql+pymysql://ctfd:<PASSWORD_BARU>@db/ctfd`.
- Port CTFd: `"8888:8000"` → `"10.10.0.4:8888:8000"` (bind ke IP WireGuard saja).

```bash
docker compose up -d
docker compose ps        # pastikan ctfd, db, cache semua healthy
curl http://10.10.0.4:8888   # test dari Raspi5 sendiri
```

Login admin pertama kali via browser di jaringan rumah dulu (sebelum publik lewat
VPS-A) untuk setup akun admin + ganti password default.

### 3a. Mode registrasi: peserta daftar sendiri, tim sudah dibuat panitia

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

## 4. VPS-A 2GB — Load Balancer + Monitoring

Install nginx:

```bash
apt install -y nginx
```

`/etc/nginx/nginx.conf` — tambah blok `stream` (di luar blok `http`, level top) untuk
proxy TCP `mona`, dan `http` → `server` block untuk CTFd + diluc:

```nginx
stream {
    server {
        listen 10110;
        proxy_pass 10.10.0.2:10110;
    }
}

http {
    server {
        listen 80;
        server_name _;

        location / {
            proxy_pass http://10.10.0.4:8888;
            proxy_set_header Host $host;
            proxy_set_header X-Forwarded-For $remote_addr;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }

    server {
        listen 8090;
        server_name _;

        location / {
            proxy_pass http://10.10.0.3:8090;
            proxy_set_header Host $host;
            proxy_set_header X-Forwarded-For $remote_addr;
        }
    }
}
```

```bash
nginx -t && systemctl reload nginx
```

Jalankan `uptime-watch` (sudah ada di `WebTecFest/deploy/uptime-watch`) untuk pantau
ketiga service lewat IP WireGuard (konsisten — ini juga sekaligus validasi tunnel
hidup):

```bash
cd WebTecFest/deploy/uptime-watch
cp .env.example .env   # isi DISCORD_WEBHOOK_URL
cp targets.json.example targets.json
```

Isi `targets.json`:

```json
[
  {"name": "CTFd Platform", "kind": "http", "host": "10.10.0.4", "port": 8888},
  {"name": "Diluc (Web warmup)", "kind": "http", "host": "10.10.0.3", "port": 8090},
  {"name": "Mona (Pwn warmup)", "kind": "tcp", "host": "10.10.0.2", "port": 10110}
]
```

```bash
docker compose up -d
```

---

## 5. Stress test — kasih traffic lewat VPS-A (bukan langsung ke backend)

Pakai `stress_test.py` di folder ini — stdlib Python saja, jalan dari mana saja yang
bisa akses IP publik VPS-A (laptop panitia juga bisa). Ini sekaligus tes jalur
lengkap: nginx LB → WireGuard tunnel → backend.

```bash
cd WebTecFest/deploy/warmup-setup
cp .env.example .env   # isi IP publik VPS-A
python3 stress_test.py
```

Lihat `stress_test.py` untuk parameter (`-c` concurrency, `-d` durasi). Mulai dari
concurrency kecil (10-20) dulu sebelum naik — tujuan sekarang validasi jalur jalan,
bukan uji batas (itu nanti bagian dari 3 serangan di `ARSITEKTUR_INFRA_DAN_ANCAMAN.md`
bagian 9, yang sengaja uji kondisi *belum di-harden* dulu).

**Yang perlu diperhatikan saat baca hasil:**
- CTFd & Diluc: cek success rate dan latency — kalau success rate anjlok di
  concurrency rendah, cek `nginx error.log` dan resource VM/container (`docker stats`).
- Mona: compose-nya sudah set `pids_limit: 100` — pantau apakah banyak koneksi
  bersamaan bikin `fork` gagal diam-diam (cek `docker compose logs mona`), itu tanda
  limit kena, bukan bug.
