# Setup Hari-H: Proxmox 16GB + deploy penuh + port lengkap

Lanjutan dari `WebTecFest/deploy/warmup-setup/README.md` — dokumen itu tetap jadi
rujukan buat Tailscale, Raspi5 (CTFd+mode tim), VPS 2GB (LB+monitoring), dan
Cloudflare (3 DNS record + skema port 5 digit). Dokumen ini isinya **cuma bagian yang
beda/baru buat hari-H**: node ke-5 (Proxmox 16GB) yang belum dipakai saat warm-up,
plus perluasan Homelab 8GB dan VPS 2GB dari 2 service jadi ~20 service.

Yang beda dari warm-up:
- **Proxmox 16GB aktif** — 3 VM buat semua soal yang memberi shell/RCE.
- **Homelab 8GB** nambah dari 2 container (Mona, Diluc) jadi semua soal non-shell
  (~14 service: Crypto A–F, Forensic E, Misc C/E, Web B/C/E/F).
- **Semua port pakai digit ke-4 = `0`** (resmi hari-H), beda dari warm-up yang
  digit ke-4 = `1` — slot `01`–`06`-nya sendiri sama persis, lihat bagian 1.
- **`competition.tecfest.site` jalan di instance CTFd baru**, port `8889`, paralel
  dengan warm-up di `8888` (bukan reuse+reset) — lihat bagian 5.
- **Deploy tetap lewat repo GitHub privat** (bukan `scp` ulang) — pola dan setup
  deploy key ada di `warmup-setup/README.md` bagian 0b: **cuma 2 repo total**
  (`Sancaaa/web-tecfest-ctf-2026` + `Sancaaa/chall-tecfest-ctf-2026`, satu folder per
  soal di dalamnya, bukan monorepo-per-soal). Soal A–F hari-H nambah sebagai subfolder
  baru di repo chall yang sama begitu mulai di-deploy.

---

## 1. Port lengkap — skema `K CC W I`

Kategori: **1=Cryptography, 2=Forensic, 3=Reverse Engineering, 4=Binary Exploitation
(Pwn), 5=Web Exploitation, 6=Miscellaneous**. Slot `01`–`06` = A–F. Digit ke-4 = `0`
karena semua ini soal resmi hari-H (bedanya cuma vs digit ke-4 `1` punya warm-up —
lihat `warmup-setup/README.md` bagian 4). Instance `1` = default. Soal yang murni
attachment (tanpa service) **tidak dapat port** — tetap diupload langsung ke CTFd,
tidak perlu baris di nginx.

| Kategori | Soal | Slot | Port | Node |
|---|---|---|---|---|
| Cryptography | A | 01 | `10101` | Homelab 8GB |
| Cryptography | B | 02 | `10201` | Homelab 8GB |
| Cryptography | C | 03 | `10301` | Homelab 8GB |
| Cryptography | D | 04 | `10401` | Homelab 8GB |
| Cryptography | E (Nahida) | 05 | `10501` | Homelab 8GB |
| Cryptography | F (Ronova) | 06 | `10601` | Homelab 8GB |
| Forensic | E (disk forensic) | 05 | `20501` | Homelab 8GB |
| Forensic | *(slot nc kedua, belum pasti — C/D/F)* | — | **reserve dulu, isi kalau sudah fix** | Homelab 8GB |
| Reverse Engineering | — | — | *(semua attachment, tak ada port)* | — |
| Binary Exploitation | A (Nilou) | 01 | `40101` | Proxmox 16GB — VM-PWN |
| Binary Exploitation | B | 02 | `40201` | Proxmox 16GB — VM-PWN |
| Binary Exploitation | C (Furina) | 03 | `40301` | Proxmox 16GB — VM-PWN |
| Binary Exploitation | D (Sandrone) | 04 | `40401` | Proxmox 16GB — VM-PWN |
| Binary Exploitation | E (Istaroth) | 05 | `40501` | Proxmox 16GB — VM-PWN |
| Binary Exploitation | F (Columbina) | 06 | `40601` | Proxmox 16GB — VM-PWN |
| Web Exploitation | A (upload→RCE) | 01 | `50101` | Proxmox 16GB — VM-RCE-2 |
| Web Exploitation | B (session forgery) | 02 | `50201` | Homelab 8GB |
| Web Exploitation | C (SSRF) | 03 | `50301` | Homelab 8GB |
| Web Exploitation | D (Rahade, privesc root) | 04 | `50401` | Proxmox 16GB — VM-RCE |
| Web Exploitation | E (Persona Overload) | 05 | `50501` | Homelab 8GB |
| Web Exploitation | F | 06 | `50601` | Homelab 8GB |
| Miscellaneous | C (Asmoday) | 03 | `60301` | Homelab 8GB |
| Miscellaneous | E (Poker) | 05 | `60501` | Homelab 8GB |

Port warm-up (`40111` Mona, `50111` Diluc — slot `01`, digit ke-4 `1`) **tidak
bentrok** dengan tabel ini: slotnya sama (`01`) dengan Binary Exploitation A/Nilou
(`40101`) dan Web Exploitation A (`50101`), tapi digit ke-4 beda (`1` vs `0`) — aman
dipakai ulang kapan pun, termasuk kalau warm-up masih hidup bersamaan sebentar
dengan hari-H.

---

## 2. Proxmox 16GB — 3 VM

Pembagian RAM/core (total 16/16, sisa 1GB/1core buat overhead host Proxmox sendiri):

| VM | Isi | RAM/core | Alasan |
|---|---|---|---|
| **VM-PWN** | 6 soal Binary Exploitation (A–F) via `socat ...,fork` | 8 GB / 8 core | Paling banyak service (6), tiap koneksi = proses baru |
| **VM-RCE-2** | Web A (upload → RCE) | 3 GB / 3 core | 1 soal, risiko RCE tapi ringan resource |
| **VM-RCE** | Web D (lab Rahade, RCE → privesc root) | 4 GB / 4 core | Paling destruktif/kompleks, butuh headroom buat reset/snapshot |

Buat tiap VM (ganti `201`/`202`/`203`, storage, bridge sesuai setup Proxmox-mu — contoh VM-PWN):

```bash
qm create 201 --name vm-pwn --memory 8192 --cores 8 \
  --net0 virtio,bridge=vmbr0 --ostype l26
qm importdisk 201 ubuntu-22.04-server-cloudimg-amd64.img local-lvm
qm set 201 --scsihw virtio-scsi-pci --scsi0 local-lvm:vm-201-disk-0
qm set 201 --boot order=scsi0 --ide2 local-lvm:cloudinit
qm set 201 --ciuser ubuntu --sshkey ~/.ssh/id_rsa.pub
qm resize 201 scsi0 +20G
qm start 201
```

Ulangi pola yang sama untuk VM-RCE-2 (`202`, 3GB/3core) dan VM-RCE (`203`, 4GB/4core).
(Kalau lebih gampang, pakai Proxmox web UI: Create VM → ISO Ubuntu Server 22.04 →
alokasikan RAM/core/disk sesuai tabel → install manual.)

**Di dalam tiap VM:**

```bash
curl -fsSL https://get.docker.com | sh
curl -fsSL https://tailscale.com/install.sh | sh
tailscale up   # login pakai akun tailnet yang sama, catat IP tailnet yang didapat
tailscale ip -4   # cek IP-nya, dipakai di nginx VPS-A bagian 4
```

Deploy soal di tiap VM (sesuaikan tiap folder soal punya `Dockerfile`+`docker-compose.yml`
sendiri — **cek dulu folder `pwn_*`/`rahade` sebelum deploy, belum semua diverifikasi
siap-deploy session ini**). Repo clone pakai pola deploy key + **sparse-checkout**
di `warmup-setup/README.md` bagian 0b — tetap repo `tecfest-challenges` yang sama
(bukan repo baru per VM), tapi tiap VM cuma checkout folder soal yang memang
dijalankan di situ, supaya kalau salah satu VM ke-pwn beneran, yang kebaca cuma
folder soal yang ada di VM itu:

```bash
# di VM-PWN, setelah deploy key VM ini didaftarkan di chall-tecfest-ctf-2026:
git clone --filter=blob:none --no-checkout git@github.com:Sancaaa/chall-tecfest-ctf-2026.git ~/tecfest-challenges
cd ~/tecfest-challenges
git sparse-checkout init --cone
git sparse-checkout set pwn_mavuika pwn_ei pwn_furina pwn_istaroth pwn_sandrone pwn_columbina
git checkout main
# tiap folder: edit port host di docker-compose.yml ke port skema (tabel bagian 1), lalu
cd pwn_mavuika    && docker compose up -d --build && cd ..
cd pwn_ei         && docker compose up -d --build && cd ..
cd pwn_furina     && docker compose up -d --build && cd ..
cd pwn_istaroth   && docker compose up -d --build && cd ..
cd pwn_sandrone   && docker compose up -d --build && cd ..
cd pwn_columbina  && docker compose up -d --build && cd ..
```

Ulangi pola yang sama (clone + sparse-checkout, deploy key VM itu didaftarkan ke
`tecfest-challenges`) di VM-RCE-2 dan VM-RCE, tapi `sparse-checkout set` cuma
folder soalnya sendiri — VM-RCE-2: `<folder web A, belum dibuat>`; VM-RCE: `rahade`.

**Isolasi jaringan (wajib, bukan opsional)** — sesuai `ARSITEKTUR_INFRA_DAN_ANCAMAN.md`
bagian 7.C:
- Firewall level-NIC Proxmox per VM: **tanpa rute** ke VM lain, ke host Proxmox, atau ke
  LAN rumah. VM cuma boleh terima koneksi dari arah VPS-A (lewat Tailscale) dan cuma
  boleh keluar ke internet kalau soal itu memang butuh (biasanya tidak — egress-off).
- Jangan mount `docker.sock` ke container apa pun.
- UI Proxmox (port 8006) jangan diekspos ke internet — akses cuma lewat Tailscale.
- Snapshot tiap VM setelah build selesai dan sebelum lomba mulai, buat reset cepat kalau
  ada soal yang dirusak peserta (lihat `ARSITEKTUR_INFRA_DAN_ANCAMAN.md` bagian 5).

---

## 3. Homelab 8GB — perluasan dari warm-up

Pola sama seperti `warmup_pwn_mona`/`warmup_web_diluc` di warm-up (plain Docker, port
host dibind ke IP Tailscale Homelab `100.105.142.39`, bukan `0.0.0.0`). Tambahkan semua
soal non-shell: Crypto A–F, Forensic E, Misc C (Asmoday)/E (Poker), Web B/C/E/F — tiap
soal pakai port dari tabel bagian 1, container-internal port ikut Dockerfile soal
masing-masing (tidak perlu diseragamkan).

```bash
# repo tecfest-challenges yang sama dari warm-up sudah ke-clone di Homelab (sparse) --
# tinggal tambah folder baru ke sparse-checkout yang sudah ada, bukan clone ulang:
cd ~/tecfest-challenges
git sparse-checkout add crypto_nahida crypto_ronova misc_asmoday misc_ana
# ... tambah juga folder Web B/C/E/F dan Forensic E begitu sudah ada/fix nama foldernya
git pull
# tiap folder: edit port host docker-compose.yml ke port skema, lalu
cd crypto_nahida && docker compose up -d --build && cd ..   # ulangi per folder baru
```

**Jangan tambah `rahade`** (Web D) ke sparse-checkout Homelab — itu soal privesc-root,
sengaja dipisah ke Proxmox VM-RCE (bagian 2), bukan Homelab.

8 GB cukup lega untuk ±16 container kecil ter-harden (`cap_drop: ALL`, `read_only`,
`no-new-privileges`, `pids_limit`, `mem_limit`, `cpus`) — pola yang sudah ada di
`misc_asmoday/`. Pastikan tiap soal baru ikut pola harden yang sama, bukan cuma 2 yang
sudah ada sekarang.

---

## 4. VPS 2GB — tambah rute nginx + `uptime-watch`

Tambahkan satu blok `stream`/`http` per port baru di `/etc/nginx/nginx.conf` (pola yang
sama seperti Mona/Diluc di warm-up), proxy ke Homelab 8GB atau ke IP Tailscale VM
Proxmox yang baru didapat di bagian 2:

```nginx
stream {
    server { listen 40101; proxy_pass <ip-tailscale-vm-pwn>:40101; }   # Nilou
    server { listen 40201; proxy_pass <ip-tailscale-vm-pwn>:40201; }   # Pwn B
    # ... ulangi untuk 40301/40401/40501/40601 (VM-PWN)
    server { listen 10101; proxy_pass 100.105.142.39:10101; }          # Crypto A
    # ... ulangi untuk semua port nc/tcp di tabel bagian 1
}

http {
    server {
        listen 50101;   # Web A, upload->RCE
        server_name chall.tecfest.site;
        location / { proxy_pass http://<ip-tailscale-vm-rce-2>:50101; proxy_set_header Host $host; proxy_set_header X-Forwarded-For $remote_addr; }
    }
    server {
        listen 50401;   # Web D, Rahade
        server_name chall.tecfest.site;
        location / { proxy_pass http://<ip-tailscale-vm-rce>:50401; proxy_set_header Host $host; proxy_set_header X-Forwarded-For $remote_addr; }
    }
    # ... ulangi untuk port web lain yang di Homelab 8GB (50201/50301/50501/50601/60301/60501)
}
```

```bash
nginx -t && systemctl reload nginx
```

Update `targets.json` di `uptime-watch` (`WebTecFest/deploy/uptime-watch`) — tambah satu
entry per service baru (nama, `kind` http/tcp, host IP Tailscale, port) biar semua soal
hari-H ikut terpantau, bukan cuma Mona/Diluc.

Tidak ada DNS record baru di Cloudflare — `chall.tecfest.site` yang sudah ada (DNS only)
otomatis mencakup semua port baru ini, karena pembedanya cuma nomor port, bukan hostname.

---

## 5. CTFd: `warmup.tecfest.site` + `competition.tecfest.site` (2 instance paralel)

**Keputusan sudah diambil: Opsi B** — dua instance CTFd terpisah, hidup bersamaan di
Raspi5 (bukan reuse+reset satu instance). Konsekuensinya Raspi5 (4GB RAM ARM) nanggung
2x stack CTFd+MariaDB+Redis sekaligus — pantau `docker stats` pas kedua jalan bareng,
dan kalau RAM mepet pas hari-H, instance warm-up (`docker-compose.yml`, bukan file
kompetisi) boleh di-`docker compose stop` manual (bukan dihapus) buat bebasin RAM,
karena warm-up memang sudah selesai sebelum kompetisi mulai.

**Port**: warm-up tetap `8888` (tidak berubah), kompetisi pakai **`8889`** — beda host
port, compose project terpisah, jadi tidak rebutan. Ini port platform CTFd, bukan port
soal — **tidak** ikut skema 5 digit `K CC W I` (itu cuma buat `chall.tecfest.site`).

Langkah di Raspi5 (repo `tecfest-platform` yang sama, sudah ter-clone dari warm-up):

```bash
cd ~/tecfest-platform
git pull   # ambil docker-compose.competition.yml yang baru
```

Edit `docker-compose.competition.yml` dulu — **ganti `MARIADB_ROOT_PASSWORD` /
`MARIADB_PASSWORD`** dari default `ctfd` ke password baru yang kuat (beda dari password
instance warm-up), lalu samakan di `DATABASE_URL` service `ctfd-competition`:

```bash
docker compose -f docker-compose.competition.yml -p tecfest-competition up -d
docker compose -f docker-compose.competition.yml -p tecfest-competition ps   # pastikan semua healthy
curl http://100.125.149.124:8889   # test dari Raspi5 sendiri
```

Setup wizard CTFd kompetisi **sama seperti warm-up** (bagian 2 & 2a di
`warmup-setup/README.md`): akun admin, `User Mode = Teams`, `Team Creation = Disabled`,
lalu login lewat jaringan rumah/tailnet dulu sebelum publik. Theme `tecart` dan plugin
sudah otomatis ke-mount sama seperti instance warm-up (volume yang sama, `:ro`) —
tidak perlu disetel ulang, tapi tetap perlu pilih **Admin Panel → Config → Theme →
`tecart` → Update** sekali di instance baru ini juga (config theme per-instance, tidak
ikut ke-share dari warm-up walau file theme-nya sama).

Update nginx VPS-A: tambah `server {}` block baru untuk `competition.tecfest.site`,
`proxy_pass` ke **`100.125.149.124:8889`** (bukan `8888` — itu punya warm-up):

```nginx
server {
    listen 80;
    server_name competition.tecfest.site;

    location / {
        proxy_pass http://100.125.149.124:8889;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
nginx -t && systemctl reload nginx
```

Tambah `competition.tecfest.site` ke `targets.json` `uptime-watch`:

```json
{"name": "CTFd Competition", "kind": "http", "host": "100.125.149.124", "port": 8889}
```

DNS Cloudflare untuk `competition.tecfest.site` **sudah ada** dari warm-up (lihat
`warmup-setup/README.md` bagian 4) — tidak perlu record baru, cukup nginx yang
ditambah block di atas.

---

## 6. Checklist sebelum hari-H (tambahan dari `ARSITEKTUR_INFRA_DAN_ANCAMAN.md` bagian 10)

- [ ] 3 VM Proxmox jalan, Tailscale ter-authorize, IP tailnet dicatat
- [ ] Firewall NIC per VM: tanpa rute ke VM lain/host/LAN rumah; egress-off kecuali yang perlu
- [ ] Semua soal (Homelab 8GB + 3 VM Proxmox) pakai port sesuai tabel bagian 1, container ter-harden
- [ ] nginx VPS-A: satu blok per port baru, `nginx -t` lolos sebelum reload
- [ ] `uptime-watch` targets.json update, semua service hari-H kelihatan "up"
- [ ] Instance CTFd kompetisi (`docker-compose.competition.yml`, port 8889) jalan di
      Raspi5, nginx `competition.tecfest.site` proxy ke `100.125.149.124:8889`, theme
      `tecart` sudah dipilih di instance ini juga (bagian 5)
- [ ] RAM Raspi5 dipantau saat kedua instance CTFd jalan bersamaan (`docker stats`) —
      siapkan rencana `docker compose stop` instance warm-up kalau mepet
- [ ] Snapshot semua VM Proxmox setelah build, sebelum lomba mulai
- [ ] Stress test ulang (`warmup-setup/stress_test.py`, arahkan ke `competition.tecfest.site` + port-port baru) sebelum hari-H beneran
