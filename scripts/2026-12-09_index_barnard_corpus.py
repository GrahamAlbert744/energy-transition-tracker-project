"""Index the local Michael Barnard corpus in Graham OS (raw/cleantech/).

Reads each clipped article's frontmatter (title, source URL, published date) and counts
words, then writes one CSV row per Barnard article. The CSV goes to gitignored
data/raw/barnard/ because it points at private raw text; only links and titles are in it.

Usage:
    python scripts/2026-12-09_index_barnard_corpus.py
    python scripts/2026-12-09_index_barnard_corpus.py --grep "hydrogen|ammonia"   # filter titles
"""
from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

CORPUS = Path.home() / "Graham OS" / "raw" / "cleantech"
OUT = Path(__file__).resolve().parents[1] / "data" / "raw" / "barnard" / "corpus_index.csv"


def frontmatter(text: str) -> dict[str, str]:
    """Return the simple key: value pairs of a markdown file's YAML frontmatter."""
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    out: dict[str, str] = {}
    if not m:
        return out
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip().strip('"')
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--grep", help="case-insensitive regex to filter titles (prints matches)")
    ap.add_argument("--dry-run", action="store_true", help="print counts, write nothing")
    args = ap.parse_args()

    rows = []
    for p in sorted(CORPUS.glob("*.md")):
        text = p.read_text(encoding="utf-8", errors="replace")
        if "Michael Barnard" not in text[:600]:
            continue
        fm = frontmatter(text)
        body = text.split("\n---\n", 1)[-1]
        rows.append({
            "published": fm.get("published", ""),
            "words": len(body.split()),
            "title": fm.get("title", p.stem),
            "url": fm.get("source", ""),
            "file": p.name,
        })
    rows.sort(key=lambda r: r["published"], reverse=True)
    print(f"{len(rows)} Barnard articles, {rows[-1]['published']} to {rows[0]['published']}")

    if args.grep:
        rx = re.compile(args.grep, re.I)
        for r in rows:
            if rx.search(r["title"]):
                print(f"{r['published']}  {r['words']:>5}  {r['title']}")
    if args.dry_run:
        return
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
