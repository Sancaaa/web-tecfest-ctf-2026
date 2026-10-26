/**
 * TECART - Easter Egg #2: Kucing Penjaga "Penguasa Challenge" di halaman Challenges.
 * Theme: TecArt - WebTecFest 2026
 * Flag Prize (dari server): Tecfest26{P3nGu45A_FL4G_T3cF3st}
 *
 * Perilaku:
 * - Terdapat 1 ekor kucing hasil ekstraksi `kucingBanyak.png` (5 pose bersih tanpa outline putih).
 * - Selama masih ada challenge yang belum solved (solved < total):
 *     * Kucing berkeliaran dan suka bersembunyi di balik kartu challenge yang BELUM solved
 *       (`.challenge-card:not(.challenge-card--solved)`).
 *     * Kucing TIDAK AKAN pernah pergi atau bersembunyi di challenge yang sudah solved.
 *     * Jika di-tap saat belum semua challenge solved, kucing hanya mengeong & kabur ke
 *       balik challenge lain yang belum solved (tidak memberikan flag).
 * - Ketika SEMUA challenge pada saat itu sudah solved (x/x):
 *     * Tidak ada lagi challenge untuk tempat sembunyi, sehingga kucing keluar ke area
 *       terbuka di luar kartu challenge dan tidur melingkar (`cat_sleep.png` / posisi tidur).
 *     * User HARUS men-tap / klik kucing yang sedang tidur tersebut untuk membuka peti
 *       dan mendapatkan flag.
 * - Jika ada wave berikutnya (muncul challenge baru yang belum solved):
 *     * Kucing yang tidur akan bangun dan masuk kembali bersembunyi di balik challenge
 *       baru yang belum solved.
 *     * Setelah seluruh challenge baru tersebut diselesaikan (x/x kembali), kondisi klaim
 *       ter-reset: kucing keluar lagi dalam posisi tidur dan bisa di-tap lagi untuk
 *       mendapatkan flag.
 * - Anti-Jitter:
 *     * Koordinat intip & sembunyi dihitung deterministik dengan rasio offset tetap per kunjungan.
 *     * Tidak ada kalkulasi acak (rand) di dalam animation loop (60fps).
 *     * Arah hadap (dir) distabilkan dengan threshold horizontal.
 *     * Langkah langkah (stride) dihitung berdasarkan jarak tempuh piksel riil, bukan waktu acak.
 *     * Saat tidur, posisi dikunci (tidak re-render DOM per frame) sehingga animasi CSS napas
 *       dan Zzz berjalan 100% mulus tanpa getar.
 */

(function () {
  "use strict";

  var ENDPOINT = "/api/v1/tecart/easter/penguasa";

  var HIDE_LINES = [
    "Miaw! Selesaikan semua challenge dulu~",
    "Meong! Aku sembunyi di soal yang belum solved!",
    "Purr~ Cari dan selesaikan semua soal dulu ya!",
    "Miaw! Masih ada challenge yang belum beres~",
  ];

  var ALREADY_CLAIMED_LINE =
    "Zzz... Flag wave ini sudah diambil! Selesaikan wave berikutnya~";

  var state = {
    loaded: false,
    pairs: [],
    allSolved: false,
    currentKey: "",
    claimedKey: "",
    inflight: false,
    stageEl: null,
    catEl: null,
    imgEl: null,
    restSpotEl: null,
    currentSrc: "",
    pos: { x: 40, y: 20 },
    target: { x: 40, y: 20 },
    peekPos: { x: 40, y: 20 },
    duckPos: { x: 40, y: 20 },
    targetOffsetRatio: 0.5,
    dir: 1,
    submode: "scurry", // "scurry" | "peek" | "duck" | "sleep"
    speed: 180,
    timer: 0,
    strideDist: 0,
    stepToggle: false,
    targetCard: null,
    targetEdge: "top",
    sprites: null,
    reduced: false,
    initializedPos: false,
  };

  var lastRendered = {
    x: null,
    y: null,
    dir: null,
  };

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

  function rand(a, b) {
    return a + Math.random() * (b - a);
  }

  function randInt(n) {
    return Math.floor(Math.random() * n);
  }

  /* Efek suara 8-bit singkat ketika kucing di-tap */
  var audioCtx = null;
  function playMeow(isHappy) {
    try {
      if (window.localStorage.getItem("tecart_fish_sfx") === "false") return;
      var AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      if (!audioCtx) audioCtx = new AC();
      if (audioCtx.state === "suspended") audioCtx.resume();
      var t0 = audioCtx.currentTime;
      var freqs = isHappy ? [523, 659, 784, 1046] : [620, 740, 480];
      freqs.forEach(function (f, i) {
        var osc = audioCtx.createOscillator();
        var gain = audioCtx.createGain();
        osc.type = "triangle";
        osc.frequency.setValueAtTime(f, t0 + i * 0.065);
        gain.gain.setValueAtTime(0.08, t0 + i * 0.065);
        gain.gain.exponentialRampToValueAtTime(0.001, t0 + (i + 1) * 0.065);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start(t0 + i * 0.065);
        osc.stop(t0 + (i + 1) * 0.065);
      });
    } catch (e) {}
  }

  function showCatToast(text) {
    if (!state.stageEl) return;
    var host = state.stageEl.parentNode || state.stageEl;
    var bubble = document.createElement("span");
    bubble.className = "egg-toast";
    bubble.textContent = text;
    bubble.style.left = Math.round(state.pos.x + 32) + "px";
    bubble.style.top = Math.round(state.pos.y - 6) + "px";
    host.appendChild(bubble);
    window.setTimeout(function () {
      if (bubble.parentNode) bubble.parentNode.removeChild(bubble);
    }, 1350);
  }

  function setSprite(url) {
    if (state.imgEl && url && state.currentSrc !== url) {
      state.currentSrc = url;
      state.imgEl.src = url;
    }
  }

  function getUnsolvedCards() {
    var nodes = document.querySelectorAll(
      ".challenge-card:not(.challenge-card--solved)",
    );
    var valid = [];
    for (var i = 0; i < nodes.length; i++) {
      var el = nodes[i];
      if (el.getAttribute("data-solved") === "true") continue;
      var r = el.getBoundingClientRect();
      if (r.width > 10 && r.height > 10) {
        valid.push(el);
      }
    }
    return valid;
  }

  function computeSleepSpot() {
    if (!state.stageEl) return { x: 40, y: 12 };
    var sRect = state.stageEl.getBoundingClientRect();
    var w = state.stageEl.clientWidth || sRect.width || 600;

    if (state.restSpotEl) {
      var rRect = state.restSpotEl.getBoundingClientRect();
      var rx = Math.max(16, Math.round((w - 64) / 2));
      var ry = Math.max(0, Math.round(rRect.top - sRect.top));
      return { x: rx, y: ry };
    }

    var prog = document.querySelector(".board-progress");
    if (prog) {
      var pRect = prog.getBoundingClientRect();
      return {
        x: Math.max(16, Math.round((w - 64) / 2)),
        y: Math.max(0, Math.round(pRect.bottom - sRect.top + 6)),
      };
    }

    return { x: Math.max(16, Math.round((w - 64) / 2)), y: 12 };
  }

  /* Menghitung posisi intip (peek) dan posisi bersembunyi (duck) secara deterministik
   * tanpa memanggil Math.random di dalam animation frame. */
  function computeCardHidePositions(card, edge, ratio) {
    if (!state.stageEl || !card) {
      return {
        peek: { x: Math.round(state.pos.x), y: Math.round(state.pos.y) },
        duck: { x: Math.round(state.pos.x), y: Math.round(state.pos.y) },
      };
    }
    var sRect = state.stageEl.getBoundingClientRect();
    var cRect = card.getBoundingClientRect();
    var left = Math.round(cRect.left - sRect.left);
    var top = Math.round(cRect.top - sRect.top);
    var w = Math.round(cRect.width);
    var h = Math.round(cRect.height);

    var r = typeof ratio === "number" ? ratio : 0.5;

    var px, py, dx, dy;
    if (edge === "left") {
      px = left - 44;
      dx = left - 30;
      py = top + Math.round(18 + Math.max(0, h - 80) * r);
      dy = py;
    } else if (edge === "right") {
      px = left + w - 20;
      dx = left + w - 34;
      py = top + Math.round(18 + Math.max(0, h - 80) * r);
      dy = py;
    } else if (edge === "bottom") {
      px = left + Math.round(16 + Math.max(0, w - 80) * r);
      dx = px;
      py = top + h - 20;
      dy = top + h - 34;
    } else {
      // default: "top" (kepala & telinga mengintip dari balik atas kartu challenge)
      px = left + Math.round(16 + Math.max(0, w - 80) * r);
      dx = px;
      py = top - 44;
      dy = top - 30;
    }

    return {
      peek: { x: px, y: py },
      duck: { x: dx, y: dy },
    };
  }

  function pickNextUnsolvedCard(forceSprint) {
    var unsolved = getUnsolvedCards();
    if (!unsolved.length) {
      return false;
    }

    var nextCard = unsolved[0];
    if (unsolved.length > 1) {
      var candidates = unsolved.filter(function (c) {
        return c !== state.targetCard;
      });
      nextCard = candidates[randInt(candidates.length)];
    }

    var edges = ["top", "top", "left", "right", "bottom"];
    var edge = edges[randInt(edges.length)];
    var offsetRatio = rand(0.2, 0.8);
    var coords = computeCardHidePositions(nextCard, edge, offsetRatio);

    state.targetCard = nextCard;
    state.targetEdge = edge;
    state.targetOffsetRatio = offsetRatio;
    state.peekPos = coords.peek;
    state.duckPos = coords.duck;
    state.target = { x: coords.peek.x, y: coords.peek.y };
    state.submode = "scurry";
    state.speed = forceSprint ? rand(290, 370) : rand(145, 230);
    state.strideDist = 0;

    // Arah hadap awal saat mulai berlari ke kartu baru
    if (Math.abs(coords.peek.x - state.pos.x) > 6) {
      state.dir = coords.peek.x >= state.pos.x ? 1 : -1;
    }

    var cid =
      nextCard.getAttribute("data-challenge-id") || nextCard.value || "";
    if (state.catEl) {
      state.catEl.setAttribute("data-target-challenge-id", String(cid));
      state.catEl.setAttribute("data-state", "hiding");
      state.catEl.classList.remove("is-sleeping");
    }
    if (state.stageEl) {
      state.stageEl.classList.remove("is-sleeping");
    }
    if (state.restSpotEl) {
      state.restSpotEl.classList.remove("is-open");
    }

    if (!state.initializedPos) {
      state.pos.x = coords.peek.x;
      state.pos.y = coords.peek.y;
      state.submode = "peek";
      state.timer = rand(1.1, 1.9);
      state.initializedPos = true;
      if (state.sprites) setSprite(state.sprites.sit);
      renderCat(0);
    }

    return true;
  }

  function enterSleepingOutsideMode() {
    state.targetCard = null;
    state.submode = "sleep";
    if (state.restSpotEl) {
      state.restSpotEl.classList.add("is-open");
    }
    if (state.stageEl) {
      state.stageEl.classList.add("is-sleeping");
    }
    if (state.catEl) {
      state.catEl.classList.add("is-sleeping");
      state.catEl.setAttribute("data-state", "sleeping");
      state.catEl.setAttribute("data-target-challenge-id", "");
      state.catEl.setAttribute(
        "aria-label",
        "Kucing sedang tidur di luar challenge, tap untuk klaim flag Penguasa Challenge",
      );
    }
    if (state.sprites) {
      setSprite(state.sprites.sleep);
    }
    var spot = computeSleepSpot();
    state.target.x = spot.x;
    state.target.y = spot.y;
    state.pos.x = spot.x;
    state.pos.y = spot.y;
    state.dir = 1;
    state.initializedPos = true;

    // Reset cache render agar posisi tidur terkunci pasti
    lastRendered.x = null;
    lastRendered.y = null;
    lastRendered.dir = null;
    renderCat(0);
  }

  /* Render posisi kucing ke DOM dengan perlindungan anti-jitter:
   * 1. Koordinat dibulatkan ke bilangan bulat (Math.round) agar pixel-snapped.
   * 2. Hanya memodifikasi transform DOM bila koordinat benar-benar berubah.
   * 3. Direction flip dijaga agar tidak berkedip cepat. */
  function renderCat(hop) {
    if (!state.catEl || !state.imgEl) return;
    var rx = Math.round(state.pos.x);
    var ry = Math.round(state.pos.y + (hop || 0));

    if (lastRendered.x !== rx || lastRendered.y !== ry) {
      lastRendered.x = rx;
      lastRendered.y = ry;
      state.catEl.style.transform = "translate3d(" + rx + "px," + ry + "px,0)";
    }

    // Pose depan / duduk / tidur simetris atau tidak perlu di-flip horizontal
    var isSymmetric =
      state.sprites &&
      (state.currentSrc === state.sprites.sit ||
        state.currentSrc === state.sprites.front ||
        state.currentSrc === state.sprites.sleep);

    var targetFlip = !isSymmetric && state.dir < 0 ? "scaleX(-1)" : "";
    if (lastRendered.dir !== targetFlip) {
      lastRendered.dir = targetFlip;
      state.imgEl.style.transform = targetFlip;
    }
  }

  function closeOpenChallengeModal() {
    var openModal = document.querySelector("#challenge-window.show");
    if (openModal) {
      var dismiss = openModal.querySelector(
        '[data-bs-dismiss="modal"], .challenge-modal__close, .btn-close',
      );
      if (dismiss) {
        try {
          dismiss.click();
        } catch (e) {}
      }
    }
  }

  function claimPenguasaFlag() {
    if (state.inflight) return;
    state.inflight = true;

    closeOpenChallengeModal();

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
        state.inflight = false;
        if (!data) return;

        if (!data.granted) {
          if (data.reason === "already_claimed") {
            state.claimedKey = state.currentKey;
            showCatToast(ALREADY_CLAIMED_LINE);
          } else if (data.reason === "incomplete") {
            showCatToast(HIDE_LINES[0]);
          }
          return;
        }

        state.claimedKey = state.currentKey;
        if (state.catEl) {
          state.catEl.setAttribute("data-claimed", "true");
        }

        if (!window.TecartChest) return;
        window.TecartChest.open({
          variant: "ruler",
          title: "PENGUASA CHALLENGE!",
          name: "Peti Kucing Penguasa",
          desc: "Semua challenge saat ini sudah kamu taklukkan! Si kucing keluar dari persembunyiannya dan tertidur pulas.",
          flag: data.flag,
          note: "Kucing Penguasa hanya akan memberimu flag 1x saat kamu menyelesaikan semua challenge yang ada saat itu!",
          isNew: true,
          persist: true,
          closeLabel: "Siap, Sudah Disalin",
        });
      })
      .catch(function () {
        state.inflight = false;
      });
  }

  function syncBackendResetWhenIncomplete() {
    fetch(root() + ENDPOINT, {
      method: "GET",
      credentials: "same-origin",
      headers: { Accept: "application/json" },
    }).catch(function () {});
  }

  function onCatClick(ev) {
    if (ev) {
      ev.preventDefault();
      ev.stopPropagation();
    }
    if (state.catEl && typeof state.catEl.blur === "function") {
      state.catEl.blur();
    }

    // Jika belum semua challenge solved (kucing masih bersembunyi di balik challenge):
    if (!state.allSolved) {
      playMeow(false);
      var msg = HIDE_LINES[randInt(HIDE_LINES.length)];
      showCatToast(msg);
      pickNextUnsolvedCard(true);
      return;
    }

    // Semua challenge pada saat itu sudah solved (kucing tidur di luar challenge):
    playMeow(true);
    claimPenguasaFlag();
  }

  function initDom() {
    if (state.stageEl && state.catEl) return true;
    var stageEl = document.getElementById("eggCatStage");
    var catEl = document.getElementById("eggCat");
    if (!stageEl || !catEl) return false;

    state.stageEl = stageEl;
    state.catEl = catEl;
    state.imgEl = catEl.querySelector(".egg-cat__img");
    state.restSpotEl = document.getElementById("eggCatRestSpot");

    var spriteBase =
      stageEl.getAttribute("data-sprite-base") ||
      "/themes/tecart/static/img/decorations/cats/";
    if (spriteBase.charAt(spriteBase.length - 1) !== "/") {
      spriteBase += "/";
    }
    var cacheBust =
      stageEl.getAttribute("data-cache-bust") || "v=tecart2026_cat1";

    function spriteUrl(name) {
      return spriteBase + name + ".png?" + cacheBust;
    }

    state.sprites = {
      front: spriteUrl("cat_front"),
      walk: spriteUrl("cat_walk"),
      sit: spriteUrl("cat_sit"),
      prowl: spriteUrl("cat_prowl"),
      sleep: spriteUrl("cat_sleep"),
    };

    ["cat_front", "cat_walk", "cat_sit", "cat_prowl", "cat_sleep"].forEach(
      function (n) {
        var pre = new Image();
        pre.src = spriteUrl(n);
      },
    );

    try {
      state.reduced = window.matchMedia(
        "(prefers-reduced-motion: reduce)",
      ).matches;
    } catch (e) {}

    catEl.addEventListener("mousedown", function () {
      if (typeof catEl.blur === "function") catEl.blur();
    });
    catEl.addEventListener("click", onCatClick);
    catEl.classList.add("is-ready");

    return true;
  }

  function evaluateBoardState() {
    if (!initDom()) return;
    if (!state.loaded || !state.pairs || !state.pairs.length) return;

    var allIds = [];
    var unsolvedCount = 0;
    for (var i = 0; i < state.pairs.length; i++) {
      allIds.push(state.pairs[i][0]);
      if (!state.pairs[i][1]) {
        unsolvedCount++;
      }
    }
    allIds.sort(function (a, b) {
      return a - b;
    });
    var key = allIds.join(",");
    var isAllSolved = allIds.length > 0 && unsolvedCount === 0;
    var wasAllSolved = state.allSolved;

    state.currentKey = key;
    state.allSolved = isAllSolved;

    if (!isAllSolved) {
      // Ada challenge yang belum solved (misal wave 1 belum beres atau wave 2 baru dibuka)
      // Reset state klaim dan suruh kucing masuk bersembunyi di balik challenge yang belum solved!
      state.claimedKey = "";
      if (state.catEl) {
        state.catEl.setAttribute("data-claimed", "false");
        state.catEl.setAttribute(
          "aria-label",
          "Kucing bersembunyi di balik challenge yang belum solved",
        );
      }
      if (wasAllSolved) {
        syncBackendResetWhenIncomplete();
      }
      // Tunggu 1 tick agar DOM kartu Alpine selesai di-render
      window.requestAnimationFrame(function () {
        if (!state.allSolved) {
          if (
            !state.targetCard ||
            !state.targetCard.isConnected ||
            state.targetCard.classList.contains("challenge-card--solved") ||
            state.submode === "sleep"
          ) {
            pickNextUnsolvedCard(false);
          }
        }
      });
    } else {
      // Semua challenge saat itu sudah solved (x/x)!
      // Kucing keluar dari balik challenge dan tidur di area terbuka.
      window.requestAnimationFrame(function () {
        if (state.allSolved) {
          enterSleepingOutsideMode();
        }
      });
    }
  }

  // Handler resize window untuk menyesuaikan letak kucing tanpa getar
  window.addEventListener("resize", function () {
    if (!state.stageEl) return;
    if (state.allSolved && state.submode === "sleep") {
      var spot = computeSleepSpot();
      state.pos.x = spot.x;
      state.pos.y = spot.y;
      lastRendered.x = null;
      lastRendered.y = null;
      renderCat(0);
    } else if (state.targetCard && state.targetCard.isConnected) {
      var coords = computeCardHidePositions(
        state.targetCard,
        state.targetEdge,
        state.targetOffsetRatio,
      );
      state.peekPos = coords.peek;
      state.duckPos = coords.duck;
      if (state.submode === "peek") {
        state.pos.x = coords.peek.x;
        state.pos.y = coords.peek.y;
        renderCat(0);
      } else if (state.submode === "duck") {
        state.pos.x = coords.duck.x;
        state.pos.y = coords.duck.y;
        renderCat(0);
      }
    }
  });

  var lastTime = 0;
  function frame(now) {
    window.requestAnimationFrame(frame);
    var dt = Math.min((now - lastTime) / 1000, 0.05);
    lastTime = now;
    if (!lastTime || dt <= 0) return;
    if (!initDom() || !state.loaded) return;
    if (window.TecartChest && window.TecartChest.isOpen()) return;

    if (state.allSolved) {
      // Saat semua challenge solved: pastikan sudah masuk sleeping mode,
      // lalu JANGAN utak-atik transform DOM per frame agar tidak ada getar sama sekali!
      if (state.submode !== "sleep") {
        enterSleepingOutsideMode();
      }
      return;
    }

    // Mode belum semua solved: pastikan targetCard masih valid & belum solved
    if (
      !state.targetCard ||
      !state.targetCard.isConnected ||
      state.targetCard.classList.contains("challenge-card--solved") ||
      state.targetCard.getAttribute("data-solved") === "true"
    ) {
      if (!pickNextUnsolvedCard(false)) {
        return;
      }
    }

    if (state.submode === "scurry") {
      state.target = state.peekPos;
      var dx = state.target.x - state.pos.x;
      var dy = state.target.y - state.pos.y;
      var dist = Math.hypot(dx, dy);
      var step = state.speed * dt;

      if (dist <= step) {
        // Tiba di posisi intip
        state.pos.x = state.target.x;
        state.pos.y = state.target.y;
        state.submode = "peek";
        state.timer = rand(1.2, 2.2);

        if (state.targetEdge === "left") {
          state.dir = 1;
          setSprite(state.sprites.sit);
        } else if (state.targetEdge === "right") {
          state.dir = -1;
          setSprite(state.sprites.sit);
        } else {
          state.dir = 1;
          setSprite(state.sprites.sit);
        }
        renderCat(0);
      } else {
        state.pos.x += (dx / dist) * step;
        state.pos.y += (dy / dist) * step;

        // Stabilkan direction hadap: hanya ganti arah jika gerakan horizontal signifikan
        if (Math.abs(dx) > 8) {
          state.dir = dx > 0 ? 1 : -1;
        }

        // Animasi stride kaki: berganti frame tiap jarak 18px perjalanan riil (mencegah kedipan)
        state.strideDist += step;
        if (state.strideDist >= 18) {
          state.strideDist = 0;
          state.stepToggle = !state.stepToggle;
        }

        if (Math.abs(dx) < 14 && Math.abs(dy) > 28) {
          setSprite(state.stepToggle ? state.sprites.front : state.sprites.sit);
        } else {
          setSprite(
            state.stepToggle ? state.sprites.prowl : state.sprites.walk,
          );
        }

        // Pantulan langkah pixelated halus (integer hop: 0 atau -2px)
        var hop = state.reduced ? 0 : state.stepToggle ? -2 : 0;
        renderCat(hop);
      }
    } else if (state.submode === "peek") {
      // Posisi intip terkunci pasti tanpa jitter
      state.pos.x = state.peekPos.x;
      state.pos.y = state.peekPos.y;
      state.timer -= dt;
      if (state.timer <= 0) {
        state.submode = "duck";
        state.timer = rand(0.7, 1.4);
      }
      renderCat(0);
    } else if (state.submode === "duck") {
      // Sembunyi meluncur perlahan ke balik kartu challenge
      var ddx = state.duckPos.x - state.pos.x;
      var ddy = state.duckPos.y - state.pos.y;
      var ddist = Math.hypot(ddx, ddy);
      var dstep = 85 * dt;
      if (ddist <= dstep) {
        state.pos.x = state.duckPos.x;
        state.pos.y = state.duckPos.y;
      } else {
        state.pos.x += (ddx / ddist) * dstep;
        state.pos.y += (ddy / ddist) * dstep;
      }
      state.timer -= dt;
      if (state.timer <= 0) {
        if (Math.random() < 0.35) {
          // Mengintip lagi dari kartu yang sama
          state.submode = "scurry";
          state.speed = 110;
        } else {
          // Pindah bersembunyi ke balik challenge lain yang belum solved
          pickNextUnsolvedCard(false);
        }
      }
      renderCat(0);
    }
  }

  window.tecartPenguasaCheck = function (loaded, pairs) {
    state.loaded = Boolean(loaded);
    state.pairs = Array.isArray(pairs) ? pairs : [];
    evaluateBoardState();
  };

  function boot() {
    initDom();
    if (state.loaded) {
      evaluateBoardState();
    }
    window.requestAnimationFrame(function (t) {
      lastTime = t;
      window.requestAnimationFrame(frame);
    });
  }

  if (document.readyState === "loading") {
    window.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
