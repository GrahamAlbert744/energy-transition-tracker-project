"""Fetch article pages and save their readable text privately, for checking figures before writing.

Purpose: feed teasers are too short to check a number against. This fetches each page, keeps the
         paragraphs, headings, list items and table rows, and saves them to a gitignored folder.
         The text is for reading only: the newsletter is written in our own words with links.
Date:    2026-12-25
Inputs:  URLs on the command line, or --file with one URL per line.
Outputs: data/raw/articles/<slug>.txt (gitignored), and the first --words words of each on screen.
Run:     python scripts/2026-12-25_read_articles.py URL [URL ...] [--words 500]
Notes:   Pages that refuse automated requests are reported and skipped, never worked around.
"""

import argparse
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "articles"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; feed-reader)"}


def slug(url: str) -> str:
    """Turn a URL into a short file name."""
    return re.sub(r"[^a-z0-9]+", "-", url.split("//")[-1].lower()).strip("-")[:110]


def fetch(url: str) -> tuple[str, str]:
    """Return (url, text); the text starts with 'ERROR' when the page could not be read."""
    try:
        resp = requests.get(url, headers=HEADERS, timeout=(6, 12))
    except requests.RequestException as exc:
        return url, f"ERROR {type(exc).__name__}"
    if resp.status_code != 200:
        return url, f"ERROR HTTP {resp.status_code}"
    soup = BeautifulSoup(resp.content, "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "aside", "form", "header"]):
        tag.decompose()
    body = soup.find("article") or soup.find("main") or soup.body or soup
    parts = []
    for node in body.find_all(["h1", "h2", "h3", "p", "li", "tr"]):
        text = " ".join(node.get_text(" ", strip=True).split())
        if len(text) > 40 and text not in parts:
            parts.append(text)
    return url, "\n".join(parts) or "ERROR no readable text"


def main() -> None:
    """Fetch the pages in parallel, save them, and print the start of each."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("urls", nargs="*")
    parser.add_argument("--file", type=Path, help="text file with one URL per line")
    parser.add_argument("--words", type=int, default=500, help="words to print per article")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    urls = list(args.urls)
    if args.file:
        urls += [u.strip() for u in args.file.read_text(encoding="utf-8").splitlines() if u.strip()]
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=6) as pool:
        for url, text in pool.map(fetch, urls):
            print(f"\n##### {url}")
            if not text.startswith("ERROR"):
                (OUT / f"{slug(url)}.txt").write_text(f"{url}\n{text}\n", encoding="utf-8")
            print(" ".join(text.split(" ")[: args.words]))


if __name__ == "__main__":
    main()
