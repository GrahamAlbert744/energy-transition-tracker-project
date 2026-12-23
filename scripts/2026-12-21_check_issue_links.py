"""Check that every link in an issue page opens.

Purpose: before an issue is published, confirm each href answers with a non-error status, so a
         reader never clicks a dead or mistyped link.
Date:    2026-12-21
Inputs:  an issue's index.html (or any HTML page).
Outputs: prints one line per failing link and a summary ("links: all open" when none fail).
         Some sites refuse automated requests (403/429); those are listed as "refused", not dead,
         and should be opened by hand once.
Run:     python scripts/2026-12-21_check_issue_links.py reports/issues/2026-W51/index.html
         python scripts/2026-12-21_check_issue_links.py <page> --skip youtube.com   (skip a host)
"""

from __future__ import annotations

import argparse
import html
import re
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HREF = re.compile(r'href="(https?://[^"]+)"')
HEADERS = {"User-Agent": "Mozilla/5.0 (transition-brief link check)"}


def status(url: str) -> tuple[str, int | str]:
    """Return (url, HTTP status or error name). Tries HEAD, then GET if HEAD is not allowed."""
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, headers=HEADERS, method=method)
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                return url, resp.status
        except urllib.error.HTTPError as err:
            if method == "HEAD" and err.code in (403, 404, 405, 429, 501):
                continue  # some servers reject HEAD only; retry with GET
            return url, err.code
        except (urllib.error.URLError, TimeoutError, OSError) as err:
            return url, type(err).__name__
    return url, "unknown"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("page", type=Path)
    ap.add_argument("--skip", action="append", default=[], help="host substring to skip")
    ap.add_argument("--dry-run", action="store_true", help="list the links without requesting them")
    args = ap.parse_args()

    urls = sorted({html.unescape(u) for u in HREF.findall(args.page.read_text(encoding="utf-8"))})
    # Font preconnect hosts are page plumbing, not links a reader clicks.
    skip = args.skip + ["fonts.googleapis.com", "fonts.gstatic.com"]
    urls = [u for u in urls if not any(s in u for s in skip)]
    print(f"{len(urls)} distinct links in {args.page}")
    if args.dry_run:
        print("\n".join(urls))
        return

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(status, urls))
    dead = [(u, s) for u, s in results if not (isinstance(s, int) and s < 400) and s not in (403, 429)]
    refused = [(u, s) for u, s in results if s in (403, 429)]
    for u, s in dead:
        print(f"  dead    {s}  {u}")
    for u, s in refused:
        print(f"  refused {s}  {u}")
    print("links: all open" if not dead else f"links: {len(dead)} dead",
          f"({len(refused)} refused automated requests; open those by hand)" if refused else "")


if __name__ == "__main__":
    main()
