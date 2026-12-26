"""Check a week's newsletter.yaml before the dashboard renders it.

Purpose: every link in the newsletter must be an item from that week's pulled feeds or videos
         (dated inside the window) or be listed under outside_links with a reason; every paragraph
         and company entry must cite at least one source; then the prose goes through the
         AI-writing check.
Date:    2026-12-20
Inputs:  reports/issues/<week>/newsletter.yaml, data/raw/feeds/*_week.jsonl,
         data/raw/videos/*_videos.jsonl, references/ai_writing_patterns.yaml (via the AI check)
Outputs: data/interim/newsletter_<week>.txt (plain prose for the AI check; gitignored) and a
         report on stdout. Exit code 1 if any check fails.
Run:     python scripts/2026-12-20_check_newsletter.py reports/issues/2026-W51
         python scripts/2026-12-20_check_newsletter.py reports/issues/2026-W52 --name topics.yaml
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")


def week_links(start: str, end: str) -> dict[str, str]:
    """Return {url: date} for every pulled feed and video item dated inside the window."""
    found: dict[str, str] = {}
    files = list((ROOT / "data/raw/feeds").glob("*_week.jsonl")) + list(
        (ROOT / "data/raw/videos").glob("*_videos.jsonl"))
    for f in files:
        for line in f.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            day = str(item.get("date", ""))[:10]
            if start <= day <= end and item.get("link"):
                found[item["link"]] = day
    return found


def blocks(doc: dict) -> list[tuple[str, str]]:
    """Every prose block as (label, text)."""
    out: list[tuple[str, str]] = []
    # newsletter.yaml is one page; topics.yaml holds several pages of the same shape under `topics`.
    for page in doc.get("topics", [doc]):
        pre = f"{page['id']}/" if "topics" in doc else ""
        out.append((f"{pre}lede", page.get("lede", "")))
        for sec in page.get("sections", []):
            for i, para in enumerate(sec.get("paragraphs", []), 1):
                out.append((f"{pre}{sec['id']} paragraph {i}", para))
            for item in sec.get("items", []):
                out.append((f"{pre}{sec['id']}: {item['name']}", item["text"]))
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("issue_dir", type=Path)
    ap.add_argument("--name", default="newsletter.yaml",
                    help="file in the issue folder to check, e.g. topics.yaml")
    ap.add_argument("--skip-ai", action="store_true", help="skip the AI-writing check")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    path = args.issue_dir / args.name
    doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    start, end = str(doc["window"]["start"]), str(doc["window"]["end"])
    known = week_links(start, end)
    outside = {o["url"] for o in doc.get("outside_links", [])}

    problems: list[str] = []
    cited: set[str] = set()
    for label, text in blocks(doc):
        links = LINK.findall(text)
        if not links:
            problems.append(f"no source cited: {label}")
        for _, url in links:
            cited.add(url)
            if url not in known and url not in outside:
                problems.append(f"link not in the week's items or outside_links: {url} ({label})")
    unused = outside - cited
    problems += [f"outside link listed but never cited: {u}" for u in sorted(unused)]

    print(f"{len(cited)} distinct links, {len(cited & outside)} outside the feeds, window {start}..{end}")
    for p in problems:
        print("  FAIL", p)
    print("links: all pass" if not problems else f"links: {len(problems)} problem(s)")

    # Plain prose (link text kept, URLs and bold markers dropped) for the AI-writing check.
    prose = "\n\n".join(LINK.sub(r"\1", t).replace("**", "") for _, t in blocks(doc))
    week = args.issue_dir.resolve().name
    txt = ROOT / "data/interim" / f"{Path(args.name).stem}_{week}.txt"
    txt.parent.mkdir(parents=True, exist_ok=True)
    txt.write_text(prose, encoding="utf-8")
    ai_ok = True
    if not args.skip_ai:
        res = subprocess.run([sys.executable, str(ROOT / "scripts/2026-12-09_check_ai_patterns.py"), str(txt)],
                             capture_output=True, text=True, encoding="utf-8")
        print(res.stdout.strip())
        ai_ok = res.returncode == 0
    sys.exit(0 if not problems and ai_ok else 1)


if __name__ == "__main__":
    main()
