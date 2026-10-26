/**
 * TECART - Easter Egg #2: "Penguasa Challenge" di halaman Challenges.
 * Theme: TecArt - WebTecFest 2026
 *
 * Saat jumlah solved sudah mentok x/x (semua challenge yang terlihat sudah
 * diselesaikan), skrip ini meminta flag ke server. Server-lah yang memutuskan:
 *   - flag TIDAK ada di berkas JS ini;
 *   - hanya diberikan bila memang x/x, maksimal 2x per akun (satu per wave),
 *     dan tidak bisa diulang.
 * Bila diberikan, animasi peti harta (easter-chest.js) diputar sekali.
 *
 * Dipanggil dari challenges.html lewat `x-effect` pada papan Alpine:
 *   window.tecartPenguasaCheck(loaded, [[id, solved_by_me], ...])
 *
 * Skrip ini klasik (tanpa defer) dan harus dimuat SEBELUM bundle core supaya
 * fungsinya sudah ada ketika Alpine pertama kali mengevaluasi x-effect.
 */

(function () {
  "use strict";

  var ENDPOINT = "/api/v1/tecart/easter/penguasa";

  var inflight = false;
  var lastKey = "";

  function root() {
    return (window.init && window.init.urlRoot) || "";
  }

  function nonce() {
    return (
      (window.init && window.init.csrfNonce) ||
      (window.CTFd && window.CTFd.config && window.CTFd.config.csrfNonce) ||
      ""
    );
  }

  // Bila modal challenge masih terbuka (baru saja submit flag terakhir),
  // beri jeda singkat agar pesan "Correct!" sempat terlihat lalu tutup modalnya.
  function whenReady(cb) {
    var modalOpen = document.querySelector(".modal.show");
    var delay = modalOpen ? 550 : 0;
    window.setTimeout(function poll() {
      if (window.TecartChest && window.TecartChest.isOpen()) {
        window.setTimeout(poll, 300);
        return;
      }
      var openModal = document.querySelector("#challenge-window.show");
      if (openModal) {
        var dismiss = openModal.querySelector('[data-bs-dismiss="modal"], .btn-close');
        if (dismiss) {
          try {
            dismiss.click();
          } catch (e) {}
        }
      }
      cb();
    }, delay);
  }

  function claim(key) {
    fetch(root() + ENDPOINT, {
      method: "POST",
      credentials: "same-origin",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
        "CSRF-Token": nonce(),
      },
      body: "{}",
    })
      .then(function (res) {
        if (!res.ok) throw new Error("http " + res.status);
        return res.json();
      })
      .then(function (data) {
        if (!data || !data.granted || !data.flag || !window.TecartChest) {
          inflight = false;
          return;
        }
        window.TecartChest.open({
          variant: "ruler",
          title: "PENGUASA CHALLENGE!",
          name: "Peti Sang Penguasa",
          desc:
            "Semua challenge sudah kamu taklukkan (solved " +
            "penuh)! Hanya penguasa sejati yang bisa membuka peti ini.",
          flag: data.flag,
          note:
            "Flag ini hanya muncul sekali per wave (maksimal " +
            data.max_claims +
            "x, ini yang ke-" +
            data.claim_number +
            ") dan tidak bisa diulang. Salin sekarang sebelum menutup jendela ini!",
          isNew: true,
          persist: true,
          closeLabel: "Siap, Sudah Disalin",
          onClose: function () {
            inflight = false;
          },
        });
      })
      .catch(function () {
        // Gagal jaringan: izinkan percobaan ulang pada pembaruan berikutnya
        inflight = false;
        lastKey = "";
      });
  }

  window.tecartPenguasaCheck = function (loaded, pairs) {
    if (!loaded || !pairs || !pairs.length) return;
    for (var i = 0; i < pairs.length; i++) {
      if (!pairs[i][1]) return; // belum x/x
    }
    var key = pairs
      .map(function (p) {
        return p[0];
      })
      .sort(function (a, b) {
        return a - b;
      })
      .join(",");
    if (inflight || key === lastKey) return;
    inflight = true;
    lastKey = key;
    whenReady(function () {
      claim(key);
    });
  };
})();
