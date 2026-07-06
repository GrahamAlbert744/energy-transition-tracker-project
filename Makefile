.PHONY: help install init-db test lint fmt dashboard scorecard \
        run-daily run-weekly run-monthly run-quarterly scheduler clean

help:
	@echo "Energy Transition Tracker -- make targets"
	@echo "  install         Install dependencies into the active environment"
	@echo "  init-db         Create all database tables (safe to re-run)"
	@echo "  test            Run the pytest suite"
	@echo "  lint            Run ruff over src/ and tests/"
	@echo "  fmt             Run black over src/ and tests/"
	@echo "  dashboard       Export the assembled HTML dashboard to outputs/"
	@echo "  scorecard       Export the markdown scorecard to outputs/"
	@echo "  run-daily       Run one round of the daily pipeline jobs"
	@echo "  run-weekly      Run one round of the weekly pipeline jobs"
	@echo "  run-monthly     Run one round of the monthly pipeline jobs"
	@echo "  run-quarterly   Run one round of the quarterly full-refresh jobs"
	@echo "  scheduler       Start the persistent APScheduler process"
	@echo "  clean           Remove __pycache__, .pytest_cache, build artifacts"

install:
	pip install -r requirements.txt

init-db:
	python -m energy_tracker.database

test:
	pytest -v

lint:
	ruff check src tests

fmt:
	black src tests

dashboard:
	python -m energy_tracker.viz.dashboard

scorecard:
	python -m energy_tracker.viz.reports

run-daily:
	python -m energy_tracker.scheduler.run_all --once daily

run-weekly:
	python -m energy_tracker.scheduler.run_all --once weekly

run-monthly:
	python -m energy_tracker.scheduler.run_all --once monthly

run-quarterly:
	python -m energy_tracker.scheduler.run_all --once quarterly

scheduler:
	python -m energy_tracker.scheduler.run_all

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache .ruff_cache .mypy_cache build dist *.egg-info
