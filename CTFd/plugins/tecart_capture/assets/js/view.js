/*
  Penimpa submit untuk challenge tipe tecart.

  Alasan berkas ini ada
  ---------------------
  CTFd versi ini mengirim submit sebagai JSON:

      { challenge_id, submission }

  JSON tidak bisa membawa berkas. Padahal panitia meminta peserta
  melampirkan Solver/Script pada saat menekan Submit. Karena itu jalur
  submit-nya diganti dengan FormData (multipart) yang membawa tiga hal:

      challenge_id, submission, ai_source, solver_file

  FormData juga lebih tahan kalau JavaScript pembungkus Alpine gagal
  terpasang: HTML modal asli punya `name="submission"`, jadi tanpa komponen
  Alpine pun pengiriman <form> masih menghasilkan field yang benar dan
  `<input type="file" name="solver_file">` ikut terkirim. Ini yang membuat
  persyaratan panitia — "cukup pastiin teks dan file ke submit" — tetap
  terpenuhi walau ada satu lapis JS yang mati.

  Berkas ini dimuat SETELAH bundel Alpine core (lihat urutan script di
  challenge.html), jadi tidak mungkin tertimpa. Sebagai jaring pengaman,
  postRender() memasang ulang override yang sama.
*/

(function () {
  "use strict";

  var ENDPOINT = "/api/v1/challenges/attempt";

  function fieldValue(id) {
    var node = document.getElementById(id);
    return node ? node.value : "";
  }

  function fileInput() {
    return document.getElementById("tecart-solver-file");
  }

  /* Ganti submitChallenge milik Alpine. `body()` asli mengembalikan JSON;
     kita kirim FormData. Jangan set header Content-Type — browser yang
     melengkapinya beserta boundary multipart. */
  function install() {
    var bridge = window.CTFd && window.CTFd.pages && window.CTFd.pages.challenge;
    if (!bridge) return false;

    bridge.submitChallenge = function (challengeId, submission, preview) {
      var form = new FormData();
      form.append("challenge_id", challengeId);
      form.append("submission", submission);

      var ai = fieldValue("tecart-ai-source");
      if (ai) form.append("ai_source", ai);

      var input = fileInput();
      if (input && input.files && input.files.length > 0) {
        form.append("solver_file", input.files[0], input.files[0].name);
      }

      var url = ENDPOINT + (preview === true ? "?preview=true" : "");

      /* `credentials: same-origin` wajib: CTFd menolak submit tanpa sesi,
         dan menerima dengan status 403 jika CSRF-Token / nonce absen. */
      var headers = { "Accept": "application/json" };
      var nonce = (window.init && window.init.csrfNonce) || (window.CTFd && window.CTFd.config && window.CTFd.config.csrfNonce);
      if (nonce) {
        headers["CSRF-Token"] = nonce;
        form.append("nonce", nonce);
      }

      return fetch(url, {
        method: "POST",
        credentials: "same-origin",
        headers: headers,
        body: form,
      })
        .then(function (response) {
          return response.json();
        })
        .then(function (data) {
          var display =
            window.CTFd._functions &&
            window.CTFd._functions.challenge &&
            window.CTFd._functions.challenge.displaySubmissionResponse;
          if (display) display(data, preview);
          return data;
        });
    };

    return true;
  }

  /* Komponen Alpine yang menyimpan nama berkas supaya peserta bisa memastikan
     lampirannya benar sebelum menekan Submit. Murni tampilan. */
  function registerFileLabel() {
    var Alpine = window.Alpine;
    if (!Alpine) return;

    Alpine.data("TecartCaptureFields", function () {
      return {
        fileName: "",
        fileError: "",
        init: function () {
          var self = this;
          var input = fileInput();
          if (!input) return;
          input.addEventListener("change", function () {
            var file = input.files && input.files[0];
            self.fileName = file ? file.name : "";
            self.fileError = "";
          });
        },
        pick: function () {
          var self = this;
          var input = fileInput();
          if (!input) return;
          /* Ukuran tidak divalidasi isinya, hanya dicek supaya berkas raksasa
             tidak terunggah lalu ditolak server setelah menunggu lama. */
          if (input.files && input.files[0] && input.files[0].size > 67108864) {
            this.fileError = "Berkas lebih dari 64 MB — server akan menolak.";
          }
          input.click();
        },
      };
    });
  }

  install();

  if (window.Alpine) {
    registerFileLabel();
  } else {
    document.addEventListener("alpine:init", registerFileLabel, { once: true });
  }

  /* Jaring pengaman: kalau bundel core memuat ulang skrip ini (mis. lewat
     mode preview admin), pasang lagi override-nya. */
  window.CTFd = window.CTFd || {};
  window.CTFd._internal = window.CTFd._internal || {};
  window.CTFd._internal.challenge = window.CTFd._internal.challenge || {};
  window.CTFd._internal.challenge.preRender = function () {};
  window.CTFd._internal.challenge.postRender = function () {
    install();
  };
})();
