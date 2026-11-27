#!/usr/bin/env python3
"""Query PickMyVPS public /api/dataset by exact province-ISP probe (latency, return route, 24h TCP loss).

Zero third-party dependencies (Python 3 standard library only).
Handles 0% loss accurately without falsy-or bugs.
"""

import argparse
import json
import subprocess
import sys
import urllib.request
from typing import Any, Dict, List, Optional


DATASET_URL = "https://www.pickmyvps.com/api/dataset"


def load_dataset(cache_file: Optional[str], timeout: int, direct: bool) -> Dict[str, Any]:
    if cache_file:
        with open(cache_file, "r", encoding="utf-8") as f:
            return json.load(f)

    cmd = ["curl", "-sS", "-L", "--max-time", str(timeout), "-A", "Mozilla/5.0"]
    if direct:
        cmd += ["--noproxy", "*"]
    cmd.append(DATASET_URL)
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
        if proc.stdout.strip().startswith("{"):
            return json.loads(proc.stdout)
    except Exception:
        pass

    handlers = [urllib.request.ProxyHandler({})] if direct else []
    opener = urllib.request.build_opener(*handlers)
    req = urllib.request.Request(DATASET_URL, headers={"User-Agent": "Mozilla/5.0"})
    with opener.open(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fmt_num(val: Any, suffix: str = "") -> str:
    if isinstance(val, (int, float)):
        return f"{val:.2f}{suffix}"
    return "NA"


def main() -> int:
    ap = argparse.ArgumentParser(description="Query PickMyVPS 24h probe metrics by province-ISP.")
    ap.add_argument("--probe", default="上海-电信", help="Target probe key, e.g. 上海-电信 / 浙江-电信 / 广东-联通 / 北京-移动")
    ap.add_argument("--region", default="", help="Filter by region code(s), comma-separated (e.g. US,DE,HK,JP,SG)")
    ap.add_argument("--route", default="", help="Filter by return route substring (e.g. CN2GIA,9929,CMIN2,163)")
    ap.add_argument("--keyword", default="", help="Filter by vendor/node name substrings, comma-separated")
    ap.add_argument("--max-loss", type=float, default=None, help="Max 24h TCP packet loss percentage (e.g. 1.0)")
    ap.add_argument("--limit", type=int, default=40, help="Max rows to display")
    ap.add_argument("--list-probes", action="store_true", help="List all available province-ISP probe keys and exit")
    ap.add_argument("--cache", default="", help="Optional local JSON file path instead of fetching live")
    ap.add_argument("--direct", action="store_true", help="Bypass proxy env vars in this process only")
    ap.add_argument("--timeout", type=int, default=25, help="HTTP timeout in seconds")
    args = ap.parse_args()

    raw = load_dataset(args.cache or None, args.timeout, args.direct)
    data = raw.get("data", raw)
    nodes: List[Dict[str, Any]] = data["sites"][0]["nodes"]
    medians = data.get("medians") or {}
    loss24h = data.get("loss24h") or {}
    ret_routes = data.get("returnRoutes") or {}

    if args.list_probes:
        sample = next(iter(medians.values()), {})
        print("Available probes:", ", ".join(sorted(sample.keys())))
        return 0

    probe = args.probe
    prov, isp = (probe.split("-", 1) + [""])[:2]
    regions = {r.strip().upper() for r in args.region.split(",") if r.strip()}
    routes_filter = [r.strip().upper() for r in args.route.split(",") if r.strip()]
    keywords = [k.strip().lower() for k in args.keyword.split(",") if k.strip()]

    rows = []
    for n in nodes:
        nid = str(n.get("id"))
        name = n.get("name", "")
        reg = (n.get("region") or "").upper()
        if regions and reg not in regions:
            continue
        if keywords and not any(k in name.lower() for k in keywords):
            continue

        med_map = medians.get(nid) or {}
        lat = med_map.get(probe)

        rr_prov = (ret_routes.get(nid) or {}).get(prov) or {}
        ret = rr_prov.get(isp) if isinstance(rr_prov, dict) else None
        if not ret:
            ret = ((n.get("routes") or {}).get(isp) or {}).get("return")

        if routes_filter and not any(rf in str(ret or "").upper() for rf in routes_filter):
            continue

        lo = loss24h.get(nid) or {}
        tp_map = lo.get("tcp_ping") or {}
        tcp_loss = tp_map.get(probe) if isinstance(tp_map, dict) else None
        if args.max_loss is not None:
            if not isinstance(tcp_loss, (int, float)) or tcp_loss > args.max_loss:
                continue

        pr = n.get("price") or {}
        pr_s = f"{pr.get('amount')}{pr.get('currency', '')}/{str(pr.get('cycle', ''))[:1]}" if pr else "NA"
        traf = n.get("trafficQuotaGb")
        bw = n.get("bandwidthMbps")
        rows.append({
            "sort_loss": tcp_loss if isinstance(tcp_loss, (int, float)) else 999.0,
            "sort_lat": lat if isinstance(lat, (int, float)) else 9999.0,
            "name": name,
            "reg": reg,
            "price": pr_s,
            "spec": f"{traf}G@{bw}M",
            "lat": lat,
            "ret": ret or "NA",
            "loss": tcp_loss,
        })

    rows.sort(key=lambda r: (r["sort_loss"], r["sort_lat"]))
    print(f"Probe: {probe} | total_nodes={len(nodes)} | matched={len(rows)} | showing={min(len(rows), args.limit)}")
    print("| Node | Reg | Price | Traffic@Port | Median(ms) | Return | TCP Loss 24h |")
    print("| --- | --- | --- | --- | ---: | --- | ---: |")
    for r in rows[: args.limit]:
        lat_s = f"{r['lat']:.1f}" if isinstance(r["lat"], (int, float)) else "NA"
        loss_s = fmt_num(r["loss"], "%")
        print(f"| {r['name']} | {r['reg']} | {r['price']} | {r['spec']} | {lat_s} | {r['ret']} | {loss_s} |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
