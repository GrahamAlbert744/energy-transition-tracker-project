# Energy-transition dashboards and data trackers: benchmarks for the sister dashboard

Research date: 2026-12-12. Scope: public dashboards and trackers that can serve as benchmarks for a personal open-data dashboard (v1 = 10 OWID charts; planned sources Ember, GEM GIPT, FMP, Electricity Maps, Cleanview, IEA renewables). Method: primary pages fetched where possible; IEA pages returned HTTP 403 to the fetcher, so IEA details come from search snippets of IEA pages and are flagged. Several notable 2026 context facts surfaced and matter for chart annotations: IEA and CREA/Carbon Brief both describe a 2026 energy/oil supply shock (a "Hormuz crisis") that is pushing EV and heat-pump sales up and oil demand down.

## What do the major dashboards and trackers offer in 2025-2026?

### Takeaway
The free, well-licensed backbone is Ember (electricity, EV sales, wind/solar capacity, Europe electrification; CC BY 4.0, API, twice-monthly updates), OWID (CC BY 4.0 GitHub/catalog CSVs, repackaging Ember and the Energy Institute), GEM (unit-level asset trackers under CC BY 4.0, download via form), Climate TRACE (monthly asset-level emissions, beta API) and ICCT (quarterly truck/bus monitors). Most of the rest (BNEF, Rho Motion/Benchmark, EHPA, Electricity Maps beyond the free tier, Grid Status beyond the free row allowance, Clean Investment Monitor database) either paywall the data or publish only headline numbers in press releases, which can still be hand-entered weekly.

### Cited Findings

**Ember (Electricity Data Explorer, API, other trackers)**
- Electricity Data Explorer covers "the latest electricity demand, generation, capacity and CO2 data by country"; 215 countries, yearly data for 91 countries covering 93% of demand, monthly data for 88 countries; "We update the data twice a month"; last updated 1 Dec 2026; "fully open and available for free under a CC BY 4.0 license" — [Ember Electricity Data Explorer](https://ember-energy.org/data/electricity-data-explorer/)
- Ember also runs: Europe Electrification Data Explorer (EU-27, Norway, UK: final energy consumption, heat pump and EV deployment, avoided fossil fuel use); EV Sales Data Tracker (monthly electric and combustion car sales for 59 countries, with EV oil displacement estimates); China Electricity Data Explorer (province-level generation and emissions); Wind and Solar Capacity Data Explorer (monthly installed capacity and month-on-month and year-to-date additions, 25 countries) — [Ember Electricity Data Explorer](https://ember-energy.org/data/electricity-data-explorer/)
- Ember API: three datasets (Yearly Electricity Data: generation, capacity, emissions, demand, 200+ geographies; Monthly Electricity Data: generation, emissions, demand, 88 areas; Monthly Wind and Solar Capacity Data, 25 countries). Requires a free API key obtained by email verification; docs at api.ember-energy.org/v1/docs; datasets showed "Last Updated: 20/03/2026" on the API page (the API landing page date may lag the explorer, which says 1 Dec 2026); site content under CC BY 4.0. Rate limits not stated on the page — [Ember API](https://ember-energy.org/data/api/)
- Ember Monthly EV Sales Data: monthly new car registrations by drivetrain for 56 countries plus EU and World (over 80% of global car sales, over 90% of global EV sales in 2025); two joinable CSVs (monthly EV sales; EV fleet and oil displacement); published 2-6 weeks after month end; CC BY 4.0; methodology dated 2026-10-07 — [Ember EV sales methodology PDF](https://ember-energy.org/app/uploads/2026/10/ev_sales_methodology_2026-10-07.pdf); [Ember Monthly EV Sales Data](https://ember-energy.org/data/monthly-ev-sales-data). (Country count: the explorer page says 59 countries, the dataset coverage says 56 countries; likely different vintages — check.)
- The EV tracker supports per-country deep links via a URL parameter (e.g. `?entity=Denmark`, `?entity=EU`) — [Ember EV Sales Data Tracker](https://ember-energy.org/data/ev-sales-tracker/?entity=EU)
- Secondary coverage of Ember's 14 Oct 2026 EV tracker launch: global BEV share 18% of new car sales in Jan-Aug 2026 (16% a year earlier); 49 of 56 countries have higher BEV share than the US; oil savings about 200 million barrels (~$20bn) Mar-Aug 2026 — [EV Infrastructure News](https://www.evinfrastructurenews.com/emobility/ember-us-falling-behind-in-global-race-to-ev-uptake) (secondary; verify against Ember)
- Ember grids work: tracks grid investment and planning; analysis of national grid development plans across 35 European countries — [Ember grids and interconnection](https://ember-energy.org/focus-areas/grids-and-interconnection); [Ember, Putting the mission in transmission](https://ember-energy.org/latest-insights/putting-the-mission-in-transmission-grids-for-europes-energy-transition/)

**Our World in Data (energy)**
- OWID energy dataset: primary energy, energy mix, electricity mix; sources are Energy Institute Statistical Review, US EIA, Ember yearly data, The Shift Dataportal; legacy CSV/XLSX/JSON release "no longer updated", new release at catalog.ourworldindata.org/energy/owid_energy/ with changed primary-energy methodology (not comparable with legacy); CC BY 4.0 (third-party data keeps original terms); latest changelog 2026-04-27 (Ember yearly update) — [OWID energy-data GitHub](https://github.com/owid/energy-data)
- Implication for v1: if v1 pulls the legacy owid-public CSV, it is frozen; switch to the catalog URL (see Inferences).

**Energy Institute Statistical Review of World Energy**
- 75th edition released 2 July 2026, data through 2025; free from energyinst.org/statistical-review; total energy supply exceeded 600 EJ in 2025 (+1.7%); emissions +1.1% to 41,000 Mt CO2 — [DieselNet](https://dieselnet.com/news/2026/07energyreview.php); [Energy Institute](https://www.energyinst.org/statistical-review)
- First-time data-centre figure: 788 TWh global data-centre electricity, 40% in the US — [KPMG summary](https://kpmg.com/xx/en/our-insights/esg/statistical-review-of-world-energy.html) (secondary)
- OWID republishes EI data (page updated 30 June 2026) — [OWID grapher](https://ourworldindata.org/grapher/energy-consumption-by-source-and-region)

**Global Energy Monitor (GEM)**
- Global Integrated Power Tracker (GIPT): thermal (coal, oil, gas, nuclear, geothermal, bioenergy) and renewables (solar, wind, hydro); unit-level capacity, status, ownership, fuel, start year, retirement date, geolocation; latest release September 2026; five summary tables as Google Sheets (capacity by technology and status, by region, country, Chinese province); related: Global Energy Transition Tracker, Global Energy Ownership Tracker — [GEM GIPT](https://globalenergymonitor.org/projects/global-integrated-power-tracker/)
- Licence: "all Global Energy Monitor tracker data are freely available under a Creative Commons Attribution 4.0 International Public License unless otherwise noted"; downloads gated by a request form — [GEM GIPT download page](https://globalenergymonitor.org/projects/global-integrated-power-tracker/download-data/); [GEM methane tracker download](https://globalenergymonitor.org/projects/global-methane-emitters-tracker/download-data/)
- Global Iron and Steel Tracker (GIST): 1,293 plants in 91 countries; 2026 "Pedal to the Metal" report (CC BY 4.0) — [GEM GIST](https://globalenergymonitor.org/projects/global-iron-steel-tracker); [Pedal to the Metal 2026 PDF](https://globalenergymonitor.org/sites/default/files/2026-05/Pedal%20to%20the%20Metal%202026.pdf)
- No GEM hydrogen tracker found in search; the IEA hydrogen database is the alternative (below).

**IEA (Global EV Data Explorer, Global EV Outlook 2026, TCEP, hydrogen database)** — IEA pages blocked automated fetch (HTTP 403); details from search snippets
- Global EV Data Explorer lets users "explore and download the full data behind the Global EV Outlook"; data product page lists "EV data by country" and "Global EV Policies" dated 20/05/2026, downloadable via Download.Stat Suite; the data product's citation says "Terms of Use for Non-CC Material", while GEVO report pages say CC BY 4.0 — licence conflict, check per file — [IEA Global EV Data Explorer](https://www.iea.org/data-and-statistics/data-tools/global-ev-data-explorer); [IEA GEVO 2026 data product](https://www.iea.org/data-and-statistics/data-product/global-ev-outlook-2026)
- IEA headline (2026): "Close to 30% of cars sold this year are set to be electric as countries and consumers respond to energy crisis" — [IEA news](https://www.iea.org/news/close-to-30-of-cars-sold-this-year-are-set-to-be-electric-as-countries-and-consumers-respond-to-energy-crisis)
- Hydrogen Production and Infrastructure Projects Database: free, listed under CC BY 4.0 (snippet only; page returned 403) — [IEA hydrogen projects database](https://www.iea.org/data-and-statistics/data-product/hydrogen-projects-database)
- Tracking Clean Energy Progress: IEA describes TCEP as assessing technologies and sectors and how they can get "on track"; I could not confirm a 2026 TCEP edition or its current ratings — [IEA TCEP event page](https://www.iea.org/events/tracking-clean-energy-progress) (Dec 2024 event; flag as possibly stale). IEA's COP28 goals tracker reports energy-intensity improvement under 2% in 2025 versus >4%/yr needed — [IEA tracking COP energy goals](https://www.iea.org/topics/tracking-cop-energy-goals)

**Clean Investment Monitor (Rhodium Group / MIT CEEPR, now with Bruegel)**
- Now global: facility-level clean-tech manufacturing capacity and investment and deployment of clean electricity and industrial decarbonization projects for every country, plus US (state and congressional district, retail purchases, federal spending, pipeline of unspent investment and jobs) and China tabs; partners Rhodium, MIT CEEPR, Bruegel — [Clean Investment Monitor](https://www.cleaninvestmentmonitor.org/)
- Latest: Q3 2026 Global Update (10 Dec 2026), US Q3 2026 Update (19 Nov 2026): US investment $59bn, -3% q/q and -22% y/y; global investment nearly $450bn, +3.3% q/q — [Clean Investment Monitor](https://www.cleaninvestmentmonitor.org/)
- Homepage does not state download terms or licence; quarterly database updates go to "subscribers" — [Clean Investment Monitor](https://www.cleaninvestmentmonitor.org/)

**Electricity Maps**
- Free tier: personal / non-commercial ("applications outside of their commercial workplace"); one zone; 50 requests/hour; carbon intensity and power breakdown (latest/history); no forecasts — [Electricity Maps free tier](https://electricitymaps.com/free-tier); [Home Assistant docs](https://www.home-assistant.io/components/sensor.co2signal/); [evcc docs](https://docs.evcc.io/en/tariffs/electricity-maps-free-api.md)
- Commercial pricing per signal, e.g. Electricity Mix real-time EUR 6,000/year; 14-day free trial — [Electricity Maps pricing](https://electricitymaps.com/pricing); [help centre](https://help.electricitymaps.com/en/articles/13169258-pricing-and-quotes). A third-party claim of a $49/mo tier is unverified — [GreenCalculus](https://greencalculus.com/developers/compare/electricity-maps/)

**Grid Status (US ISOs)**
- Hosted API free allowance reported at 500,000 rows/month, billed by rows returned; open-source `gridstatus` Python library pulls directly from ISO/RTO sources with no account — [apis.io profile](https://apis.io/plans/gridstatus/gridstatus-plans-pricing/); [Grid Status docs llms.txt](https://docs.gridstatus.io/llms.txt) (row figure from a third-party aggregator; verify on gridstatus.io/pricing)
- Editorial "records" pattern: Grid Status blog reported ERCOT broke solar, battery discharge, load and net-load records within two days at end of July 2026 — [Grid Status blog](https://blog.gridstatus.io/ercot-record-july-2026/); IEEFA reports ERCOT peak demand 91,089 MW on July 22 with record 11,980 MW battery discharge — [IEEFA](https://ieefa.org/resources/despite-record-summer-demand-solar-storage-kept-ercot-prices-low)

**Cleanview (US projects)**
- Free Project Explorer of operating and planned solar, wind, battery and data-center projects in every US state; California projects compiled from county permits, interconnection agreements, etc.; an API was announced — [Cleanview newsletter: Project Explorer](https://newsletter.cleanview.co/p/introducing-cleanviews-new-project); [Cleanview California](https://newsletter.cleanview.co/p/a-new-way-to-track-california-clean); [Cleanview API announcement](https://newsletter.cleanview.co/p/announcing-the-cleanview-api)

**Climate TRACE**
- Latest release 5.13.0 (24 Nov 2026) with monthly emissions through September 2026; monthly releases with ~60-day lag; public API in beta (asset search by sector/owner/location, emissions lookups, country aggregates) with an availability warning; also on Google BigQuery; inventory archived on Zenodo — [Climate TRACE data](https://climatetrace.org/data); [Climate TRACE monthly updates explainer](https://climatetrace.org/news/what-to-know-about-climate-traces-monthly-data-updates); [Zenodo](https://zenodo.org/records/20830133)

**Climate Action Tracker**
- 2026 Global Update released at COP31: world heading into "irrecoverable overshoot" of 1.5C — [CAT 2026 global update](https://climateactiontracker.org/publications/warming-projections-global-update-2026/)
- Category ratings (e.g. US "Critically insufficient", Canada "Highly insufficient" in Oct 2026; Germany "Insufficient") comparing targets/policies to fair share and feasibility — [CAT press](https://climateactiontracker.org/press/); [CAT Germany](https://climateactiontracker.org/countries/germany/)

**ICCT (trucks and buses)**
- Global EV Market Monitor for trucks and buses: Q1 2026 101,418 zero-emission trucks and buses, +29% y/y, 99% battery-electric, China 85%; 2025 total 525,486 — [ICCT Q1 2026 monitor](https://theicct.org/publication/global-ev-market-monitor-trucks-buses-q12026/); [ICCT press release 2025](https://theicct.org/pr-global-electric-truck-and-bus-sales-nearly-doubled-in-2025/)
- EU ZE trucks (>3.5 t) 4.5% sales share Q1 2026 vs 3.6% Q1 2025; quarterly EU and US "market spotlight" PDFs — [ICCT HDV market monitors series](https://theicct.org/series/hdv-market-monitors); [ICCT EU HDV Q1-Q2 2026 PDF](https://theicct.org/wp-content/uploads/2026/07/ID-680-%E2%80%93-EU-HDVs-Q1%E2%80%93Q2-2026_market-spotlight_final.pdf)

**Rho Motion / Benchmark Mineral Intelligence (EV sales)**
- Rho Motion merged with Benchmark in June 2024; monthly global EV sales published as free press articles on source.benchmarkminerals.com (e.g. 2.15M in Sept 2026) — [Benchmark Source Sept 2026](https://source.benchmarkminerals.com/article/global-ev-sales-reach-2-15-million-units-in-september-2026)
- Nov 2026 global EV sales ~2.26M, 2026 high, US EV sales down 23% YTD — [Electrek](https://electrek.co/2026/12/09/global-ev-sales-hit-a-2026-high-as-plug-in-hybrids-stumble/)
- Full dataset appears subscription-only (not confirmed).

**China EV data (CPCA via CnEVPost)**
- CnEVPost publishes CPCA weekly/partial-month NEV retail and wholesale penetration; 1-6 Dec 2026: retail penetration 74.6%, wholesale 78.1% (Nov: 72.6% / 70.0%); NEV retail penetration topped 70% for the first time in early Dec 2026 — [CnEVPost 10 Dec 2026](https://cnevpost.com/2026/12/10/china-nev-retail-first-week-dec-2026/); [CnEVPost 8 Dec 2026](https://cnevpost.com/2026/12/08/china-nev-retail-penetration-tops-70-first-time/)
- CnEVPost hosts a running "China NEV Monthly Sales (CPCA) 2024-2026" page — [CnEVPost](https://cnevpost.com/2026/08/11/china-nev-retail-jul-2026-cpca/)

**EHPA (heat pumps)**
- 2025 European heat pump sales ~2.88M across 21 countries (+13%); stock 29.3M; H1 2026 +11% (12 countries), Q1 2026 +17% (11 countries), linked to higher gas prices; interactive market platform is members/subscribers only — [EHPA market data](https://ehpa.org/market-data/); [pv magazine](https://www.pv-magazine.com/2026/06/22/european-heat-pump-sales-increased-13-last-year/); [Euronews](https://www.euronews.com/2026/09/30/europe-is-ending-its-addiction-to-a-toxic-costly-drug-heat-pump-sales-soar-as-electricity-)

**BNEF**
- Energy Transition Investment Trends 2026: record $2.3tn in 2025 (+8%); free summary PDF, full charts client-only — [BNEF press release](https://about.bnef.com/insights/clean-energy/bloombergnef-finds-global-energy-transition-investment-reached-record-2-3-trillion-in-2025-up-8-from-2024); [BNEF ETIT page](https://about.bnef.com/energy-transition-investment/)

**RMI**
- X-Change framing: learning curves -> falling prices -> rapid capacity growth -> generation mix on an S-curve; S-curve middle phase "often underestimated in projections" — [RMI X-Change Electricity](https://rmi.org/insight/x-change-electricity/); [RMI Harnessing the power of S-curves](https://rmi.org/resources/harnessing-the-power-of-s-curves/)
- 2026 trends: battery grid storage costs >2x lower than 2 years ago, >3x lower than 3 years ago — [RMI 10 trends 2026](https://rmi.org/resources/the-energy-transition-in-2026-10-trends-to-watch/)

**Carbon Brief**
- Quarterly China CO2 analyses (CREA/Lauri Myllyvirta): Q1 2026 +~2%, Q2 2026 ~-1%, Q3 2026 ~-3% ("largest drop since Covid", oil -4%, coal -3%) — [Carbon Brief Q3 2026](https://www.carbonbrief.org/analysis-chinas-quarterly-co2-falls-3-in-largest-drop-since-covid); [Carbon Brief Q2 2026](https://www.carbonbrief.org/analysis-chinas-co2-emissions-fall-in-q2-2026-due-to-plummeting-oil-use); [Climate Home](https://climatechangenews.com/2026/06/04/chinas-carbon-emissions-rise-again-as-more-clean-power-is-wasted)
- CREA attributes the Q3 drop partly to the Hormuz crisis weighing on oil demand — [CREA](https://energyandcleanair.org/analysis-chinas-quarterly-co2-falls-3-in-largest-drop-since-covid/)

### Inferences
- The fastest win for the dashboard is to standardise on Ember (API + CSVs) for power, capacity and car sales, and on GEM for asset-level "stocks", because both are CC BY 4.0 and machine-readable; everything else is a weekly hand-entered "signpost" table citing press releases.
- Ember's EV tracker likely makes the IEA EV Data Explorer redundant for monthly cars; IEA remains the source for annual buses/trucks/vans stock and charging points, subject to the licence check.
- OWID is best used for long-run context charts (1965 onward), not for current-month signals, because it lags Ember and EI by months.

### Gaps
- Could not fetch IEA pages (403): TCEP 2026 status, exact hydrogen database version/date, and EV Data Explorer chart features are unverified.
- Open Energy Monitor-style household dashboards: not researched within budget (no sources gathered).
- Grid Status dashboard UI features and official pricing could not be read (JS page); 500k rows/month is third-party.
- Cleanview pricing and API terms not found.
- Hydrogen Insight's own cancellation tracker: not found in search; may be paywalled or not exist as a standalone tool.
- Rho Motion/Benchmark dataset access terms unconfirmed.

## Which track project pipelines vs completions, cancellations, or forecast vs actual?

### Takeaway
Pipeline-with-status data is strongest at GEM (unit-level status, start and retirement years, across power and steel), Cleanview (US operating and planned projects), Clean Investment Monitor (facility-level investment and US "pipeline of unspent investment") and the IEA hydrogen database. Forecast-vs-actual is mostly something you build yourself, e.g. RMI-style S-curve fits against IEA forecasts, or BNEF's 2026-2030 investment base case against actuals.

### Cited Findings
- GEM GIPT records unit-level status, start year and retirement date, and publishes summary tables of capacity "by technology and status" — [GEM GIPT](https://globalenergymonitor.org/projects/global-integrated-power-tracker/)
- GEM GIST tracks 1,293 iron and steel plants, with its "Pedal to the Metal" report examining planned capacity — [GEM GIST](https://globalenergymonitor.org/projects/global-iron-steel-tracker); [Pedal to the Metal 2026](https://globalenergymonitor.org/sites/default/files/2026-05/Pedal%20to%20the%20Metal%202026.pdf)
- Clean Investment Monitor tracks the US "pipeline of unspent investment and associated jobs" at facility level — [Clean Investment Monitor](https://www.cleaninvestmentmonitor.org/)
- Cleanview covers "operating and planned" solar, wind, battery and data-center projects — [Cleanview Project Explorer](https://newsletter.cleanview.co/p/introducing-cleanviews-new-project)
- Hydrogen cancellations are tracked in news rather than a free open tracker: BP cancelled 1.2 GW H2Teesside, ExxonMobil froze Baytown, 1.5 GW Duqm project in Oman cancelled Dec 2025 — [Chemistry World](https://www.chemistryworld.com/news/clean-hydrogen-project-cancellations-point-to-narrower-future/4023051.article); no major CCS-hydrogen project reached FID in H1 2026 — [Argus](https://www.argusmedia.com/en/news-and-insights/latest-market-news/2849021-blue-h2-prospects-suffer-more-setbacks); strategy pivot accounts for 48% of cancelled capacity (24% of project count) — [Oilprice](https://oilprice.com/Alternative-Energy/Renewable-Energy/Clean-Hydrogen-Projects-Face-Mounting-Cancellations-and-Delays.amp.html) (secondary); Rystad also covers halts — [Rystad](https://www.rystadenergy.com/insights/low-carbon-hydrogen-faces-headwinds-amid-project-halts-and-cancellations)
- Forecast vs actual: RMI/Oxford deck overlays S-curve fits on actual solar, battery and EV-share data against IEA forecasts — [Oxford/RMI Cleantech Revolution deck](https://www.energy.ox.ac.uk/wp-content/uploads/2024/08/The-Cleantech-Revolution-Oxford-11a-PDF.pdf) (2024; older)
- BNEF base case: energy transition investment rising to $2.9tn over 2026-2030 — [BNEF press release](https://about.bnef.com/insights/clean-energy/bloombergnef-finds-global-energy-transition-investment-reached-record-2-3-trillion-in-2025-up-8-from-2024)
- Plans vs delivery for grids: Ember compared national grid development plans for 35 European countries (Spain to exceed 50,000 km from ~45,000 km) — [Ember grids](https://ember-energy.org/latest-insights/putting-the-mission-in-transmission-grids-for-europes-energy-transition/); UNEZA utilities installed >21,000 km of new grid in 2025 vs ~14,000 km in 2024 — [Oilprice](https://oilprice.com/Energy/Energy-General/Global-Power-Grid-Expansion-Surges-50-to-Record-High.amp.html) (secondary)
- CAT: targets/policies rated against fair-share and feasible pathways, i.e. a "pledge vs required" frame — [CAT](https://climateactiontracker.org/press/release-global-update-2026/)

### Inferences
- A "pipeline funnel" (announced -> pre-construction -> construction -> operating, with a cancelled/shelved side-channel) built from GEM GIPT snapshots taken each release would let the newsletter test hypotheses like "coal pipeline in China is shrinking" directly, and diffs between releases give a cancellations count for free.
- Hydrogen cancellations need a hand-maintained table (project, GW or t/yr, country, date, reason, source link), using the IEA database for the denominator.
- Store each forecast (IEA, BNEF, CPCA monthly forecast) with its vintage date so actual-vs-forecast charts can be drawn later.

### Gaps
- Exact GEM status category names were not shown on the GIPT page (linked "Status definitions" not fetched).
- Whether Clean Investment Monitor data downloads remain free after the global expansion is unclear (homepage mentions subscribers).
- No free, open, maintained transmission-km-built time series found globally; Ember has Europe plan data, IEA/UNEZA give aggregates.

## Which free APIs or CSV downloads exist for each indicator, with licence terms?

### Takeaway
Free and openly licensed (CC BY 4.0): Ember (API key + CSVs), OWID, GEM (form-gated), Climate TRACE (beta API, BigQuery), IEA hydrogen database (licence per snippet). Free but restricted: Electricity Maps free tier (non-commercial, 1 zone, 50 req/h), Grid Status (row-limited) plus the open `gridstatus` library. Licence unclear: IEA EV data (conflicting labels). Press-release-only: ICCT, CPCA/CnEVPost, Benchmark/Rho Motion, EHPA, BNEF, Clean Investment Monitor headlines.

### Cited Findings
- Ember: CC BY 4.0; API key by email; Yearly, Monthly and Wind/Solar capacity datasets; EV sales CSVs CC BY 4.0 — [Ember API](https://ember-energy.org/data/api/); [Ember EV methodology](https://ember-energy.org/app/uploads/2026/10/ev_sales_methodology_2026-10-07.pdf)
- OWID: CC BY 4.0; new catalog CSV/XLSX at catalog.ourworldindata.org/energy/owid_energy/ — [OWID GitHub](https://github.com/owid/energy-data)
- GEM: CC BY 4.0 unless noted, via download form — [GEM GIPT download](https://globalenergymonitor.org/projects/global-integrated-power-tracker/download-data/)
- Climate TRACE: beta API, BigQuery, Zenodo archive — [Climate TRACE data](https://climatetrace.org/data)
- IEA hydrogen database: free, CC BY 4.0 (snippet) — [IEA](https://www.iea.org/data-and-statistics/data-product/hydrogen-projects-database)
- IEA EV data: "Terms of Use for Non-CC Material" on the data product vs CC BY 4.0 on report pages — [IEA GEVO 2026 data product](https://www.iea.org/data-and-statistics/data-product/global-ev-outlook-2026)
- Electricity Maps free tier limits — [Home Assistant](https://www.home-assistant.io/components/sensor.co2signal/); [Electricity Maps free tier](https://electricitymaps.com/free-tier)
- Grid Status free allowance and open-source library — [apis.io](https://apis.io/plans/gridstatus/gridstatus-plans-pricing/)
- EHPA interactive data members-only — [EHPA market data](https://ehpa.org/market-data/)
- BNEF free summary only — [BNEF ETIT](https://about.bnef.com/energy-transition-investment/)

### Inferences — proposed 18 indicators to add (sector -> indicator -> source; stock or flow)
1. **Power:** Clean (wind+solar, and all low-carbon) share of monthly generation, rolling 12-month, by major country — Ember Monthly Electricity Data API (CC BY 4.0) — flow.
2. **Power:** Fossil generation y/y change (TWh) per month, "is fossil power falling yet?" — Ember monthly API — flow.
3. **Power stocks:** Operating capacity by technology and country, plus the announced/construction pipeline funnel — GEM GIPT (CC BY 4.0) — stock.
4. **Power stocks, monthly:** Wind and solar capacity additions YTD vs same period last year (25 countries) — Ember Monthly Wind and Solar Capacity Data — stock change.
5. **Power intensity:** Grid carbon intensity (gCO2/kWh) by country, monthly — Ember API — flow ratio.
6. **Grid:** Transmission km added per year vs national plans (Europe) — Ember grids analyses, UNEZA/IEA aggregates; hand-entered — stock change (weakest data).
7. **Storage:** Battery discharge records and installed battery GW in ERCOT/CAISO — `gridstatus` open-source library (free) or Grid Status free tier; GEM GIPT does not list batteries per page text — flow and stock.
8. **Cars:** BEV and PHEV share of new car sales, monthly, 56 countries + World — Ember Monthly EV Sales CSV (CC BY 4.0) — flow.
9. **Cars (China leading edge):** CPCA weekly NEV retail penetration — CnEVPost press items, hand-entered — flow.
10. **Oil displacement:** Barrels/day displaced by the EV fleet — Ember EV fleet and oil displacement CSV — derived flow.
11. **Trucks:** ZE share of new truck (>3.5 t) registrations, EU/US/China, quarterly — ICCT market monitors (free PDFs, hand-entered) — flow. Directly answers the Barnard signpost.
12. **Buses:** ZE share of new bus sales (24.8% in 2025 per ICCT) — ICCT — flow.
13. **Steel:** Share of planned steel capacity that is EAF/DRI vs blast furnace, and its change between GEM releases — GEM GIST (CC BY 4.0) — stock pipeline.
14. **Cement/chemicals/steel emissions:** Monthly sector emissions (cement, steel, chemicals, shipping, aviation) — Climate TRACE (beta API/BigQuery; check licence on data page) — flow. Covers shipping and aviation where no free sales-share data was found.
15. **Buildings:** Heat pump sales y/y in Europe (quarterly/annual, 11-21 countries) — EHPA press releases (data platform paywalled), plus Ember Europe Electrification Explorer for heat pump deployment — flow.
16. **Hydrogen:** Electrolyser capacity at FID/operational vs announced, plus a hand-kept cancellations log (GW, reason) — IEA hydrogen projects database (CC BY 4.0) + news — stock pipeline.
17. **Fossil decline:** Global coal, oil, gas consumption (annual) and China quarterly CO2 — EI Statistical Review via OWID (CC BY 4.0) + Carbon Brief/CREA quarterly — flow.
18. **Investment:** Clean manufacturing/deployment investment, US and global, quarterly — Clean Investment Monitor headline numbers + BNEF annual total — flow (money).
- Optional 19-20: Electricity Maps live carbon intensity for one home zone (free tier, non-commercial); CAT country rating badges for policy context.
- Not covered by free data found: rail electrification, shipping/aviation fuel sales shares (only emissions via Climate TRACE).

### Gaps
- Climate TRACE licence terms not confirmed in this research.
- Ember API rate limits not published on the API page.
- No free open source for shipping (e.g. methanol/ammonia-ready orderbook) or aviation SAF volumes was researched.

## What chart patterns work best for transition data?

### Takeaway
The patterns the leading tools rely on are: share-of-new-sales lines (Ember, IEA, CPCA), S-curves with forecast overlays (RMI), stacked monthly generation with clean share (Ember), status funnels from asset trackers (GEM), category ratings (CAT), "records broken" callouts (Grid Status), and quarterly y/y bars for emissions (Carbon Brief). Little of this comes from published design writeups; most is inferred from how each tool presents data.

### Cited Findings
- S-curve logic: adoption "slow at first, then rapidly rises before flattening"; the middle "often underestimated in projections" — [RMI S-curves](https://rmi.org/resources/harnessing-the-power-of-s-curves/); learning curve -> capacity -> mix on S-curve — [RMI X-Change](https://rmi.org/insight/x-change-electricity/)
- Per-entity deep links and country switching in a single tracker (`?entity=` parameter) — [Ember EV tracker](https://ember-energy.org/data/ev-sales-tracker/?entity=Denmark)
- Month-on-month and year-to-date additions framing for capacity — [Ember Electricity Data Explorer](https://ember-energy.org/data/electricity-data-explorer/)
- Status summaries "by technology and status" — [GEM GIPT](https://globalenergymonitor.org/projects/global-integrated-power-tracker/)
- Rating categories (Critically insufficient ... ) as a speedometer-like verdict — [CAT press](https://climateactiontracker.org/press/)
- Records framing (solar, battery discharge, load, net load records) — [Grid Status blog](https://blog.gridstatus.io/ercot-record-july-2026/)
- Quarterly y/y change by fuel (oil -4%, coal -3%) — [Carbon Brief](https://www.carbonbrief.org/analysis-chinas-quarterly-co2-falls-3-in-largest-drop-since-covid)
- Weekly partial-month penetration readings (retail vs wholesale) — [CnEVPost](https://cnevpost.com/2026/12/10/china-nev-retail-first-week-dec-2026/)
- Global/US/China tab structure, "Highlights" headline cards with quarter-on-quarter numbers — [Clean Investment Monitor](https://www.cleaninvestmentmonitor.org/)

### Inferences — 10 design patterns to copy
1. **Share-of-new-sales line per sector on one page (small multiples):** cars, trucks, buses, heat pumps, each 0-100% on the same axis, so the reader sees which sectors are on the steep part of the S-curve. Matches Barnard signposts.
2. **S-curve with fitted logistic and dated forecast overlays:** plot actual share, a fitted curve, and past IEA/BNEF forecasts by vintage (RMI style) to show forecast miss.
3. **Stacked monthly generation with a bold clean-share line on a secondary axis**, plus a rolling 12-month version to remove seasonality (Ember data).
4. **Y/Y change bars ("is it falling?")** for fossil generation and China CO2 by fuel, red/green around zero (Carbon Brief style).
5. **Pipeline funnel / status bar from GEM snapshots:** announced, pre-construction, construction, operating, with cancelled and retired as a side bar; show change since last release.
6. **Verdict badges / "speedometer" against target:** per hypothesis show On track / Behind / Off track with the number that drives it (CAT and IEA TCEP style). Fits Barnard-style verdicts in the newsletter.
7. **Records ticker:** "New record this week" callouts for battery discharge, solar output, NEV penetration (Grid Status and CnEVPost style).
8. **Headline KPI cards with q/q and y/y deltas and source date** at the top (Clean Investment Monitor style), each with a "last updated" stamp since sources lag 2-8 weeks.
9. **Region tabs and shareable URL state** (Global/US/China/EU; Ember's `?entity=`), so each newsletter issue can link to a specific view.
10. **Stock vs flow pairing:** put each flow chart (sales share, generation) next to its stock chart (fleet, installed GW) so readers see that stocks lag flows; include the Ember oil-displacement series as the bridge.

### Gaps
- No published design-methodology writeups from these tools were found within budget; patterns above are inferred from tool content, not from stated design rationale.
- Electricity Maps and Grid Status UI details (map, live generation stack) were not directly inspected.
