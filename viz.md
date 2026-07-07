---
paths:
  - "src/energy_tracker/viz/**"
---

# Chart conventions

Colors are never hardcoded in a chart function — load them from
`references/color_scheme.yaml` via the module's `_load_colors()` helper.
Quick reference (canonical, but the YAML file is the source of truth):
Solar `#F4A460` · Wind `#4682B4` · Nuclear `#9370DB` · Hydro `#20B2AA` ·
Coal `#2F4F4F` · Gas `#778899` · Battery `#32CD32` · EV `#00CED1` ·
Hydrogen `#FF6347` · Biomass `#8FBC8F`.

If a chart needs a color concept the technology palette doesn't cover (e.g.
litigation stance, policy status), define a small local palette in that
chart's module with a comment explaining why it's separate — don't stretch
the technology colors to cover an unrelated concept.

Every chart function:
- Takes a SQLAlchemy engine (or a pre-built DataFrame) and queries only the
  table(s) it needs via `_query()`.
- Returns a `plotly.graph_objects.Figure` — never calls `.show()`.
- Uses `_empty_figure()` for empty query results (centered "No data available
  for the selected filters" annotation) instead of raising. Dashboards must
  never crash on sparse data.
- Gets added to `DASHBOARD_LAYOUT` in `viz/dashboard.py` if it belongs in the
  default dashboard, per `CONTRIBUTING.md`.
