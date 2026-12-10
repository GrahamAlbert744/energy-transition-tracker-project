# energy-transition-tracker-project: context

As of 2026-12-09. The FLAGSHIP: the Friday EV & renewables brief, published as an Artifact and archived in an OKF wiki.

Question, hypotheses and status are on the **Purpose card** in `README.md`. Rules are in `CLAUDE.md`.

**Data flow:** RSS feeds (`references/sources.yaml`) → `scripts/` pulls into `data/raw/feeds/` → tagging → `prompts/weekly_brief_prompt.md` → `reports/issues/`

**Folder map** (each main folder has its own `CLAUDE.md` rules and `CONTEXT.md`):
- `data/`: data (gitignored)
- `docs/`: documentation
- `prompts/`: versioned prompt library
- `references/`: dictionaries and source catalogs
- `reports/`: generated outputs
- `scripts/`: entry points and dated one-offs
- `.claude/`: Claude Code rules, skills, agents and hooks (context layer 4)

Layout standard: `../standards/claude-context-layers.md` (ccds v2 with context overrides).
