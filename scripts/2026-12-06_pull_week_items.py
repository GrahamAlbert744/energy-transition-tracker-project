#!/usr/bin/env python3
"""
Purpose: Gather the past week's items from every working feed (per the latest feed check) to
         write a weekly brief issue. Keeps title, link, date, author, source and a short
         plain-text teaser. The full text stays at the publisher; the teaser is for Claude's
         reading only and stays in gitignored data/raw/ (copyright rule).
Date:    2026-12-06
Inputs:  references/sources.yaml, reports/feed_check/2026-12-06_feed_check.csv
Outputs: data/raw/feeds/<end-date>_week.jsonl (gitignored); a compact title list on stdout,
         grouped by source, watchlist authors first.
Run:     python scripts/2026-12-06_pull_week_items.py [--days 8] [--end 2026-12-06]
"""

import argparse
import csv
import html
import json
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

import requests
import yaml

REPO = Path(__file__).resolve().parent.parent
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0 Safari/537.36"}
ATOM = "{http://www.w3.org/2005/Atom}"
DC = "{http://purl.org/dc/elements/1.1/}"
TAG_RE = re.compile(r"<[^>]+>")


def parse_date(s):
    if not s:
        return None
    try:
        d = parsedate_to_datetime(s)
    except (TypeError, ValueError):
        try:
            d = datetime.fromisoformat(s.replace("Z", "+00:00"))
        except ValueError:
            return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def teaser(raw):
    text = html.unescape(TAG_RE.sub(" ", raw or ""))
    return re.sub(r"\s+", " ", text).strip()[:350]


def items_from(xml_text):
    root = ET.fromstring(xml_text.lstrip("﻿").strip().encode("utf-8"))
    for i in root.findall(".//item"):
        yield {
            "title": (i.findtext("title") or "").strip(),
            "link": (i.findtext("link") or "").strip(),
            "date": i.findtext("pubDate") or i.findtext(f"{DC}date"),
            "author": i.findtext(f"{DC}creator") or i.findtext("author") or "",
            "teaser": teaser(i.findtext("description")),
        }
    for e in root.findall(f"{ATOM}entry"):
        link = e.find(f"{ATOM}link")
        yield {
            "title": (e.findtext(f"{ATOM}title") or "").strip(),
            "link": link.get("href") if link is not None else "",
            "date": e.findtext(f"{ATOM}published") or e.findtext(f"{ATOM}updated"),
            "author": e.findtext(f"{ATOM}author/{ATOM}name") or "",
            "teaser": teaser(e.findtext(f"{ATOM}summary") or e.findtext(f"{ATOM}content")),
        }


def main():
    sys.stdout.reconfigure(encoding="utf-8")  # titles carry characters the Windows console can't print (2026-12-19)
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=8)
    ap.add_argument("--end", default=datetime.now(timezone.utc).date().isoformat())
    a = ap.parse_args()
    end = datetime.fromisoformat(a.end).replace(tzinfo=timezone.utc) + timedelta(days=1)
    start = end - timedelta(days=a.days)

    cfg = yaml.safe_load((REPO / "references/sources.yaml").read_text(encoding="utf-8"))
    meta = {s["name"]: s for s in cfg["sources"]}
    watch = {x["name"] for x in cfg["authors"]}
    with (REPO / "reports/feed_check/2026-12-06_feed_check.csv").open(encoding="utf-8") as f:
        feeds = [r for r in csv.DictReader(f) if r["status"].startswith("ok")]

    seen, out = set(), []
    for r in feeds:
        try:
            resp = requests.get(r["feed_used"], headers=HEADERS, timeout=25)
            got = list(items_from(resp.text))
        except (requests.RequestException, ET.ParseError) as e:
            print(f"skip {r['name']}: {type(e).__name__}", file=sys.stderr)
            continue
        src = r["name"].removeprefix("author: ")
        for it in got:
            d = parse_date(it["date"])
            if not d or not (start <= d < end) or it["link"] in seen:
                continue
            seen.add(it["link"])
            it["date"] = d.date().isoformat()
            it["source"] = "CleanTechnica" if r["name"].startswith("author:") else src
            it["watchlist"] = it["author"] in watch or r["name"].startswith("author:")
            it["priority"] = 1 if it["watchlist"] else meta.get(src, {}).get("priority", 2)
            out.append(it)

    dest = REPO / "data/raw/feeds" / f"{a.end}_week.jsonl"
    dest.parent.mkdir(parents=True, exist_ok=True)
    # Merge with an earlier pull for the same end date, so a shorter window never drops its items
    # (feeds forget old items, so they can't always be pulled again). New copies win. 2026-12-25.
    merged = {x["link"]: x for x in out}
    if dest.exists():
        for line in dest.read_text(encoding="utf-8").splitlines():
            if line.strip():
                old = json.loads(line)
                merged.setdefault(old["link"], old)
    dest.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in merged.values()), encoding="utf-8")

    out.sort(key=lambda x: (not x["watchlist"], x["priority"], x["source"], x["date"]))
    cur = None
    for x in out:
        if x["source"] != cur:
            cur = x["source"]
            print(f"\n## {cur}")
        star = "*" if x["watchlist"] else " "
        print(f"{star}{x['date'][5:]} {x['title'][:110]}")
    print(f"\n{len(out)} items {start.date()}..{(end - timedelta(days=1)).date()} -> {dest.relative_to(REPO)}")


if __name__ == "__main__":
    main()
