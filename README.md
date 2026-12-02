# Mineral Processing Benchmarking

A personal benchmarking database built from public mining technical reports (NI 43-101, S-K 1300, JORC),
covering CAPEX and OPEX by standard category, throughput, metallurgy and comminution, with a clean web interface.
Every number links back to the page of the report it came from.

The full plan is in [`PLAN.md`](PLAN.md).

## Layout

| Folder | What's in it |
|---|---|
| `reports/` | The source reports. **PDFs stay on your computer** (git-ignored); metadata and parsed text are tracked |
| `data/` | `benchmark.db` (SQLite) and exports |
| `app/` | The web interface (static site) |
| `pipeline/` | Discover → download → parse → extract → normalize → validate |
| `config/` | Parameter dictionary, cost categories, flowsheet vocabulary, sources |

## Setup on your computer

You need Python 3.11+, Git and Claude Code (desktop app or CLI).

```bash
git clone https://github.com/charlesblais3-debug/Mineral-Processing-Benchmarking.git
```

```bash
cd Mineral-Processing-Benchmarking
```

```bash
python -m venv .venv
```

Activate it: `source .venv/bin/activate` (macOS/Linux) or `.venv\Scripts\activate` (Windows). Then:

```bash
pip install -e ".[dev]"
```

```bash
python -m pipeline init-db
```

```bash
python -m pipeline check-config
```

```bash
pytest
```

Then open Claude Code in this folder. Discovery, downloads and extraction run there, so the PDFs land in `reports/` on your machine.

## Useful commands

```bash
python -m pipeline map-cost initial_capex "Area 200 - Grinding"
```

## The interface

```bash
python -m pipeline export-web
```

This rebuilds `app/web/dist/index.html` from the database. Open that file in any browser: no server is needed. It has four parts:

- **Explore**: preset charts (initial CAPEX, process plant CAPEX, site and process OPEX per tonne, Bond work index) against throughput, with a fitted power-law curve, filters by commodity, by-product / co-product, stage, site setting, flowsheet and region, and a sortable project table. Points can be coloured by metal or by site setting.
- **Map**: the same filters on a world map; drag a box ("Select area") to restrict the charts and table to the projects inside it.
- **Estimate**: describe a project (commodity, flowsheet, site setting, t/d, optional BWi) and get peer-based ranges for CAPEX and OPEX, plus the closest comparable projects. The site setting scales the fitted curve by the median ratio of that setting's peers to it (for copper studies, remote greenfield peers sit near 1.4x the curve for initial CAPEX).
- **Project sheet**: click any project or chart point. Every number has a page reference; click it to see the verbatim quote and open the report.


## Metric definitions

- **Site OPEX (US$/t milled):** mining + processing + G&A + tailings/water lines per tonne milled, summed from the report's own lines, so every project has the same scope (by-product credits, royalties, freight, TC/RC and capitalised-stripping adjustments excluded). When a report gives no such breakdown, its stated total per tonne milled is used and labelled as such.
- **OPEX per tonne product:** the report's stated cash cost per tonne of concentrate / pellets / product (iron ore and similar).
- **Initial CAPEX:** new-build pre-production capital only; expansions, restarts and cost-to-complete are growth capital and are not plotted.

- **Iron ore OPEX.** Iron ore studies state OPEX per tonne of product (dry concentrate or pellets), not per tonne milled.
  The "Iron ore: OPEX per tonne product" chart sums the same site lines as Site OPEX (mining, processing, G&A,
  tailings/water; rail, port, shipping and royalties excluded). Where a report states a mass yield, those lines are
  also converted to per tonne milled (US$/t product × yield) so iron ore appears on the shared Site OPEX chart.

- **By-products.** Each project has one primary commodity (largest revenue share as stated, or the report's
  metal-equivalent basis) and a list of by-product metals from the report. Selecting a commodity shows a
  "By-product" filter listing only the by-products that occur for it (at least 3 projects), e.g. Copper:
  Gold, Silver, Molybdenum, Zinc. Picking one narrows charts, map and table to that combination (Cu-Mo, Cu-Au).
  The list is the report's payable metals, so it does not distinguish a major co-product from a minor credit.
  Where the report states its revenue split by metal (or its LOM revenue or payable production and prices by
  metal, recorded as derived), a by-product with at least 10 % of revenue (5 % for molybdenum) is a co-product;
  the "Co-products only" switch narrows the filter to those. Without a stated split, the share is estimated from
  head grade x recovery x price and labelled as an estimate.

- **Site setting.** Each project is tagged brownfield (operating mine, restart, expansion, or ore to an existing
  plant), remote greenfield (must build major off-site works: no year-round road, its own power or a power line
  over ~50 km, a new port, rail line or pipeline, or a new access road over ~50 km) or connected greenfield
  (year-round road and grid nearby), with a quote from the report.

- **Partial unit costs.** A per-tonne line that covers only part of its category (for example crushing alone,
  when the concentrator is costed per tonne of concentrate) is kept on the project sheet but left out of the
  benchmark sums (`partial_scope`).
