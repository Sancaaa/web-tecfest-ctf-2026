/**
 * TECART - animasi "peti harta" untuk Easter Egg.
 * Theme: TecArt - WebTecFest 2026
 *
 * Dipakai bersama oleh:
 *   - easter-rooster.js  (halaman Scoreboard: ayam berkeliaran)
 *   - easter-penguasa.js (halaman Challenges: semua challenge solved x/x)
 *
 * Alur animasi (mirip mini game Mancing Mania, tetapi bentuk petinya berbeda):
 *   1. Peti jatuh dari atas lalu memantul
 *   2. Peti bergetar
 *   3. Tutup peti terbuka (celah cahaya -> terbuka penuh) + sinar + konfeti,
 *      bendera emas melayang keluar
 *   4. Kartu hasil muncul berisi flag + tombol SALIN
 *
 * API:
 *   window.TecartChest.open({
 *     variant: "rooster" | "ruler",   // bentuk peti
 *     title, name, desc, flag, note,   // teks kartu
 *     isNew: bool,                     // lencana "Baru!"
 *     persist: bool,                   // true = tidak bisa ditutup ESC/klik latar
 *     onClose: function,
 *   })
 *
 * Seluruh gambar peti digambar dari peta piksel (tanpa emoji / aset gambar)
 * agar tampil konsisten di semua OS.
 */

(function () {
  "use strict";

  if (window.TecartChest) return;

  /* ------------------------------------------------------------------ */
  /* Sprite piksel                                                       */
  /* ------------------------------------------------------------------ */
  var COLS = 16;

  var CHESTS = {
    // Peti Kandang Ayam: merah lumbung, tutup melengkung, jengger di tengah
    rooster: {
      name: "Peti Kandang Ayam",
      pal: {
        K: "#2e1410",
        R: "#e8553f",
        r: "#c0392b",
        d: "#8a2219",
        o: "#ff9f1c",
        Y: "#ffd23f",
        w: "#fff3d6",
        C: "#ff4f23",
        b: "#c8402f",
        B: "#e0614a",
        n: "#4a1d12",
        g: "#ffe98a",
        G: "#fff7c2",
      },
      lid: [
        "....KKKKKKKK....",
        "..KKRRRRRRRRKK..",
        ".KRRRRRCCRRRRRK.",
        "KRRooRRCCRRooRRK",
        "KRRooRRYYRRooRRK",
        "KrrooddYYddoodrK",
      ],
      body: [
        "KKKKKKKKKKKKKKKK",
        "KbbooBBYYBBoobbK",
        "KbbooBYKKYBoobbK",
        "KbbooBBYYBBoobbK",
        "KbbooBBBBBBoobbK",
        "KddooddddddooddK",
        "KKKKKKKKKKKKKKKK",
      ],
      openLid: [
        "..KKKKKKKKKKKK..",
        ".KddddddddddddK.",
        "KddooddddddooddK",
        "KddooddddddooddK",
        "KdddddddddddddrK",
        "KKKKKKKKKKKKKKKK",
      ],
      inner: [
        ".KnnnnngGGgnnnK.",
        "KnnnngGGYYGgnnnK",
        "KnnnoYYYwwYYonnK",
        "KKKKKKKKKKKKKKKK",
      ],
      confetti: ["#ff4f23", "#ffd23f", "#fff3d6", "#ff9f1c", "#e8553f"],
      glow: "255,190,80",
      flagFill: "#ffd23f",
    },

    // Peti Sang Penguasa: ungu kerajaan, tutup datar bermahkota emas
    ruler: {
      name: "Peti Sang Penguasa",
      pal: {
        K: "#150f2e",
        p: "#4b2a8f",
        P: "#7a52d6",
        q: "#2f1a63",
        s: "#e3e9f5",
        S: "#8f9bb8",
        Y: "#ffd23f",
        y: "#e6a700",
        G: "#3be3a1",
        R: "#ff4d6d",
        n: "#1a0f3a",
        g: "#ffe98a",
        w: "#fff7c2",
      },
      lid: [
        "...K..K.KK.K..K.",
        "..KYK.KYYYK.KYK.",
        "..KYYKKYRYKKYYK.",
        "..KYYYYYYYYYYYK.",
        "..KyyyyyyyyyyyK.",
        ".KKKKKKKKKKKKKKK",
        "KPPPPPPPPPPPPPPK",
        "KPppppppppppppPK",
        "KPpssssssssssqPK",
        "KqqqqqqqqqqqqqqK",
      ],
      body: [
        "KKKKKKKKKKKKKKKK",
        "KSSsssSSYYSSsssK",
        "KpPPPPPPYKYPPPpK",
        "KpPPGPPPYYPPRPpK",
        "KpPPPPPPPPPPPPpK",
        "KqpppppppppppppK",
        "KqqqqqqqqqqqqqqK",
        "KKKKKKKKKKKKKKKK",
      ],
      openLid: [
        "..KKKKKKKKKKKK..",
        ".KqqqqqqqqqqqqK.",
        "KqqSSSSSSSSSSqqK",
        "KqqqqqqqqqqqqqqK",
        "KqqqqYYYYYYqqqqK",
        "KKKKKKKKKKKKKKKK",
      ],
      inner: [
        ".KnnnnngGGgnnnK.",
        "KnnnngGGwwGgnnnK",
        "KnnnYYYYYYYYYnnK",
        "KKKKKKKKKKKKKKKK",
      ],
      confetti: ["#ffd23f", "#7a52d6", "#3be3a1", "#ff4d6d", "#e3e9f5"],
      glow: "190,150,255",
      flagFill: "#ff4d6d",
    },
  };

  // Bendera kecil yang melayang keluar dari peti ("F" diisi warna varian)
  var FLAG_ITEM = {
    map: [
      "p.........",
      "pKKKKKK...",
      "pKFFFFFKK.",
      "pKFFFFFFFK",
      "pKFFFFFFFK",
      "pKFFFFFFK.",
      "pKFFFFKK..",
      "pKKKKK....",
      "p.........",
      "p.........",
      "p.........",
    ],
    pal: { p: "#d9a066", K: "#2b1d14" },
  };

  function makeCanvas(w, h) {
    var cv = document.createElement("canvas");
    cv.width = w;
    cv.height = h;
    return cv;
  }

  function drawMap(rows, pal, u, padTop, totalH) {
    var cv = makeCanvas(COLS * u, totalH * u);
    var c = cv.getContext("2d");
    for (var y = 0; y < rows.length; y++) {
      var row = rows[y];
      for (var x = 0; x < row.length; x++) {
        var ch = row.charAt(x);
        if (ch === "." || !pal[ch]) continue;
        c.fillStyle = pal[ch];
        c.fillRect(x * u, (y + padTop) * u, u, u);
      }
    }
    return cv;
  }

  // Tiga bingkai: tertutup, celah cahaya, terbuka penuh (rata bawah)
  function chestFrames(key, u) {
    var d = CHESTS[key];
    var slit = ["K" + "gggggggggggggg" + "K", "K" + "wwwwwwwwwwwwww" + "K"];
    var maps = {
      closed: d.lid.concat(d.body),
      ajar: d.lid.concat(slit, d.body),
      open: d.openLid.concat(d.inner, d.body.slice(1)),
    };
    var maxH = 0;
    Object.keys(maps).forEach(function (k) {
      maxH = Math.max(maxH, maps[k].length);
    });
    var out = { width: COLS * u, height: maxH * u };
    Object.keys(maps).forEach(function (k) {
      var cv = drawMap(maps[k], d.pal, u, maxH - maps[k].length, maxH);
      out[k] = cv.toDataURL("image/png");
    });
    return out;
  }

  function flagItemUrl(fill, u) {
    var map = FLAG_ITEM.map;
    var pal = { p: FLAG_ITEM.pal.p, K: FLAG_ITEM.pal.K, F: fill };
    var cv = makeCanvas(10 * u, map.length * u);
    var c = cv.getContext("2d");
    for (var y = 0; y < map.length; y++) {
      for (var x = 0; x < map[y].length; x++) {
        var ch = map[y].charAt(x);
        if (ch === "." || !pal[ch]) continue;
        c.fillStyle = pal[ch];
        c.fillRect(x * u, y * u, u, u);
      }
    }
    return cv.toDataURL("image/png");
  }

  var frameCache = {};
  function framesFor(key) {
    if (!frameCache[key]) frameCache[key] = chestFrames(key, 8);
    return frameCache[key];
  }

  /* ------------------------------------------------------------------ */
  /* Util                                                                */
  /* ------------------------------------------------------------------ */
  function rand(a, b) {
    return a + Math.random() * (b - a);
  }

  function reducedMotion() {
    try {
      return window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    } catch (e) {
      return false;
    }
  }

  /* ------------------------------------------------------------------ */
  /* Efek suara 8-bit (WebAudio, tanpa berkas eksternal)                 */
  /* ------------------------------------------------------------------ */
  var Sfx = {
    ctx: null,
    allowed: function () {
      try {
        return window.localStorage.getItem("tecart_fish_sfx") !== "false";
      } catch (e) {
        return true;
      }
    },
    ensure: function () {
      if (!this.allowed()) return null;
      try {
        if (!this.ctx) {
          var AC = window.AudioContext || window.webkitAudioContext;
          if (AC) this.ctx = new AC();
        }
        if (this.ctx && this.ctx.state === "suspended") this.ctx.resume();
        return this.ctx;
      } catch (e) {
        return null;
      }
    },
    tone: function (freq, type, duration, delay, vol) {
      var ctx = this.ensure();
      if (!ctx) return;
      try {
        var t0 = ctx.currentTime + (delay || 0);
        var osc = ctx.createOscillator();
        var gain = ctx.createGain();
        osc.type = type || "square";
        osc.frequency.setValueAtTime(freq, t0);
        gain.gain.setValueAtTime(vol || 0.1, t0);
        gain.gain.exponentialRampToValueAtTime(0.001, t0 + duration);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start(t0);
        osc.stop(t0 + duration);
      } catch (e) {}
    },
    drop: function () {
      this.tone(220, "triangle", 0.12, 0.36, 0.16);
      this.tone(140, "triangle", 0.1, 0.62, 0.14);
    },
    shake: function () {
      this.tone(330, "square", 0.06, 0, 0.1);
      this.tone(392, "square", 0.06, 0.25, 0.1);
      this.tone(440, "square", 0.06, 0.5, 0.12);
    },
    fanfare: function () {
      var self = this;
      [523.25, 659.25, 783.99, 1046.5].forEach(function (f, i) {
        self.tone(f, "square", 0.18, i * 0.1, 0.16);
      });
    },
  };

  /* ------------------------------------------------------------------ */
  /* DOM                                                                 */
  /* ------------------------------------------------------------------ */
  var els = null;
  var state = null; // sesi animasi yang sedang berjalan

  function ensureDom() {
    if (els) return els;

    var root = document.createElement("div");
    root.className = "egg-modal";
    root.setAttribute("role", "dialog");
    root.setAttribute("aria-modal", "true");
    root.setAttribute("aria-labelledby", "eggTitle");
    root.setAttribute("aria-hidden", "true");
    root.innerHTML =
      '<canvas class="egg-fx" aria-hidden="true"></canvas>' +
      '<div class="egg-modal__inner">' +
      '<div class="egg-stage" aria-hidden="true">' +
      '<div class="egg-chest">' +
      '<div class="egg-rays"></div>' +
      '<img class="egg-chest__img" alt="" draggable="false">' +
      '<img class="egg-chest__flag" alt="" draggable="false">' +
      "</div>" +
      "</div>" +
      '<div class="egg-card" tabindex="-1">' +
      '<span class="egg-card__badge" hidden>Baru!</span>' +
      '<h4 class="egg-card__title" id="eggTitle"></h4>' +
      '<p class="egg-card__name"></p>' +
      '<p class="egg-card__desc"></p>' +
      '<div class="egg-flag">' +
      "<code></code>" +
      '<button type="button" class="egg-copy">SALIN</button>' +
      "</div>" +
      '<p class="egg-card__note" hidden></p>' +
      '<button type="button" class="egg-close">Tutup</button>' +
      "</div>" +
      '<p class="egg-skip" aria-hidden="true">Klik untuk melewati animasi</p>' +
      "</div>" +
      '<span class="egg-live visually-hidden" aria-live="polite"></span>';
    document.body.appendChild(root);

    els = {
      root: root,
      fx: root.querySelector(".egg-fx"),
      stage: root.querySelector(".egg-stage"),
      chest: root.querySelector(".egg-chest"),
      chestImg: root.querySelector(".egg-chest__img"),
      flagImg: root.querySelector(".egg-chest__flag"),
      card: root.querySelector(".egg-card"),
      badge: root.querySelector(".egg-card__badge"),
      title: root.querySelector(".egg-card__title"),
      name: root.querySelector(".egg-card__name"),
      desc: root.querySelector(".egg-card__desc"),
      note: root.querySelector(".egg-card__note"),
      flagBox: root.querySelector(".egg-flag"),
      flagCode: root.querySelector(".egg-flag code"),
      copyBtn: root.querySelector(".egg-copy"),
      closeBtn: root.querySelector(".egg-close"),
      live: root.querySelector(".egg-live"),
    };

    els.copyBtn.addEventListener("click", copyFlag);
    els.closeBtn.addEventListener("click", function () {
      close();
    });
    root.addEventListener("click", function (ev) {
      if (!state) return;
      if (!state.cardShown) {
        // Lewati animasi
        skipToCard();
        return;
      }
      if (ev.target === root && !state.opts.persist) close();
    });
    document.addEventListener("keydown", onKeydown, true);

    return els;
  }

  function onKeydown(ev) {
    if (!state) return;
    if (ev.key === "Escape") {
      ev.preventDefault();
      ev.stopPropagation();
      if (!state.cardShown) skipToCard();
      else if (!state.opts.persist) close();
      return;
    }
    if (ev.key === "Tab" && state.cardShown) {
      var list = [els.copyBtn, els.closeBtn];
      var idx = list.indexOf(document.activeElement);
      if (idx === -1) {
        ev.preventDefault();
        list[0].focus();
      } else if (ev.shiftKey && idx === 0) {
        ev.preventDefault();
        list[list.length - 1].focus();
      } else if (!ev.shiftKey && idx === list.length - 1) {
        ev.preventDefault();
        list[0].focus();
      }
    } else if (ev.key === "Tab") {
      ev.preventDefault();
    }
  }

  /* ------------------------------------------------------------------ */
  /* Partikel (konfeti piksel + kilau)                                   */
  /* ------------------------------------------------------------------ */
  function fxResize() {
    var cv = els.fx;
    var dpr = 1;
    cv.width = Math.max(1, Math.floor(window.innerWidth * dpr));
    cv.height = Math.max(1, Math.floor(window.innerHeight * dpr));
  }

  function chestMouth() {
    var r = els.chest.getBoundingClientRect();
    return { x: r.left + r.width / 2, y: r.top + r.height * 0.35 };
  }

  function burst(n) {
    var p = chestMouth();
    var colors = state.def.confetti;
    for (var i = 0; i < n; i++) {
      var ang = rand(-Math.PI * 0.95, -Math.PI * 0.05);
      var sp = rand(3, 9.5);
      state.particles.push({
        x: p.x + rand(-18, 18),
        y: p.y,
        vx: Math.cos(ang) * sp,
        vy: Math.sin(ang) * sp,
        g: 0.22,
        life: rand(55, 95),
        max: 95,
        size: Math.random() < 0.35 ? 8 : 5,
        color: colors[(Math.random() * colors.length) | 0],
      });
    }
  }

  function sparkle() {
    var p = chestMouth();
    var colors = state.def.confetti;
    state.particles.push({
      x: p.x + rand(-80, 80),
      y: p.y + rand(-70, 30),
      vx: rand(-0.3, 0.3),
      vy: rand(-1.1, -0.3),
      g: -0.005,
      life: rand(30, 55),
      max: 55,
      size: 4,
      color: colors[(Math.random() * colors.length) | 0],
      star: true,
    });
  }

  function fxLoop() {
    if (!state) return;
    state.raf = window.requestAnimationFrame(fxLoop);
    var c = els.fx.getContext("2d");
    c.clearRect(0, 0, els.fx.width, els.fx.height);
    c.imageSmoothingEnabled = false;
    if (state.sparkling && state.frame % 4 === 0) sparkle();
    state.frame++;
    for (var i = state.particles.length - 1; i >= 0; i--) {
      var pt = state.particles[i];
      pt.life--;
      if (pt.life <= 0) {
        state.particles.splice(i, 1);
        continue;
      }
      pt.vy += pt.g;
      pt.x += pt.vx;
      pt.y += pt.vy;
      c.globalAlpha = Math.min(1, pt.life / (pt.max * 0.5));
      c.fillStyle = pt.color;
      var sx = Math.round(pt.x);
      var sy = Math.round(pt.y);
      if (pt.star) {
        c.fillRect(sx - 2, sy, 6, 2);
        c.fillRect(sx, sy - 2, 2, 6);
      } else {
        c.fillRect(sx, sy, pt.size, pt.size);
      }
    }
    c.globalAlpha = 1;
  }

  /* ------------------------------------------------------------------ */
  /* Alur animasi                                                        */
  /* ------------------------------------------------------------------ */
  function later(fn, ms) {
    var id = window.setTimeout(function () {
      if (!state) return;
      fn();
    }, ms);
    state.timers.push(id);
  }

  function clearTimers() {
    if (!state) return;
    state.timers.forEach(function (id) {
      window.clearTimeout(id);
    });
    state.timers = [];
  }

  function setFrame(name) {
    els.chestImg.src = state.frames[name];
  }

  function openLid() {
    if (state.opened) return;
    state.opened = true;
    els.root.classList.remove("is-shaking");
    setFrame("ajar");
    later(
      function () {
        setFrame("open");
        els.root.classList.add("is-open");
        Sfx.fanfare();
        if (!state.reduced) burst(70);
        state.sparkling = !state.reduced;
      },
      state.reduced ? 0 : 260,
    );
  }

  function showCard() {
    if (state.cardShown) return;
    state.cardShown = true;
    els.root.classList.add("show-card");
    els.root.classList.add("is-open");
    els.live.textContent = state.opts.title + " " + state.opts.flag;
    var skipHint = els.root.querySelector(".egg-skip");
    if (skipHint) skipHint.hidden = true;
    later(
      function () {
        els.copyBtn.focus({ preventScroll: true });
      },
      state.reduced ? 0 : 60,
    );
  }

  function skipToCard() {
    if (!state || state.cardShown) return;
    clearTimers();
    if (!state.opened) {
      state.opened = true;
      setFrame("open");
      els.root.classList.remove("is-shaking");
      els.root.classList.add("is-open");
      if (!state.reduced) burst(40);
    }
    showCard();
  }

  function fillCard(opts) {
    els.title.textContent = opts.title || "";
    els.name.textContent = opts.name || state.def.name;
    els.desc.textContent = opts.desc || "";
    els.badge.hidden = !opts.isNew;
    els.flagCode.textContent = opts.flag || "";
    els.copyBtn.textContent = "SALIN";
    if (opts.note) {
      els.note.textContent = opts.note;
      els.note.hidden = false;
    } else {
      els.note.textContent = "";
      els.note.hidden = true;
    }
    els.closeBtn.textContent = opts.closeLabel || "Tutup";
  }

  function open(opts) {
    opts = opts || {};
    if (!opts.flag) return;
    if (state) close(true);
    ensureDom();

    var key = CHESTS[opts.variant] ? opts.variant : "rooster";
    var def = CHESTS[key];
    var frames = framesFor(key);

    state = {
      opts: opts,
      def: def,
      frames: frames,
      timers: [],
      particles: [],
      frame: 0,
      raf: 0,
      opened: false,
      cardShown: false,
      sparkling: false,
      reduced: reducedMotion(),
      prevFocus: document.activeElement,
    };

    fillCard(opts);

    els.root.setAttribute("data-variant", key);
    els.root.style.setProperty("--egg-glow", def.glow);
    els.root.classList.remove("is-open", "show-card", "is-shaking", "is-dropping");
    els.root.classList.toggle("is-reduced", state.reduced);
    els.chestImg.width = frames.width;
    els.chestImg.height = frames.height;
    els.flagImg.src = flagItemUrl(def.flagFill, 4);
    setFrame("closed");

    var skipHint = els.root.querySelector(".egg-skip");
    if (skipHint) skipHint.hidden = false;

    document.documentElement.classList.add("egg-lock");
    els.root.classList.add("active");
    els.root.setAttribute("aria-hidden", "false");
    fxResize();
    window.addEventListener("resize", fxResize);
    if (opts.persist) window.addEventListener("beforeunload", warnUnload);

    state.raf = window.requestAnimationFrame(fxLoop);

    if (state.reduced) {
      openLid();
      later(showCard, 120);
      return;
    }

    // 1. jatuh + pantul, 2. getar, 3. buka, 4. kartu
    // (kelas dipasang di frame berikutnya agar animasi CSS mulai dari awal)
    Sfx.drop();
    window.requestAnimationFrame(function () {
      if (!state) return;
      els.root.classList.add("is-dropping");
    });
    later(function () {
      els.root.classList.remove("is-dropping");
      els.root.classList.add("is-shaking");
      Sfx.shake();
    }, 800);
    later(openLid, 1700);
    later(showCard, 2850);
  }

  function warnUnload(ev) {
    ev.preventDefault();
    ev.returnValue = "";
    return "";
  }

  function close(silent) {
    if (!state) return;
    var s = state;
    clearTimers();
    window.cancelAnimationFrame(s.raf);
    window.removeEventListener("resize", fxResize);
    window.removeEventListener("beforeunload", warnUnload);
    state = null;

    els.root.classList.remove(
      "active",
      "is-open",
      "show-card",
      "is-shaking",
      "is-dropping",
    );
    els.root.setAttribute("aria-hidden", "true");
    document.documentElement.classList.remove("egg-lock");
    var c = els.fx.getContext("2d");
    c.clearRect(0, 0, els.fx.width, els.fx.height);

    if (silent) return;
    try {
      if (s.prevFocus && s.prevFocus.classList && s.prevFocus.classList.contains("egg-rooster")) {
        if (typeof s.prevFocus.blur === "function") s.prevFocus.blur();
      } else if (s.prevFocus && typeof s.prevFocus.focus === "function") {
        s.prevFocus.focus({ preventScroll: true });
      }
    } catch (e) {}
    if (typeof s.opts.onClose === "function") {
      try {
        s.opts.onClose();
      } catch (e) {}
    }
  }

  /* ------------------------------------------------------------------ */
  /* Salin flag                                                          */
  /* ------------------------------------------------------------------ */
  function copyFlag() {
    if (!state) return;
    var flag = state.opts.flag;
    var btn = els.copyBtn;
    var done = function (ok) {
      btn.textContent = ok ? "TERSALIN!" : "BLOK MANUAL";
      window.setTimeout(function () {
        btn.textContent = "SALIN";
      }, 2000);
    };
    var fallbackCopy = function () {
      var ok = false;
      try {
        var ta = document.createElement("textarea");
        ta.value = flag;
        ta.setAttribute("readonly", "");
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        ok = document.execCommand("copy");
        document.body.removeChild(ta);
      } catch (e) {
        ok = false;
      }
      if (!ok) {
        try {
          var sel = window.getSelection();
          var range = document.createRange();
          range.selectNodeContents(els.flagCode);
          sel.removeAllRanges();
          sel.addRange(range);
        } catch (e) {}
      }
      done(ok);
    };
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(flag).then(
        function () {
          done(true);
        },
        function () {
          fallbackCopy();
        },
      );
      return;
    }
    fallbackCopy();
  }

  window.TecartChest = {
    open: open,
    close: function () {
      close();
    },
    isOpen: function () {
      return !!state;
    },
  };
})();
