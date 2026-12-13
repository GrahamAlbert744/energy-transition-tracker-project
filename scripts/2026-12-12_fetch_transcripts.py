"""Download English captions for the week's videos and tag each transcript by sector.

Reads video items from data/raw/videos/*.jsonl (made by 2026-12-12_fetch_youtube_feeds.py),
fetches each video's existing captions with youtube-transcript-api (MIT; approved by Graham
2026-12-12), and saves them privately to
    data/raw/transcripts/<channel-slug>/<date>_<video_id>.txt
with a header (title, url, date, channel) and the text in paragraphs stamped [mm:ss] about
every 60 seconds. Videos already saved are skipped. Each transcript is tagged with sectors from
references/transition_sectors.yaml using the full text: a sector counts when its patterns match
at least --min-hits times (title matches count 3). Results go to data/raw/transcripts/index.csv.

Usage:
    python scripts/2026-12-12_fetch_transcripts.py --start 2026-12-06 --end 2026-12-13
    python scripts/2026-12-12_fetch_transcripts.py --start ... --end ... --dry-run   # list only
    python scripts/2026-12-12_fetch_transcripts.py --retag                           # re-tag saved files
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import json
import re
import sys
import time
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VIDEOS = ROOT / "data" / "raw" / "videos"
OUT = ROOT / "data" / "raw" / "transcripts"
INDEX = OUT / "index.csv"

_spec = importlib.util.spec_from_file_location("cov", ROOT / "scripts" / "2026-12-12_map_barnard_coverage.py")
cov = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cov)


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def paragraphs(snippets) -> str:
    out, cur, mark = [], [], -60.0
    for sn in snippets:
        if sn.start - mark >= 60 and cur:
            out.append(" ".join(cur))
            cur = []
        if not cur:
            mark = sn.start
            cur.append(f"[{int(sn.start // 60):02d}:{int(sn.start % 60):02d}]")
        cur.append(" ".join(sn.text.split()))
    if cur:
        out.append(" ".join(cur))
    return "\n\n".join(out)


def sector_hits(title: str, text: str, secs: dict, min_hits: int) -> Counter:
    if any(r.search(title) for r in cov.EXCLUDE):
        return Counter()
    c = Counter()
    for k, s in secs.items():
        n = 3 * sum(1 for r in s["rx"] if r.search(title)) + sum(len(r.findall(text)) for r in s["rx"])
        if n >= min_hits:
            c[k] = n
    return c


def load_videos(start: date, end: date) -> list[dict]:
    seen, rows = set(), []
    for fp in sorted(VIDEOS.glob("*.jsonl")):
        for line in fp.read_text(encoding="utf-8").splitlines():
            d = json.loads(line)
            if d["video_id"] not in seen and start <= date.fromisoformat(d["date"]) <= end:
                seen.add(d["video_id"])
                rows.append(d)
    return sorted(rows, key=lambda d: d["date"])


def write_index(secs: dict, min_hits: int) -> None:
    rows = []
    for p in sorted(OUT.glob("*/*.txt")):
        head, _, body = p.read_text(encoding="utf-8").partition("\n\n")
        meta = dict(line.split(": ", 1) for line in head.splitlines() if ": " in line)
        hits = sector_hits(meta.get("title", ""), body, secs, min_hits)
        rows.append({"date": meta.get("date", ""), "channel": meta.get("channel", ""), "title": meta.get("title", ""),
                     "url": meta.get("url", ""), "words": len(body.split()),
                     "sectors": ";".join(f"{k}:{n}" for k, n in hits.most_common()),
                     "file": str(p.relative_to(ROOT)).replace("\\", "/")})
    with INDEX.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["date"])
        w.writeheader()
        w.writerows(sorted(rows, key=lambda r: r["date"], reverse=True))
    print(f"index: {len(rows)} transcripts -> {INDEX.relative_to(ROOT)}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--start", type=date.fromisoformat)
    ap.add_argument("--end", type=date.fromisoformat)
    ap.add_argument("--min-hits", type=int, default=4)
    ap.add_argument("--delay", type=float, default=2.0, help="seconds between requests")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--retag", action="store_true", help="only rebuild index.csv from saved files")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    _, secs = cov.load_tax()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.retag:
        write_index(secs, args.min_hits)
        return
    if not (args.start and args.end):
        ap.error("--start and --end are required unless --retag")

    from youtube_transcript_api import (IpBlocked, NoTranscriptFound, RequestBlocked, TranscriptsDisabled,
                                        VideoUnavailable, YouTubeTranscriptApi)
    api = YouTubeTranscriptApi()
    got = skipped = failed = 0
    for v in load_videos(args.start, args.end):
        dest = OUT / slug(v["source"]) / f"{v['date']}_{v['video_id']}.txt"
        if dest.exists():
            skipped += 1
            continue
        if args.dry_run:
            print(f"  would fetch {v['date']} {v['source']}: {v['title']}")
            continue
        try:
            tr = api.fetch(v["video_id"], languages=["en", "en-US", "en-GB"])
        except (IpBlocked, RequestBlocked) as exc:
            print(f"  BLOCKED by YouTube after {got} transcripts; stopping ({type(exc).__name__})")
            break
        except (NoTranscriptFound, TranscriptsDisabled, VideoUnavailable) as exc:
            print(f"  no transcript: {v['source']}: {v['title']} ({type(exc).__name__})")
            failed += 1
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        head = (f"title: {v['title']}\nurl: {v['link']}\ndate: {v['date']}\nchannel: {v['source']}\n"
                f"weight: {v.get('weight', '')}\ncaptions: {'auto' if tr.is_generated else 'manual'} ({tr.language_code})")
        dest.write_text(head + "\n\n" + paragraphs(tr.snippets) + "\n", encoding="utf-8")
        got += 1
        print(f"  saved {dest.relative_to(ROOT)} ({sum(len(s.text.split()) for s in tr.snippets)} words)")
        time.sleep(args.delay)
    print(f"fetched {got}, already saved {skipped}, no transcript {failed}")
    if not args.dry_run:
        write_index(secs, args.min_hits)


if __name__ == "__main__":
    main()
