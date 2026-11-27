#!/usr/bin/env python3
"""Direct-egress latency prober replicating FindPing's keep-alive HTTPS RTT + TCP handshake method.

Safety guarantees:
- Zero third-party dependencies (Python 3 standard library only).
- Clears proxy env vars ONLY inside this script process; NEVER touches system proxy or user proxy apps.
- Redacts last two IPv4 octets when displaying local egress info.
- Purely read-only HEAD/TCP probes; never submits data to any remote result endpoint.
"""

import argparse
import http.client
import json
import os
import re
import socket
import ssl
import statistics
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Dict, List, Tuple
from urllib.parse import urlparse

# Built-in verified public Looking Glass endpoints across Asia/US/EU for quick baseline runs.
BUILTIN_TARGETS: List[Dict[str, str]] = [
    {"name": "HostKVM Tokyo", "url": "https://jpty.speedtest.hostkvm.com/", "note": "JP"},
    {"name": "HostKVM Osaka", "url": "https://jpsk.speedtest.hostkvm.com/", "note": "JP"},
    {"name": "HostHatch Tokyo", "url": "https://lg.tok.hosthatch.com/", "note": "JP Std"},
    {"name": "V.PS SJC Premium", "url": "https://sjc-premium.lg.xtom.com/", "note": "US Opt"},
    {"name": "ColoCrossing San Jose", "url": "https://lg.sj.colocrossing.com/", "note": "US 163"},
    {"name": "ColoCrossing Los Angeles", "url": "https://lg.la.colocrossing.com/", "note": "US 163"},
    {"name": "SpeedyPage Los Angeles", "url": "https://la.lg.speedypage.com/", "note": "US 163"},
    {"name": "RackNerd San Jose", "url": "http://lg-sj.racknerd.com/", "note": "US 163"},
    {"name": "RackNerd LA DC-03", "url": "http://lg-lax03.racknerd.com/", "note": "US 163"},
    {"name": "CloudCone Los Angeles", "url": "https://lg-la.us.cloudc.one/", "note": "US MC"},
    {"name": "DediRock Los Angeles", "url": "tcp://107.174.123.100:80", "note": "US 163"},
    {"name": "Hosteons Los Angeles", "url": "https://lg.la.hosteons.com/", "note": "US 163"},
    {"name": "V.PS Frankfurt Premium", "url": "https://fra-premium.lg.xtom.com/", "note": "DE Opt"},
    {"name": "V.PS Frankfurt Nano", "url": "https://fra.lg.xtom.com/", "note": "DE Std"},
]


def clear_process_proxy_env() -> None:
    for k in ("http_proxy", "https_proxy", "all_proxy", "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY"):
        os.environ.pop(k, None)


def redact_ipv4(text: str) -> str:
    return re.sub(r"\b(\d{1,3}\.\d{1,3})\.\d{1,3}\.\d{1,3}\b", r"\1.*.*", text)


def check_direct_egress(timeout: float) -> str:
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    req = urllib.request.Request(
        "https://api.findping.com/api/v1/network",
        headers={"User-Agent": "Mozilla/5.0"},
    )
    try:
        with opener.open(req, timeout=timeout) as r:
            info = json.loads(r.read().decode("utf-8", errors="replace"))
        ip_masked = redact_ipv4(str(info.get("ip", "")))
        asn = info.get("asn")
        isp = info.get("isp")
        loc = info.get("location") or {}
        country = ((loc.get("country") or {}).get("names") or {}).get("zh-CN") or ""
        city = ((loc.get("city") or {}).get("names") or {}).get("en") or ""
        return f"egress={ip_masked} asn={asn} isp={isp} loc={country}/{city}"
    except Exception as e:
        return f"egress_check_failed={e}"


def probe_one(item: Dict[str, str], samples: int, timeout: float, ctx: ssl.SSLContext) -> Tuple:
    name = item["name"]
    url = item["url"]
    note = item.get("note", "")
    u = urlparse(url)
    scheme = u.scheme.lower()
    host = u.hostname or ""
    port = u.port or (443 if scheme == "https" else 80)
    path = u.path or "/"

    try:
        ip = socket.gethostbyname(host)
    except Exception:
        return (99999.0, name, None, None, f"{samples}/{samples}", note, "DNS_ERR")

    # 1. TCP handshake RTT samples
    tcp_rtts: List[float] = []
    tcp_fail = 0
    for _ in range(samples):
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        t0 = time.perf_counter()
        try:
            s.connect((ip, port))
            tcp_rtts.append((time.perf_counter() - t0) * 1000.0)
        except Exception:
            tcp_fail += 1
        finally:
            try:
                s.close()
            except Exception:
                pass
        time.sleep(0.05)

    tcp_med = round(statistics.median(tcp_rtts), 1) if tcp_rtts else None

    # 2. Keep-alive HTTP/HTTPS RTT (1 warmup + N samples)
    http_rtts: List[float] = []
    if scheme in ("http", "https"):
        conn = None
        try:
            conn = (
                http.client.HTTPSConnection(ip, port, timeout=timeout, context=ctx)
                if scheme == "https"
                else http.client.HTTPConnection(ip, port, timeout=timeout)
            )
            hdrs = {"Host": host, "User-Agent": "Mozilla/5.0", "Connection": "keep-alive"}
            conn.request("HEAD", path, headers=hdrs)
            conn.getresponse().read()
            for _ in range(samples):
                t0 = time.perf_counter()
                try:
                    conn.request("HEAD", path, headers=hdrs)
                    conn.getresponse().read()
                    http_rtts.append((time.perf_counter() - t0) * 1000.0)
                except Exception:
                    try:
                        conn.close()
                    except Exception:
                        pass
                    conn = (
                        http.client.HTTPSConnection(ip, port, timeout=timeout, context=ctx)
                        if scheme == "https"
                        else http.client.HTTPConnection(ip, port, timeout=timeout)
                    )
                time.sleep(0.05)
        except Exception:
            pass
        finally:
            try:
                if conn:
                    conn.close()
            except Exception:
                pass

    http_med = round(statistics.median(http_rtts), 1) if http_rtts else None
    sort_key = http_med if http_med is not None else (tcp_med if tcp_med is not None else 99999.0)
    return (sort_key, name, http_med, tcp_med, f"{tcp_fail}/{samples}", note, "OK")


def main() -> int:
    ap = argparse.ArgumentParser(description="Direct-egress VPS latency prober (zero system proxy edits).")
    ap.add_argument("--targets", default="", help="Path to JSON list of {name, url, note} entries")
    ap.add_argument("--builtin", action="store_true", help="Use built-in verified public LG baseline list")
    ap.add_argument("--samples", type=int, default=5, help="Samples per node (default: 5)")
    ap.add_argument("--concurrency", type=int, default=6, help="Concurrent probes (default: 6, keep modest to avoid saturating home router)")
    ap.add_argument("--timeout", type=float, default=2.2, help="Per-attempt timeout in seconds (default: 2.2)")
    ap.add_argument("--dry-run", action="store_true", help="Validate target list without sending network probes")
    args = ap.parse_args()

    clear_process_proxy_env()

    if args.targets:
        with open(args.targets, "r", encoding="utf-8") as f:
            targets = json.load(f)
    elif args.builtin:
        targets = BUILTIN_TARGETS
    else:
        ap.error("Specify either --targets <file.json> or --builtin")

    if args.dry_run:
        print(f"DRY_RUN OK | targets={len(targets)} | samples={args.samples} | concurrency={args.concurrency}")
        return 0

    print("Direct check:", check_direct_egress(timeout=max(5.0, args.timeout)))
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE

    results = []
    with ThreadPoolExecutor(max_workers=max(1, min(args.concurrency, 12))) as ex:
        futs = [ex.submit(probe_one, item, args.samples, args.timeout, ctx) for item in targets]
        for f in as_completed(futs):
            results.append(f.result())

    results.sort(key=lambda x: x[0])
    print("\n| Rank | Node | HTTPS RTT (ms) | TCP RTT (ms) | TCP Fail | Note |")
    print("| ---: | --- | ---: | ---: | :---: | --- |")
    for idx, (_, name, h_ms, t_ms, fail, note, st) in enumerate(results, 1):
        hs = f"{h_ms:.1f}" if isinstance(h_ms, (int, float)) else ("DNS_ERR" if st == "DNS_ERR" else "-")
        ts = f"{t_ms:.1f}" if isinstance(t_ms, (int, float)) else ("DNS_ERR" if st == "DNS_ERR" else "-")
        print(f"| {idx} | {name} | {hs} | {ts} | {fail} | {note} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
