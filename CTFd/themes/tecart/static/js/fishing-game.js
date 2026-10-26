/**
 * Route XXI - "Mancing Mania": mini game memancing bergaya Stardew Valley.
 * Theme: TecArt - WebTecFest 2026
 * Flag Prize: TecFest26{M4nc1ng_m4NiA}
 *
 * Alur (sesuai Stardew Valley):
 *   1. LEMPAR  - lempar kail ke sungai
 *   2. TARIK   - tunggu tanda "!" lalu tarik secepatnya
 *   3. TAHAN   - tahan tombol/SPASI agar bar hijau tetap menempel pada ikan
 *
 * Catatan teknis:
 *   - Simulasi memakai fixed timestep 60 Hz, jadi kecepatan game sama di
 *     monitor 60/120/144 Hz (versi lama dihitung per frame).
 *   - SPASI hanya ditangkap saat area game / tombol aksinya sedang fokus,
 *     sehingga scroll halaman tetap berfungsi.
 *   - Seluruh gambar ikan/benda digambar dari peta piksel (tanpa emoji) agar
 *     tampil konsisten di semua OS.
 */

(function () {
  "use strict";

  /* ------------------------------------------------------------------ */
  /* Konstanta & util                                                    */
  /* ------------------------------------------------------------------ */
  var W = 640;
  var H = 384;
  var STEP_MS = 1000 / 60;
  var FLAG = "TecFest26{M4nc1ng_m4NiA}";

  var LS = {
    count: "tecart_fish_count",
    score: "tecart_fish_score",
    flag: "tecart_flag_unlocked",
    log: "tecart_fish_log",
    sfx: "tecart_fish_sfx",
  };

  // Geometri adegan
  var WATER_Y = 158;
  var DECK_Y = 150;
  var FARMER_X = 96;
  var FARMER_U = 3;
  var FARMER_Y = DECK_Y - 20 * FARMER_U;
  var ROD_LEN = 104;

  // Geometri meter menarik ikan
  var MX = 552;
  var MW = 34;
  var MY = 46;
  var MH = 270;
  var BAR_H = 118; // Bar hijau lebih tinggi (44% dari meter) agar sangat pemaaf dan mudah dimainkan

  function lsGet(key, fallback) {
    try {
      var v = window.localStorage.getItem(key);
      return v === null ? fallback : v;
    } catch (e) {
      return fallback;
    }
  }

  function lsSet(key, value) {
    try {
      window.localStorage.setItem(key, String(value));
    } catch (e) {
      /* mode privat: abaikan */
    }
  }

  function submitFishingScore(score, fishCount) {
    try {
      var guestId = localStorage.getItem("tecart_angler_id");
      if (!guestId) {
        guestId = "angler_" + Math.random().toString(36).substring(2, 10);
        localStorage.setItem("tecart_angler_id", guestId);
      }
      var guestName =
        localStorage.getItem("tecart_angler_name") ||
        "Kamu (Nelayan Route XXI)";
      var nonce =
        (window.init && window.init.csrfNonce) ||
        (window.CTFd && window.CTFd.config && window.CTFd.config.csrfNonce) ||
        "";

      fetch("/api/v1/fishing/score", {
        method: "POST",
        credentials: "same-origin",
        headers: {
          "Content-Type": "application/json",
          Accept: "application/json",
          "CSRF-Token": nonce,
        },
        body: JSON.stringify({
          score: score,
          fish_count: fishCount,
          guest_id: guestId,
          guest_name: guestName,
        }),
      }).catch(function () {});
    } catch (e) {}
  }

  function rand(a, b) {
    return a + Math.random() * (b - a);
  }
  function clamp(v, a, b) {
    return Math.max(a, Math.min(b, v));
  }
  function lerp(a, b, t) {
    return a + (b - a) * t;
  }
  function easeOut(t) {
    return 1 - Math.pow(1 - t, 3);
  }

  function hexToRgb(hex) {
    var n = parseInt(hex.slice(1), 16);
    return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
  }

  function mix(c1, c2, t) {
    var a = hexToRgb(c1);
    var b = hexToRgb(c2);
    return (
      "rgb(" +
      Math.round(lerp(a[0], b[0], t)) +
      "," +
      Math.round(lerp(a[1], b[1], t)) +
      "," +
      Math.round(lerp(a[2], b[2], t)) +
      ")"
    );
  }

  function seeded(seed) {
    var s = seed >>> 0;
    return function () {
      s = (s + 0x6d2b79f5) >>> 0;
      var t = s;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function makeCanvas(w, h) {
    var cv = document.createElement("canvas");
    cv.width = w;
    cv.height = h;
    return cv;
  }

  function rect(c, x, y, w, h, color) {
    c.fillStyle = color;
    c.fillRect(Math.round(x), Math.round(y), w, h);
  }

  // Lingkaran berundak (pixel circle)
  function pixelCircle(c, cx, cy, r, u, color) {
    c.fillStyle = color;
    for (var dy = -r; dy <= r; dy += u) {
      var half = Math.floor(Math.sqrt(Math.max(0, r * r - dy * dy)) / u) * u;
      c.fillRect(cx - half, cy + dy, half * 2 || u, u);
    }
  }

  /* ------------------------------------------------------------------ */
  /* Sprite piksel                                                       */
  /* ------------------------------------------------------------------ */
  var FISH_BASE = [
    "......KKKK....",
    "..K.KKbbbbKK..",
    ".KfKbbbbbbbbK.",
    "KffKbbbbbbbebK",
    ".KfKllllllllK.",
    "..K.KKlllKK...",
    "......KKKK....",
  ];

  var TROUT_MAP = FISH_BASE.slice();
  TROUT_MAP[3] = "KffKbppppppebK";
  TROUT_MAP[2] = ".KfKbbbppbbbK.";

  var CATFISH_MAP = FISH_BASE.map(function (row, i) {
    if (i === 2 || i === 4) return row + ".m";
    if (i === 3) return row + "mm";
    return row + "..";
  });

  var SPRITES = {
    carp: {
      map: FISH_BASE,
      pal: {
        K: "#3b2a20",
        b: "#e8893a",
        l: "#f7c98b",
        e: "#1a1a1a",
        f: "#c2571f",
      },
    },
    trout: {
      map: TROUT_MAP,
      pal: {
        K: "#2c3b3a",
        b: "#6fb3a0",
        l: "#f2dcd2",
        e: "#1a1a1a",
        f: "#4d8f80",
        p: "#e86f8c",
      },
    },
    catfish: {
      map: CATFISH_MAP,
      pal: {
        K: "#1f2a33",
        b: "#6b7f8f",
        l: "#b9c6cf",
        e: "#ffffff",
        f: "#4a5a68",
        m: "#1f2a33",
      },
    },
    floppy: {
      map: [
        "KKKKKKKKKK.",
        "KbbggggbbKK",
        "KbbggggbbbK",
        "KbbggggbbbK",
        "KbbbbbbbbbK",
        "KbbbbbbbbbK",
        "KbwwwwwwwbK",
        "KbwrwwwwwbK",
        "KbwwwwwrwbK",
        "KbwwwwwwwbK",
        "KKKKKKKKKKK",
      ],
      pal: {
        K: "#2b2d42",
        b: "#3a5a98",
        g: "#aab0b8",
        w: "#e9e2d0",
        r: "#b5651d",
      },
    },
    chest: {
      map: [
        "..KKKKKKKKKK..",
        ".KyyyyyyyyyyK.",
        "KyYYYYYYYYYYyK",
        "KyYYYYYYYYYYyK",
        "KKKKKKLLKKKKKK",
        "KnnnnnLLnnnnnK",
        "KnnnnnLKnnnnnK",
        "KnnnnnnnnnnnnK",
        "KNNNNNNNNNNNNK",
        "KKKKKKKKKKKKKK",
      ],
      pal: {
        K: "#3b2314",
        y: "#e6a700",
        Y: "#ffd24d",
        L: "#f4efe0",
        n: "#8a5a30",
        N: "#6b4423",
      },
    },
    farmer: {
      map: [
        "....KKKKKK....",
        "..KKhhhhhhKK..",
        ".KhhhhhhhhhhK.",
        "KHHHHHHHHHHHHK",
        ".KKrrssssssKK.",
        "..KrrsssKssK..",
        "..KrrsssssssK.",
        "...KKsssssKK..",
        "....KKKKKK....",
        "..KKcccccccK..",
        ".KcccccccccccK",
        ".KcccccccccsK.",
        ".KcccooooocccK",
        "..KKoooooooKK.",
        "...KoooKooooK.",
        "...KoooKooooK.",
        "...KoooKooooK.",
        "...KkkkKkkkkK.",
        "..KkkkkKkkkkkK",
        "..KKKKKKKKKKK.",
      ],
      pal: {
        K: "#2b1d14",
        h: "#f2cc6b",
        H: "#d0a23f",
        r: "#7a4a2a",
        s: "#f5c28f",
        c: "#4c85ab",
        o: "#6b4f3a",
        k: "#3b2a20",
      },
    },
  };

  var spriteCache = {};

  function sprite(key, u) {
    var id = key + "@" + u;
    if (spriteCache[id]) return spriteCache[id];
    var def = SPRITES[key];
    var h = def.map.length;
    var w = 0;
    def.map.forEach(function (r) {
      if (r.length > w) w = r.length;
    });
    var cv = makeCanvas(w * u, h * u);
    var c = cv.getContext("2d");
    for (var y = 0; y < h; y++) {
      for (var x = 0; x < def.map[y].length; x++) {
        var ch = def.map[y][x];
        if (ch === "." || !def.pal[ch]) continue;
        c.fillStyle = def.pal[ch];
        c.fillRect(x * u, y * u, u, u);
      }
    }
    spriteCache[id] = cv;
    return cv;
  }

  var iconCache = {};
  function spriteDataUrl(key, u) {
    var id = key + "@" + u;
    if (!iconCache[id]) iconCache[id] = sprite(key, u).toDataURL("image/png");
    return iconCache[id];
  }

  /* ------------------------------------------------------------------ */
  /* Data tangkapan                                                      */
  /* ------------------------------------------------------------------ */
  var ITEMS = [
    {
      id: "carp",
      sprite: "carp",
      name: "Ikan Mas Sungai (Carp)",
      score: 50,
      diff: 0.6,
      desc: "Ikan air tawar yang santai berenang di Kolam Keajaiban.",
    },
    {
      id: "trout",
      sprite: "trout",
      name: "Rainbow Trout",
      score: 100,
      diff: 0.8,
      desc: "Ikan berkilau warna-warni khas pedesaan TecArt.",
    },
    {
      id: "catfish",
      sprite: "catfish",
      name: "Legendary Catfish",
      score: 250,
      diff: 1.0,
      desc: "Ikan Lele raksasa yang ramah dan berenang perlahan di Kolam.",
    },
    {
      id: "floppy",
      sprite: "floppy",
      name: "Rusty Floppy Disk",
      score: 30,
      diff: 0.45,
      desc: 'Disket kuno 3.5" berisi artefak semua PR Kamu.',
    },
    {
      id: "chest",
      sprite: "chest",
      name: "Cyber Treasure Chest",
      score: 500,
      diff: 1.05,
      isFlag: true,
      desc: "Peti Emas Legendaris berisi Flag TecFest 2026!",
    },
  ];

  var ITEM_BY_ID = {};
  ITEMS.forEach(function (it) {
    ITEM_BY_ID[it.id] = it;
  });

  /* ------------------------------------------------------------------ */
  /* Palet adegan                                                        */
  /* ------------------------------------------------------------------ */
  var PALETTE = {
    day: {
      skyTop: "#6ec1ec",
      skyBot: "#d7f2fb",
      hillFar: "#78b65c",
      hillNear: "#5e9a45",
      grass: "#7cc356",
      grassDark: "#5ea443",
      grassLight: "#9bdb74",
      bankEdge: "#3f7a30",
      waterTop: "#43a9cf",
      waterBot: "#1c5a94",
      wave: "rgba(255,255,255,0.30)",
      foam: "rgba(255,255,255,0.35)",
      deck: "#b07a45",
      deckHi: "#cf9a5f",
      deckDark: "#7d512a",
      deckLine: "#5a3a1e",
      post: "#6e4524",
      shadow: "rgba(6,36,70,0.22)",
      cloud: "#ffffff",
      cloudShade: "#d6e7f2",
      pad: "#4f9e3e",
      padDark: "#3b7b2e",
    },
    night: {
      skyTop: "#090d2a",
      skyBot: "#2a336c",
      hillFar: "#254a46",
      hillNear: "#1a3836",
      grass: "#336b44",
      grassDark: "#285838",
      grassLight: "#41805a",
      bankEdge: "#17382a",
      waterTop: "#17315d",
      waterBot: "#060f24",
      wave: "rgba(150,180,255,0.18)",
      foam: "rgba(170,200,255,0.18)",
      deck: "#7a5430",
      deckHi: "#91663b",
      deckDark: "#52371f",
      deckLine: "#33210f",
      post: "#45301a",
      shadow: "rgba(0,0,10,0.35)",
      cloud: "rgba(120,132,200,0.35)",
      cloudShade: "rgba(90,100,170,0.35)",
      pad: "#2f6a3c",
      padDark: "#23522d",
    },
  };

  /* ------------------------------------------------------------------ */
  /* Audio 8-bit (Web Audio API)                                         */
  /* ------------------------------------------------------------------ */
  var Sfx = {
    ctx: null,
    enabled: lsGet(LS.sfx, "on") !== "off",
    unlock: function () {
      try {
        if (!this.ctx) {
          var AC = window.AudioContext || window.webkitAudioContext;
          if (AC) this.ctx = new AC();
        }
        if (this.ctx && this.ctx.state === "suspended") this.ctx.resume();
      } catch (e) {
        /* abaikan */
      }
    },
    tone: function (freq, type, duration, delay, vol) {
      if (!this.enabled || !this.ctx) return;
      try {
        var t0 = this.ctx.currentTime + (delay || 0);
        var osc = this.ctx.createOscillator();
        var gain = this.ctx.createGain();
        osc.type = type || "square";
        osc.frequency.setValueAtTime(freq, t0);
        gain.gain.setValueAtTime(vol || 0.1, t0);
        gain.gain.exponentialRampToValueAtTime(0.001, t0 + duration);
        osc.connect(gain);
        gain.connect(this.ctx.destination);
        osc.start(t0);
        osc.stop(t0 + duration);
      } catch (e) {
        /* abaikan */
      }
    },
    cast: function () {
      this.tone(280, "sine", 0.15, 0, 0.18);
      this.tone(420, "sine", 0.2, 0.08, 0.16);
    },
    splash: function () {
      this.tone(180, "triangle", 0.08, 0, 0.22);
      this.tone(110, "triangle", 0.12, 0.04, 0.18);
    },
    bite: function () {
      this.tone(880, "square", 0.08, 0, 0.2);
      this.tone(1320, "square", 0.18, 0.06, 0.2);
    },
    tick: function () {
      this.tone(380 + Math.random() * 80, "square", 0.03, 0, 0.035);
    },
    catchOk: function () {
      var self = this;
      [523.25, 659.25, 783.99, 1046.5].forEach(function (f, i) {
        self.tone(f, "square", 0.18, i * 0.1, 0.18);
      });
    },
    escape: function () {
      this.tone(280, "sawtooth", 0.15, 0, 0.15);
      this.tone(180, "sawtooth", 0.25, 0.12, 0.15);
    },
  };

  /* ------------------------------------------------------------------ */
  /* Teks & tampilan per status                                          */
  /* ------------------------------------------------------------------ */
  var UI = {
    IDLE: {
      step: 1,
      icon: "fa-fish",
      tone: "info",
      text: "Siap memancing! Lempar kail ke sungai.",
      btn: "LEMPAR KAIL",
      cls: "is-cast",
    },
    CASTING: {
      step: 1,
      icon: "fa-fish",
      tone: "info",
      text: "Melempar kail...",
      btn: "MELEMPAR...",
      cls: "is-wait",
      busy: true,
    },
    WAITING: {
      step: 2,
      icon: "fa-hourglass-half",
      tone: "info",
      text: "Sabar... tunggu ikan menyambar kail.",
      btn: "TARIK KAIL",
      cls: "is-wait",
    },
    BITE: {
      step: 2,
      icon: "fa-bolt",
      tone: "alert",
      text: "IKAN MENYAMBAR! Tekan sekarang!",
      btn: "TARIK!",
      cls: "is-bite",
    },
    REELING: {
      step: 3,
      icon: "fa-hand",
      tone: "info",
      text: "Tahan tombol / SPASI agar bar hijau mengikuti ikan.",
      btn: "TAHAN!",
      cls: "is-reel",
    },
    CAUGHT: {
      step: 3,
      icon: "fa-star",
      tone: "good",
      text: "Dapat! Angkat tangkapanmu...",
      btn: "MENGANGKAT...",
      cls: "is-wait",
      busy: true,
    },
    RESULT: {
      step: 3,
      icon: "fa-star",
      tone: "good",
      text: "Tangkapan berhasil!",
      btn: "LANJUT MANCING",
      cls: "is-wait",
      busy: true,
    },
  };

  /* ================================================================== */
  /* Game                                                                */
  /* ================================================================== */
  class FishingGame {
    constructor(root) {
      this.root = root;
      this.canvas = root.querySelector("#tecartFishingCanvas");
      this.ctx = this.canvas.getContext("2d");
      this.ctx.imageSmoothingEnabled = false;
      this.reduced = !!(
        window.matchMedia &&
        window.matchMedia("(prefers-reduced-motion: reduce)").matches
      );

      this.cacheDom();

      // Data tersimpan
      this.fishCount = parseInt(lsGet(LS.count, "0"), 10) || 0;
      this.totalScore = parseInt(lsGet(LS.score, "0"), 10) || 0;
      this.flagUnlocked = lsGet(LS.flag, "false") === "true";
      this.log = {};
      try {
        this.log = JSON.parse(lsGet(LS.log, "{}")) || {};
      } catch (e) {
        this.log = {};
      }
      if (this.flagUnlocked && !this.log.chest) this.log.chest = 1;

      // Status permainan
      this.state = "IDLE";
      this.notice = null;
      this.t = 0;
      this.acc = 0;
      this.last = 0;
      this.visible = true;
      this.holding = false;
      this.keyHeld = false;
      this.shake = 0;
      this.particles = [];
      this.bobber = { x: 380, y: 250 };
      this.target = { x: 380, y: 250 };
      this.launch = { x: 0, y: 0 };
      this.castT = 0;
      this.waitT = 0;
      this.waitDur = 0;
      this.biteT = 0;
      this.biter = null;
      this.caughtT = 0;
      this.item = null;
      this.perfect = true;
      this.lastGain = 0;
      this.reel = {
        barY: 0,
        barV: 0,
        fishY: 0,
        fishTarget: 0,
        fishTimer: 0,
        progress: 45,
      };

      // Latar & hiasan
      this.dark = null;
      this.bgDirty = true;
      this.bgSky = makeCanvas(W, H);
      this.bgScene = makeCanvas(W, H);
      this.scaledCache = {};
      this.loadImages();
      this.initDecor();

      this.bindEvents();
      this.renderLog();
      this.updateStats(false);
      this.syncUI();
      this.setupVisibility();

      this.loop = this.loop.bind(this);
      this.last = performance.now();
      requestAnimationFrame(this.loop);

      if (this.totalScore > 0 || this.fishCount > 0) {
        submitFishingScore(this.totalScore, this.fishCount);
      }
    }

    /* ---------------------------- DOM ---------------------------- */
    cacheDom() {
      var r = this.root;
      this.stage = r.querySelector("#fishStage");
      this.actionBtn = r.querySelector("#fishActionBtn");
      this.actionLabel = r.querySelector("#fishActionLabel");
      this.banner = r.querySelector("#fishBanner");
      this.bannerIcon = r.querySelector("#fishBannerIcon");
      this.instruction = r.querySelector("#fishInstruction");
      this.steps = [].slice.call(r.querySelectorAll("#fishSteps [data-step]"));
      this.statCount = r.querySelector("#fishStatCount");
      this.statScore = r.querySelector("#fishStatScore");
      this.sfxBtn = r.querySelector("#fishSfxBtn");
      this.logList = r.querySelector("#fishLog");
      this.flagBtn = r.querySelector("#fishFlagBtn");
      this.modal = r.querySelector("#fishLootModal");
      this.lootIcon = r.querySelector("#fishLootIcon");
      this.lootBadge = r.querySelector("#fishLootBadge");
      this.lootTitle = r.querySelector("#fishLootTitle");
      this.lootName = r.querySelector("#fishLootName");
      this.lootDesc = r.querySelector("#fishLootDesc");
      this.flagBanner = r.querySelector("#fishFlagBanner");
      this.flagCode = r.querySelector("#fishFlagCode");
      this.copyBtn = r.querySelector("#fishCopyBtn");
      this.closeBtn = r.querySelector("#fishCloseModalBtn");
      this.modalOpen = false;
    }

    bindEvents() {
      var self = this;

      // Pointer pada kanvas (mouse, sentuh, pena)
      this.canvas.addEventListener("pointerdown", function (e) {
        if (e.button !== undefined && e.button > 0) return;
        self.stage.focus({ preventScroll: true });
        self.press();
      });
      this.actionBtn.addEventListener("pointerdown", function (e) {
        if (e.button !== undefined && e.button > 0) return;
        self.press();
      });
      var release = function () {
        self.release();
      };
      window.addEventListener("pointerup", release);
      window.addEventListener("pointercancel", release);
      window.addEventListener("blur", function () {
        self.release();
        self.keyHeld = false;
      });
      this.canvas.addEventListener("contextmenu", function (e) {
        e.preventDefault();
      });

      // Keyboard
      window.addEventListener("keydown", function (e) {
        self.onKeyDown(e);
      });
      window.addEventListener("keyup", function (e) {
        if ((e.code === "Space" || e.code === "Enter") && self.keyHeld) {
          self.keyHeld = false;
          self.release();
        }
      });

      // Efek suara
      this.syncSfxBtn();
      this.sfxBtn.addEventListener("click", function () {
        Sfx.enabled = !Sfx.enabled;
        lsSet(LS.sfx, Sfx.enabled ? "on" : "off");
        if (Sfx.enabled) {
          Sfx.unlock();
          Sfx.tone(660, "square", 0.08, 0, 0.12);
        }
        self.syncSfxBtn();
      });

      // Modal
      this.closeBtn.addEventListener("click", function () {
        self.closeModal();
      });
      this.copyBtn.addEventListener("click", function () {
        self.copyFlag();
      });
      this.flagBtn.addEventListener("click", function () {
        self.viewFlag();
      });
      this.modal.addEventListener("keydown", function (e) {
        self.trapFocus(e);
      });
    }

    isGameTarget(e) {
      return e.target === this.stage || e.target === this.actionBtn;
    }

    onKeyDown(e) {
      if (this.modalOpen) {
        if (e.code === "Escape") {
          e.preventDefault();
          this.closeModal();
        }
        return;
      }
      var isAction =
        e.code === "Space" ||
        (e.code === "Enter" && e.target === this.actionBtn);
      if (!isAction || !this.isGameTarget(e)) return;
      e.preventDefault(); // cegah scroll halaman / klik ganda tombol
      if (e.repeat) return;
      this.keyHeld = true;
      this.press();
    }

    trapFocus(e) {
      if (e.key !== "Tab") return;
      var focusables = [this.copyBtn, this.closeBtn].filter(function (el) {
        return el && el.offsetParent !== null;
      });
      if (!focusables.length) return;
      var first = focusables[0];
      var lastEl = focusables[focusables.length - 1];
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        lastEl.focus();
      } else if (!e.shiftKey && document.activeElement === lastEl) {
        e.preventDefault();
        first.focus();
      }
    }

    setupVisibility() {
      var self = this;
      if (!("IntersectionObserver" in window)) return;
      var io = new IntersectionObserver(
        function (entries) {
          self.visible = entries[0].isIntersecting;
        },
        { threshold: 0.05 },
      );
      io.observe(this.stage);
    }

    syncSfxBtn() {
      var on = Sfx.enabled;
      this.sfxBtn.setAttribute("aria-pressed", on ? "true" : "false");
      this.sfxBtn.setAttribute(
        "title",
        on ? "Efek suara: nyala" : "Efek suara: mati",
      );
      this.sfxBtn.setAttribute(
        "aria-label",
        on ? "Efek suara nyala" : "Efek suara mati",
      );
      var i = this.sfxBtn.querySelector("i");
      if (i) i.className = "fas " + (on ? "fa-volume-high" : "fa-volume-xmark");
    }

    /* ------------------------ Tampilan teks ----------------------- */
    syncUI() {
      var d = UI[this.state];
      var text = d.text;
      var tone = d.tone;
      if (this.state === "IDLE" && this.notice) {
        text = this.notice.text;
        tone = this.notice.tone;
      }
      this.instruction.textContent = text;
      this.banner.setAttribute("data-tone", tone);
      this.bannerIcon.className =
        "fas " +
        (this.state === "IDLE" && this.notice ? this.notice.icon : d.icon);

      this.actionLabel.textContent = d.btn;
      this.actionBtn.className = "fishing-action-btn " + d.cls;
      this.actionBtn.setAttribute("aria-disabled", d.busy ? "true" : "false");

      var step = d.step;
      this.steps.forEach(function (li) {
        var n = parseInt(li.getAttribute("data-step"), 10);
        li.classList.toggle("is-active", n === step && !d.busy);
        li.classList.toggle("is-done", n < step || (n === step && d.busy));
        if (n === step && !d.busy) li.setAttribute("aria-current", "step");
        else li.removeAttribute("aria-current");
      });

      var active =
        this.state === "WAITING" ||
        this.state === "BITE" ||
        this.state === "REELING";
      this.stage.style.touchAction = active ? "none" : "manipulation";
      this.stage.setAttribute("data-state", this.state);
    }

    setState(s) {
      this.state = s;
      this.syncUI();
    }

    updateStats(bump) {
      this.statCount.textContent = this.fishCount;
      this.statScore.textContent = this.totalScore;
      if (bump && !this.reduced) {
        [this.statCount, this.statScore].forEach(function (el) {
          el.classList.remove("is-bump");
          void el.offsetWidth;
          el.classList.add("is-bump");
        });
      }
    }

    renderLog() {
      var self = this;
      var html = "";
      ITEMS.forEach(function (it) {
        var n = self.log[it.id] || 0;
        var found = n > 0;
        html +=
          '<li class="fishing-slot ' +
          (found ? "is-found" : "is-locked") +
          '" title="' +
          (found ? it.name + " (x" + n + ")" : "Belum ditemukan") +
          '">' +
          '<img src="' +
          spriteDataUrl(it.sprite, 4) +
          '" alt="' +
          (found ? it.name : "Belum ditemukan") +
          '" width="' +
          sprite(it.sprite, 4).width +
          '" height="' +
          sprite(it.sprite, 4).height +
          '">' +
          (found
            ? '<span class="fishing-slot__count">x' + n + "</span>"
            : '<span class="fishing-slot__q" aria-hidden="true">?</span>') +
          "</li>";
      });
      this.logList.innerHTML = html;
      this.flagBtn.hidden = !this.flagUnlocked;
    }

    /* --------------------------- Input --------------------------- */
    press() {
      Sfx.unlock();
      switch (this.state) {
        case "IDLE":
          this.startCast();
          break;
        case "WAITING":
          if (this.waitT > 24) this.retract();
          break;
        case "BITE":
          this.hook();
          this.holding = true;
          break;
        case "REELING":
          this.holding = true;
          break;
        default:
          break;
      }
      this.actionBtn.classList.toggle("is-held", this.holding);
    }

    release() {
      this.holding = false;
      this.actionBtn.classList.remove("is-held");
    }

    /* ----------------------- Alur permainan ---------------------- */
    startCast() {
      this.notice = null;
      this.castT = 0;
      this.launch = null;
      this.target = { x: rand(330, 450), y: rand(222, 296) };
      this.bobber = { x: 0, y: 0 };
      this.biter = null;
      this.setState("CASTING");
      Sfx.cast();
    }

    landBobber() {
      this.bobber = { x: this.target.x, y: this.target.y };
      this.splash(this.bobber.x, this.bobber.y, 12);
      this.ring(this.bobber.x, this.bobber.y);
      Sfx.splash();
      this.waitT = 0;
      this.waitDur = Math.round(rand(70, 150)); // 1.1s - 2.5s (respon cepat & tidak membosankan)
      var fromX = Math.min(W - 130, this.target.x + rand(120, 170));
      this.biter = {
        x: fromX,
        startX: fromX,
        y: this.target.y + rand(10, 24),
        startY: this.target.y + rand(30, 55),
      };
      this.setState("WAITING");
    }

    retract() {
      this.biter = null;
      this.release();
      this.notice = {
        icon: "fa-circle-exclamation",
        tone: "bad",
        text: 'Terlalu cepat! Tunggu tanda "!" muncul dulu.',
      };
      Sfx.escape();
      this.setState("IDLE");
    }

    triggerBite() {
      this.biteT = 110; // ~1.85 detik waktu bereaksi yang santai dan pemaaf
      this.biter = null;
      this.shake = 10;
      Sfx.bite();
      this.ring(this.bobber.x, this.bobber.y);
      this.setState("BITE");
    }

    missBite() {
      this.splash(this.bobber.x, this.bobber.y, 8);
      this.notice = {
        icon: "fa-circle-exclamation",
        tone: "bad",
        text: "Terlambat! Ikan kabur. Coba lempar lagi.",
      };
      Sfx.escape();
      this.setState("IDLE");
    }

    selectItem() {
      // Peti harta karun (flag) dijamin muncul di tangkapan ke-3 jika belum ditemukan.
      if (!this.flagUnlocked && (this.fishCount >= 2 || Math.random() < 0.35)) {
        return ITEM_BY_ID.chest;
      }
      var pool = ITEMS.filter(function (it) {
        return !it.isFlag;
      });
      return pool[Math.floor(Math.random() * pool.length)];
    }

    hook() {
      this.item = this.selectItem();
      var r = this.reel;
      r.barY = MH - BAR_H;
      r.barV = 0;
      r.fishY = MH / 2;
      r.fishTarget = r.fishY;
      r.fishTimer = 0;
      r.progress = 45; // Mulai dari 45% (hampir separuh jalan agar cepat & menyenangkan)
      this.perfect = true;
      this.splash(this.bobber.x, this.bobber.y, 10);
      this.setState("REELING");
    }

    updateReel() {
      var r = this.reel;
      var diff = this.item.diff || 0.8;

      // Bar hijau pemain: kendali mantap, tidak terlalu licin atau mental liar
      if (this.holding) {
        r.barV -= 0.68;
        if (this.t % 4 === 0) Sfx.tick();
      } else {
        r.barV += 0.38;
      }
      r.barV = clamp(r.barV, -5.5, 5.5);
      r.barY += r.barV;
      if (r.barY < 0) {
        r.barY = 0;
        r.barV = 0;
      }
      if (r.barY > MH - BAR_H) {
        r.barY = MH - BAR_H;
        r.barV = -r.barV * 0.2;
      }

      // Gerak ikan: tenang, berenang santai, tidak melompat ekstrem
      r.fishTimer--;
      if (r.fishTimer <= 0) {
        // Ikan diam/bertahan lebih lama di satu area sebelum bergeser
        r.fishTimer = Math.max(38, Math.floor(75 / diff));
        // Pergeseran target bertahap dan wajar
        var maxShift = (MH - 40) * 0.52;
        var shift = (Math.random() - 0.5) * 2 * maxShift;
        r.fishTarget = clamp(r.fishY + shift, 24, MH - 24);
      }
      // Kecepatan interpolasi gerak ikan jauh lebih lambat dan terkendali
      r.fishY += (r.fishTarget - r.fishY) * 0.038 * diff;

      // Area toleransi luas (padding 8px di atas dan bawah bar hijau)
      var inside = r.fishY >= r.barY - 8 && r.fishY <= r.barY + BAR_H + 8;
      if (inside) {
        // Gauge naik cepat dan memuaskan (~2.2 detik jika stabil)
        r.progress += 0.65;
        if (this.t % 3 === 0)
          this.sparkle(MX + rand(4, MW - 4), MY + r.barY + rand(0, BAR_H));
      } else {
        // Penurunan gauge lambat dan sangat pemaaf bila ikan lepas sesaat
        r.progress -= 0.12;
        this.perfect = false;
      }
      r.progress = clamp(r.progress, 0, 100);

      if (r.progress >= 100) this.triggerCaught();
      else if (r.progress <= 0) this.triggerEscape();
    }

    triggerEscape() {
      this.release();
      this.splash(this.bobber.x, this.bobber.y, 10);
      this.notice = {
        icon: "fa-circle-exclamation",
        tone: "bad",
        text: "Ikan terlepas! Jangan menyerah, lempar kail lagi.",
      };
      Sfx.escape();
      this.setState("IDLE");
    }

    triggerCaught() {
      this.release();
      var it = this.item;
      var isNew = !this.log[it.id];
      this.lastGain =
        it.score + (this.perfect ? Math.round(it.score * 0.5) : 0);
      this.fishCount++;
      this.totalScore += this.lastGain;
      this.log[it.id] = (this.log[it.id] || 0) + 1;
      this.isNew = isNew;
      if (it.isFlag) this.flagUnlocked = true;

      lsSet(LS.count, this.fishCount);
      lsSet(LS.score, this.totalScore);
      lsSet(LS.log, JSON.stringify(this.log));
      if (it.isFlag) lsSet(LS.flag, "true");

      // Beritahu leaderboard Alpine di samping agar langsung update
      try {
        window.dispatchEvent(
          new CustomEvent("fishing:score-updated", {
            detail: {
              score: this.totalScore,
              fishCount: this.fishCount,
              lastGain: this.lastGain,
              item: it,
            },
          }),
        );
      } catch (e) {}
      submitFishingScore(this.totalScore, this.fishCount);

      this.caughtT = 0;
      this.flightFrom = { x: this.bobber.x, y: this.bobber.y };
      this.splash(this.bobber.x, this.bobber.y, 16);
      Sfx.catchOk();
      this.setState("CAUGHT");
    }

    openResult() {
      var it = this.item;
      this.setState("RESULT");
      this.updateStats(true);
      this.renderLog();
      this.fillModal(it, {
        title: this.perfect ? "PERFECT CATCH!" : "BERHASIL MENANGKAP!",
        gain: this.lastGain,
        isNew: this.isNew,
        perfect: this.perfect,
      });
    }

    viewFlag() {
      if (this.state !== "IDLE" || !this.flagUnlocked) return;
      this.setState("RESULT");
      this.fillModal(ITEM_BY_ID.chest, { title: "FLAG TERSIMPAN", view: true });
    }

    fillModal(it, opt) {
      var u = it.id === "chest" ? 6 : 5;
      this.lootIcon.innerHTML =
        '<img src="' +
        spriteDataUrl(it.sprite, u) +
        '" alt="" width="' +
        sprite(it.sprite, u).width +
        '" height="' +
        sprite(it.sprite, u).height +
        '">';
      this.lootTitle.textContent = opt.title;
      this.lootName.textContent = it.name;
      this.lootBadge.hidden = !opt.isNew;
      this.modal.classList.toggle("is-perfect", !!opt.perfect);

      if (opt.view) {
        this.lootDesc.textContent =
          "Flag dari peti harta karun sudah kamu temukan. Salin dan kirim ke challenge yang sesuai.";
      } else {
        var bonus = opt.perfect ? " (termasuk bonus perfect +50%)" : "";
        this.lootDesc.textContent =
          "+" + opt.gain + " poin" + bonus + ". " + it.desc;
      }

      if (it.isFlag) {
        this.flagCode.textContent = FLAG;
        this.flagBanner.hidden = false;
      } else {
        this.flagCode.textContent = "";
        this.flagBanner.hidden = true;
      }
      this.copyBtn.textContent = "SALIN";

      this.modalOpen = true;
      this.modal.classList.add("active");
      this.modal.setAttribute("aria-hidden", "false");
      this.stage.setAttribute("aria-busy", "true");
      var self = this;
      window.setTimeout(function () {
        (it.isFlag ? self.copyBtn : self.closeBtn).focus({
          preventScroll: true,
        });
      }, 30);
    }

    closeModal() {
      this.modalOpen = false;
      this.modal.classList.remove("active");
      this.modal.setAttribute("aria-hidden", "true");
      this.stage.removeAttribute("aria-busy");
      this.notice = null;
      this.item = null;
      this.setState("IDLE");
      this.stage.focus({ preventScroll: true });
    }

    copyFlag() {
      var self = this;
      var done = function (ok) {
        self.copyBtn.textContent = ok ? "TERSALIN!" : "BLOK MANUAL";
        window.setTimeout(function () {
          self.copyBtn.textContent = "SALIN";
        }, 2000);
      };
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(FLAG).then(
          function () {
            done(true);
          },
          function () {
            done(false);
          },
        );
        return;
      }
      // Fallback untuk http non-secure (mis. jaringan LAN lomba)
      var ok = false;
      try {
        var ta = document.createElement("textarea");
        ta.value = FLAG;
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
        var sel = window.getSelection();
        var range = document.createRange();
        range.selectNodeContents(this.flagCode);
        sel.removeAllRanges();
        sel.addRange(range);
      }
      done(ok);
    }

    /* ----------------------------- Partikel ---------------------- */
    splash(x, y, n) {
      if (this.reduced) n = Math.ceil(n / 3);
      for (var i = 0; i < n; i++) {
        this.particles.push({
          kind: "dot",
          x: x + rand(-4, 4),
          y: y,
          vx: rand(-1.6, 1.6),
          vy: rand(-3.6, -1.2),
          g: 0.22,
          life: 30,
          max: 30,
          size: 3,
          color: Math.random() < 0.5 ? "#ffffff" : "#bfe8ff",
        });
      }
    }

    ring(x, y) {
      this.particles.push({
        kind: "ring",
        x: x,
        y: y + 2,
        r: 3,
        life: 36,
        max: 36,
      });
    }

    sparkle(x, y) {
      this.particles.push({
        kind: "dot",
        x: x,
        y: y,
        vx: rand(-0.8, 0.8),
        vy: rand(-1.4, 0.2),
        g: 0,
        life: 20,
        max: 20,
        size: 3,
        color: "#ffd166",
      });
    }

    confetti(x, y, n) {
      if (this.reduced) n = Math.ceil(n / 3);
      var colors = ["#ffd166", "#52b788", "#ef476f", "#48cae4", "#ffffff"];
      for (var i = 0; i < n; i++) {
        this.particles.push({
          kind: "dot",
          x: x,
          y: y,
          vx: rand(-4.5, 4.5),
          vy: rand(-6.5, -1.5),
          g: 0.2,
          life: 55,
          max: 55,
          size: 4,
          color: colors[Math.floor(Math.random() * colors.length)],
        });
      }
    }

    /* ----------------------------- Update ------------------------ */
    update() {
      this.t++;
      if (this.shake > 0) this.shake--;

      this.updateDecor();

      switch (this.state) {
        case "CASTING": {
          this.castT++;
          var launchAt = 12;
          var dur = 44;
          if (this.castT === launchAt) {
            this.launch = this.rodTip();
          }
          if (this.launch) {
            var q = clamp((this.castT - launchAt) / (dur - launchAt), 0, 1);
            this.bobber.x = lerp(this.launch.x, this.target.x, q);
            this.bobber.y =
              lerp(this.launch.y, this.target.y, q) -
              Math.sin(q * Math.PI) * 70;
          }
          if (this.castT >= dur) this.landBobber();
          break;
        }
        case "WAITING": {
          this.waitT++;
          var p = clamp(this.waitT / this.waitDur, 0, 1);
          if (this.biter) {
            var e = easeOut(p);
            this.biter.x = lerp(this.biter.startX, this.target.x + 10, e);
            this.biter.y = lerp(this.biter.startY, this.target.y + 14, e);
          }
          // Nibble: riak kecil menjelang ikan menyambar
          if (p > 0.7 && this.waitT % 22 === 0)
            this.ring(this.bobber.x, this.bobber.y);
          if (this.waitT >= this.waitDur) this.triggerBite();
          break;
        }
        case "BITE":
          if (this.t % 9 === 0) this.ring(this.bobber.x, this.bobber.y);
          this.biteT--;
          if (this.biteT <= 0) this.missBite();
          break;
        case "REELING":
          this.updateReel();
          break;
        case "CAUGHT":
          this.caughtT++;
          if (this.caughtT === 40) {
            var hx = FARMER_X + 21;
            this.confetti(hx, FARMER_Y - 30, this.item.isFlag ? 50 : 26);
          }
          if (this.caughtT >= 78) this.openResult();
          break;
        default:
          break;
      }

      // Partikel
      for (var i = this.particles.length - 1; i >= 0; i--) {
        var pt = this.particles[i];
        pt.life--;
        if (pt.kind === "dot") {
          pt.x += pt.vx;
          pt.y += pt.vy;
          pt.vy += pt.g;
        } else {
          pt.r += 0.55;
        }
        if (pt.life <= 0) this.particles.splice(i, 1);
      }
    }

    /* ------------------------ Hiasan adegan ---------------------- */
    initDecor() {
      var rng = seeded(2026);
      this.stars = [];
      for (var i = 0; i < 46; i++) {
        this.stars.push({
          x: Math.floor(rng() * W),
          y: Math.floor(rng() * 96),
          ph: rng() * 6.28,
        });
      }
      this.clouds = [
        { x: 40, y: 22, s: 3, v: 0.08 },
        { x: 300, y: 48, s: 2, v: 0.05 },
        { x: 470, y: 14, s: 3, v: 0.065 },
      ];
      this.ambient = [];
      for (var k = 0; k < 4; k++) {
        this.ambient.push({
          x: rng() * W,
          y: 252 + rng() * 100,
          sp: 0.2 + rng() * 0.25,
          dir: rng() < 0.5 ? -1 : 1,
          s: 0.8 + rng() * 0.6,
        });
      }
      this.sparkles = [];
      for (var j = 0; j < 14; j++) {
        this.sparkles.push({
          x: 230 + rng() * 400,
          y: 190 + rng() * 180,
          ph: rng() * 6.28,
          per: 140 + rng() * 120,
        });
      }
    }

    updateDecor() {
      var i;
      for (i = 0; i < this.clouds.length; i++) {
        var c = this.clouds[i];
        c.x += c.v;
        if (c.x > W + 20) c.x = -90;
      }
      for (i = 0; i < this.ambient.length; i++) {
        var a = this.ambient[i];
        a.x += a.sp * a.dir;
        if (a.x > W + 60 || a.x < -60) {
          a.dir *= -1;
          a.y = rand(252, 352);
        }
      }
    }

    loadImages() {
      var self = this;
      this.imgs = {};
      ["tree", "bush1", "bush2", "cat"].forEach(function (key) {
        var url = self.canvas.getAttribute("data-" + key);
        if (!url) return;
        var im = new Image();
        im.onload = function () {
          self.bgDirty = true;
        };
        im.src = url;
        self.imgs[key] = im;
      });
    }

    // Skala ulang gambar besar dengan smoothing agar tetap tajam saat dipakai di kanvas kecil
    scaledImage(key, w, h) {
      var im = this.imgs[key];
      if (!im || !im.complete || !im.naturalWidth) return null;
      var id = key + "@" + w + "x" + h;
      if (this.scaledCache[id]) return this.scaledCache[id];
      var cv = makeCanvas(w, h);
      var c = cv.getContext("2d");
      c.imageSmoothingEnabled = true;
      c.imageSmoothingQuality = "high";
      c.drawImage(im, 0, 0, w, h);
      this.scaledCache[id] = cv;
      return cv;
    }

    themeIsDark() {
      var el = document.documentElement;
      var th =
        el.getAttribute("data-theme") ||
        (document.body && document.body.getAttribute("data-theme"));
      return th === "dark";
    }

    rebuild() {
      var P = this.dark ? PALETTE.night : PALETTE.day;
      this.P = P;
      this.drawSkyLayer(P);
      this.drawSceneLayer(P);
      this.bgDirty = false;
    }

    drawSkyLayer(P) {
      var c = this.bgSky.getContext("2d");
      c.clearRect(0, 0, W, H);
      var bands = 12;
      var skyH = 140;
      for (var i = 0; i < bands; i++) {
        rect(
          c,
          0,
          Math.floor((i * skyH) / bands),
          W,
          Math.ceil(skyH / bands) + 1,
          mix(P.skyTop, P.skyBot, i / (bands - 1)),
        );
      }
      if (this.dark) {
        // Bulan sabit
        pixelCircle(c, 548, 48, 24, 4, "rgba(243,239,208,0.15)");
        pixelCircle(c, 548, 48, 16, 4, "#f3efd0");
        pixelCircle(c, 556, 42, 14, 4, mix(P.skyTop, P.skyBot, 48 / skyH));
      } else {
        // Matahari
        pixelCircle(c, 548, 48, 32, 4, "rgba(255,240,150,0.28)");
        pixelCircle(c, 548, 48, 24, 4, "rgba(255,236,130,0.55)");
        pixelCircle(c, 548, 48, 16, 4, "#ffe066");
      }
    }

    drawSceneLayer(P) {
      var c = this.bgScene.getContext("2d");
      c.clearRect(0, 0, W, H);
      var rng = seeded(77);
      var x, y, i;

      // Perbukitan
      var layers = [
        { base: 112, amp: 14, f: 0.011, ph: 1.2, color: P.hillFar },
        { base: 124, amp: 10, f: 0.017, ph: 4.1, color: P.hillNear },
      ];
      layers.forEach(function (L) {
        for (x = 0; x < W; x += 8) {
          var h =
            L.base -
            Math.round(
              (Math.sin(x * L.f + L.ph) * L.amp +
                Math.sin(x * L.f * 2.3 + L.ph * 1.7) * L.amp * 0.4) /
                4,
            ) *
              4;
          rect(c, x, h, 8, 140 - h, L.color);
        }
      });

      // Tepi sungai berumput
      rect(c, 0, 128, W, WATER_Y - 128, P.grass);
      for (x = 0; x < W; x += 8) {
        var top = 124 + Math.floor(rng() * 3) * 4;
        rect(c, x, top, 8, 8, P.grass);
      }
      for (i = 0; i < 240; i++) {
        var gx = Math.floor(rng() * (W / 2)) * 2;
        var gy = 130 + Math.floor(rng() * 14) * 2;
        if (rng() < 0.55) rect(c, gx, gy, 2, 4, P.grassDark);
        else rect(c, gx, gy, 4, 2, P.grassLight);
      }
      // Bunga kecil
      var flowerColors = ["#ff8fab", "#ffe066", "#ffffff", "#b794f6"];
      for (i = 0; i < 16; i++) {
        var fx = 230 + Math.floor(rng() * 190) * 2;
        var fy = 134 + Math.floor(rng() * 9) * 2;
        rect(c, fx, fy, 4, 4, flowerColors[i % flowerColors.length]);
        rect(c, fx + 1, fy + 1, 2, 2, "#ffd166");
      }
      // Garis tepi tanah
      for (x = 0; x < W; x += 8) {
        var lip = WATER_Y - 6 + Math.floor(rng() * 2) * 2;
        rect(c, x, lip, 8, 8, P.bankEdge);
      }

      // Pohon & semak (gambar tema)
      var tree = this.scaledImage("tree", 96, 160);
      if (tree) {
        c.drawImage(tree, 214, 148 - 160);
        var tree2 = this.scaledImage("tree", 72, 120);
        c.drawImage(tree2, 520, 144 - 120);
      }
      var bush1 = this.scaledImage("bush1", 40, 41);
      var bush2 = this.scaledImage("bush2", 36, 37);
      if (bush1) {
        c.drawImage(bush1, 330, 148 - 41);
        c.drawImage(bush1, 596, 150 - 41);
      }
      if (bush2) {
        c.drawImage(bush2, 392, 148 - 37);
      }

      // Air sungai
      var wBands = 16;
      var wH = H - WATER_Y;
      for (i = 0; i < wBands; i++) {
        rect(
          c,
          0,
          WATER_Y + Math.floor((i * wH) / wBands),
          W,
          Math.ceil(wH / wBands) + 1,
          mix(P.waterTop, P.waterBot, i / (wBands - 1)),
        );
      }
      // Buih tepi
      for (x = 0; x < W; x += 6) {
        if (rng() < 0.7)
          rect(c, x, WATER_Y + 2 + Math.floor(rng() * 2) * 2, 6, 2, P.foam);
      }

      // Teratai
      this.lilyPad(c, P, 300, 192);
      this.lilyPad(c, P, 480, 336);
      this.lilyPad(c, P, 262, 300);

      // Ilalang di sisi kanan
      for (i = 0; i < 7; i++) {
        var rx = 586 + i * 7 + Math.floor(rng() * 3) * 2;
        var rh = 18 + Math.floor(rng() * 4) * 4;
        rect(c, rx, WATER_Y - rh + 6, 2, rh, P.grassDark);
        if (i % 2 === 0) rect(c, rx - 1, WATER_Y - rh + 2, 4, 8, "#7a4a2a");
      }

      // Dermaga kayu
      this.drawDock(c, P);

      // Kucing tidur di dermaga (aset tema)
      var cat = this.scaledImage("cat", 74, 78);
      if (cat) c.drawImage(cat, 10, DECK_Y - 78 + 2);
    }

    lilyPad(c, P, x, y) {
      rect(c, x + 4, y, 16, 2, P.padDark);
      rect(c, x, y + 2, 24, 6, P.pad);
      rect(c, x + 4, y + 8, 16, 2, P.padDark);
      rect(c, x + 10, y + 2, 4, 3, P.shadow);
      rect(c, x + 6, y + 3, 3, 3, "#ff8fab");
    }

    drawDock(c, P) {
      var x;
      // Tiang penyangga + bayangan air
      [26, 104, 188].forEach(function (px) {
        rect(c, px - 2, 222, 18, 4, P.shadow);
        rect(c, px, 168, 12, 54, P.post);
        rect(c, px, 168, 3, 54, P.deckHi);
        rect(c, px + 9, 168, 3, 54, P.deckDark);
        rect(c, px - 2, 196, 16, 4, "rgba(255,255,255,0.28)");
      });
      // Lantai papan
      rect(c, 0, DECK_Y - 2, 214, 4, P.deckHi);
      rect(c, 0, DECK_Y + 2, 214, 14, P.deck);
      rect(c, 0, DECK_Y + 16, 214, 4, P.deckDark);
      rect(c, 0, DECK_Y + 20, 214, 4, "rgba(0,0,0,0.25)");
      for (x = 22; x < 214; x += 26) {
        rect(c, x, DECK_Y + 2, 2, 14, P.deckLine);
        rect(c, x + 10, DECK_Y + 6, 3, 2, P.deckLine);
      }
      rect(c, 212, DECK_Y - 2, 4, 26, P.deckLine);
      rect(c, 0, DECK_Y - 2, 214, 2, P.deckLine);
    }

    /* --------------------------- Geometri joran ------------------- */
    rodAngle() {
      var t = this.t;
      switch (this.state) {
        case "IDLE":
          return -62 + Math.sin(t * 0.05) * 1.5;
        case "CASTING": {
          var p = clamp(this.castT / 44, 0, 1);
          if (p < 0.27) return lerp(-62, -128, p / 0.27);
          return lerp(-128, -34, easeOut((p - 0.27) / 0.73));
        }
        case "WAITING":
          return -38 + Math.sin(t * 0.04);
        case "BITE":
          return -38 + Math.sin(t * 1.3) * 5;
        case "REELING":
          return -52 + Math.sin(t * 0.9) * 2.5;
        default:
          return -78;
      }
    }

    rodBend() {
      switch (this.state) {
        case "REELING":
          return 26 + Math.sin(this.t * 0.7) * 5;
        case "BITE":
          return 20;
        case "WAITING":
          return 8;
        case "CAUGHT":
          return 30;
        default:
          return 6;
      }
    }

    handPos() {
      var jump = 0;
      if (this.state === "BITE" && !this.reduced)
        jump = -Math.abs(Math.sin(this.t * 0.45)) * 5;
      return {
        x: FARMER_X + 11 * FARMER_U + 1,
        y: FARMER_Y + 11 * FARMER_U + 1 + jump,
        jump: jump,
      };
    }

    rodPoints() {
      var hand = this.handPos();
      var a = (this.rodAngle() * Math.PI) / 180;
      var bend = (this.rodBend() * Math.PI) / 180;
      var p1 = {
        x: hand.x + Math.cos(a) * ROD_LEN * 0.62,
        y: hand.y + Math.sin(a) * ROD_LEN * 0.62,
      };
      var a2 = a + bend;
      var tip = {
        x: p1.x + Math.cos(a2) * ROD_LEN * 0.38,
        y: p1.y + Math.sin(a2) * ROD_LEN * 0.38,
      };
      return { hand: hand, p1: p1, tip: tip };
    }

    rodTip() {
      return this.rodPoints().tip;
    }

    /* ----------------------------- Render ------------------------- */
    render() {
      var c = this.ctx;
      var dark = this.themeIsDark();
      if (dark !== this.dark || this.bgDirty) {
        this.dark = dark;
        this.rebuild();
      }
      var P = this.P;
      var t = this.t;

      c.save();
      c.imageSmoothingEnabled = false;
      if (this.shake > 0 && !this.reduced)
        c.translate(Math.round(rand(-2, 2)), Math.round(rand(-2, 2)));

      c.drawImage(this.bgSky, 0, 0);

      if (dark) {
        for (var s = 0; s < this.stars.length; s++) {
          var st = this.stars[s];
          var tw = 0.45 + 0.55 * Math.abs(Math.sin(t * 0.03 + st.ph));
          c.globalAlpha = tw;
          rect(c, st.x, st.y, 2, 2, "#fff7d6");
        }
        c.globalAlpha = 1;
      }
      this.drawClouds(c, P);

      c.drawImage(this.bgScene, 0, 0);

      this.drawWaterFx(c, P);
      this.drawRodAndLine(c);
      this.drawFarmer(c);
      this.drawBobber(c);
      this.drawBiteBubble(c);
      if (this.state === "REELING") this.drawMeter(c);
      this.drawCaughtItem(c);
      this.drawParticles(c);

      c.restore();
    }

    drawClouds(c, P) {
      for (var i = 0; i < this.clouds.length; i++) {
        var k = this.clouds[i];
        var q = 4 * k.s;
        var x = Math.round(k.x);
        rect(c, x + q * 2, k.y, q * 4, q, P.cloud);
        rect(c, x + q, k.y + q, q * 7, q, P.cloud);
        rect(c, x, k.y + q * 2, q * 9, q, P.cloud);
        rect(c, x, k.y + q * 3 - 2, q * 9, 2, P.cloudShade);
      }
    }

    drawWaterFx(c, P) {
      var t = this.t;
      var r, i;
      c.fillStyle = P.wave;
      for (r = 0; r < 7; r++) {
        var y = 180 + r * 29;
        for (i = 0; i < 6; i++) {
          var span = W + 60;
          var x =
            ((((i * 130 + r * 47 + t * (r % 2 ? 0.3 : -0.3)) % span) + span) %
              span) -
            30;
          if (x < 224 && y < 232) continue;
          c.fillRect(Math.round(x), y, 16 + ((i + r) % 3) * 6, 2);
        }
      }
      // Kilau (siang) / pantulan bulan (malam)
      for (i = 0; i < this.sparkles.length; i++) {
        var sp = this.sparkles[i];
        var ph = ((t + sp.ph * 40) % sp.per) / sp.per;
        if (ph < 0.12) {
          c.fillStyle = this.dark
            ? "rgba(243,239,208,0.7)"
            : "rgba(255,255,255,0.85)";
          c.fillRect(Math.round(sp.x) - 2, Math.round(sp.y), 6, 2);
          c.fillRect(Math.round(sp.x), Math.round(sp.y) - 2, 2, 6);
        }
      }
      // Bayangan ikan yang berenang
      for (i = 0; i < this.ambient.length; i++) {
        var a = this.ambient[i];
        this.drawShadowFish(c, a.x, a.y, a.dir, a.s, P.shadow);
      }
      if (this.biter) {
        this.drawShadowFish(
          c,
          this.biter.x,
          this.biter.y,
          -1,
          1.5,
          this.dark ? "rgba(0,0,10,0.5)" : "rgba(5,28,58,0.42)",
        );
      }
    }

    drawShadowFish(c, x, y, dir, s, color) {
      x = Math.round(x);
      y = Math.round(y);
      var u = Math.max(2, Math.round(2 * s));
      c.fillStyle = color;
      var body = function (ox, oy, w, h) {
        c.fillRect(
          dir > 0 ? x + ox * u : x - (ox + w) * u,
          y + oy * u,
          w * u,
          h * u,
        );
      };
      body(3, 0, 6, 1);
      body(1, 1, 9, 3);
      body(3, 4, 6, 1);
      body(-2, 0, 2, 1); // sirip ekor atas
      body(-2, 4, 2, 1); // sirip ekor bawah
      body(-1, 1, 2, 3); // pangkal ekor
    }

    drawRodAndLine(c) {
      var g = this.rodPoints();
      var hand = g.hand;
      var tip = g.tip;

      // Joran
      c.lineJoin = "round";
      c.lineCap = "round";
      c.strokeStyle = "#3b2a20";
      c.lineWidth = 6;
      c.beginPath();
      c.moveTo(hand.x, hand.y);
      c.lineTo(g.p1.x, g.p1.y);
      c.lineTo(tip.x, tip.y);
      c.stroke();
      c.strokeStyle = "#d9a066";
      c.lineWidth = 3;
      c.beginPath();
      c.moveTo(hand.x, hand.y);
      c.lineTo(g.p1.x, g.p1.y);
      c.lineTo(tip.x, tip.y);
      c.stroke();
      c.strokeStyle = "#f0c590";
      c.lineWidth = 1;
      c.beginPath();
      c.moveTo(hand.x, hand.y - 1);
      c.lineTo(g.p1.x, g.p1.y - 1);
      c.stroke();

      // Senar
      var lineColor = this.dark
        ? "rgba(235,240,255,0.85)"
        : "rgba(255,255,255,0.95)";
      c.strokeStyle = lineColor;
      c.lineWidth = 1.5;
      c.beginPath();
      c.moveTo(tip.x, tip.y);
      var st = this.state;
      var end = null;
      if (st === "IDLE") {
        end = { x: tip.x + 4, y: tip.y + 44 };
        c.lineTo(end.x, end.y);
      } else if (st === "CASTING" && !this.launch) {
        end = { x: tip.x - 2, y: tip.y + 40 };
        c.lineTo(end.x, end.y);
      } else if (st === "CAUGHT") {
        var f = this.flightPos();
        end = { x: f.x, y: f.y - 8 };
        c.lineTo(end.x, end.y);
      } else {
        var b = this.bobber;
        end = { x: b.x, y: b.y - 12 };
        var sag =
          st === "WAITING"
            ? 16
            : st === "BITE"
              ? 6
              : st === "REELING"
                ? 1
                : 22 * (1 - clamp((this.castT - 12) / 32, 0, 1));
        var wob = st === "REELING" ? Math.sin(this.t * 0.8) * 2 : 0;
        c.quadraticCurveTo(
          (tip.x + end.x) / 2 + wob,
          (tip.y + end.y) / 2 + sag,
          end.x,
          end.y,
        );
      }
      c.stroke();
      if (st === "IDLE" || (st === "CASTING" && !this.launch)) {
        rect(c, end.x - 1, end.y, 3, 4, "#c8ccd4");
      }
    }

    drawFarmer(c) {
      var hand = this.handPos();
      c.drawImage(
        sprite("farmer", FARMER_U),
        FARMER_X,
        FARMER_Y + Math.round(hand.jump),
      );
    }

    drawBobber(c) {
      var st = this.state;
      if (st === "IDLE" || st === "CAUGHT" || st === "RESULT") return;
      if (st === "CASTING" && !this.launch) return;
      var b = this.bobber;
      var bob = 0;
      if (st === "WAITING") bob = Math.sin(this.t * 0.1) * 1.5;
      if (st === "BITE") bob = 3 + Math.abs(Math.sin(this.t * 0.7)) * 5;
      if (st === "REELING") bob = Math.sin(this.t * 0.5) * 2;
      var x = Math.round(b.x);
      var y = Math.round(b.y + bob);
      var inWater = st !== "CASTING";
      if (inWater) {
        c.fillStyle = "rgba(255,255,255,0.35)";
        c.fillRect(x - 8, y + 2, 16, 2);
      }
      rect(c, x - 6, y - 14, 12, 16, "#3b2a20");
      rect(c, x - 4, y - 12, 8, 6, "#e63946");
      rect(c, x - 4, y - 6, 8, 6, "#ffffff");
      rect(c, x - 3, y - 11, 2, 2, "#ff8a94");
      rect(c, x - 1, y - 18, 2, 4, "#3b2a20");
    }

    drawBiteBubble(c) {
      if (this.state !== "BITE") return;
      var pulse = this.reduced ? 0 : Math.abs(Math.sin(this.t * 0.35)) * 5;
      var x = FARMER_X + 6;
      var y = FARMER_Y - 44 - pulse;
      var w = 36;
      var h = 36;
      rect(c, x + 3, y, w - 6, h, "#2b1d14");
      rect(c, x, y + 3, w, h - 6, "#2b1d14");
      rect(c, x + 6, y + 3, w - 12, h - 6, "#ffffff");
      rect(c, x + 3, y + 6, w - 6, h - 12, "#ffffff");
      rect(c, x + 8, y + h, 6, 6, "#2b1d14");
      rect(c, x + 10, y + h - 2, 2, 4, "#ffffff");
      rect(c, x + 15, y + 7, 6, 14, "#e63946");
      rect(c, x + 15, y + 24, 6, 5, "#e63946");
    }

    drawMeter(c) {
      var r = this.reel;
      var item = this.item;
      var fx = MX - 10;
      var fy = MY - 10;
      var fw = MW + 8 + 14 + 20;
      var fh = MH + 20;

      // Bingkai kayu
      rect(c, fx - 3, fy - 3, fw + 6, fh + 6, "#2b1d14");
      rect(c, fx, fy, fw, fh, "#a06a3f");
      rect(c, fx, fy, fw, 3, "#cf9a5f");
      rect(c, fx + 3, fy + 3, fw - 6, fh - 6, "#6b4423");

      // Lintasan
      rect(c, MX - 2, MY - 2, MW + 4, MH + 4, "#2b1d14");
      rect(c, MX, MY, MW, MH, this.dark ? "#14304a" : "#2d6f93");
      for (var y = 0; y < MH; y += 14) {
        rect(c, MX, MY + y, MW, 2, "rgba(255,255,255,0.07)");
      }

      // Bar hijau
      var inside = r.fishY >= r.barY - 8 && r.fishY <= r.barY + BAR_H + 8;
      var by = Math.round(MY + r.barY);
      rect(c, MX + 1, by - 2, MW - 2, BAR_H + 4, "#1c4a1c");
      rect(c, MX + 3, by, MW - 6, BAR_H, inside ? "#7ee87e" : "#4fbf4f");
      rect(c, MX + 3, by, 5, BAR_H, inside ? "#b5f7b5" : "#7ad77a");
      rect(c, MX + MW - 9, by, 6, BAR_H, inside ? "#3fae3f" : "#38993a");

      // Ikan di dalam meter
      var spr = sprite(item.sprite, 2);
      var shakeX = inside && !this.reduced ? Math.round(rand(-1, 1)) : 0;
      c.drawImage(
        spr,
        Math.round(MX + MW / 2 - spr.width / 2) + shakeX,
        Math.round(MY + r.fishY - spr.height / 2),
      );

      // Bar progres
      var px = MX + MW + 8;
      var pw = 14;
      rect(c, px - 2, MY - 2, pw + 4, MH + 4, "#2b1d14");
      rect(c, px, MY, pw, MH, "#3b2a20");
      var col =
        r.progress > 60 ? "#38b000" : r.progress > 30 ? "#ffb703" : "#ef233c";
      var fillH = Math.round((r.progress / 100) * MH);
      rect(c, px + 2, MY + MH - fillH, pw - 4, fillH, col);
      rect(c, px + 2, MY + MH - fillH, 3, fillH, "rgba(255,255,255,0.35)");
    }

    flightPos() {
      var from = this.flightFrom || this.bobber;
      var toX = FARMER_X + 21;
      var toY = FARMER_Y - 30;
      var p = clamp(this.caughtT / 40, 0, 1);
      var e = easeOut(p);
      return {
        x: lerp(from.x, toX, e),
        y: lerp(from.y, toY, e) - Math.sin(p * Math.PI) * 70,
      };
    }

    drawCaughtItem(c) {
      if (this.state !== "CAUGHT" || !this.item) return;
      var f = this.flightPos();
      var spr = sprite(this.item.sprite, 4);
      var x = Math.round(f.x - spr.width / 2);
      var y = Math.round(f.y - spr.height / 2);
      if (this.caughtT >= 40) {
        // Kilau berputar saat tangkapan diangkat
        var rays = this.item.isFlag ? 10 : 6;
        c.fillStyle = "rgba(255,230,120,0.85)";
        for (var i = 0; i < rays; i++) {
          var ang = (i / rays) * Math.PI * 2 + this.t * 0.06;
          var rx = f.x + Math.cos(ang) * 34;
          var ry = f.y + Math.sin(ang) * 34;
          c.fillRect(Math.round(rx) - 2, Math.round(ry) - 2, 4, 4);
        }
      }
      c.drawImage(spr, x, y);
    }

    drawParticles(c) {
      for (var i = 0; i < this.particles.length; i++) {
        var p = this.particles[i];
        var a = p.life / p.max;
        if (p.kind === "ring") {
          c.globalAlpha = a * 0.9;
          c.strokeStyle = "#ffffff";
          c.lineWidth = 2;
          c.beginPath();
          c.ellipse(
            Math.round(p.x),
            Math.round(p.y),
            p.r * 2,
            p.r * 0.8,
            0,
            0,
            Math.PI * 2,
          );
          c.stroke();
        } else {
          c.globalAlpha = a;
          c.fillStyle = p.color;
          c.fillRect(Math.round(p.x), Math.round(p.y), p.size, p.size);
        }
      }
      c.globalAlpha = 1;
    }

    /* ----------------------------- Loop --------------------------- */
    loop(now) {
      requestAnimationFrame(this.loop);
      var dt = now - this.last;
      this.last = now;
      if (!this.visible || document.hidden) {
        this.acc = 0;
        return;
      }
      this.acc += Math.min(dt, 100);
      var guard = 0;
      while (this.acc >= STEP_MS && guard < 6) {
        this.update();
        this.acc -= STEP_MS;
        guard++;
      }
      if (guard === 6) this.acc = 0;
      this.render();
    }
  }

  /* ------------------------------------------------------------------ */
  /* Inisialisasi                                                        */
  /* ------------------------------------------------------------------ */
  function init() {
    var root = document.getElementById("fishingPanel");
    if (!root || !root.querySelector("#tecartFishingCanvas")) return;
    window.tecartFishingGame = new FishingGame(root);
  }

  if (document.readyState === "loading") {
    window.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
