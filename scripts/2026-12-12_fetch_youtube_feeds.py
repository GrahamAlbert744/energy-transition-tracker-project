"""Collect new videos from the YouTube channels in references/sources.yaml (video_channels).

Standard library only. Reads each channel's public RSS feed (its 15 newest videos) and writes
the videos published in the window to data/raw/videos/<end>_videos.jsonl, in the same shape as
the news feeds (title, link, date, author, teaser, source) plus channel weight and video id.
The teaser is the start of the video description. Transcripts are a separate step
(docs/transcripts_plan.md).

Usage:
    python scripts/2026-12-12_fetch_youtube_feeds.py --start 2026-11-29 --end 2026-12-06
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "videos"
UA = {"User-Agent": "Mozilla/5.0 (research feed check)"}
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015",
      "media": "http://search.yahoo.com/mrss/"}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--start", type=date.fromisoformat, required=True)
    ap.add_argument("--end", type=date.fromisoformat, required=True)
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    chans = yaml.safe_load((ROOT / "references" / "sources.yaml").read_text(encoding="utf-8"))["video_channels"]
    rows = []
    for c in chans:
        url = f"https://www.youtube.com/feeds/videos.xml?channel_id={c['channel_id']}"
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
            feed = ET.fromstring(r.read())
        n = 0
        oldest = None
        for e in feed.findall("a:entry", NS):
            d = date.fromisoformat(e.findtext("a:published", namespaces=NS)[:10])
            oldest = d
            if not (args.start <= d <= args.end):
                continue
            vid = e.findtext("yt:videoId", namespaces=NS)
            desc = e.findtext("media:group/media:description", default="", namespaces=NS)
            rows.append({"title": e.findtext("a:title", namespaces=NS), "link": f"https://www.youtube.com/watch?v={vid}",
                         "date": d.isoformat(), "author": c["name"], "teaser": " ".join(desc.split())[:400],
                         "source": c["name"], "kind": "video", "video_id": vid, "weight": c["weight"]})
            n += 1
        gap = " (feed starts after the window opens; older videos need a backfill)" if oldest and oldest > args.start else ""
        print(f"  {c['name']:<30} {n} videos in window{gap}")
        time.sleep(1)
    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"{args.end.isoformat()}_videos.jsonl"
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(f"wrote {len(rows)} videos to {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
