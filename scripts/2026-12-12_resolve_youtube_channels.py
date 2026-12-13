"""Resolve YouTube @handles to channel ids and test each channel's public RSS feed.

Standard library only (no youtube packages). For each handle it fetches the public channel
page, reads the channel id, then fetches
https://www.youtube.com/feeds/videos.xml?channel_id=<id> and reports the feed title, the
number of entries and the newest video. Output is printed so it can be pasted into
references/sources.yaml under video_channels.

Usage:
    python scripts/2026-12-12_resolve_youtube_channels.py EnergiMedia EngineeringwithRosie ...
"""
from __future__ import annotations

import argparse
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET

UA = {"User-Agent": "Mozilla/5.0 (research feed check)", "Accept-Language": "en"}
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}


def get(url: str) -> str:
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.read().decode("utf-8", errors="replace")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("handles", nargs="+")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    for h in args.handles:
        h = h.lstrip("@")
        try:
            page = get(f"https://www.youtube.com/@{h}")
            m = (re.search(r'<link rel="canonical" href="https://www\.youtube\.com/channel/(UC[\w-]{22})"', page)
                 or re.search(r'"(?:externalId|channelId)":"(UC[\w-]{22})"', page))
            if not m:
                print(f"@{h}: channel id not found on page")
                continue
            cid = m.group(1)
            feed = ET.fromstring(get(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}"))
            entries = feed.findall("a:entry", NS)
            newest = entries[0] if entries else None
            print(f"@{h}: channel_id={cid} feed_title={feed.findtext('a:title', namespaces=NS)!r} entries={len(entries)}")
            if newest is not None:
                print(f"   newest: {newest.findtext('a:published', namespaces=NS)[:10]} "
                      f"{newest.findtext('a:title', namespaces=NS)} "
                      f"(video {newest.findtext('yt:videoId', namespaces=NS)})")
        except Exception as exc:  # report and continue with the next handle
            print(f"@{h}: ERROR {type(exc).__name__}: {exc}")
        time.sleep(1.5)


if __name__ == "__main__":
    main()
