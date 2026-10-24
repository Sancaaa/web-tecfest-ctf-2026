path = "CTFd/themes/tecart/static/js/theme.js"
with open(path, "r", encoding="utf-8") as f:
    js = f.read()

audio_code = """  /* --- Audio / BGM Controller (Continuous with ON/OFF State) --- */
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

"""

target = "  function ready(fn) {"
if target in js:
    js = js.replace(target, audio_code + target)
    print("Injected initAudioPlayer")
else:
    print("target ready(fn) not found")

ready_target = "    installChallengeSubmitBridge();"
if ready_target in js:
    js = js.replace(ready_target, ready_target + "\n    initAudioPlayer();")
    print("Injected initAudioPlayer call in ready()")
else:
    print("ready_target not found")

with open(path, "w", encoding="utf-8") as f:
    f.write(js)

print("Saved theme.js successfully")
