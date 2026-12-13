"""Check a brief draft for AI writing patterns, and compare its style with Barnard's.

Loads phrase lists and limits from references/ai_writing_patterns.yaml (never hardcoded).
For an HTML issue it reads only reader-visible prose (strips <style>, <script> and tags).

Usage:
    python scripts/2026-12-09_check_ai_patterns.py reports/issues/2026-W49/index.html
    python scripts/2026-12-09_check_ai_patterns.py --barnard 2026      # profile his 2026 articles
Exit code 1 when any limit is exceeded, so it can gate a publish step.
"""
from __future__ import annotations

import argparse
import html
import re
import statistics
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = ROOT / "references" / "ai_writing_patterns.yaml"
CORPUS = Path.home() / "Graham OS" / "raw" / "cleantech"

# Candidate lists "a, b and c"; abstract_triplets() keeps only the AI-style kind: exactly three
# short, lowercase, number-free items (e.g. "fast, flexible and future-proof"). Lists of named or
# counted things (Barnard lists ports, rail, vehicles all the time) are fine and not counted.
LIST = re.compile(r"((?:[^,.;:!?()]+, ){1,}[^,.;:!?()]*?,? (?:and|or) [^,.;:!?()]+)")
ING_TACKON = re.compile(r", (?:highlighting|underscoring|reflecting|emphasi[sz]ing|ensuring|showcasing|"
                        r"contributing|fostering|signal(?:l)?ing|cementing|marking|paving)\b[^.]*\.", re.I)
SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9“\"‘(])")


def visible_text(raw: str, is_html: bool) -> tuple[str, int]:
    """Return reader-visible prose and the count of bold tags inside paragraphs."""
    if not is_html:
        body = raw.split("\n---\n", 1)[-1] if raw.startswith("---") else raw
        body = re.sub(r"!\[[^\]]*\]\([^)]*\)|\[([^\]]*)\]\([^)]*\)", r"\1", body)
        return body, len(re.findall(r"\*\*[^*]+\*\*", body))
    raw = re.sub(r"<(style|script)\b.*?</\1>", " ", raw, flags=re.S | re.I)
    bold = sum(len(re.findall(r"<(b|strong)>", p, re.I)) for p in re.findall(r"<p\b.*?</p>", raw, re.S | re.I))
    raw = re.sub(r"<(br|/p|/li|/h\d|/td|/tr|/aside|/figcaption)\b[^>]*>", "\n", raw, flags=re.I)
    text = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    return re.sub(r"[ \t]+", " ", text), bold


def abstract_triplets(text: str) -> list[str]:
    out = []
    for m in LIST.finditer(text):
        items = re.split(r",? (?:and|or) |, ", m.group(1).strip())
        if len(items) != 3:
            continue
        items[0] = items[0].split()[-1] if items[0].split() else ""   # lead-in words are not an item
        items[2] = " ".join(items[2].split()[:2])
        if all(i and len(i.split()) <= 2 and i[0].islower() and not re.search(r"\d", i) for i in items):
            out.append(", ".join(items))
    return out


def profile(text: str) -> dict[str, float]:
    words = text.split()
    n = max(len(words), 1)
    sents = [s for s in SENT_SPLIT.split(re.sub(r"\s+", " ", text)) if len(s.split()) > 2]
    lens = [len(s.split()) for s in sents] or [0]
    paras = [p for p in re.split(r"\n\s*\n|\n", text) if len(p.split()) > 15]
    return {
        "words": len(words),
        "sentence_mean": statistics.mean(lens),
        "sentence_sd": statistics.pstdev(lens),
        "short_sentence_share": sum(1 for x in lens if x <= 10) / len(lens),
        "words_per_paragraph": statistics.mean([len(p.split()) for p in paras]) if paras else 0,
        "em_dash_per_1000": text.count("—") / n * 1000,
        "first_person_per_1000": len(re.findall(r"\b(I|my|I’ve|I'm|I’m|I've)\b", text)) / n * 1000,
        "numbers_per_100": len(re.findall(r"\d", " ".join(re.findall(r"\S*\d\S*", text)))) and
                           len(re.findall(r"\S*\d\S*", text)) / n * 100,
        "rule_of_three_per_1000": len(abstract_triplets(text)) / n * 1000,
        "ing_tackon_per_1000": len(ING_TACKON.findall(text)) / n * 1000,
    }


def check(path: Path, cfg: dict) -> int:
    raw = path.read_text(encoding="utf-8")
    text, bold = visible_text(raw, path.suffix.lower() in {".html", ".htm"})
    p = profile(text)
    n = max(p["words"], 1)
    print(f"{path}: {p['words']} words")
    print("  style: " + ", ".join(f"{k}={v:.2f}" for k, v in p.items() if k != "words"))

    hits_total = 0
    neg = 0
    for group, pats in cfg["phrases"].items():
        found = []
        for pat in pats:
            for m in re.finditer(pat, text, re.I):
                ctx = text[max(m.start() - 50, 0): m.end() + 40].replace("\n", " ")
                near = text[max(m.start() - 20, 0): m.end() + 25]
                if any(re.search(a, near) for a in cfg.get("allow", [])):
                    continue
                found.append(f"'{m.group(0)}' … {ctx.strip()}")
        if group == "negative_parallelism":
            neg = len(found)
        hits_total += len(found)
        if found:
            print(f"  [{group}] {len(found)}")
            for f in found[:8]:
                print(f"     - {f}")

    lim = cfg["limits"]
    checks = {
        "em_dash_per_1000": p["em_dash_per_1000"],
        "rule_of_three_per_1000": p["rule_of_three_per_1000"],
        "negative_parallelism_per_1000": neg / n * 1000,
        "ing_tackon_per_1000": p["ing_tackon_per_1000"],
    }
    failed = [f"{k} {v:.2f} > {lim[k]}" for k, v in checks.items() if v > lim[k]]
    if bold > lim["bold_in_prose_max"]:
        failed.append(f"bold_in_prose {bold} > {lim['bold_in_prose_max']}")
    for m in abstract_triplets(text)[:6]:
        print(f"     rule-of-three? {m}")
    print(f"  phrase hits: {hits_total}; limits: {'FAIL ' + '; '.join(failed) if failed else 'all pass'}")
    return 1 if failed else 0


def barnard(year: str) -> None:
    rows = []
    for f in CORPUS.glob("*.md"):
        raw = f.read_text(encoding="utf-8", errors="replace")
        if "Michael Barnard" in raw[:600] and re.search(rf"^published: {year}", raw, re.M):
            rows.append(profile(visible_text(raw, False)[0]))
    print(f"Barnard {year}: {len(rows)} articles (medians)")
    for k in rows[0]:
        print(f"  {k}: {statistics.median(r[k] for r in rows):.2f}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("files", nargs="*", type=Path)
    ap.add_argument("--barnard", metavar="YEAR", help="profile Barnard's articles from YEAR")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    cfg = yaml.safe_load(PATTERNS.read_text(encoding="utf-8"))
    if args.barnard:
        barnard(args.barnard)
    rc = 0
    for f in args.files:
        rc |= check(f, cfg)
    sys.exit(rc)


if __name__ == "__main__":
    main()
