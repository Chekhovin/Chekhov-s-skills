#!/usr/bin/env python3
"""Fetch and filter recent posts from a public Telegram channel via t.me/s/<channel>.

Zero third-party dependencies (Python 3 standard library only).
Read-only GET requests; never bypasses anti-bot challenges or login walls.
"""

import argparse
import html
import json
import os
import re
import subprocess
import sys
import urllib.request
from typing import Dict, List, Optional


POST_BLOCK_RE = re.compile(
    r'data-post="(?P<post>[^"]+)"(?P<body>.*?)(?=data-post="|\Z)', re.S
)
TEXT_RE = re.compile(r'tgme_widget_message_text[^>]*>(.*?)</div>', re.S)
TIME_RE = re.compile(r'datetime="([^"]+)"')
HREF_RE = re.compile(r'href="(https?://[^"]+)"')


def fetch_html(url: str, timeout: int, direct: bool) -> str:
    """Fetch page HTML using curl when available (better TLS compatibility), else urllib."""
    cmd = ["curl", "-sS", "-L", "--max-time", str(timeout), "-A", "Mozilla/5.0"]
    if direct:
        cmd += ["--noproxy", "*"]
    cmd.append(url)
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
        if proc.stdout:
            return proc.stdout
    except Exception:
        pass

    handlers = [urllib.request.ProxyHandler({})] if direct else []
    opener = urllib.request.build_opener(*handlers)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with opener.open(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def clean_text(raw_html: str) -> str:
    s = re.sub(r"<br\s*/?>", "\n", raw_html)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    lines = [re.sub(r"[ \t]+", " ", ln).strip() for ln in s.splitlines()]
    return "\n".join(ln for ln in lines if ln)


def parse_messages(page_html: str, channel: str) -> List[Dict]:
    items = []
    seen = set()
    for m in POST_BLOCK_RE.finditer(page_html):
        post_ref = m.group("post")
        if post_ref in seen or "/" not in post_ref:
            continue
        ch, num_s = post_ref.split("/", 1)
        if ch.lower() != channel.lower() or not num_s.isdigit():
            continue
        seen.add(post_ref)
        body = m.group("body")
        tm = TEXT_RE.search(body)
        if not tm:
            continue
        text = clean_text(tm.group(1))
        dt_m = TIME_RE.search(body)
        dt = dt_m.group(1) if dt_m else ""
        links = [u for u in HREF_RE.findall(tm.group(1)) if not u.startswith("https://t.me/")]
        items.append({
            "id": int(num_s),
            "post": post_ref,
            "datetime": dt,
            "text": text,
            "links": list(dict.fromkeys(links))[:5],
        })
    return items


def crawl_channel(channel: str, pages: int, timeout: int, direct: bool) -> List[Dict]:
    all_msgs: Dict[int, Dict] = {}
    before: Optional[int] = None
    for _ in range(max(1, pages)):
        url = f"https://t.me/s/{channel}" if before is None else f"https://t.me/s/{channel}?before={before}"
        page_html = fetch_html(url, timeout=timeout, direct=direct)
        batch = parse_messages(page_html, channel)
        if not batch:
            break
        for it in batch:
            all_msgs[it["id"]] = it
        min_id = min(it["id"] for it in batch)
        if before is not None and min_id >= before:
            break
        before = min_id
    return sorted(all_msgs.values(), key=lambda x: x["id"])


def main() -> int:
    ap = argparse.ArgumentParser(description="Fetch recent posts from a public Telegram channel.")
    ap.add_argument("--channel", required=True, help="Public channel handle without @ (e.g. lowendtalk_offer, PMV_Stock)")
    ap.add_argument("--pages", type=int, default=3, help="Number of web preview pages to crawl backwards (~20 posts/page)")
    ap.add_argument("--keyword", default="", help="Comma-separated case-insensitive keywords to filter posts")
    ap.add_argument("--limit", type=int, default=40, help="Max posts to print in text mode (newest first)")
    ap.add_argument("--timeout", type=int, default=15, help="Per-request timeout in seconds")
    ap.add_argument("--direct", action="store_true", help="Bypass proxy env vars in this process only")
    ap.add_argument("--json", dest="as_json", action="store_true", help="Output JSON array")
    args = ap.parse_args()

    msgs = crawl_channel(args.channel.lstrip("@"), args.pages, args.timeout, args.direct)
    total = len(msgs)
    keywords = [k.strip().lower() for k in args.keyword.split(",") if k.strip()]
    if keywords:
        msgs = [m for m in msgs if any(kw in m["text"].lower() for kw in keywords)]

    if args.as_json:
        print(json.dumps({"channel": args.channel, "total_fetched": total, "matched": len(msgs), "items": msgs}, ensure_ascii=False, indent=2))
        return 0

    span = f"{msgs[0]['datetime']} -> {msgs[-1]['datetime']}" if msgs else "none"
    print(f"Channel: @{args.channel} | fetched={total} | matched={len(msgs)} | span={span}")
    for m in reversed(msgs[-args.limit:]):
        first_line = m["text"].replace("\n", " | ")[:220]
        print(f"#{m['id']} [{m['datetime']}] {first_line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
