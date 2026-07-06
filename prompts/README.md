# Prompts

This directory is the single source of truth for every prompt sent to an
LLM anywhere in this project. Code never hardcodes prompt text inline --
`nlp/ai_summarizer.py` loads these files at runtime and fills in the
`{placeholders}`. This keeps prompt engineering reviewable in diffs/PRs
independently of code changes, and means the exact prompt used to produce
any stored `ai_summary` is always reproducible from this folder.

## Runtime prompt templates (loaded by `nlp/ai_summarizer.py`)

| File | Used by | Feeds column(s) |
|---|---|---|
| `news_summary_prompt.md` | `summarize_news_article()` | `news_articles.ai_summary` |
| `publication_summary_prompt.md` | `summarize_publication()` | `publications.ai_summary`, `publications.key_findings_json` |
| `weekly_brief_prompt.md` | `generate_weekly_brief()` | `weekly_briefs.brief_text` |
| `sector_classification_prompt.md` | optional AI cross-check for `nlp/tagger.py` | `news_articles.sector_tags` (fallback path) |

All four templates:
- Instruct the model to return **JSON only** (no prose, no markdown fences).
- Are called with `model="claude-sonnet-4-6"` and `max_tokens=1000` per
  project convention (see `config.py`).
- Are rate-limited to at least 1 request/second in `ai_summarizer.py`.

## Historical build prompts

`energy_transition_tracker_prompts.md` is the phase-by-phase prompt set
originally used to design and scaffold this project (schema design,
pipeline conventions, AI summarization patterns, visualization
conventions). It's kept here for provenance/reproducibility -- if you
need to regenerate or extend a part of the system with an LLM coding
assistant, start from the relevant phase prompt in that file.

## Editing a runtime prompt

1. Edit the `.md` file directly -- treat the fenced code block inside it
   as the literal prompt text (including the JSON schema instructions).
2. Keep the `{placeholder}` names in sync with the `.format(...)` calls in
   `nlp/ai_summarizer.py`.
3. Because outputs are parsed with `json.loads()`, any prompt edit that
   changes the expected JSON shape must also update the corresponding
   `pydantic` schema in `nlp/ai_summarizer.py`.
