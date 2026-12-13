"""Print the body text of local Barnard articles whose title matches a regex.

Reads from Graham OS raw/cleantech/ (private corpus). For reading and note-taking only:
anything that reaches the brief is written in our own words with a link.

Usage:
    python scripts/2026-12-09_read_barnard.py "Red-Flag Pass" --words 500
    python scripts/2026-12-09_read_barnard.py "hydrogen train" --max 2
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

CORPUS = Path.home() / "Graham OS" / "raw" / "cleantech"
SKIP = re.compile(r"fundjournalism|^\s*!\[|^\s*[\[\]]\s*$|^\s*$")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pattern", nargs="?", default=".", help="case-insensitive regex matched against file names")
    ap.add_argument("--words", type=int, default=450, help="words to print per article")
    ap.add_argument("--max", type=int, default=3, help="articles to print")
    ap.add_argument("--sector", help="sector key from references/transition_sectors.yaml (added 2026-12-12); "
                                     "reads the newest tagged articles via data/raw/barnard/corpus_tagged.csv")
    ap.add_argument("--since", default="2000-01-01", help="with --sector: only articles published on/after this date")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    rx = re.compile(args.pattern, re.I)
    if args.sector:
        import csv
        tagged = Path(__file__).resolve().parents[1] / "data" / "raw" / "barnard" / "corpus_tagged.csv"
        with tagged.open(encoding="utf-8") as f:
            want = [r["url"] for r in csv.DictReader(f)
                    if args.sector in r["sectors"].split(";") and r["published"] >= args.since and rx.search(r["title"])]
        by_url = {}
        for p in CORPUS.glob("*.md"):
            m = re.search(r'^source:\s*"?([^"\n]+)', p.read_text(encoding="utf-8", errors="replace")[:600], re.M)
            if m:
                by_url[m.group(1)] = p
        hits = [by_url[u] for u in want if u in by_url][: args.max]
    else:
        hits = [p for p in sorted(CORPUS.glob("*.md")) if rx.search(p.stem)][: args.max]
    if not hits:
        print("no match")
    for p in hits:
        text = p.read_text(encoding="utf-8", errors="replace")
        url = re.search(r'^source:\s*"?([^"\n]+)', text, re.M)
        body = text.split("\n---\n", 1)[-1]
        lines = [ln for ln in body.splitlines() if not SKIP.search(ln)]
        words = " ".join(lines).split()
        print(f"=== {p.stem}\n{url.group(1) if url else ''}\n{' '.join(words[: args.words])}\n")


if __name__ == "__main__":
    main()
