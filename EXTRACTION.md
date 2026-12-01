# Extraction guide (v1)

How a Claude Code session turns one parsed report into `reports/<report_id>/extracted/v1.json`.
The loader (`python -m pipeline load <report_id>`) validates the file and writes the database.

## Rules

1. **Only what the report states.** Never compute, infer or fill in a value. If the report doesn't give it, leave it out.
2. **Every value needs `page` + `quote`.** `page` is the parsed page file number (`parsed/pages/NNNN.md`).
   `quote` is copied *verbatim* from that page, short (one table row or one sentence fragment) but containing the number.
   The loader rejects quotes it can't find on that page.
3. **Read only the mapped sections** in `parsed/sections.json`: summary, testwork, recovery, costs, economics (reserves/mining for scale).
   If a section is missing from the map, search all pages for its key tables (e.g. `grep -il "initial capital" parsed/pages/*.md`).
4. **Keep the report's own units and currency.** The loader converts (kWh/st → kWh/t, CAD → USD, escalation).
5. **Prefer LOM / design values** over single-year values. Say which in `statistic`.
6. **Costs: copy each line of the summary cost tables**, using the report's wording in `raw_label`. Mark subtotals `is_subtotal: true` and the grand total `is_total: true`, so the loader can check that the lines add up. A breakdown of one line (e.g. Processing → labour, power, reagents) gets `part_of: "<that line's raw_label>"` and is checked against it. Only set `l1`/`l2` when the automatic mapping (`python -m pipeline map-cost <type> "<label>"`) would get it wrong.
7. **Effective date** comes from the title page or QP certificate (not the signature date or the economics reference date): give `effective_date_page` + `effective_date_quote`.
8. **Comminution:** record the measurement details in `context`: `test` (Bond ball mill standard / Bond-equivalent from SMC ...), `closing_screen_um`, `n_samples`, `ore_type`, `lab`. Use `statistic` for mean / p75 / p80 / design.

## File format

```json
{
  "extractor": "claude-code",
  "report": {
    "project": "Lynn Lake", "title": "...", "standard": "NI 43-101", "study_level": "FS",
    "effective_date": "2023-08-02", "effective_date_page": 1, "effective_date_quote": "Effective Date: August 2, 2023", "primary_commodity": "Au", "by_products": ["Ag"],
    "country": "Canada", "region": "Manitoba", "mine_type": "open_pit", "project_status": "study",
    "currency": "CAD", "cost_base_year": 2022, "qps": ["..."]
  },
  "flowsheet": {"unit_ops": ["primary_gyratory", "sag_mill", "ball_mill", "pebble_crush", "gravity", "cil", "elution_ew", "cyanide_detox"],
                "page": 231, "quote": "..."},
  "facts": [
    {"parameter": "throughput_tpd", "value": 8000, "unit": "t/d", "statistic": "design", "page": 231, "quote": "..."},
    {"parameter": "recovery_lom", "metal": "Au", "value": 91.0, "unit": "%", "statistic": "lom_average", "page": 140, "quote": "..."},
    {"parameter": "bwi_ball", "value": 15.2, "unit": "kWh/t", "statistic": "p80",
     "context": {"test": "Bond ball mill (standard)", "closing_screen_um": 106, "n_samples": 42}, "page": 110, "quote": "..."}
  ],
  "costs": [
    {"cost_type": "initial_capex", "raw_label": "Process Plant", "value": 189.0, "multiplier": "M", "currency": "CAD",
     "basis_unit": "total", "page": 319, "quote": "Process Plant | $189.0 | $189.0"},
    {"cost_type": "initial_capex", "raw_label": "Total Initial Capital", "value": 842.4, "multiplier": "M",
     "is_total": true, "page": 319, "quote": "Total Initial Capital | $842.4"},
    {"cost_type": "opex", "raw_label": "Processing", "value": 15.31, "multiplier": "", "basis_unit": "per_t_milled", "page": 330, "quote": "..."}
  ]
}
```

Valid `parameter` keys and units: `config/parameters.yaml`. Valid unit ops: `config/flowsheet_taxonomy.yaml`.
`cost_type`: `initial_capex` | `sustaining` | `growth` (operating-mine expansion capital) | `closure` | `opex`. Exactly one `is_total` per cost_type and basis: intermediate totals (Total Direct, Sub-total, Total before X) are `is_subtotal`. A line the report lists outside its own total gets `outside_total: true`. Anything a reviewer should look at (inconsistent table, ambiguous column) gets `review_note: "..."`. A unit-cost line that covers only part of its category (for example crushing alone, when the concentrator is costed per tonne of concentrate) gets `partial_scope: true`: it stays on record but is left out of the benchmark sums. A total whose breakdown the report gives only in part gets `partial_breakdown: true` (no sum check; works on a grand total or on any line other lines are `part_of`); a total from a coarsely rounded table may set `tolerance_pct` (default 2). Costs per short ton (imperial reports) get `per_short_ton: true`, per long ton (2,240 lb, e.g. taconite $/WLT) `per_long_ton: true`; facts use units like `st/d` or `kWh/st`; monthly rates (`t/month`, `kt/month`, `Mt/month`) convert automatically. Multipliers (`k`, `M`, `B`, `bn`, `thousand`...) are case-insensitive; an unknown one is a load error. `basis_unit`: see `config/cost_taxonomy.yaml`.


**Derived values:** any value not printed in its quote must carry `derived: true` and a note (facts: `context.derived_note`). The loader rejects it otherwise. Never compute remainders or fill gaps.

**Revenue split (`revenue_share_pct`):** one fact per payable metal, unit `%`, `context.basis` = `gross revenue`, `NSR` or `payable value`. Record it when the report states the life-of-mine split, or states LOM revenue by metal (then `derived: true` with the figures in the note), or states LOM payable production by metal and the base-case price of each (`derived: true`, both in the note). Never from resources, metal-equivalent factors or outside prices. The interface uses it to choose the primary commodity and to call a by-product a co-product (≥ 10 % of revenue, ≥ 5 % for Mo).

**Site setting (`site_setting`):** `brownfield` (operating mine, restart, expansion, or ore to an existing plant or site infrastructure), `greenfield_remote` (new site that must build major off-site works: no year-round road, its own power or a new power line over ~50 km, a new port, rail line or pipeline, or a new access road over ~50 km) or `greenfield_connected` (year-round road and grid power nearby). Unit `enum`, a supporting quote, and a short reason in `context.evidence`.
