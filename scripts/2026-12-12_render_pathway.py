"""Render "The transition, sector by sector" into a weekly issue from transition_pathway.yaml.

For each sector: what wins and what doesn't pencil out (Barnard's position, our words), the
numbers behind it, this week's tagged news, and the signposts to watch. Writes HTML between
<!-- pathway:start --> and <!-- pathway:end --> in the issue file.

Usage:
    python scripts/2026-12-12_render_pathway.py --check          # links + numbers, before rendering
    python scripts/2026-12-12_render_pathway.py reports/issues/2026-W49/index.html \
        --start 2026-11-29 --end 2026-12-06
    add --dry-run to print instead of writing.

--check confirms each fact's URL is in the Barnard corpus, that every number in the fact text
appears in that article's body, and that every verdict id exists in engineering_verdicts.yaml.
Tagging this week's items uses scripts/2026-12-12_map_barnard_coverage.py's rule (title match,
or two matches in the teaser).
"""
from __future__ import annotations

import argparse
import html
import importlib.util
import json
import re
import sys
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
REFS = ROOT / "references"
FEEDS = ROOT / "data" / "raw" / "feeds"
CORPUS = Path.home() / "Graham OS" / "raw" / "cleantech"
VLABEL = {"strong": "strong case", "niche": "niche", "weak": "weak case"}

_spec = importlib.util.spec_from_file_location("cov", ROOT / "scripts" / "2026-12-12_map_barnard_coverage.py")
cov = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cov)


def load() -> tuple[dict, dict, dict, dict]:
    path = yaml.safe_load((REFS / "transition_pathway.yaml").read_text(encoding="utf-8"))
    groups, secs = cov.load_tax()
    verdicts = {v["id"]: v for v in yaml.safe_load((REFS / "engineering_verdicts.yaml").read_text(encoding="utf-8"))["verdicts"]}
    return path, groups, secs, verdicts


def corpus_bodies() -> dict[str, str]:
    out = {}
    for p in CORPUS.glob("*.md"):
        text = p.read_text(encoding="utf-8", errors="replace")
        m = re.search(r'^source:\s*"?([^"\n]+)', text[:600], re.M)
        if m and "Michael Barnard" in text[:600]:
            out[m.group(1).rstrip("/")] = text.split("\n---\n", 1)[-1]
    return out


def numbers(s: str) -> list[str]:
    return [n.rstrip(".,") for n in re.findall(r"\d[\d,.]*", s) if len(n.rstrip(".,")) > 1 or n.isdigit()]


def check(path: dict, secs: dict, verdicts: dict) -> int:
    bodies = corpus_bodies()
    bad = n = 0
    for s in path["sectors"]:
        if s["key"] not in secs:
            print(f"  UNKNOWN SECTOR {s['key']}"); bad += 1
        for vid in s.get("verdicts", []):
            if vid not in verdicts:
                print(f"  UNKNOWN VERDICT {s['key']}: {vid}"); bad += 1
        for f in s["facts"]:
            n += 1
            body = bodies.get(f["url"].rstrip("/"))
            if body is None:
                print(f"  NOT IN CORPUS {s['key']}: {f['url']}"); bad += 1
                continue
            flat = body.replace(",", "").replace(" ", " ")
            missing = [x for x in numbers(f["text"]) if x.replace(",", "") not in flat]
            if missing:
                print(f"  NUMBERS NOT FOUND {s['key']}: {missing}\n     {f['text']}\n     {f['url']}"); bad += 1
        for d in s.get("dissent", []):
            n += 1
            if not all(d.get(k) for k in ("who", "text", "url", "dated")):
                print(f"  DISSENT MISSING who/text/url/dated {s['key']}: {d}"); bad += 1
                continue
            body = bodies.get(d["url"].rstrip("/"))
            if body is None:
                if not d.get("verified"):  # outside the corpus: a person must have read the page
                    print(f"  DISSENT NOT VERIFIED {s['key']}: {d['url']}"); bad += 1
                continue
            flat = body.replace(",", "")
            missing = [x for x in numbers(d["text"]) if x.replace(",", "") not in flat]
            if missing:
                print(f"  DISSENT NUMBERS NOT FOUND {s['key']}: {missing}\n     {d['text']}"); bad += 1
    print(f"{n} facts and dissents checked, {bad} problems")
    return bad


def week_items(start: date, end: date, secs: dict, include_videos: bool = False) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    seen = set()
    files = sorted(FEEDS.glob("*.jsonl"))
    if include_videos:  # data/raw/videos/*.jsonl from 2026-12-12_fetch_youtube_feeds.py
        files += sorted((ROOT / "data" / "raw" / "videos").glob("*.jsonl"))
    for fp in files:
        for line in fp.read_text(encoding="utf-8").splitlines():
            d = json.loads(line)
            if d["link"] in seen or not (start <= date.fromisoformat(d["date"][:10]) <= end):
                continue
            seen.add(d["link"])
            for k in cov.tag(html.unescape(d["title"]), d.get("teaser", ""), secs):
                out.setdefault(k, []).append(d)
    for k in out:
        out[k].sort(key=lambda d: (d.get("author") != "Michael Barnard", d.get("priority", 9), d["date"]), reverse=False)
    return out


def render(path: dict, groups: dict, secs: dict, verdicts: dict, items: dict) -> str:
    e = html.escape
    by_key = {s["key"]: s for s in path["sectors"]}
    parts = []
    for g, glabel in groups.items():
        cards = []
        for k, sec in secs.items():
            if sec["group"] != g or k not in by_key:
                continue
            s = by_key[k]
            facts = "".join(f'<li>{e(f["text"])} <a href="{e(f["url"])}">Barnard</a></li>' for f in s["facts"][:2])
            chips = " ".join(f'<span class="vd {verdicts[v]["verdict"]}" title="{VLABEL[verdicts[v]["verdict"]]}">'
                             f'{e(verdicts[v]["solution"])}</span>' for v in s.get("verdicts", []))
            wk = items.get(k, [])[:3]
            # A video claim is a lead until checked against its primary source (style guide).
            lead = ' <span class="st lead">Lead</span>'
            wk_html = ("; ".join(f'<a href="{e(d["link"])}">{e(html.unescape(d["title"]))}</a> ({e(d["source"])})'
                                 + (lead if d.get("kind") == "video" else "") for d in wk)
                       if wk else "Nothing tagged in this week's feeds.")
            dis = "".join(f'<li><b>{e(d["who"])}</b> ({str(d["dated"])[:4]}): {e(d["text"])} '
                          f'<a href="{e(d["url"])}">Source</a></li>' for d in s.get("dissent", []))
            more = f' <span class="pn">+{len(items[k]) - 3} more</span>' if len(items.get(k, [])) > 3 else ""
            cards.append(
                f'<div class="pcard" id="p-{k}">\n<h4>{e(sec["label"])}</h4>\n'
                f'<dl>\n<dt>Wins</dt><dd>{e(s["route"])}</dd>\n<dt>Doesn\'t pencil out</dt><dd>{e(s["loses"])}</dd>\n'
                f'<dt>The numbers</dt><dd><ul class="facts">{facts}</ul></dd>\n'
                + (f'<dt>His verdicts</dt><dd class="chips">{chips}</dd>\n' if chips else "")
                + (f'<dt>Strongest dissent</dt><dd><ul class="facts dis">{dis}</ul></dd>\n' if dis else "")
                + f'<dt>This week</dt><dd class="wk">{wk_html}{more}</dd>\n'
                f'<dt>Watch</dt><dd class="watch">{e("; ".join(s["signposts"]))}.</dd>\n</dl>\n</div>'
            )
        if cards:
            parts.append(f'<h3 class="pgrp">{e(glabel)}</h3>\n<div class="pgrid">\n' + "\n".join(cards) + "\n</div>")
    return f'<p class="thesis">{e(path["thesis"])}</p>\n' + "\n".join(parts)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("issue", nargs="?", type=Path)
    ap.add_argument("--start", type=date.fromisoformat)
    ap.add_argument("--end", type=date.fromisoformat)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--videos", action="store_true", help="also tag YouTube videos from data/raw/videos/")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    path, groups, secs, verdicts = load()
    if args.check:
        sys.exit(1 if check(path, secs, verdicts) else 0)
    if not (args.issue and args.start and args.end):
        ap.error("issue, --start and --end are required unless --check")
    items = week_items(args.start, args.end, secs, args.videos)
    block = render(path, groups, secs, verdicts, items)
    if args.dry_run:
        print(block)
        print("\nitems per sector:", {k: len(v) for k, v in sorted(items.items(), key=lambda kv: -len(kv[1]))})
        return
    text = args.issue.read_text(encoding="utf-8")
    pat = re.compile(r"(<!-- pathway:start -->).*?(<!-- pathway:end -->)", re.S)
    if not pat.search(text):
        sys.exit("markers <!-- pathway:start --> / <!-- pathway:end --> not found in issue")
    args.issue.write_text(pat.sub(lambda m: f"{m.group(1)}\n{block}\n{m.group(2)}", text), encoding="utf-8")
    print(f"rendered {len(path['sectors'])} sectors into {args.issue}")
    print("items per sector:", {k: len(v) for k, v in sorted(items.items(), key=lambda kv: -len(kv[1]))})


if __name__ == "__main__":
    main()
