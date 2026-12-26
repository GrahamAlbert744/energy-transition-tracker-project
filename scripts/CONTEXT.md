# scripts/

As of 2026-12-25. Runnable entry points and saved one-off scripts.

**ccds role:** none (project addition; see standards/claude-context-layers.md §4).

**Contents:**
- Feeds: `2026-12-06_check_feeds.py` (test feeds), `2026-12-06_pull_week_items.py` (pull a week),
  `2026-12-06_show_teasers.py` (read pulled items)
- Barnard corpus: `2026-12-09_index_barnard_corpus.py`, `2026-12-09_read_barnard.py`,
  `2026-12-12_map_barnard_coverage.py` (sector tags, `docs/barnard_coverage.md`),
  `2026-12-12_fix_barnard_author_field.py` (one-off fix)
- Issue sections: `2026-12-09_render_verdicts.py` (verdicts table),
  `2026-12-12_render_pathway.py` (sector cards, with dissent; `--check`),
  `2026-12-19_track_storage.py` (Storage watch; keeps `data/interim/storage_tracker.csv`; `--list`)
- Review page: `2026-12-19_render_source_digest.py` ("Your sources" tabs; `--skeleton`, `--list "<tab>"`)
- Dashboard newsletter gate: `2026-12-20_check_newsletter.py <issue_dir>` (links in window, a source per block, AI check; `--name topics.yaml` for the topic tabs)
- Article reader: `2026-12-25_read_articles.py <url> ...` (saves readable text to private `data/raw/articles/`; reports refusals)
- Week lister: `2026-12-25_list_week.py --start --end [--source REGEX] [--match REGEX] [--teaser N] [--links]` (the pulled items by source; `*` marks links an earlier yaml already cites)
- `2026-12-06_pull_week_items.py` merges into an existing file for the same end date, so a shorter pull never drops items (2026-12-25)
- One-off topic edits: `2026-12-25_fix_topics_wording.py`, `2026-12-25_carry_over_topics.py`
- Issue link check: `2026-12-21_check_issue_links.py <page>` (every href opens; sites that refuse bots are listed to open by hand)
- Feed probe: `2026-12-20_probe_feeds.py <url> ...` (tests a feed, or finds one a site advertises, before it goes in `sources.yaml`)
- Issue gates: `2026-12-09_check_ai_patterns.py` (AI writing patterns),
  `2026-12-14_check_issue.py` (read-time stamp and layout v2 check)
- Video: `2026-12-12_resolve_youtube_channels.py`, `2026-12-12_fetch_youtube_feeds.py`,
  `2026-12-12_fetch_transcripts.py`
