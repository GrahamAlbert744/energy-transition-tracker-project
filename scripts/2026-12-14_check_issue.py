"""Stamp a weekly issue's read time and check it against the issue layout (v2, 2026-12-13).

Date: 2026-12-14. Layout source: reports/issues/_template/index.html, which applies the ten
"quick wins" from reports/Energy transition newsletter benchmarks.md.

Input:  one issue file, reports/issues/<YYYY-Www>/index.html (or the template).
Output: with --stamp, rewrites the text between <!-- readtime:start --> and
        <!-- readtime:end -->; always prints a list of problems. Exit code 1 if any.

Checks
  placeholders   no {{slot}} left (skip with --template)
  readtime       the read-time markers exist and hold a stamp
  top5           a ranked list of exactly five items, each with a link
  notw           a "Number of the week" box with a link
  labels         every <section> opens with one News/Comment/Research/Data/Calendar label
  claims         every video or podcast claim carries a status (Lead / Checked: ...)
  calendar       every "Coming up" row starts with a YYYY-MM-DD date
  made           a "How this issue was made" paragraph
  unlinked       a paragraph or list item that has a number but no link (outside the
                 generated pathway and verdicts blocks, tables and margin notes)

Run:
    python scripts/2026-12-14_check_issue.py reports/issues/2026-W50/index.html --stamp
    python scripts/2026-12-14_check_issue.py reports/issues/_template/index.html --template
"""
from __future__ import annotations

import argparse
import html
import math
import re
import sys
from pathlib import Path

WPM = 200  # reading speed PRSA cites; see the benchmarks report
KINDS = {"news", "comment", "research", "data", "calendar"}
NUM = re.compile(r"(?<![\w{])\d[\d,.]*%?")
YEAR = re.compile(r"^(19|20)\d\d$")


def visible_text(doc: str) -> str:
    body = doc.split("<body", 1)[-1]
    body = re.sub(r"<(script|style)\b.*?</\1>", " ", body, flags=re.S)
    body = re.sub(r"<!--.*?-->", " ", body, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", " ", body))


def stamp(doc: str) -> tuple[str, int, int]:
    # Count the issue without its old stamp, so re-running gives the same number.
    clean = re.sub(r"(<!-- readtime:start -->).*?(<!-- readtime:end -->)", r"\1\2", doc, flags=re.S)
    words = len(re.findall(r"[A-Za-z0-9€$£%][\w'’.,%-]*", visible_text(clean)))
    mins = max(1, math.ceil(words / WPM))
    text = (f"{words:,} words, about {mins} minutes. Five-minute path: the top five, the number of "
            f"the week and Coming up. The sector cards and verdicts below are reference.")
    new = re.sub(r"(<!-- readtime:start -->).*?(<!-- readtime:end -->)", rf"\g<1>{text}\g<2>", doc, flags=re.S)
    return new, words, mins


def block(doc: str, pattern: str) -> str:
    m = re.search(pattern, doc, flags=re.S)
    return m.group(0) if m else ""


def has_number(text: str) -> bool:
    return any(not YEAR.match(n.rstrip(".,%")) for n in NUM.findall(text))


def check(doc: str, template: bool) -> list[str]:
    bad: list[str] = []
    if not template and "{{" in doc:
        bad.append(f"placeholders: {len(re.findall(r'{{', doc))} {{{{slot}}}} markers left")
    rt = block(doc, r"<!-- readtime:start -->.*?<!-- readtime:end -->")
    if not rt:
        bad.append("readtime: markers missing")
    elif not template and "words, about" not in rt:
        bad.append("readtime: not stamped; run with --stamp")

    top = block(doc, r'<div class="top5".*?</ol>')
    items = re.findall(r"<li\b.*?</li>", top, flags=re.S)
    if len(items) != 5:
        bad.append(f"top5: {len(items)} items, need exactly 5")
    bad += [f"top5: item {i} has no link" for i, li in enumerate(items, 1) if "<a href" not in li]

    notw = block(doc, r'<div class="notw".*?</div>\s*</div>')
    if not notw:
        bad.append("notw: Number of the week box missing")
    elif "<a href" not in notw:
        bad.append("notw: no source link")

    for sid, sec in re.findall(r'<section id="([^"]+)".*?>(.*?)</section>', doc, flags=re.S):
        first = re.search(r"<p class=\"kicker\"><span class=\"kind (\w+)\">", sec[:200])
        if not first or first.group(1) not in KINDS:
            bad.append(f"labels: section #{sid} has no News/Comment/Research/Data/Calendar label first")

    claims = block(doc, r'<ul class="items claims">.*?</ul>')
    for li in re.findall(r"<li\b.*?</li>", claims, flags=re.S):
        if 'class="st ' not in li:
            bad.append(f"claims: no status on: {visible_text(li).strip()[:70]}")

    cal = block(doc, r'<table class="cal">.*?</table>')
    for row in re.findall(r"<tbody>.*?</tbody>", cal, flags=re.S)[:1]:
        for tr in re.findall(r"<tr>(.*?)</tr>", row, flags=re.S):
            first = re.search(r"<td>(.*?)</td>", tr, flags=re.S)
            if not first or not (template or re.fullmatch(r"\d{4}-\d\d-\d\d", first.group(1).strip())):
                bad.append(f"calendar: row without a YYYY-MM-DD date: {visible_text(tr).strip()[:60]}")

    if 'id="made"' not in doc:
        bad.append("made: 'How this issue was made' paragraph missing")

    # Unlinked numbers: written prose only. Generated blocks and tables are checked elsewhere.
    prose = re.sub(r"<!-- (pathway|verdicts|storage):start -->.*?<!-- \1:end -->", " ", doc, flags=re.S)
    prose = re.sub(r"<(table|aside|script|style|header|footer)\b.*?</\1>", " ", prose, flags=re.S)
    article = block(prose, r"<article>.*</article>")
    for tag in re.findall(r"<(?:p|li)\b[^>]*>.*?</(?:p|li)>", article, flags=re.S):
        if 'class="kicker"' in tag or 'class="legend"' in tag:
            continue
        text = visible_text(tag)
        if "{{" not in text and has_number(text) and "<a href" not in tag:
            bad.append(f"unlinked: number with no link: {text.strip()[:80]}")
    return bad


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("issue", type=Path)
    ap.add_argument("--stamp", action="store_true", help="write the read time into the issue")
    ap.add_argument("--template", action="store_true", help="allow {{slots}} and an empty stamp")
    args = ap.parse_args()

    doc = args.issue.read_text(encoding="utf-8")
    if args.stamp:
        doc, words, mins = stamp(doc)
        args.issue.write_text(doc, encoding="utf-8")
        print(f"stamped: {words:,} words, about {mins} minutes")
    problems = check(doc, args.template)
    for p in problems:
        print("  " + p)
    print(f"{len(problems)} problems" if problems else "layout: all pass")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
