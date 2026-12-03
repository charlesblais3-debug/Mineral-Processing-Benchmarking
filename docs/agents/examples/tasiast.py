import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from pipeline.extract.compose import F, C, save
rid = "2025-03-27_kinross-gold-corp_ex-99-1"
rep = dict(project="Tasiast", title="Tasiast Mine Mauritania National Instrument 43-101 Technical Report", standard="NI 43-101",
           study_level="operating", effective_date="2024-12-31", effective_date_quote="Effective Date: December 31, 2024",
           primary_commodity="Au", by_products=[], country="Mauritania", region="Inchiri", mine_type="open_pit",
           project_status="operating", currency="USD", cost_base_year=2025)
fs = dict(unit_ops=["primary_gyratory", "sag_mill", "pebble_crush", "ball_mill", "gravity", "ilr", "cil", "elution_ew"],
          quote="a primary gyratory crusher that reduces rock to less than 210 mm")
D = dict(page=88, statistic="design")
facts = [
 F("throughput_tpd", 24000, "t/d", "Daily throughput t/d 24,000", **D),
 F("plant_availability", 92.0, "%", "Process plant availability % 92.0", **D),
 F("cwi", 14.6, "kWh/t", "Crusher work index kWh/t 14.6", **D),
 F("axb", 31.4, "", "JKTech Axb - 31.4", **D),
 F("bwi_ball", 13.3, "kWh/t", "Bond Ball Mill work index kWh/t 13.3", page=88, statistic="design", context={"test": "Bond ball mill (design value)"}),
 F("grind_p80_um", 90, "µm", "Ball mill product size (P 80 ) µm 90", **D),
 F("leach_residence_h", 18, "h", "Total leach + CIL h 18", **D),
 F("metal_price", 1600, "USD/oz", "Mineral Reserves are estimated using an average long-term gold price of US$1,600 per ounce", metal="Au"),
]
P = dict(page=101)
costs = [
 C("opex", "Mining", 3.8, "0.0 0.0 0.0 0.0 0.0 3.8 Processing (Mill)", multiplier="", basis_unit="per_t_mined", **P),
 C("opex", "Processing (Mill)", 14.4, "13.4 12.8 12.7 14.4 Site Admin", multiplier="", basis_unit="per_t_milled", l1="processing", l2="other", **P),
 C("opex", "Mining (incl. capitalized stripping) LOM", 1602, "25 25 19 1,602 Processing", l1="mining", **P),
 C("opex", "Processing (Mill) LOM", 1384, "117 112 106 1,384", l1="processing", l2="other", **P),
 C("opex", "Site Admin LOM", 754, "34 30 17 754 Royalties million", l1="ga", **P),
 C("opex", "Royalties LOM", 782, "39 38 35 782", l1="royalties_taxes", **P),
 C("sustaining", "Sustaining capitalized stripping", 36.5, "Total 36.5 49.8 48.3 65.3 29.3", page=98, l1="mining"),
 C("sustaining", "Mining sustaining capital", 49.8, "Total 36.5 49.8 48.3 65.3 29.3", page=98, l1="mining"),
 C("sustaining", "Mill sustaining capital", 48.3, "Total 36.5 49.8 48.3 65.3 29.3", page=98, l1="process", l2="general"),
 C("sustaining", "Tailings sustaining capital", 65.3, "Total 36.5 49.8 48.3 65.3 29.3", page=98, l1="tailings_water"),
 C("sustaining", "Other sustaining capital", 29.3, "Total 36.5 49.8 48.3 65.3 29.3", page=98, l1="other"),
 C("growth", "Non-sustaining capitalized stripping", 628.1, "Total 628.1 73.1 2.5", page=98, l1="mining"),
 C("growth", "Mobile equipment maintenance non-sustaining", 73.1, "Total 628.1 73.1 2.5", page=98, l1="mining"),
 C("growth", "Other non-sustaining capital", 2.5, "Total 628.1 73.1 2.5", page=98, l1="other"),
]
print(save(rid, rep, fs, facts, costs))
