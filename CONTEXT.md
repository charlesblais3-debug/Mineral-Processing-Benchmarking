# Context for an AI picking up this project

Read this first. It explains what the project is, how the data is built, the rules we follow, and how the work has been organised so far. The other docs go deeper: [`README.md`](README.md) (setup, interface, metric definitions), [`EXTRACTION.md`](EXTRACTION.md) (the exact extraction file format and rules), [`PLAN.md`](PLAN.md) (the original design), and [`docs/agents/`](docs/agents/) (the prompts and helper scripts used to run extraction and search agents).

## 1. What this is and who it is for

A benchmarking tool for a mineral-processing consultant. It turns public mining technical reports (NI 43-101, SEC S-K 1300 technical report summaries, JORC study announcements) into a database of CAPEX, OPEX, throughput, metallurgy and comminution values, and shows them in a web page with charts, a map and an estimator. The consultant uses it to benchmark "similar exploitations": same commodity mix, flowsheet, scale and site setting.

What the user cares about (keep to these):

- **Trust over coverage.** Only values stated in reports, each with page and verbatim quote. A wrong number silently skews a curve a consultant quotes to clients; when unsure, leave it out.
- **Granular, consistent CAPEX/OPEX categories** (mining, process, tailings/water, on-site and off-site infrastructure, indirects, owners, contingency; opex mining / processing / G&A / tailings-water / off-site / royalties), so projects compare on the same scope.
- **Bond ball mill work index with how it was measured** (test, closing screen, statistic).
- **A clean, uncluttered interface.** When asked for UI ideas, the user wants only major things.
- **Extensible design**: new commodities and parameters should be cheap to add. Flowsheet families do not name commodities (e.g. "Flotation + concentrate leach", not "copper-gold").
- **Sub-commodities are handled by revenue share, not new commodity codes.** "Copper-gold" matters because it implies a mineralogy and flowsheet. "Copper with a little silver" does not. So a by-product counts as a co-product only when it carries ≥ 10 % of revenue (≥ 5 % for Mo).

## 2. Current state (December 2026)

- **528 projects from 561 reports** (latest report per project; older versions kept). By primary commodity: gold 264, copper 91, silver 45, lithium 34, nickel 30, iron ore 29, zinc/lead 20, PGM 15.
- Site setting on every project but one (El Aouj East, a mining-only reserve statement): brownfield 289, connected greenfield 152, remote greenfield 86. 174 projects have a revenue split by metal.
- `python -m pipeline audit` gives about 360 review notes, 320 derived values and 106 curve outliers. The outliers have been checked as they came in; nearly all have real causes (heap leach, autoclaves, ultra-deep or tiny mines, ore trucked to a distant mill).
- The interface is published as a private claude.ai Artifact: https://claude.ai/artifact/XjdADKm1m9sSHy3VoFEdiv (republish the file `app/web/benchmark.html` to that URL after each rebuild). A duplicate at https://claude.ai/artifact/C8FN3vRbXm3hpM3JWtT1iH was published by mistake; it can be deleted if the user agrees.
- Work happens on branch `claude/optimistic-mccarthy-a3e22z` of `charlesblais3-debug/Mineral-Processing-Benchmarking`. No pull request has been opened (do not open one unless asked).

## 3. How the data flows

```
discover (EDGAR, company sites, search agents) -> reports/catalog.csv
parse <url>        -> reports/<id>/source.json, parsed/pages/NNNN.md, parsed/sections.json
extraction agent   -> reports/<id>/extracted/v1.json   (hand-checked JSON, one file per report)
load <id>          -> validates every value against its quote and page, writes data/benchmark.db
rebuild            -> recreates the DB from every v1.json (FX + escalation applied)
locate             -> project coordinates from stated lat/long or UTM, else region/country centre
audit              -> outliers vs fitted curves, implausible unit costs, derived values, review notes
export-web         -> app/web/benchmark.html (+ app/web/dist/index.html), data embedded in the page
```

Key commands (all `python -m pipeline <cmd>`): `discover-edgar`, `classify`, `dedupe`, `import-candidates [--parse]`, `parse <url>`, `brief <id> "<regex>"`, `scout <id>`, `load <id>`, `rebuild`, `locate`, `audit`, `export-web`, `check-config`. Tests: `pytest` (42 tests, mostly the loader).

What is in git and what is not:

- **Tracked:** `reports/<id>/extracted/v1.json` (the real dataset), `reports/<id>/source.json`, `parsed/sections.json`, `reports/catalog.csv`, `reports/_skipped.csv`, `reports/_candidates/*.csv|yaml`, `config/`, `pipeline/`, `app/web/template.html`, `app/web/benchmark.html`, `data/indices/*.csv`.
- **Not tracked:** PDFs, `parsed/pages/` (the page text) and `data/benchmark.db`. On a fresh clone, re-run `python -m pipeline parse <url>` for each report (the URL is in each `source.json`) before `rebuild`, or the loader cannot re-verify quotes.
- `.env` holds the contact string used as the SEC EDGAR User-Agent. It is git-ignored. Never commit it and never put the user's contact details in queries, URLs or files.

Important code:

- `pipeline/extract/load.py`: the validator. Checks each quote appears on its page, that the value is in the quote (space and nbsp thousands separators allowed), unit/currency consistency, plausible ranges, multipliers (case-insensitive; unit costs take none), one `is_total` per cost type and basis, sums of breakdowns, `part_of` trees, `partial_breakdown`, `partial_scope`, short/long tons, monthly rates, native units per metal.
- `pipeline/normalize/`: FX and escalation. FX uses the rate stated in the report first, else Bank of Canada annual averages. CAPEX/sustaining/closure are escalated with 50 % BLS PPI WPU11 + 50 % WPUIP2312001, OPEX with WPUFD4, to 2025 US$.
- `pipeline/export_web.py`: builds the project records and metrics (below), picks the latest report per project and lists earlier ones, revenue shares and co-products, site setting, locations, and the world map geometry.
- `pipeline/geo.py`: coordinate parsing (lat/long, UTM), country polygons (Natural Earth 50 m), continents.
- `app/web/template.html`: the whole interface (ECharts, no build step).
- `config/parameters.yaml`, `config/cost_taxonomy.yaml`, `config/flowsheet_taxonomy.yaml`: the vocabularies. `config/sources.yaml`: EDGAR queries and commodities. `config/issuers.yaml`: company sites.

## 4. Data rules that matter (summary of EXTRACTION.md plus later decisions)

- **Only stated values**, each with page and verbatim quote. A value not printed in its quote needs `derived: true` and a note. Never compute remainders, sums or gaps.
- **Cost types:** `initial_capex` is new-build pre-production capital only. Expansions, restarts, cost-to-complete on a project already under construction, and new mines whose ore goes to an existing plant are **growth**. Operating mines usually have only sustaining capital. Closure is its own type.
- **Totals:** exactly one `is_total` per cost type and basis; intermediate totals are `is_subtotal`; breakdown lines use `part_of`; a total whose breakdown is only partly given uses `partial_breakdown`; lines the report lists outside its own total use `outside_total`.
- **`partial_scope`:** a per-tonne line covering only part of its category (e.g. crushing alone, with the concentrator costed per tonne of concentrate) stays on record but is left out of benchmark sums. Added after Keliber showed a fake US$0.5/t process OPEX.
- **Basis units:** `total`, `per_year`, `per_t_milled`, `per_t_mined`, `per_t_moved`, `per_oz_payable`, `per_lb_payable`, `per_t_concentrate`, `per_t_li_chemical`. Unit costs take no multiplier; imperial costs get `per_short_ton` / `per_long_ton`.
- **Phases:** take the base case and the phase that matches the costs; never average. When throughput is given per phase, list the phase that matches the initial capital first (the exporter takes the first design throughput).
- **Primary commodity:** the metal with the largest share of life-of-mine revenue; if the report reports in metal-equivalent terms, that metal; lead is never a code of its own: lead-dominant mines (Sorby Hills) use the zinc/lead code Zn. Codes: Au, Cu, Ni, Fe, Ag, Zn (zinc/lead), Li, PGM. In December 2026, 11 projects were switched to follow their revenue split (KSM and Mount Milligan became gold, for example).
- **Revenue share (`revenue_share_pct`):** per metal, from a stated split, from stated LOM revenue by metal (derived), or from stated LOM payable production × base-case price (derived). Never from resources, metal-equivalent factors or outside prices. Without it, the exporter estimates shares from head grade × recovery × price and labels them as estimates.
- **Site setting (`site_setting`):** brownfield (operating, restart, expansion, ore to an existing plant or site), remote greenfield (major off-site works: no year-round road, own power generation or a power line over ~50 km, new port / rail / slurry or water pipeline, access road over ~50 km), connected greenfield (year-round road and grid nearby). With a supporting quote and a short reason.
- **Iron ore and lithium OPEX:** iron ore states OPEX per tonne of product; with a stated mass yield it is converted to per tonne milled. Lithium chemical plants use `per_t_li_chemical`.
- **Latest report per project:** older reports for the same project stay in the DB and are listed on the project sheet. Watch for **re-filings**: a company sometimes re-files an old report years later (Pan American re-filed Tahoe's reports in 2019; Rio Tinto re-files Escondida with the same effective date). Check the effective date before treating a filing as newer.

## 5. Metrics shown in the interface

Initial CAPEX, process plant CAPEX, site OPEX per tonne milled (mining + processing + G&A + tailings/water from the report's own lines; the stated total only when no breakdown exists), process OPEX per tonne, Bond ball mill work index, OPEX per tonne of product (iron ore, lithium concentrate), OPEX per tonne of lithium chemical against capacity. All in 2025 US$. Power-law fits (cost = a · throughput^b) with ±1 standard error bands. Details in README.md.

## 6. Interface (app/web/template.html)

- **Explore:** preset charts against throughput, filters (commodity, by-product or co-product, stage, site setting, flowsheet family, continent/country), colour by metal or by site setting, sortable table with a Site column.
- **Map:** same filters on a world map, markers sized by throughput, hollow for approximate locations; "Select area" box restricts charts and table to the selected projects.
- **Estimate:** commodity, flowsheet, site setting, t/d and optional BWi give peer-based CAPEX and OPEX ranges. The site setting scales the curve by the median ratio of that setting's peers to it; for copper studies remote greenfield sits near 1.4x the curve for CAPEX and connected near 0.8x, while OPEX barely moves.
- **Project sheet:** every number has a page button showing the quote, the conversion chain (raw value, currency, FX and its source, escalation) and a link to the report.

## 7. Where reports come from, and the hard limits

- **SEC EDGAR** (S-K 1300 exhibits 96, NI 43-101 exhibits 99 of cross-listed issuers): the official API with a declared User-Agent, max 10 requests/s. As of December 2026 it is close to exhausted: a full re-run of the queries found only 4 new filings.
- **Company websites and ASX announcement PDFs:** found by search agents (prompt in `docs/agents/search_prompt.md`), recorded in `reports/_candidates/<round>.csv`, then `import-candidates --parse`. Yields are falling: the last rounds found 3-10 reports per non-gold commodity, 24 for gold and 12 from a list of named leads.
- **Not allowed, ever:** SEDAR+ (its terms forbid automated access and it has bot protection), mirrors and aggregators (minedocs, miningdataonline, weblink, Scribd, docplayer and similar), anything behind a login, CAPTCHA or bot check. If a download returns a bot-verification page (as Sanbrado did), skip it; do not try to get around it. If a tool or classifier denies an access route (it denied the ASX "markit" API), do not use it.
- Some company hosts do not resolve from the cloud session's network; skip them.

## 8. How the work is organised (the strategy that has worked)

1. **Discover**, then **triage** before spending extraction effort: `docs/agents/tools/triage.py` lists parsed-but-unextracted reports with page counts and counts of "capital cost", "operating cost" and NPV mentions, and flags names already in the DB. Skip resource-only reports, news releases, short ASX notices under ~15 pages, re-filings and older versions; record every skip with a reason in `reports/_skipped.csv`.
2. **Extract in batches with Sonnet subagents**, 6-8 reports per agent, 3-4 agents at a time. Each agent gets `docs/agents/extract_prompt.md` plus its report list, writes one compose script per report (see `docs/agents/examples/`) and runs `python -m pipeline load <id>` until zero problems. Agents only write `reports/<id>/extracted/`; they never run `rebuild` (it deletes the shared DB), never touch config or git.
3. **Review each agent's report table** before accepting. The judgement calls agents most often get wrong or leave open: initial vs growth capital (existing plant, restarts, cost-to-complete), phase/throughput mismatches, site setting for own power generation, primary commodity on polymetallic projects, duplicate or condensed reprints. Fix these in the v1.json and reload.
4. **Then:** `rebuild`, `locate`, `pytest`, `audit` (look at outliers on the new projects; most have real causes such as heap leach, autoclaves or ultra-deep mines, but some are extraction errors), `export-web`, commit, republish the Artifact.
5. **Targeted passes** for one field across many reports work well with a small helper that edits only that field and reloads: revenue share (`docs/agents/revenue_share_prompt.md` + `tools/add_share.py`), site setting (`docs/agents/site_setting_prompt.md` + `tools/set_site.py`). Cross-check the results afterwards (`tools/check_site_tags.py` compares site tags with off-site CAPEX shares).
6. **Sonnet usage limits:** agents stop at a 5-hour and a weekly limit. Their work so far is saved; resume the same agent with a message after the reset rather than starting a new one.
7. **Commit after each batch.** A stop hook asks for uncommitted changes to be committed and pushed before a turn ends; background downloads keep adding files, so commit again when they finish.

## 9. Conventions

- Branch `claude/optimistic-mccarthy-a3e22z`; push with `git push -u origin <branch>`. No PR unless asked.
- Commit messages end with the session attribution trailers the harness provides. No model identifiers in commits or files.
- Plain, direct explanations for the user; they write in English and sometimes French.
- Useful checks:

```bash
python -m pipeline rebuild && python -m pipeline locate && pytest -q && python -m pipeline audit | tail -1 && python -m pipeline export-web
```

```bash
python docs/agents/tools/triage.py
```

```bash
python docs/agents/tools/have_projects.py | cut -f1 | sort | uniq -c
```

## 10. Open threads and ideas

- **Coverage:** EDGAR is exhausted; growth now depends on company sites and ASX PDFs. Remaining named leads mostly exist only on SEDAR+ or mirrors (Bellevue, Windfall, Magino, Troilus, Cinovec, Citronen, Eagle's Nest, Mason and others). Newer versions we could not reach: Kiaka 2024 update, Sulphur Springs 2023/2025 DFS, Nifty 2024 PFS.
- **Loader range:** `bwi_ball` must be 4-30 kWh/t, so very soft oxide ores (Kobada states 3.7) are dropped; consider lowering the floor in `config/parameters.yaml`.
- **Data gaps:** many projects lack a BWi, a process plant CAPEX split or a revenue split; about 360 values carry review notes; Bornite's US$28.6M process line looks low (possibly a plant shared with Arctic) and is flagged for review.
- **Ideas not yet built:** throughput-phase awareness in the exporter (pair initial CAPEX with the initial phase explicitly rather than by order); a flowsheet-family adjustment in Estimate like the site-setting one; the page is ~9 MB and growing (limit 16 MB), so the map geometry or data could move to a separate file if needed.
