#!/usr/bin/env python3
"""Ship Nginx JSONL metadata to CTFd, using only the Python standard library.

The SQLite outbox and file checkpoints commit together. Transient failures
retain events; permanently rejected events are quarantined for review.
"""

import argparse
import glob
import http.client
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
    if "next_attempt" not in {row[1] for row in connection.execute("PRAGMA table_info(outbox)")}:
        connection.execute("ALTER TABLE outbox ADD COLUMN next_attempt REAL NOT NULL DEFAULT 0")
    connection.execute("""CREATE TABLE IF NOT EXISTS rejected (
        id INTEGER PRIMARY KEY, event TEXT, reason TEXT NOT NULL,
        rejected_at REAL NOT NULL, source_file TEXT, source_offset INTEGER
    )""")
    connection.commit()
    return connection


def metadata(raw):
    # Explicit whitelist: query strings, cookies, authorization and body are
    # never forwarded even if a locally supplied log format includes them.
    if not isinstance(raw, dict):
        raise ValueError("metadata must be an object")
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
                    except (ValueError, TypeError, KeyError, OverflowError) as exc:
                        # Don't log raw data: it may contain secrets from a bad
                        # custom log configuration. Keep its source location.
                        connection.execute(
                            "INSERT INTO rejected(reason, rejected_at, source_file, source_offset) VALUES (?, ?, ?, ?)",
                            ("invalid source metadata: " + type(exc).__name__, time.time(), path.name, position),
                        )
                        LOG.warning("Quarantined invalid metadata location in %s at byte %s", path.name, position)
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
    rows = connection.execute(
        "SELECT id, event FROM outbox WHERE next_attempt <= ? ORDER BY id LIMIT ?",
        (time.time(), batch_size),
    ).fetchall()
    pending = connection.execute("SELECT COUNT(*) FROM outbox").fetchone()[0]
    while True:
        payload = json.dumps({"events": [json.loads(row[1]) for row in rows], "pending": max(0, pending - len(rows))}, separators=(",", ":")).encode()
        # Non-ASCII paths/UAs can expand substantially when JSON-escaped.
        if len(payload) > 480 * 1024 and len(rows) > 1:
            rows = rows[:max(1, len(rows) // 2)]
            continue
        req = urllib.request.Request(endpoint, data=payload, headers={
            "Content-Type": "application/json", "X-Tecart-Server": server_id,
            "X-Tecart-Key": key, "User-Agent": "tecart-monitor/1",
        })
        try:
            with urllib.request.build_opener(NoRedirect()).open(req, timeout=10) as response:
                result = json.loads(response.read(4096))
                if response.status != 200 or not isinstance(result, dict) or result.get("success") is not True:
                    raise ValueError("unexpected collector response")
        except urllib.error.HTTPError as exc:
            # Only the collector's explicit, atomic event-validation failure
            # permits quarantine. Auth/configuration/unknown errors retain data.
            code = exc.code
            try:
                with exc:
                    error = json.loads(exc.read(4096))
            except (OSError, ValueError, http.client.HTTPException):
                error = None
            invalid = (code == 400 and isinstance(error, dict)
                       and error.get("error_code") == "invalid_events"
                       and isinstance(error.get("retryable"), bool))
            if rows and (invalid or code == 413):
                if len(rows) > 1:
                    # Narrow the failed batch until good events can be ACKed
                    # or a single rejected event can be handled atomically.
                    rows = rows[:max(1, len(rows) // 2)]
                    continue
                with connection:
                    if invalid and error["retryable"]:
                        connection.execute("UPDATE outbox SET next_attempt=? WHERE id=?", (time.time() + 60, rows[0][0]))
                    else:
                        reason = str(error.get("error", "invalid event"))[:1024] if invalid else "event exceeds collector request size limit (HTTP 413)"
                        connection.execute("INSERT INTO rejected(event, reason, rejected_at) VALUES (?, ?, ?)", (rows[0][1], reason, time.time()))
                        connection.execute("DELETE FROM outbox WHERE id=?", (rows[0][0],))
                LOG.warning("Collector HTTP %s: one event %s; remaining events can continue", code,
                            "deferred for retry" if invalid and error["retryable"] else "quarantined")
                return True
            LOG.warning("Collector returned HTTP %s; outbox retained (check endpoint and server credentials)", code)
            return False
        except (OSError, ValueError, urllib.error.URLError, http.client.HTTPException):
            LOG.warning("Collector unavailable or response invalid; outbox retained")
            return False
        if rows:
            with connection:
                connection.executemany("DELETE FROM outbox WHERE id=?", [(row[0],) for row in rows])
        return bool(rows)


def queue_status(connection):
    pending, deferred = connection.execute(
        "SELECT COUNT(*), COALESCE(SUM(next_attempt > ?), 0) FROM outbox", (time.time(),)
    ).fetchone()
    rejected = connection.execute("SELECT COUNT(*) FROM rejected").fetchone()[0]
    return dict(pending=pending, deferred=deferred, rejected=rejected)


def retry_rejected(connection):
    """Replay saved metadata after the operator fixes the rejection's cause."""
    with connection:
        count = connection.execute("INSERT INTO outbox(event) SELECT event FROM rejected WHERE event IS NOT NULL").rowcount
        connection.execute("DELETE FROM rejected WHERE event IS NOT NULL")
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--once", action="store_true", help="Read logs and attempt delivery once, then exit")
    maintenance = parser.add_mutually_exclusive_group()
    maintenance.add_argument("--status", action="store_true", help="Print pending/deferred/rejected counts without contacting the collector")
    maintenance.add_argument("--retry-rejected", action="store_true", help="Requeue saved rejected events, preserving event IDs, then exit")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    if args.status or args.retry_rejected:
        connection = open_state(os.environ.get("TECART_MONITOR_STATE", "/state/shipper.sqlite"))
        try:
            if args.retry_rejected:
                print(json.dumps(dict(requeued=retry_rejected(connection), **queue_status(connection))))
            else:
                print(json.dumps(queue_status(connection)))
        finally:
            connection.close()
        return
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
