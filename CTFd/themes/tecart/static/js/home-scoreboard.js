/* TECART — Leaderboard Mancing Mania (Route XXI).
 *
 * Menggantikan papan skor CTF umum di beranda dengan papan juara murni untuk
 * mini game mancing ala Stardew Valley. Menampilkan tepat 10 pemancing terbaik.
 *
 * Pola pemuatan WAJIB skrip klasik tanpa `defer` dan SEBELUM bundle core,
 * karena Alpine.start() dipanggil di akhir bundle tersebut dan Alpine
 * menembakkan 'alpine:init' tepat sebelum start.
 */
(function () {
  "use strict";

  var TOP_N = 10;

  var DEFAULT_ANGLERS = [
    { name: "Willy (Master Angler)", score: 1250, fish_count: 18 },
    { name: "Linus (Penjaga Danau)", score: 980, fish_count: 14 },
    { name: "Elliott (Pondok Pantai)", score: 820, fish_count: 11 },
    { name: "Demetrius (Peneliti Air)", score: 690, fish_count: 9 },
    { name: "Abigail (Petualang)", score: 540, fish_count: 8 },
    { name: "Sebastian (Malam Dermaga)", score: 450, fish_count: 6 },
    { name: "Haley (Pantai Pasir)", score: 360, fish_count: 5 },
    { name: "Pam (Dermaga Bus)", score: 270, fish_count: 4 },
    { name: "Sam (Pancing Kayu)", score: 180, fish_count: 3 },
    { name: "Lewis (Walikota Pelican)", score: 100, fish_count: 2 },
  ];

  function getGuestId() {
    var id = localStorage.getItem("tecart_angler_id");
    if (!id) {
      id = "angler_" + Math.random().toString(36).substring(2, 10);
      try {
        localStorage.setItem("tecart_angler_id", id);
      } catch (e) {}
    }
    return id;
  }

  function getGuestName() {
    return localStorage.getItem("tecart_angler_name") || "Kamu (Nelayan Route XXI)";
  }

  function register() {
    Alpine.data("HomeScoreboard", function () {
      return {
        rows: [],
        userRank: null,
        loaded: false,
        guestId: "",
        guestName: "",

        init: function () {
          var self = this;
          this.guestId = getGuestId();
          this.guestName = getGuestName();

          this.load();

          // Dengar event saat pemain menangkap ikan di mini game
          window.addEventListener("fishing:score-updated", function (ev) {
            self.onScoreUpdated(ev.detail);
          });

          // Refresh saat kembali ke tab
          window.addEventListener("focus", function () {
            self.load();
          });
        },

        load: function () {
          var self = this;
          var url = "/api/v1/fishing/leaderboard?guest_id=" + encodeURIComponent(this.guestId);

          fetch(url, {
            method: "GET",
            credentials: "same-origin",
            headers: { Accept: "application/json" },
          })
            .then(function (response) {
              if (!response.ok) throw new Error("Status " + response.status);
              return response.json();
            })
            .then(function (body) {
              if (body && body.data) {
                self.rows = (body.data || []).slice(0, TOP_N);
                self.userRank = body.user || null;
              } else {
                self.loadFallback();
              }
            })
            .catch(function () {
              self.loadFallback();
            })
            .then(function () {
              self.loaded = true;
            });
        },

        /* Fallback offline/kegagalan: gabungkan skor lokal dengan default anglers */
        loadFallback: function () {
          var localScore = parseInt(localStorage.getItem("tecart_fish_score") || "0", 10);
          var localCount = parseInt(localStorage.getItem("tecart_fish_count") || "0", 10);
          var list = [];

          DEFAULT_ANGLERS.forEach(function (a) {
            list.push({
              name: a.name,
              score: a.score,
              fish_count: a.fish_count,
              is_self: false,
            });
          });

          if (localScore > 0 || localCount > 0) {
            list.push({
              name: this.guestName,
              score: localScore,
              fish_count: localCount,
              is_self: true,
            });
          }

          list.sort(function (a, b) {
            if (b.score !== a.score) return b.score - a.score;
            return b.fish_count - a.fish_count;
          });

          var top10 = [];
          var userRank = null;

          list.forEach(function (item, idx) {
            var pos = idx + 1;
            var row = {
              pos: pos,
              name: item.name,
              score: item.score,
              fish_count: item.fish_count,
              is_self: item.is_self,
            };
            if (pos <= TOP_N) top10.push(row);
            if (item.is_self) {
              userRank = {
                pos: pos,
                score: item.score,
                fish_count: item.fish_count,
                in_top_10: pos <= TOP_N,
              };
            }
          });

          this.rows = top10;
          this.userRank = userRank;
        },

        onScoreUpdated: function (detail) {
          var self = this;
          this.guestName = getGuestName();
          // Reload dari server agar posisi resmi tersinkronisasi
          setTimeout(function () {
            self.load();
          }, 300);
        },

        formatNumber: function (n) {
          if (n === undefined || n === null) return "0";
          try {
            return Number(n).toLocaleString("id-ID");
          } catch (e) {
            return String(n);
          }
        },
      };
    });
  }

  document.addEventListener("alpine:init", register, { once: true });
})();
