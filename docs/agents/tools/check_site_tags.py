"""Cross-check site_setting tags against each report's own initial-capex split."""
import sqlite3, json, csv, sys, glob, os
import pathlib
ROOT = str(pathlib.Path(__file__).resolve().parents[3])
c = sqlite3.connect(f"{ROOT}/data/benchmark.db")
SP = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(__file__)   # folder holding the log*.tsv files
unsure = set()
for f in glob.glob(f"{SP}/log*.tsv"):
    for row in csv.reader(open(f), delimiter="\t"):
        if row and any("unsure" in x.lower() for x in row[1:]): unsure.add(row[0])
tags = {r: (v, p, q, json.loads(ctx or "{}").get("evidence", "")) for r, v, p, q, ctx in c.execute(
    "select report_id,value_text,page,quote,context from facts where parameter_key='site_setting'")}
rows = []
for rid, (tag, page, quote, ev) in tags.items():
    lines = c.execute("""select category_l1, value_usd_escalated, is_subtotal, raw_label from cost_items
        where report_id=? and cost_type='initial_capex' and basis_unit='total' and value_usd_escalated is not null""", (rid,)).fetchall()
    direct = sum(v for l1, v, sub, _ in lines if not sub and l1 not in ("indirects", "owners", "contingency", "other"))
    off = sum(v for l1, v, sub, _ in lines if not sub and l1 == "offsite_infra")
    share = off / direct if direct else None
    flag = ""
    if share is not None:
        if tag == "greenfield_connected" and share >= 0.15: flag = "connected but off-site >=15%"
        elif tag == "greenfield_remote" and share < 0.03: flag = "remote but off-site <3%"
        elif tag == "brownfield" and share >= 0.20: flag = "brownfield but off-site >=20%"
    rows.append((rid, tag, share, off / 1e6, direct / 1e6, flag, page, quote[:160], ev[:160]))
mode = sys.argv[1] if len(sys.argv) > 1 else "flags"
from collections import Counter
print(Counter(r[1] for r in rows))
for tag in ("greenfield_remote", "greenfield_connected", "brownfield"):
    s = sorted(r[2] for r in rows if r[1] == tag and r[2] is not None)
    if s: print(tag, "n", len(s), "median off-site share", round(s[len(s)//2], 3), "p75", round(s[3*len(s)//4], 3))
for r in sorted(rows, key=lambda r: (r[5] == "", r[1], -(r[2] or 0))):
    if mode == "all" or r[5]:
        print(f"{r[0]}\t{r[1]}\t{'' if r[2] is None else round(r[2],3)}\toff {r[3]:.0f}M / direct {r[4]:.0f}M\t{r[5]}\n    q: {r[7]}\n    e: {r[8]}")
