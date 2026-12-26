# Energy Transition Tracker

AI-powered, open-source system tracking the global energy transition across
power, transport, hard-to-decarbonize industry, aviation/shipping, agriculture,
built environment, and policy/litigation — via automated pipelines, NLP, and
Claude-based summarization.

## Orientation (read these before writing code, don't re-derive from scratch)
- `README.md` — project overview, directory layout, quickstart
- `docs/architecture.md` — system design and the reasoning behind it
- `docs/data_dictionary/schema.yaml` + `README.md` — every table, column, enum
- `docs/data_sources.md` — every external source, which pipeline uses it, known caveats
- `docs/pipeline_schedule.md` — daily/weekly/monthly/quarterly cadence
- `prompts/README.md` — every LLM prompt used anywhere, and how it's loaded at runtime
- `CONTRIBUTING.md` — conventions for adding a pipeline, chart, or prompt

## Stack
Python 3.11+ · SQLAlchemy (SQLite dev / Postgres+BigQuery prod) · pandas ·
requests/httpx/BeautifulSoup4/feedparser · spaCy/transformers · Anthropic API
(`claude-sonnet-4-6`) · Plotly · APScheduler · pydantic · loguru · pytest

## Environment
Plain venv, no conda. `python -m venv .venv`, then activate with
`.venv\Scripts\Activate.ps1` (PowerShell) — no `environment.yml`/conda config
in this repo. Install with `pip install -r requirements.txt`.

## Non-negotiable rules
- **Never hardcode an LLM prompt in Python.** Prompt text lives in `prompts/*.md`
  as a fenced code block; code loads it at runtime. If you change a prompt's
  JSON schema, update the matching pydantic model in the same commit.
- **Never hardcode tagging keywords, entity lists, or color values in Python.**
  They live in `references/*.yaml`; code loads them at import time.
- **Sources and authors** for the weekly brief live in `references/sources.yaml` (Graham's
  list, 2026-12-06, with priority, access and an author watchlist). Re-test feeds with
  `python scripts/2026-12-06_check_feeds.py`. Never hardcode a feed URL in code.
- **Weekly issue:** `python scripts/2026-12-06_pull_week_items.py --days 8 --end <date>` pulls
  the week's items to gitignored `data/raw/feeds/` (raw text stays private), and
  `scripts/2026-12-06_show_teasers.py "<regex>"` reads them. Issues live at
  `reports/issues/<YYYY-Www>/index.html`, written in our own words with links, and are published as
  private Artifacts. From issue #2, start from `reports/issues/_template/` (layout v2: ranked top
  five, number of the week, News/Comment labels, claim status, dissent, dated "Coming up") and gate
  with `scripts/2026-12-14_check_issue.py --stamp` (must say "layout: all pass") and
  `scripts/2026-12-21_check_issue_links.py` (must say "links: all open"). Issue #2 (2026-W51) is
  Artifact https://claude.ai/artifact/5BH4pfoH9fTTx6HvQBecSu. Layout rules:
  `docs/style_guide.md` "Issue layout".
- **Storage watch (Graham, 2026-12-19):** track vehicle lithium, sodium-ion, grid and home batteries,
  redox flow, heat batteries, other long-duration storage, solid-state and high-energy cells for
  aviation, plus battery makers. Technologies, stages and number patterns live in
  `references/storage_tracker.yaml`; `scripts/2026-12-19_track_storage.py` tags the pulled feeds
  (New Atlas, SciTechDaily and Interesting Engineering were added for this) into gitignored
  `data/interim/storage_tracker.csv` and renders each issue's Storage watch. Use `--list` to tune
  patterns by eye. A lab result is never written up as a product.
- **Your sources digest (Graham, 2026-12-19):** a weekly review page, separate from the issue, with
  one tab per favorite author, outlet or channel (list and order in `sources.yaml` `digest`).
  Write each tab's summary and picks in `reports/issues/<week>/digest_notes.yaml` (`--skeleton`
  prints an outline, `--list "<tab>"` the items), then render `sources.html` with
  `scripts/2026-12-19_render_source_digest.py` and run the AI-pattern check on it. Kept as the
  private Artifact https://claude.ai/artifact/VZwnYMvt46SshtTzLFNJed (republish weekly).
- **Dashboard Newsletter tab (Graham, 2026-12-20):** each week write `reports/issues/<week>/newsletter.yaml`
  (lede; From your authors, Energy and power, The transition across sectors, Industry
  decarbonization, Agriculture decarbonization (AgFunderNews, added 2026-12-20), New companies with
  a stage on each). Industry and agriculture close with Barnard's standing view from
  `transition_pathway.yaml`. A new feed only reaches the weekly pull after
  `scripts/2026-12-06_check_feeds.py` rewrites the feed-check CSV; probe candidates first with
  `scripts/2026-12-20_probe_feeds.py <url>`. Every claim carries an inline `[outlet](url)` link to a pulled item in the window,
  or one listed under `outside_links` with a reason. Gate with `scripts/2026-12-20_check_newsletter.py
  reports/issues/<week>` (must say "links: all pass" and "limits: all pass"), then rebuild the sister
  dashboard (it reads the newest newsletter.yaml), copy its `index.html` to gitignored
  `data/interim/dashboard_index.html` and update Artifact https://claude.ai/artifact/KUE1mPdg8edkEAGuv2mupG.
- **Dashboard topic tabs (Graham, 2026-12-25):** Storage (LDES deep dive), Offshore wind & ocean,
  Industry, and Farming & agtech live in `reports/issues/<week>/topics.yaml` (own window; the newest
  file is used). Gate with `scripts/2026-12-20_check_newsletter.py reports/issues/<week> --name topics.yaml`,
  then rebuild and update the same dashboard Artifact as the Newsletter tab. A newsletter section whose
  id matches a topic id is replaced by a link to that tab, so carry its items over. Read a page before
  citing its numbers: `scripts/2026-12-25_read_articles.py <url> ...`, one page at a time per site.
- **Voice and verdicts (Graham, 2026-12-09):** issues are written in Michael Barnard's analytical
  style (denominator first, whole-system boundary, real alternative, activity vs performance)
  without impersonating him, and with no AI writing patterns. Read `docs/style_guide.md` before
  drafting. The "What works, what doesn't" section renders from `references/engineering_verdicts.yaml`
  (Barnard's calls, linked) via `scripts/2026-12-09_render_verdicts.py`; run `--check-links` after
  adding a source. Gate every issue with `scripts/2026-12-09_check_ai_patterns.py` (must say
  "limits: all pass"; phrase lists live in `references/ai_writing_patterns.yaml`). Barnard's corpus
  (1,213 articles to 2026-12-12; WordPress author id 40) is in Graham OS `raw/cleantech/`; index it with
  `scripts/2026-12-09_index_barnard_corpus.py` and read with `scripts/2026-12-09_read_barnard.py`
  (`--sector <key> --since <date>` reads the newest articles in a sector).
- **Sector by sector (Graham, 2026-12-12):** each issue carries "The transition, sector by sector":
  Barnard's pathway for power, every transport mode (cars, trucks, transit, rail, inland and
  short-sea, deep-sea, aviation), industry, buildings and fuels. Positions and numbers live in
  `references/transition_pathway.yaml`; sectors and tagging patterns in
  `references/transition_sectors.yaml`. Run `scripts/2026-12-12_render_pathway.py --check` (every
  number must appear in the linked article), then render with `--start/--end` (add `--videos` once
  video items exist). Refresh `docs/barnard_coverage.md` with `scripts/2026-12-12_map_barnard_coverage.py`
  after each backfill. When he changes a view, edit the yaml entry and note it.
- **Video and podcast intake (2026-12-12):** channels in `references/sources.yaml` `video_channels`;
  `scripts/2026-12-12_fetch_youtube_feeds.py` collects a week's videos into private
  `data/raw/videos/`; `scripts/2026-12-12_fetch_transcripts.py` saves their captions to private
  `data/raw/transcripts/` and tags sectors in `index.csv` (youtube-transcript-api, approved
  2026-12-12). Electric Viking and Energi Media post ~15 videos a week, so fetch their feeds at
  least every 5 days. See `docs/transcripts_plan.md`.
  A video claim is a lead, never a fact, until checked against its primary source.
- **Schema changes** (`database.py`, `schema.yaml`, `docs/data_dictionary/README.md`)
  land in the same commit — they must never drift from each other.
- **Every pipeline** gets `main()` + argparse (`--dry-run` at minimum), dedups
  on a documented natural key, and logs to `data_runs` via `PipelineRun`.
- Run `make fmt && make lint && make test` before considering any change done.

## Where the detailed conventions live
Topic-specific rules auto-load when you're working in the matching directory —
see `.claude/rules/`. Don't ask me to re-read this file for chart colors or
tagging keywords; check the scoped rule file instead, since those are kept in
sync with `references/*.yaml` and won't drift the way a duplicated table here would.

## Recovery note (2026-11-28)
This copy was re-cloned from GitHub after the original local folder
(`Documents\Data_Projects\energy-transition-tracker-project`) was lost. Only what was
committed survived: README, prompts, references, rules, packaging files. **`src/`,
`tests/`, `docs/`, `notebooks/` and `.github/` were never committed and are gone** —
the docs above describe code that is not in this repo. Rebuild before relying on them.
The CourtListener litigation work continues in `../Revised-Energy-Transition-Revised`.
