import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from pipeline.extract.compose import F, C, save
# ---- Springpole PFS
rid = "2025-12-29_first-mining-gold-corp_ex-99-1"
rep = dict(project="Springpole", title="Springpole Gold Project NI 43-101 Technical Report and Pre-Feasibility Study", standard="NI 43-101",
           study_level="PFS", effective_date="2025-12-01", effective_date_quote="Effective Date: December 1, 2025",
           primary_commodity="Au", by_products=["Ag"], country="Canada", region="Ontario", mine_type="open_pit",
           project_status="study", currency="USD", cost_base_year=2025)
fs = dict(unit_ops=["sag_mill", "ball_mill", "flotation", "regrind", "conc_thickener", "tails_thickener", "tank_leach", "merrill_crowe"],
          quote="Crushed ore is reclaimed to a grinding circuit consisting of a SAG mill and a ball mill operating in closed circuit with a classification cyclone cluster.")
E = dict(page=43)
facts = [
 F("throughput_tpd", 30000, "t/d", "Mill Throughput t/d 30,000 30,000", statistic="design", **E),
 F("recovery_lom", 86.0, "%", "Average Recovery Rate – Au % 86.0 86.7", metal="Au", statistic="lom_average", **E),
 F("head_grade_lom", 0.94, "g/t", "Mill Feed Grade – Au g/t 0.94 1.09", metal="Au", statistic="lom_average", **E),
 F("metal_price", 3100, "USD/oz", "Gold Price US$/oz 3,100 3,100", metal="Au", **E),
 F("npv_after_tax", 2150, "MUSD", "On a post-tax basis, the NPV5% is US$2,150 million, the IRR is 40.9%, and the payback period is 1.8 years.", context={"discount_rate_pct": 5}),
 F("irr_after_tax", 40.9, "%", "On a post-tax basis, the NPV5% is US$2,150 million, the IRR is 40.9%, and the payback period is 1.8 years."),
 F("payback_years", 1.8, "years", "On a post-tax basis, the NPV5% is US$2,150 million, the IRR is 40.9%, and the payback period is 1.8 years."),
]
costs = [
 C("initial_capex", "Mining", 302.5, "1000 Mining 302.5 304.1 40.5 647.1"),
 C("initial_capex", "Site Development", 39.6, "2000 Site Development 39.6 - - 39.6", l1="onsite_infra"),
 C("initial_capex", "Process Plant", 348.6, "3000 Process Plant 348.6 - - 348.6", l1="process", l2="general"),
 C("initial_capex", "On-Site Infrastructure", 75.5, "4000 On-Site Infrastructure 75.5 - - 75.5"),
 C("initial_capex", "Off-Site Infrastructure", 47.0, "5000 Off-Site Infrastructure 47.0 - - 47.0"),
 C("initial_capex", "Total Direct Costs", 813.2, "Total Direct Costs 813.2 304.1 40.5 1157.9", is_subtotal=True),
 C("initial_capex", "Indirects", 68.6, "6000 Indirects 68.6 - - 68.6", l1="indirects"),
 C("initial_capex", "EPCM Services", 70.2, "7000 EPCM Services 70.2 18.5 - 88.8", l1="indirects"),
 C("initial_capex", "Owners Costs", 24.4, "8000 Owners Costs 24.4 - - 24.4", l1="owners"),
 C("initial_capex", "Provisions (Contingency)", 127.5, "9000 Provisions (Contingency) 127.5 - - 127.5", l1="contingency"),
 C("initial_capex", "Project Total", 1104.1, "Project Total 1,104.1 322.6 40.5 1,467.2", is_total=True),
 C("sustaining", "Sustaining CAPEX", 322.6, "Project Total 1,104.1 322.6 40.5 1,467.2", is_total=True),
 C("closure", "Closure Costs", 40.5, "Project Total 1,104.1 322.6 40.5 1,467.2"),
]
U = dict(multiplier="", basis_unit="per_t_milled", page=42)
costs += [
 C("opex", "Process", 10.72, "Process 113.1 10.72", l1="processing", l2="other", **U),
 C("opex", "G&A", 2.56, "G&A 27.0 2.56", l1="ga", **U),
 C("opex", "Total", 23.15, "Total 246.9 23.15", is_total=True, partial_breakdown=True, **U),
]
print("springpole", save(rid, rep, fs, facts, costs))
# ---- Courageous Lake PFS
rid = "2026-04-28_seabridge-gold-inc_ex-99-4"
rep = dict(project="Courageous Lake", title="Courageous Lake Project Pre-feasibility Study and Preliminary Economic Assessment NI 43-101 Technical Report",
           standard="NI 43-101", study_level="PFS", effective_date="2024-01-05", effective_date_quote="Effective Date : January 5, 2024",
           primary_commodity="Au", by_products=["Ag"], country="Canada", region="Northwest Territories", mine_type="open_pit",
           project_status="study", currency="USD", cost_base_year=2023)
fs = dict(unit_ops=["ball_mill", "flotation", "regrind", "pox", "tank_leach", "merrill_crowe"],
          quote="Overflow from regrind cyclones undergoes acidulation and pre-oxidation stages followed by the POX circuit that will effectively oxidize the concentrate.")
facts = [
 F("throughput_mtpa", 2.74, "Mt/a", "The processing plant is designed for a throughput of 2.74 Mt/a with availability of 90%.", statistic="design"),
 F("plant_availability", 90, "%", "The processing plant is designed for a throughput of 2.74 Mt/a with availability of 90%.", statistic="design"),
 F("metal_price", 1850, "USD/oz", "Gold Price US$/oz 1,850 FX Rate C$:US$ 0.74", metal="Au"),
 F("npv_after_tax", 523, "MUSD", "On a post-tax basis, the NPV discounted at 5% is US$523M, the internal rate of return (IRR) is 20.6%", context={"discount_rate_pct": 5}),
 F("irr_after_tax", 20.6, "%", "On a post-tax basis, the NPV discounted at 5% is US$523M, the internal rate of return (IRR) is 20.6%"),
 F("payback_years", 2.8, "years", "the payback period is 2.8 years"),
 F("exchange_rate", 0.74, "USD/CAD", "Gold Price US$/oz 1,850 FX Rate C$:US$ 0.74", context={"pair": "USD per CAD"}),
]
P = dict(page=39)
costs = [
 C("initial_capex", "Mining", 89, "Mining 89 156 245", **P),
 C("initial_capex", "Process Plant", 204, "Process Plant 204 48 252", l1="process", l2="general", **P),
 C("initial_capex", "Tailings Facility", 35, "Tailings Facility 35 21 56", **P),
 C("initial_capex", "On-Site Infrastructure", 98, "On-Site Infrastructure 98 11 109", **P),
 C("initial_capex", "Off-Site Infrastructure", 45, "Off-Site Infrastructure 45 37 82", **P),
 C("initial_capex", "Subtotal Direct Costs", 471, "Subtotal Direct Costs 471 273 744", is_subtotal=True, **P),
 C("initial_capex", "Project Indirects", 146, "Project Indirects 146 6 153", l1="indirects", **P),
 C("initial_capex", "Owner's Costs", 25, "Owner’s Costs 25 - 25", **P),
 C("initial_capex", "Contingency", 105, "Contingency 105 13 118", **P),
 C("initial_capex", "Project Total", 747, "Project Total 747 293 1,040", is_total=True, **P),
 C("sustaining", "Sustaining", 293, "Project Total 747 293 1,040", is_total=True, **P),
]
U = dict(multiplier="", basis_unit="per_t_milled", page=39)
costs += [
 C("opex", "Mining", 25.4, "Mining 68.2 25.4 860", l1="mining", **U),
 C("opex", "Processing", 26.9, "Processing 72.2 26.9 911", l1="processing", l2="other", **U),
 C("opex", "G&A", 7.9, "G&A 20.9 7.9 269", l1="ga", **U),
 C("opex", "Water Treatment", 0.8, "Water Treatment 2.1 0.8 39", l1="tailings_water", **U),
 C("opex", "Total", 61.0, "Total 163.5 61.0 2,079", is_total=True, tolerance_pct=3, **U),
]
print("courageous", save(rid, rep, fs, facts, costs))
