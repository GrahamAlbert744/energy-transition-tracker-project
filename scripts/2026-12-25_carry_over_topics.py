"""One-off: carry the W51 industry and farm items not yet in topics.yaml over to the topic tabs.

Date: 2026-12-25. The dashboard drops newsletter sections that now have their own tab, so nothing
in them may be lost. Input/output: reports/issues/2026-W52/topics.yaml (edited in place).
Run: python scripts/2026-12-25_carry_over_topics.py
"""
from pathlib import Path

P = Path(__file__).resolve().parents[1] / "reports/issues/2026-W52/topics.yaml"
text = P.read_text(encoding="utf-8")


def sub(old: str, new: str) -> None:
    global text
    assert text.count(old) == 1, (text.count(old), old)
    text = text.replace(old, new)


# Outside link for the carbon-capture section
sub("  # Agriculture\n", """  - url: https://cleantechnica.com/2025/05/26/why-direct-air-capture-wont-replicate-the-solar-revolution/
    why: Barnard on carbon capture (Climeworks' measured tonnes).
  # Agriculture
""")
# Industry: recycling paragraph and a carbon-capture section, before the agriculture topic
sub("  # -------------------------------------------------------------- AGRICULTURE\n", """          - >-
            Recycling is starting to matter for metals. SPR is expanding US recovery of old solar panels
            ([PV Tech](https://www.pv-tech.org/bifacial-perovskite-spr-targets-us-solar-recycling-growth/)),
            and researchers are testing sunlight as the energy source for pulling metals out of
            e-waste, which is growing five times faster than recycling
            ([OilPrice](https://oilprice.com/Energy/Energy-General/Sunlight-Recycling-Trick-Could-Dent-Chinas-Metals-Grip.html)).
      - id: capture
        heading: Carbon capture
        paragraphs:
          - >-
            Work began in Decatur, Illinois, on a gas plant that will try to capture its CO2
            ([Canary Media](https://www.canarymedia.com/articles/carbon-capture/nations-first-carbon-capture-plant-backlash)).
            Exhaust from a gas plant is mostly nitrogen, so the CO2 is thin and costly to separate.
            Barnard backs capture only where the CO2 stream is nearly pure. His caution comes from
            results: Climeworks' flagship air-capture plant was rated at 40,000 tonnes a year and had
            taken in about 105 tonnes in total
            ([CleanTechnica](https://cleantechnica.com/2025/05/26/why-direct-air-capture-wont-replicate-the-solar-revolution/)).

  # -------------------------------------------------------------- AGRICULTURE
""")
# Agriculture: rice risk, plant breeding, and two funding items
sub("      - id: livestock\n", """      - id: crops
        heading: Crops and climate risk
        paragraphs:
          - >-
            El Niño could bring the first fall in rice output to last four seasons
            ([Heatmap](https://heatmap.news/am/rice-price-g20)). AgFunderNews lists 15 plant-breeding
            startups to watch in 2027, many using gene editing to speed up tougher varieties
            ([AgFunderNews](https://agfundernews.com/the-race-to-build-better-crops-15-plant-breeding-startups-to-watch-in-2027)).
      - id: livestock
""")
sub("""            The trade press calls it the industry's "prove-it phase\"""", """            Vivici plans to make dairy proteins by fermentation in India
            ([AgFunderNews](https://agfundernews.com/vivici-bets-on-india-to-scale-precision-fermented-dairy-proteins)).
            The trade press calls it the industry's "prove-it phase\"""")
sub("            AgFunderNews belongs to an agtech investor", """            The climate fund Planet A closed a second fund of $214 million
            ([AgFunderNews](https://agfundernews.com/agrifood-signals-planet-a-closes-214m-second-fund-gas-fermentation-gets-80m-boost)).
            AgFunderNews belongs to an agtech investor""")
P.write_text(text, encoding="utf-8")
print("edited", P.name)
