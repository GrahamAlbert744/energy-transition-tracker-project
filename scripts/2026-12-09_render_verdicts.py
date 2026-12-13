"""Render the "What works, what doesn't" section of a weekly issue from engineering_verdicts.yaml.

Writes HTML between <!-- verdicts:start --> and <!-- verdicts:end --> in the issue file.
Sources dated inside the issue window get a "new this week" mark.

Usage:
    python scripts/2026-12-09_render_verdicts.py --check-links            # verify every URL first
    python scripts/2026-12-09_render_verdicts.py reports/issues/2026-W49/index.html \
        --start 2026-11-29 --end 2026-12-06
    add --dry-run to print the HTML instead of writing it.

--check-links matches each source title against the local Barnard corpus index
(data/raw/barnard/corpus_index.csv) and the week's feed files, and reports URLs that differ.
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import re
import sys
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
VERDICTS = ROOT / "references" / "engineering_verdicts.yaml"
INDEX = ROOT / "data" / "raw" / "barnard" / "corpus_index.csv"
FEEDS = ROOT / "data" / "raw" / "feeds"
LABEL = {"strong": "Strong case", "niche": "Works in niches", "weak": "Weak case"}
ORDER = ["strong", "niche", "weak"]


def norm(t: str) -> str:
    t = html.unescape(t).replace("’", "'").replace("‘", "'")
    return re.sub(r"[^a-z0-9]+", " ", t.lower()).strip()


def known_urls() -> dict[str, str]:
    out: dict[str, str] = {}
    if INDEX.exists():
        with INDEX.open(encoding="utf-8") as f:
            for r in csv.DictReader(f):
                out[norm(r["title"])] = r["url"]
    for fp in FEEDS.glob("*.jsonl"):
        for line in fp.read_text(encoding="utf-8").splitlines():
            d = json.loads(line)
            out[norm(d["title"])] = d["link"]
    return out


def check_links(cfg: dict) -> int:
    urls = known_urls()
    bad = 0
    srcs = [cfg["method_source"]] + [s for v in cfg["verdicts"] for s in v["sources"]]
    for s in srcs:
        k = norm(s["title"])
        hit = urls.get(k) or next((u for t, u in urls.items() if t.startswith(k[:40])), None)
        if hit is None:
            print(f"  NOT FOUND  {s['title']}")
            bad += 1
        elif hit.rstrip("/") != s["url"].rstrip("/"):
            print(f"  URL DIFFERS {s['title']}\n     yaml:   {s['url']}\n     corpus: {hit}")
            bad += 1
    print(f"{len(srcs)} sources checked, {bad} problems")
    return bad


def render(cfg: dict, start: date, end: date) -> str:
    def src_html(s: dict) -> str:
        new = start <= date.fromisoformat(str(s["date"])) <= end
        mark = ' <span class="new">new this week</span>' if new else ""
        return f'<a href="{html.escape(s["url"])}">{html.escape(s["title"])}</a>{mark}'

    rows = []
    group = None
    for v in sorted(cfg["verdicts"], key=lambda v: ORDER.index(v["verdict"])):
        if v["verdict"] != group:
            group = v["verdict"]
            n = sum(1 for x in cfg["verdicts"] if x["verdict"] == group)
            rows.append(f'<tr class="vgrp"><th colspan="4">{LABEL[group]} ({n})</th></tr>')
        where = f' <span class="where">{html.escape(v["where"])}</span>' if v.get("where") else ""
        srcs = "<br>".join(src_html(s) for s in sorted(v["sources"], key=lambda s: str(s["date"]), reverse=True)[:2])
        rows.append(
            f'<tr class="{v["verdict"]}"><td class="sol">{html.escape(v["solution"])}</td>'
            f'<td><span class="vd {v["verdict"]}">{LABEL[v["verdict"]]}</span></td>'
            f'<td>{html.escape(v["why"])}{where}</td><td class="ev">{srcs}</td></tr>'
        )
    method = "".join(f"<li><b>{html.escape(m['name'])}.</b> {html.escape(m['ask'])}</li>" for m in cfg["method"])
    ms = cfg["method_source"]
    return (
        '<div class="scroll"><table class="verdicts">\n'
        "<thead><tr><th>Solution</th><th>Verdict</th><th>Why</th><th>Barnard's evidence</th></tr></thead>\n<tbody>\n"
        + "\n".join(rows)
        + "\n</tbody></table></div>\n"
        f'<p class="src">How the calls are made: Barnard\'s red-flag screens, from <a href="{html.escape(ms["url"])}">'
        f"{html.escape(ms['title'])}</a>.</p>\n<ol class=\"screens\">{method}</ol>"
    )


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("issue", nargs="?", type=Path)
    ap.add_argument("--start", type=date.fromisoformat)
    ap.add_argument("--end", type=date.fromisoformat)
    ap.add_argument("--check-links", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    cfg = yaml.safe_load(VERDICTS.read_text(encoding="utf-8"))
    if args.check_links:
        sys.exit(1 if check_links(cfg) else 0)
    if not (args.issue and args.start and args.end):
        ap.error("issue, --start and --end are required unless --check-links")
    block = render(cfg, args.start, args.end)
    if args.dry_run:
        print(block)
        return
    text = args.issue.read_text(encoding="utf-8")
    pat = re.compile(r"(<!-- verdicts:start -->).*?(<!-- verdicts:end -->)", re.S)
    if not pat.search(text):
        sys.exit("markers <!-- verdicts:start --> / <!-- verdicts:end --> not found in issue")
    args.issue.write_text(pat.sub(lambda m: f"{m.group(1)}\n{block}\n{m.group(2)}", text), encoding="utf-8")
    print(f"rendered {len(cfg['verdicts'])} verdicts into {args.issue}")


if __name__ == "__main__":
    main()
