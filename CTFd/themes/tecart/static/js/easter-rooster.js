/**
 * TECART - Easter Egg #1: Kawanan 7 Ayam Semesta (dewasa & bayi dari ayamBanyak.png)
 * di halaman Scoreboard.
 * Theme: TecArt - WebTecFest 2026
 * Flag Prize: TecFest26{aY4M_ay4m_4pA_Y4nG_BeS4r???_Ay4m_5em3St4}
 *
 * Perilaku:
 * - 7 ekor ayam (4 ayam dewasa + 3 anak ayam/bayi hasil ekstraksi ayamBanyak.png)
 *   berkeliaran di area halaman scoreboard (menempel pada dokumen/screen, tidak
 *   ikut menempel di viewport saat di-scroll).
 * - Gerakan acak bervariasi: kadang pelan mengendap, kadang jalan santai, kadang
 *   mendadak lari kencang zig-zag ("ayam ngiprit"), dan sesekali duduk/istirahat.
 * - Setiap saat hanya 1 ayam acak dari 7 ayam yang membawa flag.
 * - Setiap kali ayam pembawa flag berhasil ditangkap, animasi peti terbuka dan
 *   flag langsung berpindah secara acak ke salah satu dari 6 ayam lainnya.
 */

(function () {
  "use strict";

  var FLAG = "TecFest26{aY4M_ay4m_4pA_Y4nG_BeS4r???_Ay4m_5em3St4}";
  var LS_FOUND = "tecart_egg_rooster";
  var TOTAL_CHICKENS = 7;

  var DECOY_LINES_ADULT = [
    "Petok! Bukan aku!",
    "Kukuruyuk! Salah ayam~",
    "Ngiprit dulu ah!",
    "Petok! Cari temenku!",
  ];

  var DECOY_LINES_CHICK = [
    "Ciap! Aku masih bayi~",
    "Ciap ciap! Kosong!",
    "Bukan di aku kak!",
    "Ciap! Kabur~!",
  ];

  function lsGet(key) {
    try {
      return window.localStorage.getItem(key);
    } catch (e) {
      return null;
    }
  }

  function lsSet(key, value) {
    try {
      window.localStorage.setItem(key, value);
    } catch (e) {
      /* mode privat: abaikan */
    }
  }

  function rand(a, b) {
    return a + Math.random() * (b - a);
  }

  function randInt(n) {
    return Math.floor(Math.random() * n);
  }

  /* Suara 8-bit singkat saat ayam kosong diklik */
  var audioCtx = null;
  function playCluck(isChick) {
    try {
      if (window.localStorage.getItem("tecart_fish_sfx") === "false") return;
      var AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      if (!audioCtx) audioCtx = new AC();
      if (audioCtx.state === "suspended") audioCtx.resume();
      var t0 = audioCtx.currentTime;
      var freqs = isChick ? [880, 1175, 987] : [360, 520, 310];
      freqs.forEach(function (f, i) {
        var osc = audioCtx.createOscillator();
        var gain = audioCtx.createGain();
        osc.type = isChick ? "triangle" : "square";
        osc.frequency.setValueAtTime(f, t0 + i * 0.055);
        gain.gain.setValueAtTime(0.08, t0 + i * 0.055);
        gain.gain.exponentialRampToValueAtTime(0.001, t0 + (i + 1) * 0.055);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start(t0 + i * 0.055);
        osc.stop(t0 + (i + 1) * 0.055);
      });
    } catch (e) {}
  }

  function init() {
    var flockEl = document.getElementById("eggFlock");
    var seedBtn = document.getElementById("eggRooster");
    if (!flockEl && !seedBtn) return;

    if (!flockEl) {
      flockEl = document.createElement("div");
      flockEl.id = "eggFlock";
      flockEl.className = "egg-flock";
      seedBtn.parentNode.insertBefore(flockEl, seedBtn);
      flockEl.appendChild(seedBtn);
    }
    if (flockEl.__eggInit) return;
    flockEl.__eggInit = true;

    var spriteBase =
      flockEl.getAttribute("data-sprite-base") ||
      "/themes/tecart/static/img/decorations/chickens/";
    if (spriteBase.charAt(spriteBase.length - 1) !== "/") {
      spriteBase += "/";
    }
    var cacheBust = flockEl.getAttribute("data-cache-bust") || "v=tecart2026_egg3";

    function spriteUrl(name) {
      return spriteBase + name + ".png?" + cacheBust;
    }

    var SPRITES = {
      adult: {
        stand: spriteUrl("adult_stand"),
        walk: spriteUrl("adult_walk"),
        sit: spriteUrl("adult_sit"),
      },
      chick: {
        stand: spriteUrl("chick_walk"),
        walk: spriteUrl("chick_step"),
        sit: spriteUrl("chick_sit"),
        front: spriteUrl("chick_front"),
      },
    };

    // Preload semua frame sprite agar pergantian frame mulus tanpa kedip
    ["adult_stand", "adult_walk", "adult_sit", "chick_walk", "chick_step", "chick_sit", "chick_front"].forEach(
      function (n) {
        var pre = new Image();
        pre.src = spriteUrl(n);
      }
    );

    var reduced = false;
    try {
      reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    } catch (e) {}

    function bounds() {
      var w = flockEl.clientWidth || document.documentElement.clientWidth || window.innerWidth;
      var h = Math.max(
        flockEl.clientHeight || 0,
        flockEl.scrollHeight || 0,
        window.innerHeight - 80
      );
      var size = 64;
      return {
        minX: 12,
        maxX: Math.max(12, w - size - 12),
        minY: 20,
        maxY: Math.max(80, h - size - 24),
      };
    }

    // Buat 7 ayam: 4 dewasa + 3 bayi (anak ayam)
    var kinds = ["adult", "chick", "adult", "chick", "adult", "chick", "adult"];
    var birds = [];
    var flagIndex = randInt(TOTAL_CHICKENS);

    // Pastikan tombol pertama dipakai sebagai ayam ke-0, sisanya dikloning
    flockEl.innerHTML = "";

    for (var i = 0; i < TOTAL_CHICKENS; i++) {
      var kind = kinds[i];
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "egg-rooster egg-rooster--" + kind;
      btn.setAttribute(
        "aria-label",
        kind === "chick"
          ? "Anak ayam semesta, klik untuk menangkap"
          : "Ayam semesta, klik untuk menangkap"
      );

      var img = document.createElement("img");
      img.className = "egg-rooster__img";
      img.src = SPRITES[kind].stand;
      img.alt = "";
      img.width = 64;
      img.height = 64;
      img.draggable = false;
      btn.appendChild(img);

      flockEl.appendChild(btn);

      var b0 = bounds();
      var startX = rand(b0.minX, b0.maxX);
      var startY = rand(b0.minY, b0.maxY);

      var bird = {
        index: i,
        kind: kind,
        el: btn,
        img: img,
        currentSrc: SPRITES[kind].stand,
        pos: { x: startX, y: startY },
        target: { x: startX, y: startY },
        dir: Math.random() < 0.5 ? 1 : -1,
        mode: "stroll", // "sit" | "slow" | "stroll" | "ngiprit"
        speed: 90,
        restLeft: rand(0, 0.7),
        tempoLeft: rand(0.5, 1.6),
        walkClock: rand(0, 10),
        stepToggle: false,
        stepTimer: 0,
      };

      pickBehavior(bird, false);
      renderBird(bird, 0);
      btn.classList.add("is-ready");
      bindBirdEvents(bird);
      birds.push(bird);
    }

    function syncFlagAttributes() {
      for (var j = 0; j < birds.length; j++) {
        var b = birds[j];
        var isHolder = j === flagIndex;
        b.el.id = isHolder ? "eggRooster" : "eggRooster-" + j;
        b.el.setAttribute("data-has-flag", isHolder ? "true" : "false");
      }
    }

    function reassignFlag(excludeIndex) {
      if (TOTAL_CHICKENS <= 1) {
        flagIndex = 0;
      } else {
        var next = excludeIndex;
        while (next === excludeIndex) {
          next = randInt(TOTAL_CHICKENS);
        }
        flagIndex = next;
      }
      syncFlagAttributes();
    }

    syncFlagAttributes();

    function setSprite(bird, url) {
      if (bird.currentSrc !== url) {
        bird.currentSrc = url;
        bird.img.src = url;
      }
    }

    function pickTargetPoint(bird, minDist, maxDist) {
      var b = bounds();
      var tries = 0;
      var tx = bird.pos.x;
      var ty = bird.pos.y;
      do {
        var angle = rand(0, Math.PI * 2);
        var d = rand(minDist, maxDist);
        tx = bird.pos.x + Math.cos(angle) * d;
        ty = bird.pos.y + Math.sin(angle) * d;
        if (tx < b.minX || tx > b.maxX) tx = rand(b.minX, b.maxX);
        if (ty < b.minY || ty > b.maxY) ty = rand(b.minY, b.maxY);
        tries++;
      } while (tries < 6 && Math.hypot(tx - bird.pos.x, ty - bird.pos.y) < minDist * 0.6);
      bird.target.x = Math.min(Math.max(tx, b.minX), b.maxX);
      bird.target.y = Math.min(Math.max(ty, b.minY), b.maxY);
    }

    function pickBehavior(bird, forceSprint) {
      if (reduced) {
        bird.mode = "slow";
        bird.speed = rand(28, 45);
        bird.tempoLeft = rand(1.5, 3.0);
        pickTargetPoint(bird, 90, 240);
        return;
      }

      var roll = forceSprint ? 0.99 : Math.random();
      if (roll < 0.20) {
        // Istirahat / duduk sejenak
        bird.mode = "sit";
        bird.restLeft = rand(0.45, 1.45);
        bird.speed = 0;
        if (bird.kind === "chick") {
          setSprite(
            bird,
            Math.random() < 0.55 ? SPRITES.chick.front : SPRITES.chick.sit
          );
        } else {
          setSprite(bird, SPRITES.adult.sit);
        }
      } else if (roll < 0.45) {
        // Jalan pelan mengendap-endap
        bird.mode = "slow";
        bird.speed = rand(28, 56);
        bird.tempoLeft = rand(0.5, 1.3);
        pickTargetPoint(bird, 60, 170);
      } else if (roll < 0.74) {
        // Jalan biasa
        bird.mode = "stroll";
        bird.speed = rand(80, 145);
        bird.tempoLeft = rand(0.6, 1.5);
        pickTargetPoint(bird, 120, 320);
      } else {
        // Lari kencang ("ayam ngiprit"!)
        bird.mode = "ngiprit";
        bird.speed = forceSprint ? rand(300, 420) : rand(215, 355);
        bird.tempoLeft = rand(0.35, 0.95);
        pickTargetPoint(bird, 180, 480);
      }
    }

    function renderBird(bird, hop) {
      bird.el.style.transform =
        "translate3d(" +
        Math.round(bird.pos.x) +
        "px," +
        Math.round(bird.pos.y + hop) +
        "px,0)";
      // Saat anak ayam menghadap depan (front/sit), jangan dibalik
      var isFrontPose =
        bird.kind === "chick" &&
        (bird.currentSrc === SPRITES.chick.front ||
          bird.currentSrc === SPRITES.chick.sit);
      bird.img.style.transform = !isFrontPose && bird.dir < 0 ? "scaleX(-1)" : "";
    }

    function showDecoyToast(bird) {
      var pool = bird.kind === "chick" ? DECOY_LINES_CHICK : DECOY_LINES_ADULT;
      var text = pool[randInt(pool.length)];
      var bubble = document.createElement("span");
      bubble.className = "egg-toast";
      bubble.textContent = text;
      bubble.style.left = Math.round(bird.pos.x + 32) + "px";
      bubble.style.top = Math.round(bird.pos.y - 6) + "px";
      flockEl.appendChild(bubble);
      window.setTimeout(function () {
        if (bubble.parentNode) bubble.parentNode.removeChild(bubble);
      }, 950);
    }

    function onBirdClick(bird, ev) {
      if (ev) ev.stopPropagation();
      if (typeof bird.el.blur === "function") bird.el.blur();

      var caughtFlag = bird.index === flagIndex;

      if (!caughtFlag) {
        // Ayam zonk: bunyi petok/ciap + kabur ngiprit!
        playCluck(bird.kind === "chick");
        showDecoyToast(bird);
        pickBehavior(bird, true);
        return;
      }

      // Berhasil menangkap ayam pembawa flag!
      // Pindahkan flag secara acak ke ayam lain untuk tangkapan berikutnya
      reassignFlag(bird.index);
      pickBehavior(bird, true);

      var firstTime = lsGet(LS_FOUND) !== "1";
      lsSet(LS_FOUND, "1");
      if (!window.TecartChest) return;
      window.TecartChest.open({
        variant: "rooster",
        title: "AYAM SEMESTA!",
        name: "Peti Kandang Ayam",
        desc: "Peti kandangnya kekecilan untuk nahan ayam semesta!",
        flag: FLAG,
        isNew: firstTime,
        closeLabel: "Kejar Ayamnya Lagi",
      });
    }

    function bindBirdEvents(bird) {
      bird.el.addEventListener("mousedown", function () {
        if (typeof bird.el.blur === "function") bird.el.blur();
      });
      bird.el.addEventListener("click", function (ev) {
        onBirdClick(bird, ev);
      });
    }

    var lastTime = 0;
    function frame(now) {
      window.requestAnimationFrame(frame);
      var dt = Math.min((now - lastTime) / 1000, 0.05);
      lastTime = now;
      if (!lastTime || dt <= 0) return;
      if (window.TecartChest && window.TecartChest.isOpen()) return;

      for (var i = 0; i < birds.length; i++) {
        var bird = birds[i];

        if (bird.mode === "sit") {
          bird.restLeft -= dt;
          if (bird.restLeft <= 0) {
            pickBehavior(bird, false);
          }
          renderBird(bird, 0);
          continue;
        }

        // Pergantian tempo mendadak di tengah jalan (efek ayam ngiprit / berubah pikiran)
        bird.tempoLeft -= dt;
        if (bird.tempoLeft <= 0) {
          var r = Math.random();
          if (r < 0.35) {
            // Mendadak ngebut ngiprit!
            bird.mode = "ngiprit";
            bird.speed = rand(230, 370);
            bird.tempoLeft = rand(0.3, 0.8);
            if (Math.random() < 0.5) pickTargetPoint(bird, 150, 420);
          } else if (r < 0.65) {
            // Melambat tiba-tiba
            bird.mode = "slow";
            bird.speed = rand(30, 60);
            bird.tempoLeft = rand(0.4, 1.0);
          } else {
            // Jalan normal
            bird.mode = "stroll";
            bird.speed = rand(85, 145);
            bird.tempoLeft = rand(0.5, 1.2);
          }
        }

        var dx = bird.target.x - bird.pos.x;
        var dy = bird.target.y - bird.pos.y;
        var dist = Math.hypot(dx, dy);
        var step = bird.speed * dt;
        var hop = 0;

        if (dist <= step) {
          bird.pos.x = bird.target.x;
          bird.pos.y = bird.target.y;
          pickBehavior(bird, false);
        } else {
          bird.pos.x += (dx / dist) * step;
          bird.pos.y += (dy / dist) * step;
          if (Math.abs(dx) > 3) bird.dir = dx > 0 ? 1 : -1;

          // Animasi langkah kaki & lompatan sesuai kecepatan
          var stepInterval =
            bird.mode === "ngiprit" ? 0.055 : bird.mode === "stroll" ? 0.11 : 0.18;
          bird.stepTimer += dt;
          if (bird.stepTimer >= stepInterval) {
            bird.stepTimer = 0;
            bird.stepToggle = !bird.stepToggle;
          }
          var sp = SPRITES[bird.kind];
          setSprite(bird, bird.stepToggle ? sp.walk : sp.stand);

          bird.walkClock += dt * (bird.speed / 10);
          var hopAmp =
            bird.mode === "ngiprit" ? 7.5 : bird.mode === "stroll" ? 4.0 : 1.8;
          hop = reduced ? 0 : -Math.abs(Math.sin(bird.walkClock)) * hopAmp;
        }

        renderBird(bird, hop);
      }
    }

    window.addEventListener("resize", function () {
      var b = bounds();
      for (var i = 0; i < birds.length; i++) {
        var bird = birds[i];
        bird.pos.x = Math.min(Math.max(bird.pos.x, b.minX), b.maxX);
        bird.pos.y = Math.min(Math.max(bird.pos.y, b.minY), b.maxY);
        bird.target.x = Math.min(Math.max(bird.target.x, b.minX), b.maxX);
        bird.target.y = Math.min(Math.max(bird.target.y, b.minY), b.maxY);
      }
    });

    window.requestAnimationFrame(function (t) {
      lastTime = t;
      window.requestAnimationFrame(frame);
    });
  }

  if (document.readyState === "loading") {
    window.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
