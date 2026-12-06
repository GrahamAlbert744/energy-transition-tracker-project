# Energy Transition Tracker

## Purpose card
- **Status:** archive (2026-12-06). The code described below was never pushed and is
  lost; only the plans, prompts and tagging rules (`references/*.yaml`) survive.
- **What's still useful:** the sector and geography tagging rules and the source list,
  for the litigation tracker or a future EV/renewables brief.
- Everything below this card describes the original plan, not working code.

An AI-powered, open-source database system that monitors the global energy
transition across **every major sector** -- power, road transport,
hard-to-decarbonize industry, aviation & shipping, agriculture, the built
environment, and policy & legislation -- using automated data pipelines,
NLP, and Anthropic-powered summarization.

Everything needed to reproduce the project's data and outputs from scratch
lives in this repository: every pipeline, every prompt sent to an LLM,
every chart, and every table's schema documentation.

## What this project does

- **Ingests** from 15+ open data sources (EIA, IEA, Global Energy Monitor,
  Our World in Data, IRENA, AFDC/NREL, Climate Watch, EDGAR, DSIRE, and
  more) plus 13 RSS news feeds and 8 research publishers, into a 23-table
  relational schema (SQLite for local dev; swap in Postgres or BigQuery via
  one `.env` variable).
- **Tags and extracts** sector/geography keywords, named entities, and
  quantitative facts from every article and publication.
- **Summarizes** news, publications, and a weekly digest using Claude,
  with every prompt kept in version-controlled markdown files under
  `prompts/`.
- **Visualizes** the result as 13 Plotly charts, an assembled HTML
  dashboard, and a markdown scorecard report.
- **Checks its own data quality** automatically after every batch (null
  rates, out-of-range values, stale pipelines, orphaned foreign keys).

## Project layout

This project follows the
[Cookiecutter Data Science](https://cookiecutter-data-science.drivendata.org/using-the-template/)
conventions (`src/` layout, `data/{raw,interim,processed,external}`,
`docs/`, `notebooks/`, `references/`, `reports/`).

```
energy-transition-tracker-project/
├── src/energy_tracker/
│   ├── config.py               # settings loaded from .env
│   ├── database.py             # SQLAlchemy models -- all 23 tables
│   ├── pipelines/               # 10 ingestion pipelines + data_quality.py
│   ├── nlp/                     # tagging, entity/fact extraction, AI summarization
│   ├── viz/                     # 13 Plotly charts, HTML dashboard, markdown scorecard
│   └── scheduler/                # APScheduler orchestration (daily/weekly/monthly/quarterly)
├── prompts/                     # every LLM prompt used anywhere in this project
├── references/                  # sector/geography tagging rules, color scheme (YAML)
├── docs/
│   ├── data_dictionary/          # schema.yaml (machine-readable) + README.md (prose)
│   ├── architecture.md
│   ├── data_sources.md
│   ├── pipeline_schedule.md
│   └── setup_guide.md
├── notebooks/exploration.ipynb
├── tests/                        # pytest suite, isolated temp SQLite per test
├── data/{raw,interim,processed,external}/   # git-ignored except .gitkeep
├── reports/figures/, models/, outputs/       # git-ignored generated artifacts
├── requirements.txt / pyproject.toml
├── .env.example
└── Makefile
```

## Quickstart

```bash
git clone https://github.com/GrahamAlbert744/energy-transition-tracker-project.git
cd energy-transition-tracker-project
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # fill in whichever API keys you have
python -m energy_tracker.database                      # create tables
python -m energy_tracker.pipelines.owid_pipeline --years-back 2   # needs no API key
python -m energy_tracker.viz.dashboard                  # -> outputs/dashboard_<date>.html
pytest                                                    # run the test suite
```

Full walkthrough, including which `.env` keys unlock which pipelines:
[`docs/setup_guide.md`](docs/setup_guide.md).

## Documentation index

| Doc | What's in it |
|---|---|
| [`docs/architecture.md`](docs/architecture.md) | System diagram and the design decisions behind it |
| [`docs/data_sources.md`](docs/data_sources.md) | Every external source, which pipeline uses it, key requirements, known caveats |
| [`docs/data_dictionary/README.md`](docs/data_dictionary/README.md) + [`schema.yaml`](docs/data_dictionary/schema.yaml) | Every table, column, type, and enum |
| [`docs/pipeline_schedule.md`](docs/pipeline_schedule.md) | Daily/weekly/monthly/quarterly cadence and how to run it |
| [`docs/setup_guide.md`](docs/setup_guide.md) | Step-by-step local setup, `.env` reference, troubleshooting |
| [`prompts/README.md`](prompts/README.md) | Every LLM prompt used in this project, and how they're loaded at runtime |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Conventions for adding a pipeline, chart, or prompt |

## Data sources at a glance

EIA · IEA · Global Energy Monitor · Our World in Data · IRENA · AFDC/NREL ·
Climate Watch · EDGAR · FAOSTAT · World Steel Association · DSIRE · EPA
FLIGHT · OpenEI · ICCT · IMO GHG Study, plus 13 RSS news feeds
(CleanTechnica, Canary Media, Electrek, CNEVPost, CarNewsChina, Recharge
News, PV Magazine US/International, Offshore Energy Biz, AgFunder News,
Carbon Tracker, Ember Energy) and 8 research publishers (RMI, Ember,
Carbon Tracker, DNV, Oxford Energy Institute, PNNL, Sandia, NREL).

**A note on API stability:** several of these sources (IEA's free tier,
GEM's plant trackers, EDGAR's bulk files, ICCT/IMO report data) don't have
a permanently stable API contract -- they're distributed as versioned bulk
downloads or undocumented CSV exports that change shape periodically.
Every pipeline's module docstring names its specific known-fragile point
and how to re-verify it; see [`docs/data_sources.md`](docs/data_sources.md)
for the full picture before you rely on this in production.

## Tech stack

Python 3.11+ · SQLAlchemy (SQLite dev / Postgres or BigQuery prod) ·
pandas · requests/httpx/BeautifulSoup4/feedparser · spaCy/transformers ·
Anthropic API (`claude-sonnet-4-6`) · Plotly · APScheduler · pydantic ·
loguru · pytest

## License

[MIT](LICENSE)
