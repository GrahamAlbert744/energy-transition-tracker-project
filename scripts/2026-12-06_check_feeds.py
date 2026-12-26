#!/usr/bin/env python3
"""
Purpose: Test every source and author feed in references/sources.yaml. For each one, try the
         listed feed URL; if that fails, auto-discover feeds from the site's homepage
         (<link rel="alternate" type="application/rss+xml">). Report which feeds work,
         how many items they hold and the newest item's date, so the brief knows which
         sources it can read by RSS and which need another route.
Date:    2026-12-06
Inputs:  references/sources.yaml (needs requests and PyYAML; no feedparser).
Outputs: reports/feed_check/2026-12-06_feed_check.csv, plus a summary table on stdout.
         Reads public feeds only; stores no article text.
Run:     python scripts/2026-12-06_check_feeds.py   (from the repo root)
"""

import csv
import re
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urljoin

import requests
import yaml

REPO = Path(__file__).resolve().parent.parent
SOURCES = REPO / "references" / "sources.yaml"
OUT = REPO / "reports" / "feed_check" / "2026-12-06_feed_check.csv"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml, */*",
}
ATOM = "{http://www.w3.org/2005/Atom}"
LINK_RE = re.compile(r"<link[^>]+>", re.I)


def parse_feed(text):
    """Return (item_count, newest_date) or None if the text is not RSS/Atom."""
    try:
        root = ET.fromstring(text.lstrip("﻿").strip().encode("utf-8"))
    except ET.ParseError:
        return None
    items = root.findall(".//item")
    if items:
        dates = [i.findtext("pubDate") or i.findtext("{http://purl.org/dc/elements/1.1/}date") for i in items]
        return len(items), next((d for d in dates if d), "")
    entries = root.findall(f"{ATOM}entry")
    if entries:
        d = entries[0].findtext(f"{ATOM}updated") or entries[0].findtext(f"{ATOM}published") or ""
        return len(entries), d
    return None


def try_feed(url):
    """Return (status, parsed). Server errors (5xx) and dropped connections get one retry."""
    for attempt in (1, 2):
        try:
            r = requests.get(url, headers=HEADERS, timeout=20)
        except requests.RequestException as e:
            if attempt == 1:
                time.sleep(2)
                continue
            return f"error: {type(e).__name__}", None
        if r.status_code < 500 or attempt == 2:
            break
        time.sleep(2)
    if r.status_code != 200:
        return f"http {r.status_code}", None
    parsed = parse_feed(r.text)
    return ("ok", parsed) if parsed else ("not a feed", None)


def discover(page_url):
    """Find RSS/Atom links advertised in a page's <head>."""
    try:
        r = requests.get(page_url, headers=HEADERS, timeout=20)
    except requests.RequestException:
        return []
    found = []
    for tag in LINK_RE.findall(r.text[:200_000]):
        if re.search(r"application/(rss|atom)\+xml", tag, re.I):
            m = re.search(r'href=["\']([^"\']+)', tag, re.I)
            # A WordPress page also advertises its reader-comments feed; that is never the news feed.
            if m and "/comments/" not in m.group(1):
                found.append(urljoin(page_url, m.group(1)))
    return list(dict.fromkeys(found))


def check(name, url, feed):
    status, parsed = try_feed(feed) if feed else ("no candidate", None)
    used, note = feed, ""
    if not parsed:
        for cand in discover(url):
            s2, p2 = try_feed(cand)
            if p2:
                used, status, parsed, note = cand, "ok (discovered)", p2, f"listed feed: {status}"
                break
    count, newest = parsed if parsed else ("", "")
    return {"name": name, "status": status, "feed_used": used if parsed else "",
            "items": count, "newest": newest, "note": note, "page": url}


def main():
    cfg = yaml.safe_load(SOURCES.read_text(encoding="utf-8"))
    rows = [check(f"author: {a['name']}", a["author_page"], a.get("feed")) for a in cfg["authors"]]
    rows += [check(s["name"], s["url"], s.get("feed")) for s in cfg["sources"]]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(f"{r['status']:<16} {str(r['items']):>4}  {r['name']:<42} {r['feed_used'] or r['note']}")
    ok = sum(1 for r in rows if r["status"].startswith("ok"))
    print(f"\n{ok}/{len(rows)} feeds work. CSV: {OUT.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
