---
paths:
  - "src/energy_tracker/pipelines/**"
  - "tests/test_pipelines*"
---

# Pipeline conventions

Every pipeline module imports shared utilities from `pipelines/base.py`:
`PipelineRun` (data_runs logging), `dedup_insert_dataframe` (natural-key dedup
+ insert), `retry_with_backoff` (max 3 attempts by default), `get_http_session`
(requests.Session with the project User-Agent).

Required shape for any new pipeline:
1. Module docstring naming the exact upstream API endpoint/file format assumed,
   and how to re-verify it if the pipeline starts silently returning zero rows.
2. `main()` with argparse: `--dry-run`, plus at least one filter flag
   (e.g. `--years-back`, `--entity`, `--days-back`).
3. All API/HTTP calls wrapped in `retry_with_backoff`.
4. All inserts go through `dedup_insert_dataframe` with an explicit
   `natural_key_columns` list — never a bare `to_sql` call.
5. Wrap the run body in `with PipelineRun(pipeline_name=...) as run:` so
   success/failure/record counts land in `data_runs` automatically.

Before writing a new pipeline: check `docs/data_dictionary/schema.yaml` for
an existing table that fits before adding a new one. If a new table is
genuinely needed, `database.py` + `schema.yaml` + the data dictionary README
change together in the same commit.

After writing a new pipeline: add it to `docs/data_sources.md`'s table, to
the correct cadence in `scheduler/run_all.py` and `docs/pipeline_schedule.md`,
and add a test against the transform/normalize function with a small
synthetic DataFrame — not the live network call (see `tests/test_pipelines_base.py`).
