# Contributing

Thanks for helping extend the Energy Transition Tracker. This project has
fairly strict conventions (see `docs/architecture.md` for the reasoning) --
please follow them so new pipelines/charts are consistent with the rest of
the codebase.

## Adding a new pipeline

1. Confirm which table(s) it feeds -- check `docs/data_dictionary/schema.yaml`
   first; extend the schema in `database.py` (+ `schema.yaml` +
   `docs/data_dictionary/README.md`) if no existing table fits.
2. Identify the API endpoint or bulk-download URL. If you're not certain the
   endpoint is stable, say so in the module docstring and note how to
   re-verify it (see any existing pipeline's docstring for the pattern).
3. Build on `pipelines/base.py`: `PipelineRun` for data_runs logging,
   `dedup_insert_dataframe` for inserts, `retry_with_backoff` for HTTP calls,
   `get_http_session` for a session with the project's User-Agent.
4. Include a `main()` with `argparse`, at minimum `--dry-run`,
   `--years-back`, and one filter flag.
5. Add the source to `docs/data_sources.md`'s table.
6. Add the pipeline to the right cadence in `scheduler/run_all.py` and
   `docs/pipeline_schedule.md`.
7. Add tests (see `tests/test_pipelines_base.py` for the pattern -- test the
   transform/normalize function with a small synthetic DataFrame, not the
   live network call).

## Adding a new chart

1. Add the function to `viz/charts.py`, following the existing pattern:
   query via `_query()`, return a `plotly.graph_objects.Figure`, use
   `_empty_figure()` for the no-data case, pull colors from
   `references/color_scheme.yaml` via `_load_colors()`.
2. Add it to `DASHBOARD_LAYOUT` in `viz/dashboard.py` if it belongs in the
   default dashboard.

## Adding/editing a prompt

All prompts live in `prompts/*.md` as a fenced code block -- see
`prompts/README.md`. Never hardcode prompt text in Python. If you change a
prompt's expected JSON shape, update the matching `pydantic` schema in
`nlp/ai_summarizer.py` in the same change.

## Code style

- Type hints on all function signatures; one-line docstring minimum
- `loguru` for logging, never bare `print()` (CLI summary output excepted)
- Constants (base URLs, table names, enum-like dicts) at the top of the file
- `black` for formatting, `ruff` for linting -- `make fmt && make lint`
  before opening a PR
- Run `make test` before opening a PR; add tests for new pure functions
  (transforms, checks) even if the pipeline's live API call isn't tested

## Commit / PR conventions

- Keep schema changes (`database.py`, `schema.yaml`,
  `docs/data_dictionary/README.md`) in the same commit -- they must never
  drift from each other.
- If you had to change a source's URL/endpoint because it moved, mention
  the old and new value in the PR description so reviewers can spot-check.
