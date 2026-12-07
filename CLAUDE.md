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
  private Artifacts.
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
