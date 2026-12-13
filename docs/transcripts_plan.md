# Video and podcast transcripts: plan

Started 2026-12-12. Graham asked to pull transcripts from five YouTube channels, and later from
podcasts, to use in the weekly brief and to track the transition.

## What works today (standard library, nothing installed)

| Step | Script | Output |
|---|---|---|
| Resolve `@handles` to channel ids and test each feed | `scripts/2026-12-12_resolve_youtube_channels.py` | ids in `references/sources.yaml` under `video_channels` |
| Collect a week's videos (title, link, date, start of description) | `scripts/2026-12-12_fetch_youtube_feeds.py --start … --end …` | `data/raw/videos/<end>_videos.jsonl` (private) |
| Tag videos to pathway sectors next to the news | `scripts/2026-12-12_render_pathway.py … --videos` | the "This week" line on each sector card |

All five channel feeds work. Each feed holds only the 15 newest videos. Engineering with Rosie,
Just Have a Think and Undecided post a few a week, so one weekly run covers them. The Electric
Viking and Energi Media post about 15 a week, so their feeds cover only about five days. Fix:
run the fetcher daily, or backfill older videos with yt-dlp (below).

## Transcripts (working since 2026-12-12)

Graham approved `youtube-transcript-api` 1.2.6 on 2026-12-12 (installed in the global Python
3.14, pinned in `requirements.txt`).
`scripts/2026-12-12_fetch_transcripts.py --start … --end …` saves the captions for every video
in `data/raw/videos/` and writes `data/raw/transcripts/index.csv`. That file holds date,
channel, title, url, word count and sector hit counts. `--retag` rebuilds the index after the
sector patterns change.

First run: 41 of 41 videos from 29 November to 13 December had English captions (auto-generated).
Notes from it:
- The feeds include Shorts. Most of Engineering with Rosie's and some of Undecided's items are
  150 to 300 words long.
- Sector tags come from keyword counts across the whole transcript (at least 4 hits, a title
  match counts 3). They over-tag where a word has a second meaning. For example, a desalination
  video tagged "deep-sea shipping" from deep-sea water intakes. Read the index by eye before
  using the tags.
- 7 transcripts matched no sector, mostly politics.

## Options considered for the transcript step

The table below records the choice that was made.

| Tool | What it does | Licence | Trade-off |
|---|---|---|---|
| `youtube-transcript-api` (recommended) | Downloads a video's existing captions, including auto-captions, as timed text | MIT | Small, no key, no video download. YouTube can rate-limit it if run on hundreds of videos at once. |
| `yt-dlp` | Downloads captions with `--write-auto-subs --skip-download`; can also list a channel's full back catalogue | Unlicense | Bigger and updated often. Also solves the backfill for the two high-volume channels. |

Transcripts sit under the gitignored `data/raw/`, so they are never committed. yt-dlp is still
the route if the two high-volume channels need older videos backfilled.

## Podcasts

Candidates are listed in `references/sources.yaml` under `podcasts`. The transcript routes, from
easiest:
1. Shows that publish their own transcripts (Volts does). A fetcher reads the episode page.
2. Shows that are also on YouTube. The same caption route as above.
3. Spotify's read-along transcripts through Graham OS `spotify-transcript/`. It signs in with
   Graham's own Spotify `sp_dc` cookie. That is Graham's call to make: it uses an undocumented
   endpoint.
4. Local speech-to-text (Whisper) on the audio. It needs a model download and a lot of compute,
   so it's a last resort.

Graham OS `PODCAST-INGEST-SPEC.md` assumes a `fetch_transcript` connector that doesn't exist. Routes 1–3
replace it.

## How transcripts are used in the brief

- **Evidence weight.** Each channel has a `weight` in `sources.yaml` (high, medium or low). A
  video claim never goes into the brief as a fact on the channel's word alone. Numbers are
  checked against the primary source the video cites, or against Barnard's articles and the
  data sources. Barnard's five red-flag screens apply to video claims too: denominator,
  performance against activity, boundary, the alternative, and asset timing.
- **Copyright.** Raw transcripts stay private. The brief carries our own summaries with a link
  to the video, and a timestamp where useful. At most one short quote per issue.
- **Tracking.** Each tagged video counts toward the sector's weekly signal. A planned
  "On video" block lists the week's videos per sector, with one line on what each claims and
  whether it holds up against the pathway in `references/transition_pathway.yaml`.
