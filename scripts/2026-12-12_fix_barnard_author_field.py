"""One-off fix: Barnard articles pulled 2026-12-12 into Graham OS raw/cleantech/ got
`author: [[40]]` (the numeric WordPress id was passed to pull_wp_author.py) instead of the
corpus convention `[[Michael Barnard]]`. Rewrites only that frontmatter line, only in files
with `created: 2026-12-12`. Nothing else in the file changes.

Usage: python scripts/2026-12-12_fix_barnard_author_field.py [--dry-run]
"""
import argparse
from pathlib import Path

CORPUS = Path.home() / "Graham OS" / "raw" / "cleantech"

ap = argparse.ArgumentParser()
ap.add_argument("--dry-run", action="store_true")
args = ap.parse_args()

n = 0
for p in CORPUS.glob("*.md"):
    text = p.read_text(encoding="utf-8")
    head = text[:500]
    if '  - "[[40]]"' in head and "created: 2026-12-12" in head:
        n += 1
        if not args.dry_run:
            p.write_text(text.replace('  - "[[40]]"', '  - "[[Michael Barnard]]"', 1), encoding="utf-8")
print(f"{'would fix' if args.dry_run else 'fixed'} {n} files")
