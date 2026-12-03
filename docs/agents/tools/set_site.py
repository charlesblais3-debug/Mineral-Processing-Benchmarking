"""Record the site_setting fact on a report and reload it.
Usage: python set_site.py <report_id> <greenfield_remote|greenfield_connected|brownfield> <page> '<verbatim quote>' '<short reason>'"""
import json, subprocess, sys, time
import pathlib
ROOT = str(pathlib.Path(__file__).resolve().parents[3])
rid, val, page, quote, reason = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5]
assert val in ("greenfield_remote", "greenfield_connected", "brownfield"), val
p = f"{ROOT}/reports/{rid}/extracted/v1.json"
d = json.load(open(p))
d["facts"] = [f for f in d["facts"] if f["parameter"] != "site_setting"]
d["facts"].append({"parameter": "site_setting", "value": val, "unit": "enum", "page": page, "quote": quote,
                   "context": {"evidence": reason}})
json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
for _ in range(6):
    r = subprocess.run(["python", "-m", "pipeline", "load", rid], cwd=ROOT, capture_output=True, text=True)
    if "locked" not in (r.stdout + r.stderr):
        break
    time.sleep(8)
out = r.stdout + r.stderr
print(out[-800:])
