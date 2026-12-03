TASK: record what share of each project's revenue comes from each payable metal, as stated in its technical report. This lets a benchmarking tool tell true co-product deposits (copper-gold porphyry, gold-copper, silver-lead-zinc) from mines where a metal is only a minor credit.

Repository: this one. Reports are under reports/<id>/parsed/pages/NNNN.md (page numbers zero-padded to 4 digits).

INPUT: a JSON file (path given below) mapping report_id to {project, primary, by_products, pages: [[page, score, snippet], ...]}. The pages are candidate pages that probably hold a revenue / NSR / payable-metal-value split by metal.

FOR EACH REPORT:
1. Read the candidate snippets. Open the best page(s) with `sed -n 1,200p reports/<id>/parsed/pages/NNNN.md` or grep. Look also at neighbouring pages if a table continues. Do NOT read the whole report. Spend at most ~3 page reads per report.
2. Find a split of LOM revenue (or NSR, or payable metal value) by metal for the PRIMARY metal and every by-product. Acceptable sources, in order of preference:
   a. Stated percentages: "gold accounts for 32% of revenue", or a pie chart table with % by metal. Record each value as stated (basis "gross revenue", "NSR" or "payable metal value", whichever the report uses).
   b. Stated LOM revenue or NSR amounts by metal (US$M), e.g. a cash-flow summary with "Copper revenue 5,200; Gold revenue 1,800". Compute each metal's share = amount / sum of the listed metal amounts × 100. Record it with derived: true and derived_note "share computed from LOM revenue by metal: Cu 5,200, Au 1,800, Ag 300 US$M". The quote must be the verbatim text containing that metal's amount.
   Never use metal-equivalent conversion factors, resource tables, or your own price × grade estimates. If nothing qualifying is found, record the report as none.
3. Write the result: run
   python docs/agents/tools/add_share.py <report_id> '<json list>'
   with one item per metal: {"metal": "Au", "value": 32.0, "page": 120, "quote": "<verbatim text from that page, short, containing the number>", "basis": "gross revenue"}, plus "derived": true and "derived_note" for case b. The quote must appear on that page exactly (whitespace may differ). The helper reloads the report. It must print a dict with no ✗ / CHECK problems; if a quote is not found, fix the quote and rerun. Metals: Au Ag Cu Mo Zn Pb Ni Co Pt Pd (use "PGM" for a combined PGM figure). Shares should sum to roughly 100 when all metals are listed; small metals the report omits may be left out.
4. Append one line per report to the results log (path below): report_id<TAB>found|none<TAB>short note.

RULES: only stated or arithmetically derived values with verbatim quotes. Do not change anything else in the extraction files (the helper only touches revenue_share_pct). No git. No internet. If the loader says "database is locked", wait and rerun. Work through the whole list; keep notes short to save tokens.

FINISH with a short summary: how many found (stated / derived), how many none, and any report where you were unsure.


---
SECOND PASS (reports where the first pass found nothing):

SECOND PASS on reports where a first quick pass found no revenue split by metal. Read <scratch folder>/revshare/prompt.md first: same goal, same helper (add_share.py), same rules, same results-log format. Differences for this pass:
- Search more widely, up to ~6 page reads per report. Useful searches: `grep -l -i -E "revenue by (metal|commodity)|gross revenue|net smelter return|payable (metal|copper|gold|silver)|metal production|percent(age)? of (revenue|NSR)" reports/<id>/parsed/pages/*.md`, then read the economic-analysis section (Section 22 / 19 for S-K 1300), the production schedule summary and the summary chapter (Section 1).
- In addition to cases (a) and (b) of prompt.md, accept (c): the report states LOM PAYABLE (or recovered) production by metal AND the base-case price for each metal. Compute share = production x price / sum, record derived: true with derived_note "computed from stated LOM payable production x base-case price: Cu 3,200 Mlb x 3.50 US$/lb; Au 2.1 Moz x 1,700 US$/oz". Quote the production figure for each metal (the price quote is not needed in the item, but name the page in the note).
- Still never use resource/reserve contained metal, metal-equivalent factors, or your own price assumptions.
- If a report covers several mines, record only if the split is for the whole operation the report is about.
If after this you still find nothing, log none.
