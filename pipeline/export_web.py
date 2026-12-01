"""Build the web interface from the database.

    python -m pipeline export-web

Reads data/benchmark.db and writes:
    app/web/benchmark.html   page body only (published as a claude.ai page)
    app/web/dist/index.html  full HTML document (open locally or host as a static site)
Every number in the export carries its source (report link, page, verbatim quote).
"""
from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path

from pipeline import geo, taxonomy
from pipeline.normalize.costs import study_fx
from pipeline.db.init_db import DEFAULT_DB

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "app" / "web"

DESIGN_STATS = ("design", "p75", "p80", "p90")


def _src(row: dict, url: str) -> dict:
    return {"page": row["page"], "quote": row["quote"], "url": url, "verified": bool(row["quote_verified"])}


def _conv(c: dict, fx_src: dict, year_of) -> dict:
    """How a cost went from the report's figure to escalated US$: reported value and currency, the exchange rate
    and where it came from, and the escalation factor. Lets the page show the arithmetic next to the quote."""
    if c.get("value_usd") is None or not c.get("value"):
        return {}
    fx = c["value_usd"] / c["value"]
    esc = c["value_usd_escalated"] / c["value_usd"] if c["value_usd"] else None
    m = re.search(r"converted from (-?[\d.]+) per (short|long) ton", c.get("review_note") or "")
    return {"raw": c["value"], "ccy": c["currency"], "fx": round(fx, 5), "fx_src": fx_src.get(c["currency"]),
            "esc": round(esc, 4) if esc else None, "year": year_of(c),
            **({"per_ton": [float(m.group(1)), m.group(2)]} if m else {})}


def build(db_path: Path = DEFAULT_DB) -> dict:
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    cost_tax = taxonomy.load("cost_taxonomy")
    flow_tax = taxonomy.load("flowsheet_taxonomy")
    params = taxonomy.load("parameters")["parameters"]
    ppi_year = con.execute("SELECT max(escalation_year) FROM cost_items").fetchone()[0]

    projects = []
    for r in con.execute("SELECT r.*, p.name, p.country, p.region, p.primary_commodity, p.by_products, p.mine_type, "
                         "p.status FROM reports r JOIN projects p ON p.id = r.project_id ORDER BY p.name"):
        r = dict(r)
        url = r["source_url"]
        facts = [dict(f) for f in con.execute("SELECT * FROM facts WHERE report_id=? ORDER BY id", (r["id"],))]
        costs = [dict(c) for c in con.execute("SELECT * FROM cost_items WHERE report_id=? ORDER BY id", (r["id"],))]
        fs = con.execute("SELECT * FROM flowsheets WHERE report_id=?", (r["id"],)).fetchone()
        fx_src = {}
        for ccy in {c["currency"] for c in costs}:
            fx_src[ccy] = None if ccy == "USD" else ("rate stated in the report" if study_fx(con, r["id"], ccy)
                                                     else "Bank of Canada annual average")
        eff_year = int(r["effective_date"][:4]) if r["effective_date"] else None
        year_of = lambda c, ey=eff_year: min(c["base_year"] or r["cost_base_year"] or ey or ppi_year, ppi_year)
        cv = lambda c: _conv(c, fx_src, year_of)

        def best_fact(key: str, metal: str | None = None):
            cands = [f for f in facts if f["parameter_key"] == key and (metal is None or f["metal"] == metal)
                     and f["value_norm"] is not None]
            if not cands:
                return None
            cands.sort(key=lambda f: (f["statistic"] not in DESIGN_STATS, f["basis"] != "estimate"))
            f = cands[0]
            return {"value": f["value_norm"], "unit": f["unit_norm"], "statistic": f["statistic"], "basis": f["basis"],
                    "context": json.loads(f["context"] or "{}"), **_src(f, url)}

        def grand_total(ctype: str, basis: str = "total"):
            rows = [c for c in costs if c["cost_type"] == ctype and c["category_l2"] == "grand_total"
                    and c["basis_unit"] == basis and c["value_usd_escalated"] is not None]
            if not rows:
                return None
            c = max(rows, key=lambda r: r["value_usd_escalated"])   # loader allows one; be safe if several
            scale = 1e6 if basis == "total" else 1
            return {"value": c["value_usd_escalated"] / scale, "label": c["raw_label"], **_src(c, url), **cv(c)}

        def category_sum(ctype: str, l1: str, basis: str):
            rows = [c for c in costs if c["cost_type"] == ctype and c["category_l1"] == l1 and c["basis_unit"] == basis
                    and not c["is_subtotal"] and not c["partial_scope"] and c["value_usd_escalated"] is not None]
            if not rows:
                return None
            scale = 1e6 if basis == "total" else 1
            return {"value": sum(c["value_usd_escalated"] for c in rows) / scale,
                    "label": " + ".join(c["raw_label"] for c in rows), **_src(rows[0], url),
                    "parts": [{"label": c["raw_label"], "page": c["page"], "usd_esc": c["value_usd_escalated"] / scale, **cv(c)}
                              for c in rows] if len(rows) > 1 else None, **(cv(rows[0]) if len(rows) == 1 else {})}

        SITE_L1 = ("mining", "processing", "ga", "tailings_water")

        def site_lines(basis: str):
            return [c for c in costs if c["cost_type"] == "opex" and c["basis_unit"] == basis and not c["is_subtotal"]
                    and not c["partial_scope"] and c["category_l1"] in SITE_L1 and c["value_usd_escalated"] is not None]

        def site_sum(basis: str, unit: str, factor: float = 1.0, factor_note: dict | None = None):
            """Consistent scope: mining + processing + G&A + tailings/water from the report's own lines
            (rail, port, shipping, royalties, by-product credits and 'other' excluded). Falls back to the stated total."""
            rows = site_lines(basis)
            if {"mining", "processing"} <= {c["category_l1"] for c in rows}:
                return {"value": sum(c["value_usd_escalated"] for c in rows) * factor,
                        "label": "Sum of site lines: " + " + ".join(c["raw_label"] for c in rows),
                        "derived": f"mining + processing + G&A + tailings/water lines{unit}", **_src(rows[0], url),
                        "parts": [{"label": c["raw_label"], "page": c["page"], "usd_esc": c["value_usd_escalated"] * factor,
                                   **cv(c), **(factor_note or {})} for c in rows]}
            if factor != 1.0:
                return None
            total = grand_total("opex", basis)
            return {**total, "derived": "report's stated total (scope as reported, may include rail, port or royalties)"} if total else None

        def site_opex():
            direct = site_sum("per_t_milled", "")
            if direct:
                return direct
            # Iron ore reports cost per tonne of product. With a stated mass yield (product t / ore t), the same
            # site lines convert to per tonne milled: US$/t product x yield = US$/t ore.
            y = best_fact("mass_yield_pct")
            if y and 5 <= y["value"] <= 100:
                f = y["value"] / 100
                conv = site_sum("per_t_concentrate", f", per tonne of product × {y['value']:g}% stated mass yield", f,
                                {"yield": y["value"], "yield_page": y["page"]})
                if conv:
                    conv["yield_src"] = {k: y[k] for k in ("page", "quote", "url", "verified")}
                    return conv
            return None

        tpd = best_fact("throughput_tpd")
        if tpd is None:
            mt = best_fact("throughput_mtpa")
            if mt:
                tpd = {**mt, "value": mt["value"] * 1e6 / 365, "unit": "t/d", "derived": "Mt/a ÷ 365"}
        metal = r["primary_commodity"]
        metrics = {
            "tpd": tpd,
            "capex": grand_total("initial_capex"),
            "plant_capex": category_sum("initial_capex", "process", "total"),
            "site_opex": site_opex(),
            "product_opex": site_sum("per_t_concentrate", ", per tonne of product"),
            "chem_opex": site_sum("per_t_li_chemical", ", per tonne of lithium carbonate/hydroxide"),
            "li_capacity": best_fact("payable_production", "Li"),
            "process_opex": category_sum("opex", "processing", "per_t_milled"),
            "bwi": best_fact("bwi_ball"),
            "axb": best_fact("axb"),
            "p80": best_fact("grind_p80_um"),
            "recovery": best_fact("recovery_lom", metal),
            "head_grade": best_fact("head_grade_lom", metal),
            "aisc": best_fact("aisc", metal),
        }
        projects.append({
            "id": r["project_id"], "report_id": r["id"], "name": r["name"], "commodity": metal,
            "by_products": json.loads(r["by_products"] or "[]"), "country": r["country"], "region": r["region"],
            "mine_type": r["mine_type"], "status": r["status"], "study_level": r["study_level"],
            "standard": r["standard"], "issuer": r["issuer"], "effective_date": r["effective_date"],
            "title": r["title"], "url": url, "currency": r["currency"], "cost_base_year": r["cost_base_year"],
            "families": json.loads(fs["families"]) if fs else [], "circuit": fs["comminution_circuit"] if fs else None,
            "unit_ops": json.loads(fs["unit_ops"]) if fs else [],
            "flowsheet_src": {"page": fs["page"], "quote": fs["description_quote"], "url": url} if fs else None,
            "metrics": {k: v for k, v in metrics.items() if v},
            "shares": revenue_shares(facts, metal, json.loads(r["by_products"] or "[]"), best_fact, url),
            "site_setting": next(({"value": f["value_text"] or f["value"], "evidence": json.loads(f["context"] or "{}").get("evidence"),
                                   **_src(f, url)} for f in facts if f["parameter_key"] == "site_setting"), None),
            "location": _location(r["id"], r["country"], r["region"], url),
            "country_std": geo.country_key(r["country"]), "continent": geo.continent(r["country"]),
            "facts": [{"key": f["parameter_key"], "label": params[f["parameter_key"]]["label"],
                       "group": params[f["parameter_key"]]["group"], "metal": f["metal"],
                       "value": f["value_norm"] if f["value_norm"] is not None else f["value"],
                       "unit": f["unit_norm"] if f["value_norm"] is not None else f["unit"],
                       "raw": f"{f['value']:g} {f['unit']}" if f["value"] is not None else f["value_text"],
                       "statistic": f["statistic"], "basis": f["basis"], "context": json.loads(f["context"] or "{}"),
                       **_src(f, url)} for f in facts],
            "costs": [{"type": c["cost_type"], "l1": c["category_l1"], "l2": c["category_l2"], "label": c["raw_label"],
                       "value": c["value"], "currency": c["currency"], "usd": c["value_usd"],
                       "usd_esc": c["value_usd_escalated"], "basis": c["basis_unit"], "subtotal": bool(c["is_subtotal"]),
                       "note": c["review_note"], **_src(c, url), **cv(c)} for c in costs],
        })

    projects = latest_per_project(projects)
    labels = {
        "cost_l1": {t: {k: v["label"] for k, v in cost_tax[t].items()} for t in ("capex", "opex")},
        "families": {f["key"]: f["label"] for f in flow_tax["families"]},
        "circuits": {c["key"]: c["label"] for c in flow_tax["comminution_circuits"]},
        "unit_ops": {k: v["label"] for k, v in flow_tax["unit_ops"].items()},
    }
    return {"escalation_year": ppi_year, "projects": projects, "labels": labels, "world": geo.world_geojson(),
            "continents": list(geo.CONTINENTS)}


def _location(report_id: str, country, region, url) -> dict | None:
    """Stated coordinates (with page + quote) if the report gives them, else an approximate region/country centre."""
    f = ROOT / "reports" / report_id / "extracted" / "location.json"
    if f.exists():
        loc = json.loads(f.read_text())
        return {"lat": loc["lat"], "lon": loc["lon"], "method": loc["method"], "page": loc["page"], "quote": loc["quote"],
                "url": url, "verified": True}
    return geo.approximate(country, region)


PGM_METALS = ("Pt", "Pd", "Rh", "Ru", "Ir", "Os")
# A by-product counts as a co-product (it shapes mineralogy and flowsheet) at >= 10 % of revenue; molybdenum at >= 5 %,
# since any meaningful Mo means a dedicated Cu-Mo separation circuit.
CO_THRESHOLD = {"Mo": 5.0}


def _is_co(metal: str, share: float) -> bool:
    return share >= CO_THRESHOLD.get(metal, 10.0)


def revenue_shares(facts, primary, by_products, best_fact, url) -> dict:
    """Share of LOM revenue by metal. Stated (or derived from stated revenue by metal) when the report gives it;
    otherwise estimated from head grade x recovery x price for every payable metal (before payables and TC/RC).
    Returns {"src": "stated"|"estimated", "pct": {metal: share}, "co": [co-products, see _is_co], ...source}."""
    stated = {}
    first = None
    for f in facts:
        if f["parameter_key"] == "revenue_share_pct" and f["value"] is not None and f["metal"]:
            m = "PGM" if f["metal"] in PGM_METALS else f["metal"]
            stated[m] = stated.get(m, 0) + f["value"]
            first = first or f
    if stated:
        co = [m for m, v in stated.items() if m != primary and _is_co(m, v)]
        return {"src": "stated", "pct": {m: round(v, 1) for m, v in stated.items()}, "co": co, **_src(first, url)}
    metals = [primary] + [b for b in by_products if b in ("Au", "Ag", "Cu", "Mo", "Zn", "Pb", "Ni", "Co", "PGM")]
    val = {}
    for m in metals:
        g, rc, pr = best_fact("head_grade_lom", m), best_fact("recovery_lom", m), best_fact("metal_price", m)
        if not (g and rc and pr):
            continue
        if g["unit"] == "g/t" and pr["unit"] == "USD/oz":
            val[m] = g["value"] / 31.1035 * rc["value"] / 100 * pr["value"]
        elif g["unit"] == "%" and pr["unit"] == "USD/lb":
            val[m] = g["value"] / 100 * 2204.62 * rc["value"] / 100 * pr["value"]
    if primary not in val or len(val) < 2:
        return None
    tot = sum(val.values())
    pct = {m: round(v / tot * 100, 1) for m, v in val.items()}
    missing = [m for m in metals if m not in val]
    return {"src": "estimated", "pct": pct, "co": [m for m, v in pct.items() if m != primary and _is_co(m, v)],
            "note": "estimated from LOM head grade x recovery x price (before payables and treatment charges)"
                    + (f"; no data for {', '.join(missing)}" if missing else "")}


def latest_per_project(projects: list[dict]) -> list[dict]:
    """One benchmark point per project: the report with the latest effective date. Earlier reports are kept
    as `earlier_reports` (with their headline CAPEX/OPEX) so the estimate's history stays visible without
    double-counting the project on the curves."""
    by_id: dict = {}
    for p in projects:
        by_id.setdefault(p["id"], []).append(p)
    out = []
    for group in by_id.values():
        group.sort(key=lambda p: (p["effective_date"] or "", p["report_id"]), reverse=True)
        head, older = group[0], group[1:]
        head["earlier_reports"] = [{
            "report_id": o["report_id"], "effective_date": o["effective_date"], "study_level": o["study_level"],
            "issuer": o["issuer"], "title": o["title"], "url": o["url"],
            "capex": (o["metrics"].get("capex") or {}).get("value"),
            "site_opex": (o["metrics"].get("site_opex") or {}).get("value"),
        } for o in older]
        out.append(head)
    return sorted(out, key=lambda p: p["name"] or "")


def write(data: dict) -> list[Path]:
    template = (WEB / "template.html").read_text(encoding="utf-8")
    blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    body = template.replace("/*__DATA__*/null", blob)
    (WEB / "dist").mkdir(parents=True, exist_ok=True)
    page = WEB / "benchmark.html"
    page.write_text(body, encoding="utf-8")
    full = WEB / "dist" / "index.html"
    full.write_text("<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\">"
                    "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1, viewport-fit=cover\">"
                    "</head><body>\n" + body + "\n</body></html>\n", encoding="utf-8")
    return [page, full]
