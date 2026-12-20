"""Probe candidate RSS feeds before adding them to references/sources.yaml.

Purpose: for each URL (a feed, or a site page whose <head> advertises one), report whether a working
         RSS/Atom feed answers, its item count and newest date, so a feed is only added to
         sources.yaml once it is known to work. Reuses the parser in 2026-12-06_check_feeds.py.
Date:    2026-12-20
Inputs:  feed or page URLs on the command line
Outputs: stdout only (nothing is saved)
Run:     python scripts/2026-12-20_probe_feeds.py https://example.com/feed https://example.com/
"""
from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("check_feeds", HERE / "2026-12-06_check_feeds.py")
check_feeds = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_feeds)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("urls", nargs="+")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    for url in args.urls:
        status, parsed = check_feeds.try_feed(url)
        if parsed:
            print(f"ok          {url}  {parsed[0]} items, newest {parsed[1][:25]}")
            continue
        found = check_feeds.discover(url)
        hits = [(f, check_feeds.try_feed(f)) for f in found]
        good = [(f, p) for f, (s, p) in hits if p]
        if good:
            f, p = good[0]
            print(f"discovered  {url} -> {f}  {p[0]} items, newest {p[1][:25]}")
        else:
            print(f"{status:<11} {url}  (advertised feeds: {len(found)})")


if __name__ == "__main__":
    main()
