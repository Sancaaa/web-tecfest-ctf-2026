#!/usr/bin/env python3
"""Active health check untuk port publik soal, dengan alert ke Discord webhook.

Berbeda dari deploy/template: alat ini tidak menyentuh CTFd atau database
platform, dan tidak mencatat aktivitas peserta. Satu-satunya tugasnya
mengecek apakah port publik tiap soal/server masih bisa disambungi, lalu
kirim notifikasi kalau tidak.

Tidak perlu diubah: atur lewat .env dan targets.json (lihat
.env.example / targets.json.example). Stdlib saja, tanpa dependency luar.
"""

import json
import logging
import os
import socket
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone

LOG = logging.getLogger("uptime-watch")


def env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except (TypeError, ValueError):
        return default


WEBHOOK_URL = os.environ["DISCORD_WEBHOOK_URL"]  # wajib; rahasia, jangan di-commit
MENTION = os.environ.get("DISCORD_MENTION", "").strip()
TARGETS_FILE = os.environ.get("TARGETS_FILE", "/app/targets.json")
INTERVAL = env_int("CHECK_INTERVAL_SECONDS", 30)
TIMEOUT = env_int("CHECK_TIMEOUT_SECONDS", 5)
FAIL_THRESHOLD = max(1, env_int("FAIL_THRESHOLD", 2))
REMINDER_INTERVAL = env_int("REMINDER_INTERVAL_SECONDS", 600)


def load_targets(path):
    with open(path, "r", encoding="utf-8") as f:
        targets = json.load(f)
    if not isinstance(targets, list) or not targets:
        raise ValueError("targets.json harus berupa daftar tidak kosong")
    names = set()
    for t in targets:
        if not isinstance(t, dict) or not {"name", "kind", "host", "port"} <= t.keys():
            raise ValueError(f"target tidak lengkap (butuh name/kind/host/port): {t!r}")
        if t["kind"] not in ("tcp", "http"):
            raise ValueError(f"kind harus 'tcp' atau 'http': {t!r}")
        if t["name"] in names:
            raise ValueError(f"nama target duplikat: {t['name']!r}")
        names.add(t["name"])
    return targets


def check_tcp(host, port, timeout):
    with socket.create_connection((host, port), timeout=timeout):
        pass


def check_http(host, port, path, timeout):
    url = f"http://{host}:{port}{path or '/'}"
    req = urllib.request.Request(url, method="GET", headers={"User-Agent": "tecart-uptime-watch"})
    urllib.request.urlopen(req, timeout=timeout)  # noqa: S310 - target dikontrol panitia sendiri


def check_one(target, timeout):
    """True = server menjawab (hidup); False = tidak bisa disambungi sama sekali."""
    try:
        if target["kind"] == "tcp":
            check_tcp(target["host"], target["port"], timeout)
        else:
            check_http(target["host"], target["port"], target.get("path", "/"), timeout)
        return True, None
    except urllib.error.HTTPError:
        # Server membalas, walau statusnya error (4xx/5xx) -> tetap dianggap hidup.
        # Yang kita cek di sini cuma keterjangkauan jaringan, bukan kebenaran aplikasi.
        return True, None
    except Exception as exc:  # noqa: BLE001 - semua kegagalan jaringan dianggap down
        return False, str(exc)


def send_discord(content, color):
    payload = json.dumps({"embeds": [{
        "description": content,
        "color": color,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }]}).encode("utf-8")
    req = urllib.request.Request(
        WEBHOOK_URL, data=payload, headers={"Content-Type": "application/json"}, method="POST"
    )
    try:
        urllib.request.urlopen(req, timeout=10)
    except Exception:
        LOG.exception("[uptime-watch] gagal kirim notifikasi ke Discord")


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    targets = load_targets(TARGETS_FILE)
    LOG.info("[uptime-watch] memantau %d target, tiap %ds, threshold %dx gagal", len(targets), INTERVAL, FAIL_THRESHOLD)

    # consecutive_fail: hitungan gagal berturut-turut sejak terakhir sukses.
    # down: status yang sudah dilaporkan ke Discord (supaya tidak spam tiap iterasi).
    state = {t["name"]: {"consecutive_fail": 0, "down": False, "down_since": None, "last_reminder": 0.0} for t in targets}
    mention_prefix = (MENTION + " ") if MENTION else ""

    while True:
        for target in targets:
            name = target["name"]
            label = f"{name} ({target['host']}:{target['port']})"
            ok, error = check_one(target, TIMEOUT)
            s = state[name]
            now = time.time()

            if ok:
                if s["down"]:
                    downtime = now - s["down_since"] if s["down_since"] else 0
                    send_discord(f"\U0001F7E2 **UP lagi**: {label}\nDowntime: {int(downtime // 60)}m {int(downtime % 60)}s", 0x2ECC71)
                    LOG.info("[uptime-watch] %s kembali up setelah %.0fs", label, downtime)
                s["consecutive_fail"] = 0
                s["down"] = False
                s["down_since"] = None
                continue

            s["consecutive_fail"] += 1
            if not s["down"]:
                if s["consecutive_fail"] >= FAIL_THRESHOLD:
                    s["down"] = True
                    s["down_since"] = now
                    s["last_reminder"] = now
                    send_discord(f"{mention_prefix}\U0001F534 **DOWN**: {label}\nError: `{error}`", 0xE74C3C)
                    LOG.warning("[uptime-watch] %s dianggap down: %s", label, error)
            elif REMINDER_INTERVAL > 0 and now - s["last_reminder"] >= REMINDER_INTERVAL:
                downtime = now - s["down_since"]
                s["last_reminder"] = now
                send_discord(
                    f"{mention_prefix}\U0001F534 **masih down**: {label}\nSudah {int(downtime // 60)}m, error terakhir: `{error}`",
                    0xE74C3C,
                )

        time.sleep(INTERVAL)


if __name__ == "__main__":
    main()
