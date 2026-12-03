import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from pipeline.extract.compose import F, C, save
rid = "2024-09-10_kinross-gold-corp_ex-99-1"
rep = dict(project="Great Bear", title="Great Bear Gold Project Ontario, Canada NI 43-101 Technical Report Preliminary Economic Assessment",
           standard="NI 43-101", study_level="PEA", effective_date="2024-04-02",
           effective_date_quote="satellite Hinge and Limb zones and have an effective date of April 2, 2024",
           primary_commodity="Au", by_products=[], country="Canada", region="Ontario", mine_type="open_pit_and_underground",
           project_status="study", currency="USD", cost_base_year=2024)
fs = dict(unit_ops=["sag_mill", "ball_mill", "pebble_crush", "gravity", "cip", "elution_ew", "cyanide_detox"],
          quote="The proposed process flowsheet includes primary crushing, SAG and ball milling, pebble crushing, gravity concentration, cyanide leaching followed by carbon adsorption in a carbon-in-pulp (CIP) circuit")
facts = [
 F("throughput_tpd", 10000, "t/d", "Steady-state annual processing rate: 10,000 tpd.", statistic="design"),
 F("recovery_lom", 95.7, "%", "LOM average metallurgical recovery: 95.7%.", metal="Au", statistic="lom_average"),
 F("head_grade_lom", 3.87, "g/t", "LOM total plant feed: 44.6 Mt at 3.87 g/t Au.", metal="Au", statistic="lom_average"),
 F("bwi_ball", 12.0, "kWh/t", "Bond Ball Mill Work Index (Design) kWh/t 12.0 Weighted test work results (SGS)", statistic="design",
   context={"test": "Bond ball mill", "basis": "weighted test work results (SGS)"}),
 F("cwi", 19.9, "kWh/t", "Bond Crusher Work Index (Design) kWh/t 19.9 LP Fault test work (SGS)", statistic="design"),
 F("ai", 0.282, "g", "Bond Abrasion Index (Design) g 0.282", statistic="design"),
 F("axb", 31.8, "", "JK Resistance to Impact (Axb) (Design) Axb 31.8", statistic="design", context={"test": "SMC"}),
 F("grind_p80_um", 75, "µm", "Grinding Circuit Particle Size (Leach Feed) (P80, nominal) µm 75", statistic="design"),
 F("metal_price", 1900, "USD/oz", "revenue is estimated based on a constant LOM gold price of $1,900/oz", metal="Au"),
 F("npv_after_tax", 1898, "MUSD", "NPV (@ 5% disc.) US$M 1,898", context={"discount_rate_pct": 5}),
 F("irr_after_tax", 24.3, "%", "IRR % 24.3 Payback Period years 2.7"),
 F("payback_years", 2.7, "years", "IRR % 24.3 Payback Period years 2.7"),
 F("aisc", 812, "USD/oz", "all-in sustaining unit cost (AISC): $812/oz Au.", metal="Au", statistic="lom_average"),
 F("exchange_rate", 0.74, "USD/CAD", "Exchange Rate CAD:USD 0.74 | x", context={"pair": "USD per CAD"}),
]
P = dict(page=162)
costs = [
 C("initial_capex", "Infrastructure", 239, "Infrastructure 239 Underground Infrastructure", l1="onsite_infra", **P),
 C("initial_capex", "Underground Infrastructure", 49, "Underground Infrastructure 49 Power", l1="mining", **P),
 C("initial_capex", "Power", 47, "Power 47 Mine Equipment", l1="onsite_infra", **P),
 C("initial_capex", "Mine Equipment", 85, "Mine Equipment 85 Processing", l1="mining", **P),
 C("initial_capex", "Processing", 217, "Processing 217 Tailings", l1="process", l2="general", **P),
 C("initial_capex", "Tailings Management Facility", 52, "Tailings Management Facility 52 Total Direct", **P),
 C("initial_capex", "Total Direct Costs", 689, "Total Direct Costs 689", is_subtotal=True, **P),
 C("initial_capex", "Indirects and Owners Cost", 276, "Indirects and Owners Cost 276", l1="indirects", **P),
 C("initial_capex", "Contingency", 216, "Contingency 216 Total Construction", **P),
 C("initial_capex", "Total Construction Capital Cost", 1181, "Total Construction Capital Cost 1,181", is_total=True, **P),
 C("initial_capex", "Capitalized Open Pit Mining", 105, "Capitalized Open Pit Mining 105", outside_total=True, l1="mining", **P),
 C("initial_capex", "Capitalized Underground Development", 143, "Capitalized Underground Development 143", outside_total=True, l1="mining", **P),
 C("sustaining", "Total Sustaining Capital", 1034, "Total Sustaining Capital 1,034", is_total=True, **P),
]
O = dict(multiplier="", basis_unit="per_t_milled", page=170)
costs += [
 C("opex", "Processing – Labour", 2.49, "Labour 111 2.49 14", l1="processing", l2="labour", part_of="Processing total", **O),
 C("opex", "Processing – Power", 3.93, "Power 176 3,93 23", l1="processing", l2="power", part_of="Processing total", **O),
 C("opex", "Processing – Reagents", 4.27, "Reagents 190 4.27 25", l1="processing", l2="reagents", part_of="Processing total", **O),
 C("opex", "Processing – Consumables", 3.24, "Consumables 145 3.24 19", l1="processing", l2="media_liners", part_of="Processing total", **O),
 C("opex", "Processing – Maintenance", 1.48, "Maintenance 66 1.48 9", l1="processing", l2="maintenance", part_of="Processing total", **O),
 C("opex", "Processing – Laboratory", 0.10, "Laboratory 5 0.10 1", l1="processing", l2="other", part_of="Processing total", **O),
 C("opex", "Processing – Other", 1.73, "Other 77 1.73 10", l1="processing", l2="other", part_of="Processing total", **O),
 C("opex", "Processing total", 17.25, "Total 770 17.25 100", l1="processing", l2="other", **O),
 C("opex", "G&A", 8.91, "Total 398 35.0 8.91", l1="ga", multiplier="", basis_unit="per_t_milled", page=171),
 C("opex", "Open pit mining", 3.59, "Total 2 674 3.59 27.71 100", multiplier="", basis_unit="per_t_mined", page=169),
 C("opex", "Underground mining (per t UG plant feed)", 68.7, "Total Operating Cost 1,395 68.7 100", multiplier="", basis_unit="per_t_mined", page=170),
]
print(save(rid, rep, fs, facts, costs))
