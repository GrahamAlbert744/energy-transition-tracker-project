"""Track energy storage news: tag each item by technology, development stage and numbers.

Date: 2026-12-19. Graham asked to keep track of storage for transport (lithium), the grid
(long-duration storage, heat batteries, sodium, redox flow) and aviation (high-energy cells).

Inputs:  data/raw/feeds/*.jsonl (from 2026-12-06_pull_week_items.py), optionally
         data/raw/videos/*.jsonl (--videos); rules in references/storage_tracker.yaml.
Outputs: data/interim/storage_tracker.csv, every storage item seen so far (gitignored; the
         weekly "Storage watch" in each committed issue is the durable record).
         With an issue path and --start/--end: HTML between <!-- storage:start --> and
         <!-- storage:end --> in that issue.

Run:
    python scripts/2026-12-19_track_storage.py --start 2026-12-12 --end 2026-12-19       # summary
    python scripts/2026-12-19_track_storage.py reports/issues/<week>/index.html \
        --start 2026-12-12 --end 2026-12-19 --videos
    add --dry-run to print the HTML instead of writing it.
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
RULES = ROOT / "references" / "storage_tracker.yaml"
VERDICTS = ROOT / "references" / "engineering_verdicts.yaml"
FEEDS = ROOT / "data" / "raw" / "feeds"
VIDEOS = ROOT / "data" / "raw" / "videos"
OUT_CSV = ROOT / "data" / "interim" / "storage_tracker.csv"
MIN_POINTS = 2          # a title match is worth 3, a teaser match 1
SHOW = 5                # items listed per technology before "+N more"


def load_rules() -> dict:
    r = yaml.safe_load(RULES.read_text(encoding="utf-8"))
    flags = re.I
    r["gate_re"] = re.compile(r["gate"], flags)
    r["exclude_re"] = [re.compile(p, flags) for p in r["exclude"]]
    r["vehicle_re"] = [re.compile(p, flags) for p in r.get("vehicle_only", [])]
    for t in r["technologies"]:
        t["res"] = [re.compile(p, flags) for p in t["patterns"]]
    for s in r["stages"]:
        s["res"] = [re.compile(p, flags) for p in s["patterns"]]
    r["metric_res"] = {k: re.compile(p, flags) for k, p in r["metrics"].items()}
    return r


def score(res: list[re.Pattern], title: str, teaser: str) -> int:
    return sum(3 * bool(rx.search(title)) + bool(rx.search(teaser)) for rx in res)


def classify(item: dict, r: dict) -> dict | None:
    """Return the item's storage tags, or None if it isn't about storage."""
    title = html.unescape(item.get("title", ""))
    teaser = html.unescape(item.get("teaser", ""))[:600]
    text = f"{title} {teaser}"
    gated = r["gate_re"].search(title) or len(r["gate_re"].findall(teaser)) >= 2
    if not gated or any(rx.search(text) for rx in r["exclude_re"]):
        return None
    techs = [t["key"] for t in r["technologies"] if score(t["res"], title, teaser) >= MIN_POINTS]
    if set(techs) <= {"supply"} and any(rx.search(text) for rx in r["vehicle_re"]):
        return None  # a vehicle launch that only mentions its battery (or its battery maker)
    # Stage: highest score wins; ties and no match go to the less mature stage (list order).
    best, best_pts = r["stages"][0]["key"], 0
    for s in r["stages"]:
        pts = score(s["res"], title, teaser)
        if pts > best_pts:
            best, best_pts = s["key"], pts
    metrics = []
    for k, rx in r["metric_res"].items():
        for m in dict.fromkeys(x.group(0).strip() for x in rx.finditer(text)):
            metrics.append(f"{k}={m}")
    return {"date": item["date"][:10], "source": item.get("source", ""), "title": title,
            "link": item["link"], "kind": item.get("kind", "article"),
            "technologies": ";".join(techs) or "unclassified",
            "stage": best if best_pts else "unclear", "metrics": "; ".join(metrics)}


def read_items(videos: bool) -> list[dict]:
    files = sorted(FEEDS.glob("*.jsonl")) + (sorted(VIDEOS.glob("*.jsonl")) if videos else [])
    seen, out = set(), []
    for fp in files:
        for line in fp.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            d = json.loads(line)
            if d["link"] not in seen:
                seen.add(d["link"])
                out.append(d)
    return out


def render(rows: list[dict], r: dict, start: date, end: date) -> str:
    e = html.escape
    verdicts = {v["id"]: v for v in yaml.safe_load(VERDICTS.read_text(encoding="utf-8"))["verdicts"]}
    stage_label = {s["key"]: s["label"] for s in r["stages"]} | {"unclear": "Stage unclear"}
    by_tech: dict[str, list[dict]] = {}
    for row in rows:
        for k in row["technologies"].split(";"):
            by_tech.setdefault(k, []).append(row)
    sources = {row["source"] for row in rows}
    parts = [f'<p class="src">{len(rows)} storage items from {len(sources)} sources, '
             f'{start:%d %b} – {end:%d %b %Y}. Stage: <span class="stg lab">Lab</span> research result, '
             f'<span class="stg pilot">Pilot</span> prototype or trial, <span class="stg announced">Announced</span> '
             f'plans, orders or funding, <span class="stg commercial">Commercial</span> in production or operating. '
             f'<span class="stg unclear">Stage unclear</span> no signal either way. Numbers are the publisher\'s or '
             f'company\'s claims until checked.</p>']
    for g, glabel in r["groups"].items():
        cards = []
        for t in (t for t in r["technologies"] if t["group"] == g):
            items = sorted(by_tech.get(t["key"], []), key=lambda x: x["date"], reverse=True)
            chips = " ".join(f'<span class="vd {verdicts[v]["verdict"]}">Barnard: {e(verdicts[v]["verdict"])} case</span>'
                             for v in t["verdicts"] if v in verdicts)
            lis = []
            for x in items[:SHOW]:
                st = x["stage"]
                mx = " · ".join(m.split("=", 1)[1] for m in x["metrics"].split("; ") if m)
                lead = ' <span class="st lead">Lead</span>' if x["kind"] == "video" else ""
                lis.append(f'<li><span class="stg {st}">{stage_label[st]}</span> '
                           f'<a href="{e(x["link"])}">{e(x["title"])}</a> ({e(x["source"])}, {date.fromisoformat(x["date"]):%d %b})'
                           + (f' <span class="mx">{e(mx)}</span>' if mx else "") + f"{lead}</li>")
            more = f'<li class="pn">+{len(items) - SHOW} more in the tracker</li>' if len(items) > SHOW else ""
            body = f'<ul class="items sitems">{"".join(lis)}{more}</ul>' if lis else '<p class="wk">Nothing this week.</p>'
            cards.append(f'<div class="pcard" id="st-{t["key"]}">\n<h4>{e(t["label"])} <span class="pn">{len(items)}</span></h4>\n'
                         + (f'<p class="chips">{chips}</p>\n' if chips else "") + body + "\n</div>")
        parts.append(f'<h3 class="pgrp">{e(glabel)}</h3>\n<div class="pgrid">\n' + "\n".join(cards) + "\n</div>")
    unc = by_tech.get("unclassified", [])
    if unc:
        parts.append('<p class="src">Storage items no technology matched (to sort by hand): '
                     + "; ".join(f'<a href="{e(x["link"])}">{e(x["title"])}</a> ({e(x["source"])})' for x in unc[:8])
                     + (f" and {len(unc) - 8} more" if len(unc) > 8 else "") + ".</p>")
    return "\n".join(parts)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("issue", nargs="?", type=Path)
    ap.add_argument("--start", type=date.fromisoformat, required=True)
    ap.add_argument("--end", type=date.fromisoformat, required=True)
    ap.add_argument("--videos", action="store_true", help="also read data/raw/videos/")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--list", action="store_true", help="print every item in the window with its tags")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")  # titles carry characters the Windows console can't print

    r = load_rules()
    tagged = [c for c in (classify(i, r) for i in read_items(args.videos)) if c]
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(tagged[0]) if tagged else ["date"])
        w.writeheader()
        w.writerows(sorted(tagged, key=lambda x: x["date"]))

    week = [t for t in tagged if args.start <= date.fromisoformat(t["date"]) <= args.end]
    techs = Counter(k for t in week for k in t["technologies"].split(";"))
    stages = Counter(t["stage"] for t in week)
    print(f"tracker: {len(tagged)} storage items in all pulled weeks -> {OUT_CSV.relative_to(ROOT)}")
    print(f"window {args.start}..{args.end}: {len(week)} items")
    print("  by technology: " + ", ".join(f"{k} {n}" for k, n in techs.most_common()))
    print("  by stage:      " + ", ".join(f"{k} {n}" for k, n in stages.most_common()))
    if args.list:  # one line per item, for tuning the patterns by eye
        for t in sorted(week, key=lambda x: (x["technologies"], x["date"])):
            print(f"  {t['stage']:<11} {t['technologies']:<22} {t['source'][:14]:<14} {t['title'][:90]}")

    if args.issue:
        block = render(week, r, args.start, args.end)
        if args.dry_run:
            print(block)
            return
        doc = args.issue.read_text(encoding="utf-8")
        new, n = re.subn(r"(<!-- storage:start -->).*?(<!-- storage:end -->)",
                         lambda m: f"{m.group(1)}\n{block}\n{m.group(2)}", doc, flags=re.S)
        if not n:
            raise SystemExit(f"no <!-- storage:start --> marker in {args.issue}")
        args.issue.write_text(new, encoding="utf-8")
        print(f"rendered Storage watch into {args.issue}")


if __name__ == "__main__":
    main()
