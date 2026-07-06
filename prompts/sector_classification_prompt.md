# Sector Classification Fallback Prompt

**Used by:** `nlp.tagger` (optional AI cross-check when keyword matching in
`references/sector_tagging_rules.yaml` finds zero tags for a piece of text
that is clearly energy-transition-relevant)
**Model:** `claude-sonnet-4-6` · **max_tokens:** 1000 · **Output:** JSON only

```
You are classifying a short piece of text against a fixed sector taxonomy
for an energy-transition tracking database. Respond with ONLY a JSON
object -- no markdown fences, no commentary -- matching exactly this schema:

{{
  "sectors": ["<zero or more tags from this exact list: solar, wind,
              ev_transport, storage, hydrogen, steel, cement, aluminum,
              fertilizer, shipping, aviation, agriculture,
              built_environment, coal_exit, natural_gas, carbon_policy,
              nuclear, grid>"],
  "confidence": "<one of: high, medium, low>"
}}

Rules:
- Only include a tag if the text is substantively about that sector, not
  merely mentioning it in passing.
- Return an empty "sectors" list if nothing in the taxonomy applies -- do
  not force a match.

Text:
\"\"\"
{text}
\"\"\"
```
