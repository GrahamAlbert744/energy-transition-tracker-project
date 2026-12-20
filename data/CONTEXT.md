# data/

As of 2026-12-19. Data files the pipeline reads and writes. Gitignored; it has no backup but this laptop.

**ccds role:** data/ (raw, interim, processed, external).

**Contents:**
- `raw/`: immutable pulls. `feeds/<end>_week.jsonl` (weekly feed items), `videos/` (YouTube
  feed items), `transcripts/` (captions plus `index.csv` with sector tags)
- `interim/`: rebuilt from raw. `storage_tracker.csv` lists every storage item seen so far
  with its technologies, stage and the numbers in its title and teaser
  (`scripts/2026-12-19_track_storage.py`)
