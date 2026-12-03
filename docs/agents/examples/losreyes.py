import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from pipeline.extract.compose import F, C, save
rid = "2026-11-06_torex-resources-inc_ex-99-61"
rep = dict(project="Los Reyes", title="Los Reyes Project NI 43-101 Technical Report and Preliminary Economic Assessment, Sinaloa and Durango, Mexico", standard="NI 43-101",
           study_level="PEA", effective_date="2026-04-25", effective_date_quote="Effective Date: April 25, 2026",
           primary_commodity="Au", by_products=["Ag"], country="Mexico", region="Sinaloa", mine_type="open_pit_and_underground",
           project_status="study", currency="USD", cost_base_year=2026)
fs = dict(unit_ops=["secondary_crush", "tertiary_crush", "ball_mill", "tank_leach", "merrill_crowe", "cyanide_detox", "tails_filter"],
          quote="Ball milling in closed circuit with a classifying cyclone cluster • Whole-ore leaching of the cyclone overflow")
facts = [
 F("throughput_tpd", 5000, "t/d", "feeding a single 5,000 t/d (1.83 Mt/a) processing plant over a life of mine of approximately 15 years", statistic="design"),
 F("bwi_ball", 17.7, "kWh/t", "Bond ball mill Wi values averaged 17.7 kWh/t, and ranged from 15.8 to 19.2 kWh/t", statistic="mean",
   context={"test": "Bond ball mill", "n_samples": 8, "min": 15.8, "max": 19.2}),
 F("axb", 38, "", "Drop weight SMC tests returned Axb values averaging 38", statistic="mean", context={"test": "SMC", "n_samples": 4}),
 F("recovery_lom", 94.8, "%", "Gold recovery % 94.8 % Silver recovery % 81.1", metal="Au", statistic="lom_average"),
 F("recovery_lom", 81.1, "%", "Gold recovery % 94.8 % Silver recovery % 81.1", metal="Ag", statistic="lom_average"),
 F("head_grade_lom", 1.68, "g/t", "LOM Au Grade g/t 1.68", metal="Au", statistic="lom_average"),
 F("metal_price", 3600, "USD/oz", "Gold price US$/oz 3,600.0", metal="Au"),
 F("npv_after_tax", 1491, "MUSD", "On a post-tax basis, the NPV discounted at 5% is $1,491 million; the IRR is 37.3%, and the payback period is 1.9 years.", context={"discount_rate_pct": 5}),
 F("irr_after_tax", 37.3, "%", "On a post-tax basis, the NPV discounted at 5% is $1,491 million; the IRR is 37.3%, and the payback period is 1.9 years."),
 F("payback_years", 1.9, "years", "On a post-tax basis, the NPV discounted at 5% is $1,491 million; the IRR is 37.3%, and the payback period is 1.9 years."),
]
P = dict(page=44)
costs = [
 C("initial_capex", "Mining", 98.2, "Mining $ 98.2 $ 414.9 $ 513.1", **P),
 C("initial_capex", "Process Plant", 113.3, "Process Plant $ 113.3 $ 89.4 $ 202.7", l1="process", l2="general", **P),
 C("initial_capex", "Additional Process Facilities", 30.9, "Additional Process Facilities $ 30.9 $ 25.2 $ 56.0", l1="process", l2="general", **P),
 C("initial_capex", "On-Site Infrastructure", 54.1, "On-Site Infrastructure $ 54.1 $ 2.0 $ 56.1", **P),
 C("initial_capex", "Off-Site Infrastructure", 16.5, "Off-Site Infrastructure $ 16.5 $ 0 $ 16.5", **P),
 C("initial_capex", "Total Direct Costs", 313.0, "Total Direct Costs $ 313.0 $ 531.4 $ 844.4", is_subtotal=True, **P),
 C("initial_capex", "Project Preliminaries", 36.5, "Project Preliminaries $ 36.5 $ 0 $ 36.5", l1="indirects", **P),
 C("initial_capex", "Indirect Costs Owners Costs", 44.2, "Indirect Costs Owners Costs $ 44.2 $ 0 $ 44.2", l1="indirects", **P),
 C("initial_capex", "Owner's Costs", 18.5, "Owner’s Costs $ 18.5 $ 0 $ 18.5", **P),
 C("initial_capex", "Contingency", 102.6, "Contingency $ 102.6 $ 47.2 $ 149.8", **P),
 C("initial_capex", "Total Capital Cost", 514.8, "Total Capital Cost $ 514.8 $ 578.6 $ 1,093.4", is_total=True, **P),
 C("sustaining", "Total sustaining", 578.6, "Total Capital Cost $ 514.8 $ 578.6 $ 1,093.4", is_total=True, **P),
]
U = dict(multiplier="", basis_unit="per_t_milled", page=45)
costs += [
 C("opex", "Mining", 37.36, "Mining 37.36 Process 23.39", l1="mining", **U),
 C("opex", "Process", 23.39, "Process 23.39 G&A 8.43", l1="processing", l2="other", **U),
 C("opex", "G&A", 8.43, "G&A 8.43 Total 79.93", l1="ga", **U),
 C("opex", "Total", 79.93, "Total 79.93", is_total=True, partial_breakdown=True, **U),
]
print(save(rid, rep, fs, facts, costs))
