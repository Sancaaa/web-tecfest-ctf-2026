#!/usr/bin/env python3
"""Generate password tim + bikin tim di CTFd lewat REST API.

Input: CSV dengan kolom `email,nama_tim` (header wajib, urutan kolom bebas).
Output: CSV lokal `email,nama_tim,password,status` -- JANGAN commit/share file
ini ke mana pun, itu kredensial asli tim (setara flag, lihat CLAUDE.md root repo:
"password tim setara kredensial, jangan bocor ke peserta lain").

Mode:
  --dry-run   cuma generate password + print, TIDAK panggil API (buat review dulu)
  (default)   generate password + POST /api/v1/teams ke CTFd beneran

Butuh admin API token: CTFd Admin Panel -> Settings -> Access Tokens -> Generate.

Usage:
    python generate_team_creds.py teams.csv --dry-run
    python generate_team_creds.py teams.csv --url https://warmup.tecfest.site --token <TOKEN>

Stdlib saja (konsisten dengan stress_test.py di warmup-setup/).
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import secrets
import sys
import time
import urllib.error
import urllib.request


def load_env(path: str = ".env") -> None:
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            os.environ.setdefault(key.strip(), value.strip())


def gen_password(length: int = 14) -> str:
    # token_urlsafe menghasilkan ~1.3 karakter per byte (base64 url-safe),
    # jadi minta sedikit lebih banyak byte lalu potong pas panjangnya.
    return secrets.token_urlsafe(length)[:length]


def read_teams(path: str) -> list[dict]:
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = {"email", "nama_tim"} - set(reader.fieldnames or [])
        if missing:
            raise SystemExit(f"Kolom wajib tidak ada di CSV: {', '.join(sorted(missing))}")
        for row in reader:
            email = (row.get("email") or "").strip()
            name = (row.get("nama_tim") or "").strip()
            if not email or not name:
                continue
            rows.append({"email": email, "nama_tim": name})
    return rows


def create_team(base_url: str, token: str, name: str, email: str, password: str, timeout: float):
    url = f"{base_url.rstrip('/')}/api/v1/teams"
    payload = json.dumps({"name": name, "email": email, "password": password}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, method="POST")
    req.add_header("Authorization", f"Token {token}")
    req.add_header("Content-Type", "application/json")
    # Tanpa ini, Cloudflare nolak request sebelum sampai ke CTFd (error code
    # 1010 -- "banned based on browser signature", User-Agent default urllib
    # kena deteksi sebagai bot/script).
    req.add_header(
        "User-Agent",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return True, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        try:
            body = json.loads(body)
        except json.JSONDecodeError:
            pass
        return False, body
    except urllib.error.URLError as e:
        return False, str(e.reason)


def main() -> None:
    load_env()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input_csv", help="CSV input, kolom: email,nama_tim")
    ap.add_argument("-o", "--output", default="team_credentials.csv", help="CSV output (default: team_credentials.csv)")
    ap.add_argument("--url", default=os.environ.get("CTFD_URL", ""), help="Base URL CTFd, misal https://warmup.tecfest.site")
    ap.add_argument("--token", default=os.environ.get("CTFD_API_TOKEN", ""), help="Admin API token")
    ap.add_argument("--dry-run", action="store_true", help="Cuma generate password, jangan panggil API")
    ap.add_argument("--delay", type=float, default=0.3, help="Jeda antar request ke API (detik, default 0.3)")
    ap.add_argument("--timeout", type=float, default=10.0, help="Timeout per request (detik)")
    ap.add_argument("--password-length", type=int, default=14, help="Panjang password yang digenerate (default 14)")
    args = ap.parse_args()

    if not args.dry_run and not (args.url and args.token):
        raise SystemExit(
            "Perlu --url dan --token (atau isi CTFD_URL/CTFD_API_TOKEN di .env), "
            "atau pakai --dry-run buat cuma generate password dulu."
        )

    teams = read_teams(args.input_csv)
    if not teams:
        raise SystemExit("Tidak ada baris valid di CSV input (cek kolom email/nama_tim terisi?)")

    results = []
    gagal = 0
    for row in teams:
        email, name = row["email"], row["nama_tim"]
        password = gen_password(args.password_length)
        status = "dry-run"

        if not args.dry_run:
            ok, resp = create_team(args.url, args.token, name, email, password, args.timeout)
            if ok:
                status = "created"
            else:
                status = f"GAGAL: {resp}"
                gagal += 1
                print(f"[GAGAL] {name} ({email}): {resp}", file=sys.stderr)
            time.sleep(args.delay)

        results.append({"email": email, "nama_tim": name, "password": password, "status": status})
        print(f"{name:30.30s} -> {status}")

    with open(args.output, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["email", "nama_tim", "password", "status"])
        writer.writeheader()
        writer.writerows(results)

    print(f"\n{len(results)} tim diproses, {gagal} gagal. Kredensial ditulis ke {args.output}")
    print("JANGAN commit/share file ini ke mana pun -- bagikan tiap baris ke tim")
    print("bersangkutan lewat jalur privat (WA/email per tim), satu-satu.")


if __name__ == "__main__":
    main()
