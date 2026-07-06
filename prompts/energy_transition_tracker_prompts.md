# Energy Transition Tracker — Master Prompt Set

This is the phase-by-phase prompt set used to design and build this
project with an LLM coding assistant (Claude). Each prompt is written to
be re-runnable on its own -- if you need to regenerate or substantially
extend a phase, paste the relevant prompt (plus current file contents,
if editing rather than starting fresh) into a coding assistant session.

These are **build-time / design-time** prompts (used once, or occasionally,
to produce code) -- distinct from the **runtime** prompts in the other
files in this `prompts/` folder, which are sent to the Anthropic API every
time the pipelines run.

---

## PROMPT 1.1 — Database Schema Design

```
Design a normalized SQLAlchemy ORM schema (SQLAlchemy 2.0 declarative
style, `Mapped`/`mapped_column`) for a database that tracks the global
energy transition across: power sector capacity/generation, fossil plant
retirements, EV sales/charging/policy, hard-to-decarbonize industrial
sectors (steel, cement, aluminum, fertilizer), aviation and shipping
emissions, agricultural emissions and ag-tech news, building codes and
efficiency programs, national/subnational climate policy, and both
structured publications and news articles with AI-generated summaries.

Requirements:
- Every numeric/time-series table has a natural-key UniqueConstraint
  suitable for dedup-on-insert.
- Include operational tables: data_runs (one row per pipeline execution,
  logging status/counts/duration/errors), data_quality_log, and
  gem_changes (diffs detected between pipeline runs against a live
  external tracker).
- JSON-shaped columns (tag lists, AI summaries, extracted facts) should be
  stored as Text and serialized/deserialized at the application layer so
  the schema works unmodified against SQLite, PostgreSQL, or BigQuery.
- Provide `get_engine()`, `init_db()`, and a context-managed
  `get_session()` that commits on success and rolls back on exception.

Output a single `database.py` file with inline comments explaining each
table's role and its natural key.
```

**Implementation:** `src/energy_tracker/database.py`
**Data dictionary:** `docs/data_dictionary/` (one markdown + yaml pair per table)

---

## PROMPT 2.1 — Pipeline Conventions & Shared Utilities

```
Before writing individual data pipelines, write a shared `base.py` that
every pipeline will import, providing:
1. A retry-with-exponential-backoff decorator (max 3 attempts by default),
   parameterized by which exceptions are retriable.
2. A `PipelineRun` context manager that times execution, logs
   start/end/record counts/errors to a `data_runs` table, and re-raises
   any exception after logging it as a failed run.
3. A `dedup_insert_dataframe(df, table_name, natural_key_columns, dry_run)`
   helper that reads existing natural keys from the target table, filters
   the incoming dataframe to only genuinely new rows, and appends via
   `to_sql(if_exists='append')` -- or, in dry-run mode, computes and logs
   the same without writing.
4. A `get_http_session()` helper returning a `requests.Session` with a
   descriptive User-Agent header set.

Every subsequent pipeline prompt (2.2 onward) assumes these utilities exist.
```

**Implementation:** `src/energy_tracker/pipelines/base.py`

---

## PROMPT 2.2 — Individual Source Pipelines

```
For each of the following data sources, write a pipeline module with a
`main()` function, `argparse` CLI (`--dry-run`, plus at least one relevant
filter flag), full error handling via the retry decorator from base.py,
and `data_runs` logging via the `PipelineRun` context manager:

1. EIA Open Data API -> electricity_capacity (generation by fuel type/state)
2. Our World in Data energy-data.csv -> electricity_capacity, computed_metrics
3. Global Energy Monitor plant trackers (local xlsx, no public API) ->
   fossil_plant_tracker, with change-detection into gem_changes
4. IEA Global EV Data Explorer + AFDC/NREL API -> ev_sales, ev_charging_infra
5. RSS aggregation across ~13 energy-transition news outlets -> news_articles,
   tagged via nlp/tagger.py and summarized via nlp/ai_summarizer.py
6. White paper / publication scraping (RMI, Ember, Carbon Tracker, DNV,
   Oxford Energy, PNNL, Sandia, NREL) -> publications, with PDF text
   extraction and AI summarization
7. Industrial sector emissions & tech tracker (steel, cement, aluminum,
   fertilizer) -> industrial_emissions, industrial_tech_tracker
8. Aviation & shipping emissions/SAF/alt-fuel tracking ->
   aviation_emissions, shipping_emissions
9. National/state/provincial policy tracking (Climate Watch, DSIRE) ->
   policy_tracker, ev_policy

For every source, note in a module docstring exactly which upstream API
route or file format is assumed, and how to re-verify it if the pipeline
starts silently returning zero rows (a very common failure mode for
government/NGO open-data APIs that change without notice).
```

**Implementation:** `src/energy_tracker/pipelines/*.py`

---

## PROMPT 3.1 — Data Quality Checks

```
Write a data_quality.py pipeline that runs a battery of automated checks
across all tables and logs results to data_quality_log with a severity
(error/warning/info):
- Null/missing critical fields (country, year, source) beyond a threshold
- Duplicate natural keys that slipped past dedup
- Out-of-range values (e.g. negative capacity, market share > 100%,
  years outside a sane bound)
- Referential checks (publication_facts.publication_id exists in
  publications)
- Freshness checks (has a pipeline not run successfully in longer than its
  expected cadence, per the project's pipeline schedule table)

Each check should be its own function so individual checks can be run or
disabled independently, and the module's main() should support
`--check <name>` to run just one.
```

**Implementation:** `src/energy_tracker/pipelines/data_quality.py`

---

## PROMPT 6.1 — NLP Tagging & Extraction

```
Write two NLP modules:
1. tagger.py -- fast, deterministic keyword-based sector and geography
   tagging, with the keyword lists stored in YAML reference files (not
   hardcoded in the module) so they're editable without a code change.
2. extractor.py -- spaCy NER for named entities (ORG, GPE, MONEY, PERCENT,
   DATE, NORP), a regex-based numeric fact extractor (capacity in GW/MW,
   emissions in Mt CO2e, percentages, dollar amounts) paired with the
   originating sentence for the publication_facts table, and an optional
   zero-shot transformers classifier as a fallback cross-check for
   ambiguous text the keyword tagger doesn't match.
```

**Implementation:** `src/energy_tracker/nlp/tagger.py`, `src/energy_tracker/nlp/extractor.py`

---

## PROMPT 6.2 — Anthropic API Summarization Patterns

```
Write ai_summarizer.py implementing three Anthropic API summarization
functions -- summarize_news_article(), summarize_publication(), and
generate_weekly_brief() -- following these conventions:
- Always use model "claude-sonnet-4-6"
- Always set max_tokens=1000
- Always prompt for JSON output only (no markdown fences, no commentary),
  loading the actual prompt text from a corresponding markdown file in
  prompts/ rather than hardcoding it in the module
- Always parse the response with json.loads(), catching
  json.JSONDecodeError and logging the raw response for debugging rather
  than crashing the pipeline
- Always rate-limit to at least 1 request/second between calls
- Wrap the API call itself in the shared retry-with-backoff decorator

Each function should validate the parsed JSON against a pydantic model
matching the schema documented in its prompt file, so a schema drift in
the model's output fails loudly and specifically rather than corrupting
downstream data silently.
```

**Implementation:** `src/energy_tracker/nlp/ai_summarizer.py`
**Prompt templates:** `prompts/news_summary_prompt.md`, `prompts/publication_summary_prompt.md`, `prompts/weekly_brief_prompt.md`

---

## PROMPT 7.1 — Visualization Conventions

```
Write charts.py with 12 Plotly chart functions covering: renewable
capacity growth by technology, fossil plant retirement timeline, EV sales
share trend, EV charging infrastructure growth, industrial sector
emissions intensity, industrial decarbonization tech pipeline (by status),
aviation SAF uptake, shipping fuel mix transition, agriculture emissions
by source, building code adoption timeline, policy tracker status
breakdown, and a cross-sector milestone timeline.

Conventions:
- Every function queries only the table(s) it needs via a passed-in
  SQLAlchemy engine or a pandas DataFrame, and returns a
  plotly.graph_objects.Figure (never calls .show() itself).
- Use this exact color mapping for any series that represents one of
  these technologies, everywhere in the project: Solar #F4A460 · Wind
  #4682B4 · Nuclear #9370DB · Hydro #20B2AA · Coal #2F4F4F · Gas #778899 ·
  Battery #32CD32 · EV #00CED1 · Hydrogen #FF6347 · Biomass #8FBC8F
- Handle empty query results by returning a figure with a centered
  annotation ("No data available for the selected filters") rather than
  raising an exception -- dashboards must never crash on sparse data.

Then write dashboard.py that assembles a subset of these charts plus
summary KPI cards into a single self-contained HTML file, and reports.py
that renders a simpler "scorecard" view (a small number of headline
numbers per sector) suitable for embedding in the weekly brief email.
```

**Implementation:** `src/energy_tracker/viz/charts.py`, `viz/dashboard.py`, `viz/reports.py`

---

## PROMPT 8.1 — Scheduling & Orchestration

```
Write run_all.py using APScheduler (BlockingScheduler) that runs each
pipeline on the cadence in the project's pipeline schedule table (daily:
news + EIA + NLP batch + AI summarization batch; weekly: GEM + publications
+ EV + NLP-on-new-pubs + weekly brief; monthly: OWID + industrial + policy
+ dashboard export; quarterly: full 5-year historical refresh for all
numeric pipelines). Each scheduled job should be wrapped so that one
pipeline's failure is logged but does not prevent other scheduled jobs
from running. Provide a `--run-now <pipeline_name>` CLI flag for manually
triggering a single pipeline outside its normal schedule, useful for
backfills and debugging.
```

**Implementation:** `src/energy_tracker/scheduler/run_all.py`
