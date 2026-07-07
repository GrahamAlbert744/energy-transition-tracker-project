---
paths:
  - "src/energy_tracker/nlp/**"
  - "prompts/**"
---

# NLP & AI summarization conventions

Sector/geography tagging is deterministic keyword matching — keywords live in
`references/sector_tagging_rules.yaml` and `references/geography_tags.yaml`,
loaded by `tagger.py` at import time. Never hardcode a keyword list in Python.
`extractor.py` handles spaCy NER and regex-based numeric fact extraction, with
an optional zero-shot classifier as a fallback for text the keyword tagger
doesn't confidently match.

Every Anthropic API call in `ai_summarizer.py` follows the same pattern:
- Model is always `claude-sonnet-4-6`, `max_tokens` is always 1000.
- Prompt text is loaded from the matching `prompts/*.md` file — never
  hardcoded inline. Each `.md` file stores its literal prompt as a single
  fenced code block.
- Response is parsed with `json.loads()`; catch `json.JSONDecodeError` and log
  the raw response rather than crashing the pipeline.
- Validate the parsed JSON against a pydantic model matching the prompt's
  documented schema, so schema drift fails loudly and specifically.
- Rate-limit to at least 1 request/second between calls.
- Wrap the API call itself in `retry_with_backoff`.

If you change a prompt's expected JSON shape, update the corresponding
pydantic model in `ai_summarizer.py` in the same change — see `prompts/README.md`
for the full file-to-function-to-table mapping.
