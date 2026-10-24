/* ==========================================================================
   TECART — paginasi papan skor

   Core CTFd menampilkan seluruh klasemen dalam satu tabel; desain Figma
   memakai daftar dua kolom dengan tombol Prev/Next dan penghitung halaman.
   Komponen Alpine ini menambahkan itu TANPA menyentuh data core: ia hanya
   membaca `standings` dari scope induk (ScoreboardList) dan memotongnya.

   Karena `$parent.standings` reaktif, setiap kali core menyegarkan data
   (tiap 5 menit) daftarnya otomatis ikut berubah — tidak ada salinan data.

   SOAL URUTAN PEMUATAN (penting):
   Bundle core dimuat lewat `Assets.js(...)` yang menghasilkan
   `<script type="module">`, dan di akhir badannya ia memanggil
   `Alpine.start()`. Skrip ini harus mendaftarkan komponen SEBELUM itu.

   Karena itu skrip ini dimuat sebagai skrip klasik TANPA `defer`, dan
   diletakkan SEBELUM panggilan `Assets.js` di scoreboard.html. Skrip klasik
   tanpa defer berjalan saat parsing; skrip module berjalan setelah parsing
   selesai — jadi listener `alpine:init` di bawah sudah terpasang lebih dulu,
   dan `alpine:init` dipancarkan bundle tepat sebelum `Alpine.start()`.
   ========================================================================== */

(function () {
  "use strict";

  function register() {
    var Alpine = window.Alpine;
    if (!Alpine) return false;

    Alpine.data("ScoreboardPager", () => ({
      page: 1,
      perPage: 12,
      // Skor tertinggi di seluruh klasemen, dipakai untuk mengukur panjang
      // bar. Dihitung dari seluruh data, bukan hanya halaman aktif, supaya
      // panjang bar tidak berubah-ubah saat berpindah halaman.
      topScore: 1,
      // Scope induk (ScoreboardList) diambil sekali lewat Alpine.$data pada
      // elemen #scoreboard. `$parent` TIDAK bisa dipakai dari dalam JS —
      // ia hanya ada di ekspresi template Alpine — jadi kita ambil langsung
      // dari pohon komponen.
      parent: null,

      init() {
        this.parent = this.resolveParent();

        // Setiap kali data atau bracket berubah, kembali ke halaman satu
        // supaya pengguna tidak melihat halaman kosong. Karena `parent` adalah
        // objek reaktif milik Alpine, `$watch` di bawah ikut memantaunya.
        if (this.parent) {
          this.$watch(() => this.parent.standings, () => this.reset());
          this.$watch(() => this.parent.activeBracket, () => this.reset());
        }
        this.reset();
      },

      /* Cari scope ScoreboardList terdekat di atas komponen ini. */
      resolveParent() {
        var node = this.$el && this.$el.parentElement;
        while (node) {
          if (node.id === "scoreboard" || (node.dataset && node.dataset.pagerParent)) {
            try {
              return window.Alpine.$data(node);
            } catch (e) {
              return null;
            }
          }
          node = node.parentElement;
        }
        return null;
      },

      reset() {
        this.page = 1;
        this.topScore = this.items.reduce(
          (max, s) => Math.max(max, Number(s.score) || 0),
          0
        ) || 1;
      },

      /* Klasemen yang sudah disaring menurut bracket aktif. */
      get items() {
        var p = this.parent;
        var standings = (p && p.standings) || [];
        var bracket = p && p.activeBracket;
        if (!bracket) return standings;
        return standings.filter((s) => s.bracket_id == bracket);
      },

      get ranked() {
        return this.items;
      },

      get pageCount() {
        return Math.max(1, Math.ceil(this.items.length / this.perPage));
      },

      get pageItems() {
        const start = (this.page - 1) * this.perPage;
        return this.items.slice(start, start + this.perPage);
      },

      /* Peringkat sebenarnya (1-based) di seluruh klasemen, bukan di halaman. */
      rankOf(standing) {
        return this.items.indexOf(standing) + 1;
      },

      /* Panjang bar relatif terhadap skor tertinggi. */
      barWidth(standing) {
        const score = Number(standing.score) || 0;
        return Math.max(2, Math.round((score / this.topScore) * 100));
      },

      prev() {
        if (this.page > 1) this.page -= 1;
      },

      next() {
        if (this.page < this.pageCount) this.page += 1;
      },
    }));

    return true;
  }

  // `window.Alpine` belum ada saat skrip ini berjalan (bundle core belum
  // dieksekusi), jadi kita SELALU mendaftarkan lewat `alpine:init`. Event itu
  // dipancarkan bundle tepat sebelum `Alpine.start()`, sehingga komponen sudah
  // terdaftar saat Alpine memindai DOM — inilah yang membuat papan skor tidak
  // lagi kosong.
  document.addEventListener("alpine:init", register, { once: true });
})();
