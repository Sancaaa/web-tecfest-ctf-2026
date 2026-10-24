/* TECART — panel HIGH SCORES di beranda.
 *
 * Panel ini dirender untuk SEMUA pengunjung, termasuk yang belum masuk —
 * beranda adalah halaman pertama yang mereka lihat. Itu aman di sini karena
 * `/api/v1/scoreboard` memang publik di instance ini (`score_visibility` dan
 * `account_visibility` keduanya 'public'). Panel ROUTE XXI di sebelahnya
 * sengaja TIDAK memanggil API: `/api/v1/challenges` butuh login, jadi panel
 * itu akan kosong atau berisik di konsol bagi calon peserta.
 *
 * Pola pemuatannya sama seperti scoreboard-pager.js dan itu bukan pilihan
 * gaya, melainkan syarat:
 *
 *   1. Skrip ini WAJIB skrip klasik tanpa `defer`, dan WAJIB dimuat SEBELUM
 *      `{{ Assets.js(...) }}` di core_page.html.
 *   2. Alasannya, bundel core adalah <script type="module"> yang memanggil
 *      Alpine.start() di baris terakhirnya. Alpine menembakkan "alpine:init"
 *      tepat sebelum start, jadi pendengar di bawah harus sudah terpasang
 *      saat itu.
 *   3. Kalau urutannya dibalik atau `defer` ditambahkan, "alpine:init" sudah
 *      lewat, `Alpine.data("HomeScoreboard", ...)` tidak pernah terdaftar,
 *      dan x-data di home.html jadi nama yang tak dikenal: panelnya kosong
 *      tanpa satu pun pesan galat.
 *
 * Yang diambil cuma 5 teratas dan itu tidak bisa diatur lewat query string —
 * `/api/v1/scoreboard` selalu mengembalikan seluruh papan. Jadi penyaringan
 * dilakukan di sisi klien.
 */
(function () {
  "use strict";

  var TOP_N = 5;

  function register() {
    Alpine.data("HomeScoreboard", function () {
      return {
        rows: [],
        loaded: false,

        init: function () {
          this.load();
        },

        /* Kegagalan sengaja ditelan, tidak dilempar. Kalau API mati atau
         * dibatasi, yang benar terjadi adalah panel menampilkan keadaan
         * kosong — bukan beranda yang rusak. `loaded` tetap diset true
         * supaya keadaan kosongnya muncul, alih-alih pemutar berputar
         * selamanya. */
        load: function () {
          var self = this;

          CTFd.fetch("/api/v1/scoreboard", {
            method: "GET",
            credentials: "same-origin",
            headers: { Accept: "application/json" },
          })
            .then(function (response) {
              return response.json();
            })
            .then(function (body) {
              self.rows = self.pick(body);
            })
            .catch(function () {
              self.rows = [];
            })
            .then(function () {
              self.loaded = true;
            });
        },

        /* Bentuk satu baris dari API:
         *   { pos, name, score, account_url, ... }
         * `score` itu angka dan tidak punya satuan; desain Figma menulis
         * "EXP" di sebelahnya, jadi satuannya ditambahkan di sini — bukan
         * dari data.
         *
         * `name` bisa kosong untuk tim anonim, tergantung `account_visibility`.
         * Barisnya tetap ditampilkan dengan tanda pisah supaya nomor urutnya
         * tidak hilang dan papan tetap terbaca.
         */
        pick: function (body) {
          var data = (body && body.data) || [];

          return data.slice(0, TOP_N).map(function (entry) {
            return {
              pos: entry.pos,
              name: entry.name || "—",
              score: entry.score,
              account_url: entry.account_url || "#",
            };
          });
        },
      };
    });
  }

  document.addEventListener("alpine:init", register, { once: true });
})();
