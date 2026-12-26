"""List a pulled week's items one per line, grouped by source, skipping links already used.

Purpose: read a week's headlines quickly before writing the newsletter.
Date:    2026-12-25
Inputs:  data/raw/feeds/*_week.jsonl, data/raw/videos/*_videos.jsonl, reports/issues/*/*.yaml
Outputs: stdout (and nothing else)
Run:     python scripts/2026-12-25_list_week.py --start 2026-12-20 --end 2026-12-25 [--source REGEX] [--teaser N]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--start", required=True)
    ap.add_argument("--end", required=True)
    ap.add_argument("--source", default=".", help="regex on the source name")
    ap.add_argument("--match", default=".", help="regex on title or teaser")
    ap.add_argument("--teaser", type=int, default=0, help="characters of teaser to print")
    ap.add_argument("--links", action="store_true", help="print the link too")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    used = "".join(p.read_text(encoding="utf-8") for p in (ROOT / "reports/issues").glob("*/*.yaml"))
    items: dict[str, dict] = {}
    for f in [*(ROOT / "data/raw/feeds").glob("*_week.jsonl"), *(ROOT / "data/raw/videos").glob("*_videos.jsonl")]:
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                it = json.loads(line)
                if args.start <= str(it.get("date", ""))[:10] <= args.end and it.get("link"):
                    items[it["link"]] = it
    rows = [i for i in items.values()
            if re.search(args.source, str(i.get("source") or i.get("channel") or ""), re.I)
            and re.search(args.match, f"{i.get('title')} {i.get('teaser') or i.get('description') or ''}", re.I)]
    rows.sort(key=lambda i: (str(i.get("source") or i.get("channel")), str(i["date"])))
    for i in rows:
        mark = "*" if i["link"] in used else " "
        text = " ".join(str(i.get("teaser") or i.get("description") or "").split())[: args.teaser]
        print(f"{mark}[{i.get('source') or i.get('channel')}] {str(i['date'])[5:10]} {i['title']}"
              + (f"\n    {i['link']}" if args.links else "") + (f"\n    {text}" if text else ""))
    print(f"{len(rows)} items (* = already cited in an earlier yaml)")


if __name__ == "__main__":
    main()
