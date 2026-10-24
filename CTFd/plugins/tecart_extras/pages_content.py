"""TECART — isi awal halaman statis.

Halaman-halaman ini (Rules, About, Contact, Privacy Policy) ditautkan dari
footer tema, lalu disemai ke tabel `pages` oleh seeder di `__init__.py`.

Kenapa dipisah dari `__init__.py`:
  Isinya prosa panjang berbahasa Indonesia. Menyatukannya dengan kode plugin
  membuat berkas itu sulit dibaca, dan prosa ini memang bukan logika —
  ia data.

Kenapa disemai lewat plugin dan bukan diketik manual di panel admin:
  Supaya instance mana pun (lokal, panggung, produksi) langsung punya
  halaman yang sama tanpa langkah manual yang gampang terlupa. Seedernya
  idempoten: baris yang sudah ada TIDAK ditimpa, jadi panitia bisa menyunting
  isinya kapan saja lewat panel admin tanpa takut hilang saat container
  di-restart.

CATATAN PENTING SOAL KURUNG KURAWAL:
  Isi halaman berformat markdown dilewatkan `format_variables()`, yang
  men-substitusi `{ctf_name}`, `{ctf_start}`, `{ctf_end}`, `{ctf_freeze}`.
  Artinya kurung kurawal itu karakter khusus. Contoh format flag
  `tecart{...}` karena itu ditulis sebagai `tecart{flag}` — namanya bukan
  variabel yang dikenal, jadi dibiarkan apa adanya oleh CTFd.

CATATAN SOAL HTML:
  Sanitasi HTML bisa dinyalakan panitia kapan saja dari panel admin. Karena
  itu seluruh isi di bawah sengaja hanya memakai markdown murni (heading,
  daftar, tebal, tautan) tanpa tag HTML mentah maupun atribut kelas.
"""

# Judul halaman juga dipakai sebagai <h1> oleh page_head.html di tema,
# jadi jangan mengulanginya sebagai heading di dalam `content`.
DEFAULT_PAGES = [
    {
        "route": "rules",
        "title": "Peraturan Kompetisi",
        "hidden": True,
        "content": """\
Aturan ini berlaku untuk seluruh peserta TECART CTF. Dengan mengikuti
kompetisi, setiap tim dianggap telah membaca dan menyetujui isinya.

## Peserta dan Tim

- Peserta adalah pelajar/mahasiswa yang terdaftar pada TecFest.
- Setiap tim berisi **3 orang**. Susunan anggota tidak dapat diubah setelah
  kompetisi dimulai.
- **Kredensial akun diberikan oleh panitia.** Peserta tidak mendaftar sendiri
  melalui situs; gunakan email dan kata sandi yang kalian terima.
- Satu akun mewakili satu tim. Berbagi akun dengan tim lain tidak diizinkan.

## Kategori Challenge

Challenge dibagi ke dalam beberapa kategori: **Web, Crypto, Forensics,
Pwn, Reverse Engineering,** dan **Misc**. Setiap challenge bernilai poin
sesuai tingkat kesulitannya.

## Format Flag

Jawaban setiap challenge berupa flag dengan format `tecart{flag}`.
Flag bersifat **case-sensitive** — perhatikan huruf besar dan kecilnya.
Salin apa adanya, jangan menambahkan spasi di awal atau akhir.

## Cara Mengumpulkan

1. Buka halaman **Challenges** dan pilih challenge yang ingin dikerjakan.
2. Kerjakan challenge tersebut, lalu temukan flag-nya.
3. Isi kolom **AI Source** dengan tautan sumber atau referensi yang kalian
   gunakan (boleh tautan dokumentasi, artikel, atau repositori).
4. Unggah berkas **Solver / Script** yang kalian pakai untuk menyelesaikan
   challenge.
5. Kirim flag kalian.

Field **AI Source** dan **Solver / Script** wajib diisi. Panitia memeriksa
keduanya secara manual setelah kompetisi berakhir. Pengumpulan yang tidak
lengkap tetap mendapat poin, tetapi dapat ditinjau ulang oleh panitia.

## Yang Dilarang

- Menyerang infrastruktur penyelenggara, termasuk situs CTF, server penilaian,
  jaringan, dan layanan pendukung lainnya.
- Menyerang akun, perangkat, atau challenge milik peserta lain.
- Membagikan flag, jawaban, atau solusi kepada tim lain dengan cara apa pun.
- Melakukan _brute force_, pemindaian massal, atau serangan otomatis terhadap
  platform lomba.
- Mencoba mengakses, mengubah, atau menghapus data milik tim lain.
- Menggunakan celah pada platform lomba untuk mendapatkan poin.
- Mencoba mengeksploitasi sistem penilaian atau memalsukan pengumpulan.

Seluruh aktivitas hanya boleh diarahkan pada challenge yang disediakan.
Lingkup penyerangan dibatasi ketat pada target di dalam challenge tersebut.

## Poin dan Papan Skor

- Poin diberikan saat flag dikirim dengan benar untuk pertama kalinya.
- Pengiriman berulang untuk challenge yang sama tidak menambah poin.
- Papan skor akan **dibekukan** menjelang akhir kompetisi. Setelah waktu
  pembekuan, penyelesaian challenge tetap tercatat, tetapi tidak lagi
  memengaruhi urutan papan skor sampai kompetisi berakhir.
- Keputusan panitia mengenai penilaian bersifat final.

## Sanksi

Panitia berhak memberikan peringatan, mengurangi poin, atau
**mendiskualifikasi** tim yang melanggar aturan di atas. Diskualifikasi
berarti seluruh poin tim dihapus dan tim tersebut tidak diikutsertakan dalam
penilaian akhir.

## Pelaporan

Jika kalian menemukan masalah teknis, bug pada challenge, atau melihat
pelanggaran oleh tim lain, laporkan segera kepada panitia melalui kanal
kontak resmi. Jangan menyelesaikan masalah tersebut sendiri.
""",
    },
    {
        "route": "about",
        "title": "Tentang TECART",
        "hidden": True,
        "content": """\
## Memahami TECART

TECART adalah kompetisi keamanan siber yang dirancang untuk menguji
kemampuan peserta dalam menemukan, menganalisis, dan mengeksploitasi
kerentanan secara etis. Bergabunglah dan buktikan kemampuanmu!

Hadapi berbagai tantangan keamanan siber dan buktikan kemampuanmu dalam
menemukan celah, menganalisis sistem, dan menyelesaikan challenge dari
berbagai kategori: Web, Crypto, Forensics, Pwn, dan lainnya.

## Apa Itu Capture The Flag

Capture The Flag (CTF) adalah bentuk kompetisi keamanan siber tempat peserta
berlomba menemukan "flag" — potongan teks rahasia — yang disembunyikan di
dalam sistem, berkas, atau program buatan. Setiap flag yang berhasil
ditemukan bernilai poin, dan tim dengan poin terbanyak memenangkan kompetisi.

CTF melatih cara berpikir yang sama dengan yang dipakai seorang praktisi
keamanan: membaca kode, memahami alur sistem, menemukan asumsi yang keliru,
dan menyusun langkah eksploitasi yang tepat.

## Kategori Lomba

- **Web** — kerentanan pada aplikasi berbasis web.
- **Crypto** — kriptografi dan pemecahan sandi.
- **Forensics** — analisis barang bukti digital dan pemulihan data.
- **Pwn** — eksploitasi tingkat rendah dan penyusunan payload.
- **Reverse Engineering** — membongkar cara kerja program dari berkasnya.
- **Misc** — tantangan lain yang tidak masuk kategori di atas.

## Penyelenggara

TECART diselenggarakan oleh **TecArtLab, Divisi Keamanan Siber**, Unit
Kegiatan Mahasiswa Karya Salemba Empat (UKM-KS) Universitas Udayana, sebagai
bagian dari rangkaian acara **TecFest**.

## Cara Mengikuti

Kredensial akun tim diberikan langsung oleh panitia kepada setiap tim yang
terdaftar. Setelah menerima kredensial, masuk ke situs ini menggunakan email
yang terdaftar, lalu mulai kerjakan challenge dari halaman Challenges.

Aturan lengkap kompetisi dapat dibaca pada halaman **Peraturan Kompetisi**.
""",
    },
    {
        "route": "contact",
        "title": "Kontak",
        "hidden": True,
        "content": """\
Ada pertanyaan, kendala teknis, atau sesuatu yang perlu dilaporkan? Hubungi
panitia melalui kanal resmi di bawah ini.

## Kanal Resmi

| Keperluan | Kanal |
|---|---|
| Pertanyaan umum | [EMAIL PANITIA] |
| Kendala teknis saat lomba | [EMAIL TEKNIS PANITIA] |
| Laporan pelanggaran | [EMAIL PANITIA] |
| Informasi cepat | [AKUN INSTAGRAM TECART] |
| Diskusi dan pengumuman | [GRUP WHATSAPP / DISCORD PANITIA] |

Seluruh detail kontak di atas masih berupa placeholder dan akan diisi oleh
panitia sebelum kompetisi dimulai.

## Sebelum Menghubungi

Supaya penanganan lebih cepat, periksa dulu hal berikut:

- Pastikan kalian sudah masuk menggunakan email yang terdaftar. Sebagian
  besar kendala tampilan berasal dari sesi yang belum masuk.
- Coba muat ulang halaman, atau keluar lalu masuk kembali.
- Pastikan koneksi internet kalian stabil.

## Saat Melapor

Sertakan informasi berikut agar panitia dapat menelusuri masalahnya:

- Nama tim dan email yang terdaftar.
- Halaman atau challenge yang bermasalah.
- Waktu kejadian.
- Tangkapan layar, pesan galat, atau langkah yang kalian lakukan sebelum
  masalah muncul.

## Waktu Layanan

Panitia melayani pertanyaan pada jam kerja selama periode kompetisi.
Laporan yang masuk menjelang penutupan akan tetap dicatat, tetapi
penyelesaiannya dapat berlanjut setelah kompetisi berakhir.

## Kanal Tidak Resmi

Panitia **tidak** menghubungi peserta melalui akun pribadi, dan tidak pernah
meminta kata sandi, kode aktivasi, atau data pribadi melalui pesan langsung.
Abaikan dan laporkan setiap permintaan semacam itu.
""",
    },
    {
        "route": "privacy-policy",
        "title": "Kebijakan Privasi",
        "hidden": True,
        "content": """\
Kebijakan ini menjelaskan data apa saja yang dikumpulkan TECART CTF, untuk
apa data itu dipakai, dan bagaimana peserta dapat meminta penghapusannya.

## Data yang Dikumpulkan

- **Data akun** — nama tim, nama anggota, dan alamat email yang terdaftar.
- **Data institusi** — asal sekolah atau kampus, bila dicantumkan saat
  pendaftaran.
- **Data kompetisi** — waktu pengiriman flag, status benar atau salah, dan
  poin yang diperoleh.
- **Berkas unggahan** — berkas Solver / Script yang kalian kirimkan bersama
  flag.
- **Tautan AI Source** — tautan referensi yang kalian cantumkan pada saat
  mengirim flag.

Kami tidak mengumpulkan kata sandi dalam bentuk yang dapat dibaca, dan tidak
melacak aktivitas kalian di luar situs kompetisi.

## Penggunaan Data

Data di atas dipakai untuk:

- menjalankan kompetisi dan menghitung poin;
- menampilkan papan skor dan hasil akhir;
- memeriksa pengumpulan Solver / Script sesuai peraturan lomba;
- menghubungi peserta mengenai hal-hal teknis selama kompetisi berlangsung;
- menyusun laporan penyelenggaraan acara dalam bentuk agregat.

Papan skor menampilkan nama tim. Pastikan nama tim tidak memuat data pribadi
yang tidak ingin kalian tampilkan secara publik.

## Berbagi Data

Kami **tidak menjual** dan tidak menyewakan data peserta kepada pihak ketiga.
Data hanya dapat dibuka oleh panitia TECART yang membutuhkannya untuk
menjalankan kompetisi.

Data akan diungkapkan kepada pihak luar hanya bila diwajibkan oleh hukum yang
berlaku, atau atas permintaan resmi dari instansi yang berwenang.

## Penyimpanan

Data kompetisi disimpan selama masa penyelenggaraan dan masa pelaporan
kegiatan. Setelah itu data dihapus atau dianonimkan sehingga tidak lagi dapat
dihubungkan dengan peserta tertentu.

Berkas Solver / Script disimpan lebih singkat, yaitu sampai proses pemeriksaan
oleh panitia selesai.

## Hak Peserta

Kalian dapat meminta hal berikut dengan menghubungi panitia melalui halaman
**Kontak**:

- melihat data apa saja yang tersimpan tentang tim kalian;
- memperbaiki data yang tidak akurat;
- meminta penghapusan data kalian.

Permintaan akan diproses setelah kompetisi berakhir, karena data tersebut
masih dibutuhkan untuk menjalankan dan menilai lomba.

## Perubahan Kebijakan

Kebijakan ini dapat diperbarui bila ada perubahan pada penyelenggaraan acara.
Versi terbaru akan selalu ditampilkan pada halaman ini.
""",
    },
]

# Isi pengganti untuk baris `index` bawaan CTFd.
#
# Beranda sebenarnya dirender oleh template tema (`home.html`), bukan oleh
# kolom ini. Teks di bawah hanya jaring pengaman: kalau suatu saat tema
# diganti, situs tetap menampilkan kalimat yang masuk akal alih-alih
# placeholder bawaan CTFd ("A cool CTF platform from ctfd.io") yang gambarnya
# bahkan sudah tidak ada.
INDEX_FALLBACK_CONTENT = """\
Kompetisi keamanan siber oleh TecArtLab, Divisi Keamanan Siber,
UKM-KS Universitas Udayana.
"""
