#!/usr/bin/env python3
"""Forward proxy JSONL metadata to the TecArt monitoring endpoint."""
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


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def event_metadata(raw, event_id):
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


def deliver(events, endpoint, server_id, key):
    request = urllib.request.Request(
        endpoint,
        data=json.dumps({"events": events}, ensure_ascii=False).encode(),
        headers={"Content-Type": "application/json", "X-Tecart-Server": server_id, "X-Tecart-Key": key},
    )
    try:
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=10) as response:
            return 200 <= response.status < 300
    except urllib.error.HTTPError as exc:
        LOG.warning("Collector HTTP %s; %s", exc.code, "batch skipped" if exc.code == 400 else "will retry")
        return exc.code == 400
    except (OSError, urllib.error.URLError, http.client.HTTPException):
        LOG.warning("Collector unavailable; will retry")
        return False


def ship(pattern, state_dir, endpoint, server_id, key):
    state = Path(state_dir)
    state.mkdir(parents=True, exist_ok=True)
    sent_any = False
    paths = [Path(path) for path in glob.glob(pattern) if Path(path).is_file() and not path.endswith(".gz")]
    for path in sorted(paths, key=lambda item: item.stat().st_mtime):
        with path.open("rb") as source:
            stat = os.fstat(source.fileno())
            file_id = f"{stat.st_dev}-{stat.st_ino}"
            checkpoint = state / f"{file_id}.offset"
            offset = int(checkpoint.read_text()) if checkpoint.exists() else 0
            source.seek(offset if offset <= stat.st_size else 0)
            while True:
                start, events = source.tell(), []
                for _ in range(200):
                    position = source.tell()
                    line = source.readline()
                    if not line.endswith(b"\n"):
                        source.seek(position)
                        break
                    try:
                        raw = json.loads(line)
                        if not isinstance(raw, dict):
                            raise ValueError
                        event_id = hashlib.sha1(f"{file_id}:{position}".encode()).hexdigest()
                        events.append(event_metadata(raw, event_id))
                    except (ValueError, TypeError, OverflowError):
                        LOG.warning("Invalid metadata skipped in %s at byte %s", path.name, position)
                if source.tell() == start:
                    break
                sent_any = True
                if not deliver(events, endpoint, server_id, key):
                    break
                temporary = checkpoint.with_suffix(".tmp")
                temporary.write_text(str(source.tell()))
                temporary.replace(checkpoint)
    if not sent_any:
        deliver([], endpoint, server_id, key)


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    endpoint = os.environ.get("TECART_MONITOR_URL", "")
    server_id = os.environ.get("TECART_MONITOR_SERVER", "")
    key = os.environ.get("TECART_MONITOR_KEY", "")
    parsed = urllib.parse.urlparse(endpoint)
    if parsed.scheme not in ("https", "http") or not parsed.netloc or not server_id or len(key) < 32:
        raise SystemExit("Set TECART_MONITOR_URL, TECART_MONITOR_SERVER, and a 32+ character TECART_MONITOR_KEY")
    if parsed.scheme == "http" and os.environ.get("TECART_MONITOR_ALLOW_HTTP") != "true":
        raise SystemExit("Use HTTPS; only set TECART_MONITOR_ALLOW_HTTP=true for a private test network")
    while True:
        try:
            ship("/logs/*.jsonl*", "/state", endpoint, server_id, key)
        except OSError:
            LOG.exception("Cannot read logs or save offsets; will retry")
        time.sleep(30)


if __name__ == "__main__":
    main()
