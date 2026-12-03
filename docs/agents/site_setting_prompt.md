TASK: tag each project with its SITE SETTING, so a benchmarking tool can compare like with like: a remote greenfield mine must build its own road, power and port, while a brownfield expansion re-uses existing facilities.

Repository: this one. Report pages: reports/<id>/parsed/pages/NNNN.md (4-digit page numbers).

INPUT: a JSON file (path below) mapping report_id -> {project, commodity, status, study_level, location, initial_capex_total_M, offsite_capex_lines, pages: [[page, score, snippet], ...]}. The snippets come from the report's access / infrastructure / local resources text. offsite_capex_lines are the report's own capital lines for off-site infrastructure, power, roads, port, rail, pipelines and camps (label, US$M or local M, currency, cost type).

TAGS (choose exactly one):
- brownfield: an operating mine, a restart, an expansion, or a new deposit whose ore goes to an EXISTING plant or uses an existing operation's site infrastructure. (status "operating" or "care_maintenance" is almost always brownfield; a report on an operating mine is brownfield.)
- greenfield_remote: a new site that must build MAJOR off-site infrastructure: no year-round road (fly-in, winter/ice road, barge only), OR its own power generation / a new transmission line longer than ~50 km, OR a new port, railway, slurry or gas pipeline, OR an access road longer than ~50 km. Large off-site capex lines are strong evidence.
- greenfield_connected: a new site with year-round road access and grid power available nearby (short spur road / short power line), needing no major off-site works.

FOR EACH REPORT:
1. Decide from status, the offsite capex lines and the snippets. If unclear, open the best page with `sed -n 1,150p reports/<id>/parsed/pages/NNNN.md` (at most 2 page reads per report).
2. Record it: python docs/agents/tools/set_site.py <report_id> <tag> <page> '<verbatim quote from that page supporting the tag, 1-2 sentences>' '<reason in <= 12 words, e.g. "190 km access road and 270 MW gas power plant">'
   The quote must appear on that page exactly (whitespace may differ); the script reloads the report and must print a dict with no ✗ / "quote not found". If it fails, fix the quote and rerun. Escape single quotes in the shell properly (or use double quotes around the argument).
3. Append one line to the results log (path below): report_id<TAB>tag<TAB>reason.

RULES: evidence from the report only; no internet; do not edit anything else; no git. If "database is locked", wait and rerun. Keep notes short. Work through the whole list.
FINISH with counts per tag and any reports where you were unsure.
