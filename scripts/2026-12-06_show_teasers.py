#!/usr/bin/env python3
"""
Purpose: Print source, date, title, link and teaser for week items whose title matches a regex,
         so Claude can read the short teasers before writing an issue (in its own words).
Date:    2026-12-06
Inputs:  data/raw/feeds/<end>_week.jsonl (from 2026-12-06_pull_week_items.py)
Outputs: stdout only (UTF-8).
Run:     python scripts/2026-12-06_show_teasers.py "regex" [--file data/raw/feeds/2026-12-06_week.jsonl]
"""

import argparse
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

ap = argparse.ArgumentParser()
ap.add_argument("pattern")
ap.add_argument("--file", default="data/raw/feeds/2026-12-06_week.jsonl")
a = ap.parse_args()
sys.stdout.reconfigure(encoding="utf-8")
rx = re.compile(a.pattern, re.I)
for line in (REPO / a.file).read_text(encoding="utf-8").splitlines():
    x = json.loads(line)
    if rx.search(x["title"]):
        print(f"[{x['source']} {x['date']} {x['author']}] {x['title']}\n  {x['link']}\n  {x['teaser'][:300]}\n")
