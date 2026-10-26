#!/usr/bin/env python3
"""Ship Nginx JSONL metadata to CTFd, using only the Python standard library.

The SQLite outbox and file checkpoints commit together. Failed HTTP requests
leave the outbox intact; the receiver deduplicates retries by event_id.
"""

import argparse
import glob
import json
import logging
import os
import sqlite3
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

LOG = logging.getLogger("tecart-monitor")


def open_state(path):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.execute("PRAGMA journal_mode=WAL")
    connection.execute("CREATE TABLE IF NOT EXISTS cursors (file_id TEXT PRIMARY KEY, offset INTEGER NOT NULL)")
    connection.execute("CREATE TABLE IF NOT EXISTS outbox (id INTEGER PRIMARY KEY, event TEXT NOT NULL)")
    connection.commit()
    return connection


def metadata(raw):
    # Explicit whitelist: query strings, cookies, authorization and body are
    # never forwarded even if a locally supplied log format includes them.
    event = {key: raw[key] for key in (
        "timestamp", "challenge_id", "ip", "kind", "method", "path", "status",
        "user_agent", "bytes_received", "bytes_sent",
    ) if key in raw}
    for key in ("timestamp", "challenge_id", "ip", "kind"):
        if key not in event:
            raise ValueError("missing " + key)
    if event["kind"] not in ("http", "tcp"):
        raise ValueError("invalid kind")
    event["event_id"] = uuid.uuid4().hex
    event["duration_ms"] = float(raw.get("duration_seconds", 0)) * 1000
    if "path" in event:
        event["path"] = str(event["path"]).split("?", 1)[0].split("#", 1)[0][:1024]
    if "user_agent" in event:
        event["user_agent"] = str(event["user_agent"])[:512]
    return event


def collect(connection, pattern, max_lines=20000, max_pending=100000):
    pending = connection.execute("SELECT COUNT(*) FROM outbox").fetchone()[0]
    remaining = min(max_lines, max(0, max_pending - pending))
    if not remaining:
        LOG.warning("Outbox full; source logs retained for retry")
        return
    paths = [Path(p) for p in glob.glob(pattern) if Path(p).is_file() and not p.endswith(".gz")]
    for path in sorted(paths, key=lambda p: p.stat().st_mtime):
        stat = path.stat()
        file_id = "%s:%s" % (stat.st_dev, stat.st_ino)
        cursor = connection.execute("SELECT offset FROM cursors WHERE file_id=?", (file_id,)).fetchone()
        offset = cursor[0] if cursor and cursor[0] <= stat.st_size else 0
        with path.open("rb") as source:
            source.seek(offset)
            with connection:
                while remaining:
                    position = source.tell()
                    line = source.readline()
                    if not line or not line.endswith(b"\n"):
                        # A partial final line is retried after Nginx finishes it.
                        source.seek(position)
                        break
                    remaining -= 1
                    try:
                        if len(line) > 64 * 1024:
                            raise ValueError("line exceeds 64 KiB")
                        raw = json.loads(line)
                        event = metadata(raw)
                    except (ValueError, TypeError, KeyError):
                        # Don't log raw data: it may contain secrets from a bad
                        # custom log configuration.
                        LOG.warning("Skipping invalid metadata line in %s at byte %s", path.name, position)
                        continue
                    connection.execute("INSERT INTO outbox(event) VALUES (?)", (json.dumps(event, separators=(",", ":")),))
                connection.execute("INSERT OR REPLACE INTO cursors(file_id, offset) VALUES (?, ?)", (file_id, source.tell()))
        if not remaining:
            break


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # Don't leak the sensor credential to another host via a redirect.
        return None


def deliver(connection, endpoint, server_id, key, batch_size=200):
    rows = connection.execute("SELECT id, event FROM outbox ORDER BY id LIMIT ?", (batch_size,)).fetchall()
    pending = connection.execute("SELECT COUNT(*) FROM outbox").fetchone()[0]
    while True:
        payload = json.dumps({"events": [json.loads(row[1]) for row in rows], "pending": max(0, pending - len(rows))}, separators=(",", ":")).encode()
        if len(payload) <= 480 * 1024 or len(rows) <= 1:
            break
        # Non-ASCII paths/UAs can expand substantially when JSON-escaped.
        rows = rows[:max(1, len(rows) // 2)]
    req = urllib.request.Request(endpoint, data=payload, headers={
        "Content-Type": "application/json", "X-Tecart-Server": server_id,
        "X-Tecart-Key": key, "User-Agent": "tecart-monitor/1",
    })
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=10) as response:
            result = json.loads(response.read(4096))
            if response.status != 200 or result.get("success") is not True:
                raise ValueError("unexpected collector response")
    except urllib.error.HTTPError as exc:
        LOG.warning("Collector returned HTTP %s; outbox retained (check endpoint, server key, challenge IDs and clock)", exc.code)
        return False
    except (OSError, ValueError, urllib.error.URLError):
        LOG.warning("Collector unavailable; outbox retained")
        return False
    if rows:
        with connection:
            connection.executemany("DELETE FROM outbox WHERE id=?", [(row[0],) for row in rows])
    return bool(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--once", action="store_true", help="Read logs and attempt delivery once, then exit")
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
    interval = max(1, int(os.environ.get("TECART_MONITOR_INTERVAL", "30")))
    connection = open_state(os.environ.get("TECART_MONITOR_STATE", "/state/shipper.sqlite"))
    pattern = os.environ.get("TECART_MONITOR_LOG_GLOB", "/logs/*.jsonl*")
    try:
        while True:
            collect(connection, pattern)
            for _ in range(100):
                if not deliver(connection, endpoint, server_id, key):
                    break
            if args.once:
                break
            time.sleep(interval)
    finally:
        connection.close()


if __name__ == "__main__":
    main()
