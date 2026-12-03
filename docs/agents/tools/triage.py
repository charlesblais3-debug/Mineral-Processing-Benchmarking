"""Triage parsed-but-unextracted reports: title, pages, cost-section signals, overlap with DB projects."""
import glob, os, re, sqlite3, sys
import pathlib
R = str(pathlib.Path(__file__).resolve().parents[3] / "reports")
db = sqlite3.connect(str(pathlib.Path(__file__).resolve().parents[3] / "data" / "benchmark.db"))
known = {n.lower(): (n, d) for n, d in db.execute(
    "SELECT p.name, max(r.effective_date) FROM projects p JOIN reports r ON r.project_id=p.id GROUP BY p.id")}
words = {k: [w for w in re.findall(r"[a-zà-ÿ]{4,}", k) if w not in ("project", "mine", "gold", "copper", "nickel", "operations", "mining", "complex", "iron")] for k in known}
import csv
skipped = {r["report_id"] for r in csv.DictReader(open(R + "/_skipped.csv"))} if os.path.exists(R + "/_skipped.csv") else set()
for d in sorted(glob.glob(R + "/*/parsed")):
    rid = d.split("/")[-2]
    if os.path.exists(f"{R}/{rid}/extracted/v1.json") or rid.startswith("_") or rid in skipped:
        continue
    pages = sorted(glob.glob(d + "/pages/*.md"))
    head = re.sub(r"\s+", " ", " ".join(open(p, errors="ignore").read() for p in pages[:3]))[:3000]
    allt = " ".join(open(p, errors="ignore").read().lower() for p in pages)
    m = re.search(r"(technical report[^.]{0,140}|feasibility[^.]{0,120}|initial assessment[^.]{0,120}|preliminary economic[^.]{0,120})", head, re.I)
    capex = len(re.findall(r"capital cost", allt)); opex = len(re.findall(r"operating cost", allt)); npv = len(re.findall(r"\bnpv\b|net present value", allt))
    hits = [known[k][0] + "@" + str(known[k][1]) for k, ws in words.items() if ws and all(w in head.lower() for w in ws[:2])]
    if len(sys.argv) > 1 and sys.argv[1] not in rid:
        continue
    print(f"{rid} | {len(pages)}p | capex {capex} opex {opex} npv {npv} | {m.group(0)[:110] if m else head[:110]!r} | DB: {', '.join(hits[:3])}")
