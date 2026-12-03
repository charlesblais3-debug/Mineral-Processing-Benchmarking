"""Append revenue_share_pct facts to a report's extraction and reload it.
Usage: python add_share.py <report_id> '<json list>'
Each item: {"metal": "Au", "value": 32.5, "page": 120, "quote": "...verbatim...", "basis": "gross revenue"|"NSR"|"payable metal value",
            optional "derived": true, "derived_note": "..."}
Existing revenue_share_pct facts for the same metal are replaced. Pass '[]' with --none to record that no split is stated."""
import json, subprocess, sys
import pathlib
ROOT = str(pathlib.Path(__file__).resolve().parents[3])
rid, items = sys.argv[1], json.loads(sys.argv[2])
p = f"{ROOT}/reports/{rid}/extracted/v1.json"
d = json.load(open(p))
metals = {i["metal"] for i in items}
d["facts"] = [f for f in d["facts"] if not (f["parameter"] == "revenue_share_pct" and f.get("metal") in metals)]
for i in items:
    f = {"parameter": "revenue_share_pct", "metal": i["metal"], "value": i["value"], "unit": "%", "page": i["page"],
         "quote": i["quote"], "statistic": "lom_average", "context": {"basis": i.get("basis", "gross revenue")}}
    if i.get("derived"):
        f["derived"] = True; f["context"]["derived_note"] = i.get("derived_note", "")
    d["facts"].append(f)
json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
for _ in range(5):
    r = subprocess.run(["python", "-m", "pipeline", "load", rid], cwd=ROOT, capture_output=True, text=True)
    if "locked" not in (r.stdout + r.stderr):
        break
    import time; time.sleep(8)
print((r.stdout + r.stderr)[-1500:])
