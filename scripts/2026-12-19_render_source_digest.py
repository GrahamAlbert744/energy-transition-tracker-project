"""Render the weekly "Your sources" digest: one tab per favorite author, outlet or channel.

Date: 2026-12-19. Graham asked for a tab to review that summarizes what his favorite blogs,
authors and channels published in the week (Barnard, Pontes, CleanTechnica, Electrek, CnEVPost,
CarNewsChina, Electric Viking, Just Have a Think, Undecided, Engineering with Rosie, Energi Media).

Inputs:  references/sources.yaml `digest` (tabs, in order) and `video_channels` (weights);
         data/raw/feeds/*.jsonl and data/raw/videos/*.jsonl (pulled items);
         data/raw/transcripts/index.csv (which videos have a transcript, and its length);
         references/transition_sectors.yaml (sector chips);
         <issue folder>/digest_notes.yaml: the summaries, written in our own words each week
         (prose lives there, not in this script). Each pick must link to an item in the window.
Outputs: <issue folder>/sources.html, a standalone page (published as a private Artifact).
         Lists titles and links only; no article or transcript text leaves data/raw/.

Run:
    python scripts/2026-12-19_render_source_digest.py reports/issues/2026-W51 --start 2026-12-12 --end 2026-12-19
    add --skeleton to print a digest_notes.yaml outline with every tab's item count;
    add --list "<tab>" to print that tab's titles and teasers for drafting its summary.
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import re
import sys
import unicodedata
from collections import Counter
from datetime import date
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "references" / "sources.yaml"
SECTORS = ROOT / "references" / "transition_sectors.yaml"
FEEDS = ROOT / "data" / "raw" / "feeds"
VIDEOS = ROOT / "data" / "raw" / "videos"
TRANSCRIPTS = ROOT / "data" / "raw" / "transcripts" / "index.csv"


def norm(s: str) -> str:
    """Compare names without accents or case ("José Pontes" == "Jose Pontes")."""
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().casefold().strip()


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", norm(s)).strip("-")


def read_jsonl(files: list[Path]) -> list[dict]:
    seen, out = set(), []
    for fp in files:
        for line in fp.read_text(encoding="utf-8").splitlines():
            if line.strip():
                d = json.loads(line)
                if d["link"] not in seen:
                    seen.add(d["link"])
                    out.append(d)
    return out


def load_sectors() -> tuple[list, dict, dict]:
    cfg = yaml.safe_load(SECTORS.read_text(encoding="utf-8"))
    exclude = [re.compile(p, re.I) for p in cfg.get("exclude", [])]
    secs = {k: {**v, "rx": [re.compile(p, re.I) for p in v["patterns"]]} for k, v in cfg["sectors"].items()}
    return exclude, secs, cfg["groups"]


def tag(item: dict, exclude: list, secs: dict) -> list[str]:
    """Same rule as the coverage map: a title match, or two matches in the teaser."""
    title, teaser = html.unescape(item.get("title", "")), html.unescape(item.get("teaser", ""))[:600]
    if any(r.search(title) for r in exclude):
        return []
    return [k for k, s in secs.items()
            if any(r.search(title) for r in s["rx"]) or sum(len(r.findall(teaser)) for r in s["rx"]) >= 2]


def belongs(item: dict, tab: dict, authors: set[str]) -> bool:
    if tab["match"] == "author":
        return norm(item.get("author", "")) == norm(tab["value"])
    if tab["match"] == "source":  # the outlet's other writers; watchlist authors get their own tabs
        return item.get("source") == tab["value"] and item.get("kind") != "video" and norm(item.get("author", "")) not in authors
    return item.get("kind") == "video" and item.get("author") == tab["value"]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("issue_dir", type=Path)
    ap.add_argument("--start", type=date.fromisoformat, required=True)
    ap.add_argument("--end", type=date.fromisoformat, required=True)
    ap.add_argument("--skeleton", action="store_true", help="print a digest_notes.yaml outline and stop")
    ap.add_argument("--list", metavar="TAB", help="print one tab's items with teasers and stop")
    ap.add_argument("--chars", type=int, default=240, help="teaser length for --list")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    cfg = yaml.safe_load(SOURCES.read_text(encoding="utf-8"))
    tabs = cfg["digest"]
    weights = {c["name"]: c.get("weight", "") for c in cfg["video_channels"]}
    authors = {norm(t["value"]) for t in tabs if t["match"] == "author"}
    everything = read_jsonl(sorted(FEEDS.glob("*.jsonl")) + sorted(VIDEOS.glob("*.jsonl")))
    in_window = [d for d in everything if args.start <= date.fromisoformat(d["date"][:10]) <= args.end]
    words = {}
    if TRANSCRIPTS.exists():
        with TRANSCRIPTS.open(encoding="utf-8") as f:
            words = {r["url"]: int(r["words"] or 0) for r in csv.DictReader(f)}
    exclude, secs, _groups = load_sectors()

    per_tab = {}
    for t in tabs:
        items = sorted((d for d in in_window if belongs(d, t, authors)), key=lambda d: d["date"], reverse=True)
        latest = None
        if not items:
            older = [d for d in everything if belongs(d, t, authors)]
            latest = max(older, key=lambda d: d["date"]) if older else None
        for d in items:
            d["sectors"] = tag(d, exclude, secs)
        per_tab[t["tab"]] = {"items": items, "latest": latest}

    if args.list:  # titles and teasers for one tab, for drafting the summary
        for d in per_tab[args.list]["items"]:
            teaser = re.sub(r"\s+", " ", html.unescape(d.get("teaser", "")))[: args.chars]
            print(f"{d['date'][:10]} | {html.unescape(d['title'])}\n    {d['link']}\n    {teaser}")
        return
    if args.skeleton:
        print(f"window: {{start: {args.start}, end: {args.end}}}\noverview: >-\n  TODO\ntabs:")
        for t in tabs:
            p = per_tab[t["tab"]]
            print(f"  {t['tab']}:   # {len(p['items'])} items")
            print("    line: TODO\n    summary: >-\n      TODO\n    picks: []")
        return

    notes = yaml.safe_load((args.issue_dir / "digest_notes.yaml").read_text(encoding="utf-8"))
    by_link = {d["link"]: d for d in in_window}
    for name, n in notes["tabs"].items():
        if name not in per_tab:
            raise SystemExit(f"digest_notes.yaml: unknown tab {name!r}")
        for p in n.get("picks") or []:
            if p["link"] not in by_link:
                raise SystemExit(f"digest_notes.yaml: pick for {name} is not an item in the window: {p['link']}")
    page = render(tabs, per_tab, notes, by_link, weights, words, secs, args.start, args.end)
    out = args.issue_dir / "sources.html"
    out.write_text(page, encoding="utf-8")
    total = sum(len(p["items"]) for p in per_tab.values())
    print(f"{total} items in {len(tabs)} tabs -> {out}")
    for t in tabs:
        print(f"  {len(per_tab[t['tab']]['items']):>3}  {t['tab']}")


def render(tabs, per_tab, notes, by_link, weights, words, secs, start, end) -> str:
    e = html.escape
    label = {k: s["label"] for k, s in secs.items()}

    def item_li(d: dict) -> str:
        chips = "".join(f'<span class="sec">{e(label[k])}</span>' for k in d.get("sectors", []))
        extra = ""
        if d.get("kind") == "video":
            w = words.get(d["link"])
            extra = ' <span class="st lead">Lead</span>' + (f' <span class="pn">transcript {w:,} words</span>' if w else ' <span class="pn">no transcript yet</span>')
        elif d.get("author") and d.get("source"):
            extra = f' <span class="pn">{e(d["author"])}</span>'
        return (f'<li><span class="dt">{date.fromisoformat(d["date"][:10]):%d %b}</span> '
                f'<a href="{e(d["link"])}">{e(html.unescape(d["title"]))}</a>{extra}'
                + (f'<span class="secs">{chips}</span>' if chips else "") + "</li>")

    rows, buttons, panels = [], [], []
    for i, t in enumerate(tabs):
        name, p = t["tab"], per_tab[t["tab"]]
        n = notes["tabs"].get(name, {})
        sid = "tab-" + slug(name)
        top = Counter(k for d in p["items"] for k in d.get("sectors", [])).most_common(3)
        weight = weights.get(t["value"]) if t["match"] == "channel" else ""
        rows.append(f'<tr><td><a href="#{sid}" data-tab="{sid}">{e(name)}</a></td><td class="num">{len(p["items"])}</td>'
                    f'<td>{e(", ".join(label[k] for k, _ in top)) or "&ndash;"}</td><td>{e(n.get("line", ""))}</td></tr>')
        buttons.append(f'<button role="tab" id="b-{sid}" aria-controls="{sid}" aria-selected="false" tabindex="-1">'
                       f'{e(name)} <span class="pn">{len(p["items"])}</span></button>')
        body = [f'<h2>{e(name)}</h2>']
        meta = f'{len(p["items"])} items, {start:%d %b} &ndash; {end:%d %b %Y}'
        if weight:
            meta += f'. Evidence weight: <b>{e(weight)}</b>. Video claims are leads until checked against their source'
        body.append(f'<p class="src">{meta}.</p>')
        if n.get("summary"):
            body.append(f'<div class="summary"><p>{e(n["summary"].strip())}</p></div>')
        picks = n.get("picks") or []
        if picks:
            body.append('<h3>Worth your time</h3><ul class="picks">' + "".join(
                f'<li><a href="{e(x["link"])}">{e(html.unescape(by_link[x["link"]]["title"]))}</a>. {e(x["why"].strip())}</li>'
                for x in picks) + "</ul>")
        if p["items"]:
            body.append(f'<h3>Everything this week</h3><ul class="all">{"".join(item_li(d) for d in p["items"])}</ul>')
        else:
            lt = p["latest"]
            body.append('<p class="wk">' + (
                f'Latest post: <a href="{e(lt["link"])}">{e(html.unescape(lt["title"]))}</a> ({date.fromisoformat(lt["date"][:10]):%d %b}).'
                if lt else "Nothing in this window, and nothing in earlier pulls.") + "</p>")
        panels.append(f'<section role="tabpanel" id="{sid}" aria-labelledby="b-{sid}">{"".join(body)}</section>')

    overview = (f'<section role="tabpanel" id="tab-overview" aria-labelledby="b-tab-overview"><h2>The week across your sources</h2>'
                f'<p class="lede">{e(notes.get("overview", "").strip())}</p>'
                '<table class="ov"><thead><tr><th>Source</th><th class="num">Items</th><th>Main sectors</th><th>In one line</th></tr></thead>'
                f'<tbody>{"".join(rows)}</tbody></table>'
                '<p class="src">Sector labels come from <code>references/transition_sectors.yaml</code> (a title match, or two matches '
                'in the opening text). Summaries are written for this review from titles, teasers and transcripts, in our own words; follow '
                'the links for the originals.</p></section>')
    tablist = ('<div class="tabs" role="tablist" aria-label="Sources"><button role="tab" id="b-tab-overview" aria-controls="tab-overview" '
               'aria-selected="true">Overview</button>' + "".join(buttons) + "</div>")
    return PAGE.format(start=f"{start:%d %b}", end=f"{end:%d %b %Y}", tablist=tablist,
                       panels=overview + "".join(panels))


PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Your sources, {start} to {end}</title>
<meta name="claude:search" content="A weekly digest of energy-transition writers and video channels, with one tab per source. Each tab has a short summary, a few links worth reading and every item published that week with sector labels. A reading list or newsletter roundup for electric vehicles, batteries, renewables and clean-tech policy.">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#ffffff,#0d0e18);--ink:light-dark(#14110f,#ecebf3);--mute:light-dark(#5c5a66,#a3a2b4);--rule:light-dark(#e3e2ea,#262838);--blue:light-dark(#1d2bd8,#8c96ff);--tint:light-dark(#f3f4ff,#151834)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Inter,system-ui,sans-serif;overflow-x:clip}}
main{{max-width:980px;margin:0 auto;padding:28px clamp(16px,4vw,40px) 60px}}
h1,h2,h3{{font-family:Spectral,Georgia,serif;font-weight:500;letter-spacing:-.02em;line-height:1.15;margin:0}}
h1{{font-size:clamp(30px,5vw,44px)}}
h2{{font-size:26px;margin:4px 0 6px}}
h3{{font-size:18px;font-weight:600;margin:22px 0 8px}}
a{{color:var(--blue)}}
.dek{{color:var(--mute);margin:6px 0 18px;max-width:680px}}
.tabs{{display:flex;flex-wrap:wrap;gap:6px;padding:10px 0;border-block:1px solid var(--rule);position:sticky;top:0;background:var(--bg);z-index:2}}
.tabs button{{font:inherit;font-size:14px;border:1px solid var(--rule);background:none;color:var(--ink);border-radius:16px;padding:3px 12px;cursor:pointer}}
.tabs button[aria-selected=true]{{background:var(--ink);color:var(--bg);border-color:var(--ink)}}
.tabs button[aria-selected=true] .pn{{color:var(--bg)}}
.tabs button:focus-visible{{outline:2px solid var(--blue);outline-offset:2px}}
section{{padding-top:22px}}
.js section[role=tabpanel][hidden]{{display:none}}
.lede,.summary p{{font-size:17px;max-width:680px}}
.summary{{border-left:3px solid var(--blue);padding:2px 0 2px 14px;margin:8px 0}}
.src{{font-size:14px;color:var(--mute);max-width:680px}}
.pn{{font-size:12px;color:var(--mute);white-space:nowrap}}
.wk{{color:var(--mute)}}
table.ov{{width:100%;border-collapse:collapse;font-size:14px;margin:14px 0}}
.ov th,.ov td{{text-align:left;padding:7px 8px;border-bottom:1px solid var(--rule);vertical-align:top}}
.ov th{{font-size:11px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--mute)}}
.ov .num{{text-align:right;font-variant-numeric:tabular-nums}}
.ov td:first-child{{white-space:nowrap}}
ul.picks,ul.all{{list-style:none;padding:0;margin:0;max-width:760px}}
.picks li{{margin:8px 0;padding-left:14px;border-left:2px solid var(--rule)}}
.all li{{margin:7px 0;line-height:1.45}}
.dt{{display:inline-block;min-width:48px;font-size:13px;color:var(--mute);font-variant-numeric:tabular-nums}}
.secs{{display:block;margin:2px 0 0 52px}}
.sec{{display:inline-block;font-size:11px;color:var(--mute);border:1px solid var(--rule);border-radius:3px;padding:0 5px;margin:0 4px 2px 0}}
.st.lead{{display:inline-block;font-size:12px;padding:0 8px;border-radius:10px;background:var(--rule);line-height:1.7}}
@media (max-width:600px){{.ov td:nth-child(3),.ov th:nth-child(3){{display:none}}.secs{{margin-left:0}}}}
</style>
</head>
<body>
<main>
<h1>Your sources this week</h1>
<p class="dek">What your favorite writers and channels published, {start} to {end}: a summary for each and every item with its link. For your review; not part of the issue.</p>
{tablist}
{panels}
</main>
<script>
document.documentElement.classList.add('js');
const tabs=[...document.querySelectorAll('[role=tab]')];
function show(id,focus){{tabs.forEach(b=>{{const on=b.getAttribute('aria-controls')===id;b.setAttribute('aria-selected',on);b.tabIndex=on?0:-1;document.getElementById(b.getAttribute('aria-controls')).hidden=!on;if(on&&focus)b.focus();}});}}
tabs.forEach((b,i)=>{{b.addEventListener('click',()=>{{show(b.getAttribute('aria-controls'));history.replaceState(null,'','#'+b.getAttribute('aria-controls'));}});
b.addEventListener('keydown',ev=>{{const d=ev.key==='ArrowRight'?1:ev.key==='ArrowLeft'?-1:0;if(d){{const n=tabs[(i+d+tabs.length)%tabs.length];show(n.getAttribute('aria-controls'),true);}}}});}});
document.querySelectorAll('a[data-tab]').forEach(a=>a.addEventListener('click',ev=>{{ev.preventDefault();show(a.dataset.tab);window.scrollTo(0,0);}}));
function fromHash(){{const h=location.hash.slice(1);show(document.getElementById(h)&&h.startsWith('tab-')?h:'tab-overview');}}
window.addEventListener('hashchange',fromHash);fromHash();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()
