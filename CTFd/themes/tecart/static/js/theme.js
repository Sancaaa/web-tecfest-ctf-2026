/* ==========================================================================
   TECART — perilaku khas tema
   Dimuat dengan `defer` dari base.html, jadi DOM sudah siap saat dijalankan.
   Sengaja tanpa dependensi supaya tidak ada yang bisa gagal dimuat.
   ========================================================================== */

(function () {
  "use strict";

  /* --- Nonaktifkan Server-Sent Events (SSE) --------------------------------
     Mencegah tab browser berada dalam status loading permanen saat login.
     Notifikasi tetap tersedia via halaman /notifications. */
  function disableSSE() {
    if (window.CTFd && window.CTFd.events) {
      window.CTFd.events.init = function () {};
      window.CTFd.events.connect = function () {};
      if (window.CTFd.events.source) {
        try { window.CTFd.events.source.close(); } catch (e) {}
        window.CTFd.events.source = null;
      }
    }
  }
  disableSSE();

  /* --- Tandai menu aktif -------------------------------------------------
     CTFd core tidak menambahkan .active ke item navbar; tanpa ini pengguna
     tidak tahu sedang di halaman mana. Desain Figma jelas menampilkan
     keadaan aktif, jadi kita tentukan dari path URL. */
  function markActiveNav() {
    var path = window.location.pathname.replace(/\/+$/, "") || "/";
    var links = document.querySelectorAll(".navbar-nav .nav-link[href]");

    links.forEach(function (link) {
      var href = link.getAttribute("href");
      if (!href || href === "#" || href.charAt(0) !== "/") return;

      var target = href.replace(/\/+$/, "") || "/";
      var match = target === "/" ? path === "/" : (path === target || path.indexOf(target + "/") === 0);
      if (match) link.classList.add("active");
    });
  }

  /* --- Parallax saat scroll ---------------------------------------------
     Hanya lapisan yang punya data-speed. Sengaja memakai transform (bukan
     background-position) supaya animasinya jalan di compositor dan tidak
     memicu reflow tiap frame. */
  function initParallax() {
    var layers = Array.prototype.slice.call(
      document.querySelectorAll("[data-speed]")
    );
    if (!layers.length) return;

    // Hormati preferensi aksesibilitas pengguna.
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

    var ticking = false;

    function update() {
      var y = window.scrollY || window.pageYOffset;
      layers.forEach(function (el) {
        var speed = parseFloat(el.dataset.speed) || 0;
        el.style.transform = "translate3d(0," + (y * speed).toFixed(2) + "px,0)";
      });
      ticking = false;
    }

    function onScroll() {
      if (!ticking) {
        ticking = true;
        window.requestAnimationFrame(update);
      }
    }

    window.addEventListener("scroll", onScroll, { passive: true });
    update();
  }

  /* --- Tombol "Lihat" pada kotak password ---------------------------------
     Desain Figma menaruh tombol kecil di dalam kotak password. Perilakunya
     hanya mengganti tipe input; tidak ada nilai yang dibaca atau dikirim,
     jadi tidak ada dampak ke autentikasi. */
  function initPasswordReveal() {
    var buttons = document.querySelectorAll("[data-reveal]");

    buttons.forEach(function (btn) {
      var input = document.getElementById(btn.dataset.reveal);
      if (!input) return;

      btn.addEventListener("click", function () {
        var shown = input.type === "text";
        input.type = shown ? "password" : "text";
        // Label diambil dari atribut supaya teksnya bisa diterjemahkan di
        // template; kalau tidak ada, teks tombol dibiarkan apa adanya.
        if (btn.dataset.labelShow && btn.dataset.labelHide) {
          btn.textContent = shown ? btn.dataset.labelShow : btn.dataset.labelHide;
        }
        btn.setAttribute("aria-pressed", String(!shown));
      });
    });
  }

  /* --- Dropdown retro kustom (Pencarian Users & Teams) --------------------- */
  function initCustomDropdowns() {
    var dropdowns = document.querySelectorAll(".custom-dropdown");
    dropdowns.forEach(function (dd) {
      if (dd.dataset.dropdownReady) return;
      dd.dataset.dropdownReady = "true";

      var toggle = dd.querySelector(".custom-dropdown__toggle");
      var menu = dd.querySelector(".custom-dropdown__menu");
      var label = dd.querySelector(".custom-dropdown__label");
      var hiddenInput = dd.querySelector("input[name='field']");
      var items = dd.querySelectorAll(".custom-dropdown__item");

      if (!toggle || !menu) return;

      function setOpen(isOpen) {
        if (isOpen) {
          dd.classList.add("custom-dropdown--open");
          toggle.setAttribute("aria-expanded", "true");
          menu.style.display = "block";
        } else {
          dd.classList.remove("custom-dropdown--open");
          toggle.setAttribute("aria-expanded", "false");
          menu.style.display = "none";
        }
      }

      toggle.addEventListener("click", function (e) {
        e.stopPropagation();
        var isOpen = dd.classList.contains("custom-dropdown--open");
        document.querySelectorAll(".custom-dropdown--open").forEach(function (other) {
          if (other !== dd) {
            other.classList.remove("custom-dropdown--open");
            var ot = other.querySelector(".custom-dropdown__toggle");
            var om = other.querySelector(".custom-dropdown__menu");
            if (ot) ot.setAttribute("aria-expanded", "false");
            if (om) om.style.display = "none";
          }
        });
        setOpen(!isOpen);
      });

      items.forEach(function (item) {
        item.addEventListener("click", function (e) {
          e.stopPropagation();
          var val = item.getAttribute("data-value");
          var text = item.querySelector(".custom-dropdown__item-text");
          if (hiddenInput && val) {
            hiddenInput.value = val;
            hiddenInput.dispatchEvent(new Event("input", { bubbles: true }));
            hiddenInput.dispatchEvent(new Event("change", { bubbles: true }));
          }
          if (label && text) {
            label.textContent = text.textContent;
          }
          items.forEach(function (it) {
            var isSel = (it === item);
            it.classList.toggle("custom-dropdown__item--selected", isSel);
            it.setAttribute("aria-selected", isSel ? "true" : "false");
          });
          setOpen(false);
        });
      });
    });

    document.addEventListener("click", function (e) {
      if (!e.target.closest(".custom-dropdown")) {
        document.querySelectorAll(".custom-dropdown--open").forEach(function (dd) {
          dd.classList.remove("custom-dropdown--open");
          var toggle = dd.querySelector(".custom-dropdown__toggle");
          var menu = dd.querySelector(".custom-dropdown__menu");
          if (toggle) toggle.setAttribute("aria-expanded", "false");
          if (menu) menu.style.display = "none";
        });
      }
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") {
        document.querySelectorAll(".custom-dropdown--open").forEach(function (dd) {
          dd.classList.remove("custom-dropdown--open");
          var toggle = dd.querySelector(".custom-dropdown__toggle");
          var menu = dd.querySelector(".custom-dropdown__menu");
          if (toggle) toggle.setAttribute("aria-expanded", "false");
          if (menu) menu.style.display = "none";
        });
      }
    });
  }

  /* --- Submit Bridge untuk AI Source & Solver Script --------------------- */
  function installChallengeSubmitBridge() {
    var bridge = window.CTFd && window.CTFd.pages && window.CTFd.pages.challenge;
    if (!bridge || bridge._tecartInstalled) return false;

    bridge.submitChallenge = function (challengeId, submission, preview) {
      var form = new FormData();
      form.append("challenge_id", challengeId);
      form.append("submission", submission);

      var aiInput = document.getElementById("tecart-ai-source");
      if (aiInput && aiInput.value) {
        form.append("ai_source", aiInput.value);
      }

      var fileInput = document.getElementById("tecart-solver-file");
      if (fileInput && fileInput.files && fileInput.files.length > 0) {
        form.append("solver_file", fileInput.files[0], fileInput.files[0].name);
      }

      var url = "/api/v1/challenges/attempt" + (preview === true ? "?preview=true" : "");
      var headers = { Accept: "application/json" };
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

    bridge._tecartInstalled = true;
    return true;
  }

  /* --- Isi otomatis dari Alpine ------------------------------------------
     Beberapa komponen CTFd core (mis. modal challenge) dirender ulang oleh
     Alpine. Kita tidak menyentuhnya; fungsi ini hanya menyiapkan hal-hal
     statis sedini mungkin. */
  /* --- Audio / BGM Controller (Continuous with ON/OFF State) --- */
  function initAudioPlayer() {
    var soundBtn = document.querySelector(".sound-switch");
    if (!soundBtn) return;

    var bgm = null;
    var bgmUrl = "/themes/tecart/static/sounds/tecart-bgm.wav";
    var STORAGE_KEY_STATE = "tecart_bgm_enabled";
    var STORAGE_KEY_TIME = "tecart_bgm_time";

    function getAudio() {
      if (!bgm) {
        bgm = new Audio(bgmUrl);
        bgm.loop = true;
        bgm.volume = 0.35;
      }
      return bgm;
    }

    var isEnabled = localStorage.getItem(STORAGE_KEY_STATE) === "true";
    var savedTime = parseFloat(localStorage.getItem(STORAGE_KEY_TIME) || "0");

    updateUI(isEnabled);

    if (isEnabled) {
      var a = getAudio();
      if (!isNaN(savedTime) && savedTime > 0) {
        try {
          a.currentTime = savedTime;
        } catch (e) {}
      }
      startPlayback();
    }

    function startPlayback() {
      var a = getAudio();
      var promise = a.play();
      if (promise !== undefined) {
        promise.catch(function () {
          // If browser blocked autoplay, start on first interaction
          var onFirstClick = function () {
            if (localStorage.getItem(STORAGE_KEY_STATE) === "true") {
              a.play().catch(function () {});
            }
            document.removeEventListener("click", onFirstClick);
          };
          document.addEventListener("click", onFirstClick, { once: true });
        });
      }
    }

    function stopPlayback() {
      if (bgm) {
        bgm.pause();
        try {
          localStorage.setItem(STORAGE_KEY_TIME, bgm.currentTime.toString());
        } catch (e) {}
      }
    }

    // Save playback position periodically and before navigating away
    setInterval(function () {
      if (bgm && !bgm.paused) {
        try {
          localStorage.setItem(STORAGE_KEY_TIME, bgm.currentTime.toString());
        } catch (e) {}
      }
    }, 1000);

    window.addEventListener("beforeunload", function () {
      if (bgm && !bgm.paused) {
        try {
          localStorage.setItem(STORAGE_KEY_TIME, bgm.currentTime.toString());
        } catch (e) {}
      }
    });

    soundBtn.addEventListener("click", function (e) {
      e.preventDefault();
      var currentlyEnabled = localStorage.getItem(STORAGE_KEY_STATE) === "true";
      var nextState = !currentlyEnabled;
      try {
        localStorage.setItem(STORAGE_KEY_STATE, nextState.toString());
      } catch (e) {}

      if (nextState) {
        startPlayback();
      } else {
        stopPlayback();
      }
      updateUI(nextState);
    });

    function updateUI(playing) {
      var icon = soundBtn.querySelector("i");
      if (playing) {
        soundBtn.classList.remove("is-muted");
        soundBtn.classList.add("is-playing");
        soundBtn.setAttribute("title", "Musik: Nyala (Klik untuk mematikan)");
        soundBtn.setAttribute("aria-label", "Musik nyala");
        if (icon) {
          icon.className = "fas fa-volume-up";
        }
      } else {
        soundBtn.classList.remove("is-playing");
        soundBtn.classList.add("is-muted");
        soundBtn.setAttribute("title", "Musik: Mati (Klik untuk menyalakan)");
        soundBtn.setAttribute("aria-label", "Musik mati");
        if (icon) {
          icon.className = "fas fa-volume-mute";
        }
      }
    }
  }


  /* --------------------------------------------------------------------------
     Theme Switcher (Day / Night Mode Toggle)
     -------------------------------------------------------------------------- */
  function initTheme() {
    var STORAGE_KEY = "tecart-theme";
    var savedTheme = localStorage.getItem(STORAGE_KEY);
    var prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
    var currentTheme = savedTheme || (prefersDark ? "dark" : "light");

    function updateThemeUI(theme) {
      document.documentElement.setAttribute("data-theme", theme);
      document.documentElement.setAttribute("data-bs-theme", theme);
      if (document.body) {
        document.body.setAttribute("data-theme", theme);
        document.body.setAttribute("data-bs-theme", theme);
      }
      var btns = document.querySelectorAll(".theme-switch");
      btns.forEach(function (btn) {
        var icon = btn.querySelector("i");
        if (theme === "dark") {
          btn.setAttribute("title", "Mode Malam (Klik untuk Mode Siang)");
          btn.setAttribute("aria-label", "Switch to light theme");
          if (icon) {
            icon.className = "fas fa-moon";
          }
        } else {
          btn.setAttribute("title", "Mode Siang (Klik untuk Mode Malam)");
          btn.setAttribute("aria-label", "Switch to dark theme");
          if (icon) {
            icon.className = "fas fa-sun";
          }
        }
      });
      // Ensure active hero video is playing smoothly on theme switch
      var videos = document.querySelectorAll(".home-hero__video, .page-head__video");
      videos.forEach(function (v) {
        if (v.paused) {
          var p = v.play();
          if (p && typeof p.catch === "function") p.catch(function () {});
        }
      });
    }

    updateThemeUI(currentTheme);

    document.addEventListener("click", function (e) {
      var btn = e.target.closest(".theme-switch");
      if (!btn) return;
      var activeTheme = document.documentElement.getAttribute("data-theme") || "light";
      var nextTheme = activeTheme === "dark" ? "light" : "dark";
      localStorage.setItem(STORAGE_KEY, nextTheme);
      updateThemeUI(nextTheme);
    });
  }

  function ready(fn) {
    if (document.readyState === "loading") {
      document.addEventListener("DOMContentLoaded", fn);
    } else {
      fn();
    }
  }

  ready(function () {
    disableSSE();
    markActiveNav();
    initParallax();
    initPasswordReveal();
    initCustomDropdowns();
    installChallengeSubmitBridge();
    initAudioPlayer();
    initTheme();

    // Listener otomatis label nama berkas solver
    document.addEventListener("change", function (e) {
      if (e.target && e.target.id === "tecart-solver-file") {
        var nameEl = document.querySelector(".tecart-solver-picker__name");
        if (nameEl) {
          var fname = (e.target.files && e.target.files[0]) ? e.target.files[0].name : "No file chosen";
          nameEl.textContent = fname;
        }
      }
    });

    window.addEventListener("shown.bs.modal", function () {
      installChallengeSubmitBridge();
    initAudioPlayer();
    });
    window.addEventListener("load-challenge", function () {
      setTimeout(installChallengeSubmitBridge, 100);
    });
  });
})();
