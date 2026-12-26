"""One-off: tighten topics.yaml wording to what the sources say, and add --name to the checker.

Date: 2026-12-25. Inputs/outputs: reports/issues/2026-W52/topics.yaml and
scripts/2026-12-20_check_newsletter.py (edited in place; each old text must occur exactly once).
Run: python scripts/2026-12-25_fix_topics_wording.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EDITS = {
    "reports/issues/2026-W52/topics.yaml": [
        ("vanadium flow battery, and all of them must run for between 8 and 22 hours", "vanadium flow battery, and they run for between 8 and 22 hours"),
        ("runs 2,682 hp\n            from a cable (", "runs 2,682 hp\n            on electricity ("),
        ("grew fivefold this year, partly because the state makes\n            solar on land so hard to permit", "grew fivefold this year, while the state makes\n            solar on land hard to permit"),
        ("The electric tractor maker is on AgFunderNews's list of the year's failures", "AgFunderNews counts the electric tractor maker's collapse among the year's low points"),
        ("Paying for the plant and its power is what\n            is failing.", "Paying for the plant is what is failing."),
        ("Those are the ministry's own figures for its best sites.", "Those are the ministry's own figures, for selected sites."),
    ],
    "scripts/2026-12-20_check_newsletter.py": [
        ('    ap.add_argument("--skip-ai"', '    ap.add_argument("--name", default="newsletter.yaml",\n                    help="file in the issue folder to check, e.g. topics.yaml")\n    ap.add_argument("--skip-ai"'),
        ('path = args.issue_dir / "newsletter.yaml"', "path = args.issue_dir / args.name"),
        ('f"newsletter_{week}.txt"\n    txt.parent', 'f"{Path(args.name).stem}_{week}.txt"\n    txt.parent'),
        ('Run:     python scripts/2026-12-20_check_newsletter.py reports/issues/2026-W51\n', 'Run:     python scripts/2026-12-20_check_newsletter.py reports/issues/2026-W51\n         python scripts/2026-12-20_check_newsletter.py reports/issues/2026-W52 --name topics.yaml\n'),
    ],
}
for rel, pairs in EDITS.items():
    p = ROOT / rel
    text = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert text.count(old) == 1, (rel, text.count(old), old)
        text = text.replace(old, new)
    p.write_text(text, encoding="utf-8")
    print("edited", rel)
