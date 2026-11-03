#!/usr/bin/env python3
"""Forward JSONL metadata in batches, checkpointing only acknowledged bytes."""
# Tidak perlu mengubah kode: URL, ID server, dan secret diatur melalui .env.
import argparse
import glob
import hashlib
import http.client
import json
import logging
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

LOG = logging.getLogger("tecart-monitor")


def metadata(raw, event_id):
    # Forward only metadata, even when a custom logger includes secrets.
    event = {key: raw[key] for key in (
        "timestamp", "challenge_id", "ip", "kind", "method", "path", "status",
        "user_agent", "bytes_received", "bytes_sent",
    ) if key in raw}
    event.update(event_id=event_id, duration_ms=float(raw.get("duration_seconds", 0)) * 1000)
    if "path" in event:
        event["path"] = str(event["path"]).split("?", 1)[0].split("#", 1)[0][:1024]
    if "user_agent" in event:
        event["user_agent"] = str(event["user_agent"])[:512]
    return event


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None  # Never forward the server secret to a redirect target.


def deliver(events, endpoint, server_id, key):
    req = urllib.request.Request(endpoint, data=json.dumps({"events": events}, ensure_ascii=False).encode(), headers={
        "Content-Type": "application/json", "X-Tecart-Server": server_id, "X-Tecart-Key": key,
    })
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=10) as response:
            return 200 <= response.status < 300
    except urllib.error.HTTPError as exc:
        with exc:
            LOG.warning("Collector HTTP %s; %s", exc.code, "batch skipped" if exc.code == 400 else "will retry")
        return exc.code == 400
    except (OSError, urllib.error.URLError, http.client.HTTPException):
        LOG.warning("Collector unavailable; will retry")
        return False


def ship(pattern, state, endpoint, server_id, key):
    state = Path(state)
    state.mkdir(parents=True, exist_ok=True)
    attempted = False
    paths = [Path(p) for p in glob.glob(pattern) if Path(p).is_file() and not p.endswith(".gz")]
    for path in sorted(paths, key=lambda p: p.stat().st_mtime):
        with path.open("rb") as source:
            stat = os.fstat(source.fileno())
            file_id = f"{stat.st_dev}-{stat.st_ino}"
            checkpoint = state / (file_id + ".offset")
            offset = int(checkpoint.read_text()) if checkpoint.exists() else 0
            source.seek(offset if offset <= stat.st_size else 0)
            while True:
                start, events = source.tell(), []
                for _ in range(200):
                    position = source.tell()
                    line = source.readline()
                    if not line.endswith(b"\n"):
                        source.seek(position)  # Retry unfinished lines after the next write.
                        break
                    try:
                        raw = json.loads(line)
                        if not isinstance(raw, dict):
                            raise ValueError("metadata must be an object")
                        event_id = hashlib.sha1(f"{file_id}:{position}".encode()).hexdigest()
                        events.append(metadata(raw, event_id))
                    except (ValueError, TypeError, OverflowError):
                        LOG.warning("Invalid metadata skipped in %s at byte %s", path.name, position)
                if source.tell() == start:
                    break
                attempted = True
                if not deliver(events, endpoint, server_id, key):
                    break
                temporary = checkpoint.with_suffix(".tmp")
                temporary.write_text(str(source.tell()))
                temporary.replace(checkpoint)
    if not attempted:
        deliver([], endpoint, server_id, key)  # Heartbeat when there is no new log data.


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--once", action="store_true", help="Read logs and attempt delivery once")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    endpoint = os.environ.get("TECART_MONITOR_URL", "")
    server_id = os.environ.get("TECART_MONITOR_SERVER", "")
    key = os.environ.get("TECART_MONITOR_KEY", "")
    parsed = urllib.parse.urlparse(endpoint)
    if parsed.scheme not in ("https", "http") or not parsed.netloc or parsed.username or parsed.password or not server_id or len(key) < 32:
        parser.error("Set TECART_MONITOR_URL, TECART_MONITOR_SERVER and TECART_MONITOR_KEY (32+ chars)")
    if parsed.scheme == "http" and os.environ.get("TECART_MONITOR_ALLOW_HTTP") != "true":
        parser.error("Use HTTPS; for a private test network only set TECART_MONITOR_ALLOW_HTTP=true")
    while True:
        try:
            ship(os.environ.get("TECART_MONITOR_LOG_GLOB", "/logs/*.jsonl*"),
                 os.environ.get("TECART_MONITOR_STATE", "/state"), endpoint, server_id, key)
        except OSError:
            LOG.exception("Cannot read logs or save offsets; will retry")
        if args.once:
            break
        time.sleep(max(1, int(os.environ.get("TECART_MONITOR_INTERVAL", "30"))))


if __name__ == "__main__":
    main()
