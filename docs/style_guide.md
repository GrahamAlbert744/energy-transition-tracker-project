# Weekly brief style guide

Graham asked on 2026-12-09 for the brief to be written in Michael Barnard's style, to carry
his engineering and economic verdicts on which solutions work, and to avoid AI writing
patterns. This page is how we do that. The checker
(`scripts/2026-12-09_check_ai_patterns.py`) enforces the mechanical parts. It can't make a
sentence specific; only the writer can.

## Whose voice this is

The brief borrows Barnard's *method and register*. It doesn't borrow his identity.

- **No impersonation.** The brief is Graham's. Never sign it as Barnard, never write "I"
  as if Barnard were speaking, and never put words in his mouth. When the brief reports
  what he concluded, say so ("Barnard's model puts…") and link the article.
- **Own words only.** Summarize, don't quote. At most one short quote per issue, under 15
  words, in quotation marks with a link. Raw article text stays in gitignored `data/raw/`
  and in Graham OS.
- **His verdicts are his.** The "What works, what doesn't" table renders from
  `references/engineering_verdicts.yaml` and is labelled as Barnard's assessment. Where the
  brief takes its own position, it says so plainly.

## What Barnard's writing does

The rules below come from reading about 15 of his articles (2021–2026) and from measuring
all 258 of his 2026 CleanTechnica articles with the checker (`--barnard 2026`). Medians:

| Measure | Barnard 2026 | Target for the brief |
|---|---|---|
| Words per sentence | 16.8 | 15–19 |
| Share of sentences of 10 words or fewer | 29% | at least 25% |
| Words per paragraph | about 90 | 60–100 in prose sections |
| Em dashes per 1,000 words | 0 | 0, at most 1 |
| First-person words per 1,000 | 0.5 | 0 (see above) |
| Abstract three-item lists per 1,000 words | 1.8 | under 3 |

### How an argument is built
1. **Open on one dated, concrete fact with a number.** For example: a working hydrogen station
   offered at €246,000 drew zero bids. Don't open with a trend, a "landscape" or a
   question.
2. **Give the denominator early.** How big is this next to the problem it's sold for? A
   ferry route isn't shipping, and a pilot isn't a market.
3. **Draw the system boundary.** Name what the claim leaves out: production, conversion
   losses, compression, delivery, stations, utilization, maintenance, financing.
4. **Compare with the real alternative.** That's usually electrification or efficiency,
   not today's fossil system.
5. **Separate activity from performance.** MoUs, grants, pilots, orders and "firsts" are
   activity. Operating hours, utilization, delivered cost and repeat orders are
   performance.
6. **Concede what's true, then say where the case fails.** "The hardware works. The
   economics around it don't."
7. **End on the verdict, in one or two plain sentences.** No summary paragraph, no "in
   conclusion", no outlook section.

### Sentences and words
- Use "is" and "has". Write "X is the largest supplier", not "X serves as" or "X boasts".
- Give numbers with units, dates and the source: €28.1 million, 95 months, 2 GW, $70/kWh.
- Mix medium sentences with short verdict sentences ("Nobody bid.").
- Write prose paragraphs. Use bullets only for genuine lists, such as next week's watch
  items.
- Barnard's recurring nouns are fine in moderation: *denominator*, *system*, *boundary*,
  *utilization*, *delivered cost*, *evidence*. Don't use "useful" more than once per issue.
- **Headlines** make a claim, often as two short sentences, in sentence case: "Hydrogen
  trains get headlines. Battery trains get used."

### Where Barnard and the AI tells overlap
Barnard's signature contrast ("A fuel cell is not a hydrogen economy") has the same shape as
the AI "not X, but Y" tell. Keep it only when both halves name specific things, and use it
at most once per section. Never use it to set up a vague claim of significance.

## AI patterns to avoid

Full list: `references/ai_writing_patterns.yaml`, built from Wikipedia's "Signs of AI
writing" field guide and the Graham OS page `wiki/writing-style/avoiding-ai-writing-signs.md`.
The ones that matter most for this brief:

- **Puffery.** Avoid *stands as, testament, pivotal, crucial, marks a shift, reflects
  broader*, and "-ing" tails that claim significance (", highlighting…", ", underscoring…").
- **AI vocabulary.** Avoid *additionally, landscape, robust, leverage, delve, showcase,
  foster, enhance, quietly, seamless, game-changer*.
- **Vague attribution.** Avoid "experts say" and "industry reports"; name the source and
  link it.
- **Vague connection.** Avoid "associated with" and "in connection with"; say the actual
  relationship.
- **Hedging disclaimers.** Avoid "it is important to note" and "based on available
  information". If something is unknown, say what is unknown in one clause.
- **Rule of three.** Avoid triplets of abstract adjectives. Lists of named or counted things
  are fine.
- **Formatting.** No em dashes and no emoji. Use bold only for a section's lead word, not
  for emphasis in prose. Headings are sentence case.
- **Chat leakage.** Nothing addressed to the reader as an assistant would ("let me know",
  "here's a breakdown").

These are signs, not the problem. Swapping a word for a synonym fixes nothing if the
sentence is still vague. The fix is to say the specific thing.

## Issue layout (v2, from issue #2)

Graham asked on 2026-12-13 for the ten quick wins in
`reports/Energy transition newsletter benchmarks.md`. Each issue starts as a copy of
`reports/issues/_template/`, whose comments mark every slot. The issue keeps its long reference
sections, but now has a top layer that gives the week in about five minutes.

1. **Read time.** `scripts/2026-12-14_check_issue.py --stamp` writes the word count and minutes
   at 200 words a minute under the date line. Never type it by hand.
2. **Top five, ranked.** Exactly five items, most important first. Each stands on its own, with
   its number and a link. Someone who reads only this list should know what happened.
3. **Number of the week.** One figure, what it is measured against, why it matters, a link.
4. **Video and podcast claims carry a status.** A claim is a `Lead` until it is checked against
   its primary source. Then it is `Checked: holds`, `Checked: overstated` (right direction,
   wrong size or timing) or `Checked: wrong`, with the primary source linked. Video items on the
   sector cards show `Lead` automatically.
5. **One item format.** In "Also this week": label, bold outlet name, linked headline, one
   sentence in our words. Attribute claims ("the company says"). A study is headlined by its
   finding, not its topic.
6. **Every section opens with one label.** News (reported facts), Comment (one analyst's or
   channel's view: Barnard's week, the sector cards, the verdicts, video), Research (a study or
   dataset), Data (prices, tables), Calendar.
7. **Strongest dissent.** Sector cards name a credible analyst who disagrees on a specific point,
   from `dissent:` entries in `references/transition_pathway.yaml`. A card without one has none
   logged yet.
8. **Coming up.** Dated rows (YYYY-MM-DD) replace "Next week": earnings for the market table,
   auctions, policy deadlines, data releases, each with the card or hypothesis it tests.
9. **How this issue was made.** The footer says what software did and what a person did, and
   it has to stay true. Every number and every named person or organization in the prose links
   to a source; the layout check flags prose that has a number and no link.
10. **Market view stays apart.** Share prices sit in their own Data section. The engineering
    verdicts rate technologies, not companies' shares. No recommendation wording, even negated.

## Storage watch (from 2026-12-19)

Each issue lists the week's storage news by technology, with a development stage on every item
(lab, pilot, announced, commercial, or stage unclear). Write it up the Barnard way:
- A lab result is not a product. Give the cell's Wh/kg or cycle count next to what ships today.
- An order, tender or MoU is activity. Operating capacity and deliveries are performance.
- Put a GWh figure next to the market it sits in (China installed over 100 GWh of EV batteries
  in one month in late 2026).
- Numbers in the list are the publisher's or company's claims until checked.
- Sort the "unclassified" items by hand, and add a pattern to `references/storage_tracker.yaml`
  when the same kind of miss repeats.

## Dashboard Newsletter tab (from 2026-12-20)

A written week in the dashboard's second tab, from `reports/issues/<week>/newsletter.yaml`:
- Cite in the sentence: `([Outlet](url))` right after the claim it supports, never in a list at the end.
  Name the outlet, not "this article".
- When two outlets give different numbers, give both and say why they differ, with a primary source
  if one exists (the Fervo loan: $4.3B, or $4.8B with capitalized interest).
- Every company entry carries a stage: lab, simulation, pilot, funded, on sale, MoU, video claim.
- Video claims stay leads. Same voice rules and AI check as the issue.
- Industry and agriculture: say plainly when the heavy end (steel, cement, ammonia) had no news, and
  when items are funding rounds with no measured emissions cut. Close with Barnard's standing view
  and its dissent, linked, from `references/transition_pathway.yaml`.

## Dashboard topic tabs (from 2026-12-25)

One tab per topic from `reports/issues/<week>/topics.yaml`, same rules as the Newsletter tab, plus:
- Open with the number that sizes the topic, then say what works, what is still a test, and why.
- Set every storage claim against the lithium price, and every wave or tidal claim against offshore
  wind. Say whether a figure is metered, company-reported or a goal.
- A percentage gain needs its base: Eco Wave Power's +17.3% compared two storms at about 10 kW.
- Count signed orders as orders until the machine runs.

## Your sources digest (from 2026-12-19)

A review page for Graham, not part of the issue. Each tab gets a summary of what that writer or
channel covered, and one to three picks with a line on why each matters to the brief:
- Lead with the source's own numbers, attributed ("CnEVPost reports..."), and say when a tab is
  mostly press releases, shopping posts or one launch event.
- Video claims are leads: name what to check and where ("check CATL's own release").
- Tie a pick to the card or section it feeds (trucks card, Storage watch, number of the week).
- The same voice rules and AI-pattern check apply as for the issue.

## Before publishing an issue

```powershell
python scripts/2026-12-12_render_pathway.py --check
python scripts/2026-12-09_render_verdicts.py --check-links
python scripts/2026-12-12_render_pathway.py reports/issues/<week>/index.html --start <date> --end <date> --videos
python scripts/2026-12-09_render_verdicts.py reports/issues/<week>/index.html --start <date> --end <date>
python scripts/2026-12-19_track_storage.py reports/issues/<week>/index.html --start <date> --end <date> --videos
python scripts/2026-12-14_check_issue.py reports/issues/<week>/index.html --stamp
python scripts/2026-12-09_check_ai_patterns.py reports/issues/<week>/index.html
```

The layout check must say "layout: all pass" and the AI checker "limits: all pass". Then read each phrase hit by hand: keep it only if
the sentence is specific (a "rather than" that names two concrete options is fine). Finally
read the issue aloud once. Anything that sounds like a press release gets rewritten.
