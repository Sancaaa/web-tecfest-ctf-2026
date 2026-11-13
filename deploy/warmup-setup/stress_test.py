#!/usr/bin/env python3
"""Stress test ringan untuk validasi jalur Cloudflare/DNS -> nginx LB -> tailnet -> backend.

Stdlib saja (konsisten dengan deploy/uptime-watch). Kirim traffic HTTP paralel ke
CTFd & Diluc, dan buka banyak koneksi TCP paralel ke Mona, lalu cetak ringkasan
success rate dan latency. Bukan alat serangan -- cuma validasi kapasitas jalur
sebelum lanjut ke 3 serangan terencana di ARSITEKTUR_INFRA_DAN_ANCAMAN.md bagian 9.

Jalankan: python3 stress_test.py (baca target dari .env atau override lewat argumen)
"""
from __future__ import annotations

import argparse
import os
import socket
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed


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


def env_str(name: str, default: str) -> str:
    return os.environ.get(name, default)


def env_int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def http_worker(url: str, deadline: float, timeout: float, results: list) -> None:
    while time.monotonic() < deadline:
        start = time.monotonic()
        try:
            with urllib.request.urlopen(url, timeout=timeout) as resp:
                resp.read(256)  # buang body, cuma perlu status+latency
                ok = resp.status < 500
        except urllib.error.HTTPError as e:
            ok = e.code < 500  # 4xx masih "hidup", server merespons
        except Exception:
            ok = False
        results.append((ok, time.monotonic() - start))


def tcp_worker(host: str, port: int, deadline: float, timeout: float, hold: float, results: list) -> None:
    while time.monotonic() < deadline:
        start = time.monotonic()
        ok = False
        try:
            with socket.create_connection((host, port), timeout=timeout) as s:
                ok = True
                time.sleep(hold)  # tahan koneksi sebentar, simulasi sesi nyata
                s.close()
        except Exception:
            ok = False
        results.append((ok, time.monotonic() - start))
        time.sleep(0.05)


def run_http_test(name: str, url: str, concurrency: int, duration: int, timeout: float) -> None:
    print(f"\n== {name} ({url}) == concurrency={concurrency} durasi={duration}s")
    results: list = []
    deadline = time.monotonic() + duration
    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        futs = [pool.submit(http_worker, url, deadline, timeout, results) for _ in range(concurrency)]
        for f in as_completed(futs):
            f.result()
    report(results)


def run_tcp_test(name: str, host: str, port: int, concurrency: int, duration: int, timeout: float, hold: float) -> None:
    print(f"\n== {name} ({host}:{port}) == concurrency={concurrency} durasi={duration}s")
    results: list = []
    deadline = time.monotonic() + duration
    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        futs = [pool.submit(tcp_worker, host, port, deadline, timeout, hold, results) for _ in range(concurrency)]
        for f in as_completed(futs):
            f.result()
    report(results)


def report(results: list) -> None:
    if not results:
        print("  tidak ada request terkirim (durasi terlalu pendek?)")
        return
    total = len(results)
    ok = sum(1 for r, _ in results if r)
    latencies = sorted(lat for _, lat in results)
    p50 = latencies[len(latencies) // 2]
    p95 = latencies[int(len(latencies) * 0.95) - 1] if len(latencies) > 1 else latencies[0]
    print(f"  total={total} sukses={ok} ({ok / total * 100:.1f}%) gagal={total - ok}")
    print(f"  latency p50={p50 * 1000:.0f}ms p95={p95 * 1000:.0f}ms max={latencies[-1] * 1000:.0f}ms")


def main() -> None:
    load_env()
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("-c", "--concurrency", type=int, default=env_int("CONCURRENCY", 20))
    ap.add_argument("-d", "--duration", type=int, default=env_int("DURATION_SECONDS", 20))
    ap.add_argument("--timeout", type=float, default=5.0)
    args = ap.parse_args()

    ctfd_url = env_str("CTFD_URL", "")
    chall_host = env_str("CHALL_HOST", "")
    if not ctfd_url or not chall_host:
        raise SystemExit("Isi CTFD_URL dan CHALL_HOST di .env dulu (lihat .env.example)")

    diluc_port = env_str("DILUC_PORT", "50111")
    diluc_url = f"http://{chall_host}:{diluc_port}/"
    mona_port = env_int("MONA_PORT", 40111)

    print(f"Target: CTFd={ctfd_url} Diluc={diluc_url} Mona={chall_host}:{mona_port}")

    run_http_test("CTFd Platform", ctfd_url, args.concurrency, args.duration, args.timeout)
    run_http_test("Diluc (Web warmup)", diluc_url, args.concurrency, args.duration, args.timeout)
    run_tcp_test("Mona (Pwn warmup)", chall_host, mona_port, args.concurrency, args.duration, args.timeout, hold=1.0)

    print("\nSelesai. Gagal tinggi di concurrency rendah = ada yang perlu dibenerin")
    print("sebelum lanjut (cek nginx/WireGuard/docker logs), bukan isu kapasitas.")


if __name__ == "__main__":
    main()
