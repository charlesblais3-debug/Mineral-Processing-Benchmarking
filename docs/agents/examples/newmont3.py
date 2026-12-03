import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from pipeline.extract.compose import F, C, save
base = dict(standard="S-K 1300", study_level="operating", effective_date="2025-12-31",
            effective_date_quote="Report current as at: December 31, 2025", project_status="operating", currency="USD", cost_base_year=2026)
B = dict(multiplier="B")
U = dict(multiplier="", basis_unit="per_t_milled")
# ---------------- Cadia
rid = "2026-02-19_newmont-corp-de_ex-96-2"
rep = dict(base, project="Cadia", title="Cadia Valley Operations New South Wales, Australia Technical Report Summary",
           primary_commodity="Au", by_products=["Cu", "Mo"], country="Australia", region="New South Wales", mine_type="underground")
fs = dict(unit_ops=["secondary_crush", "hpgr", "sag_mill", "ball_mill", "vertical_mill", "gravity", "flotation", "regrind"],
          quote="which included the addition of a HPGR circuit, ahead of the SAG mill, and a third ball mill and third flotation train")
facts = [
 F("throughput_mtpa", 34, "Mt/a", "incorporated into a LOM plan that includes a concentrator throughput increase to 33–35 Mt/a", statistic="design",
   context={"note": "midpoint of the stated 33–35 Mt/a; Concentrator 1 26 Mt/a + Concentrator 2 8 Mt/a"}),
 F("recovery_lom", 79, "%", "Recovery, gold % 79", metal="Au", statistic="lom_average"),
 F("recovery_lom", 84, "%", "Recovery, copper % 84", metal="Cu", statistic="lom_average"),
 F("metal_price", 2000, "USD/oz", "2026 is evaluated at a gold price of US$2,000/oz; with the copper price at US$3.75/lb", metal="Au"),
 F("metal_price", 3.75, "USD/lb", "2026 is evaluated at a gold price of US$2,000/oz; with the copper price at US$3.75/lb", metal="Cu"),
 F("npv_after_tax", 2600, "MUSD", "The NPV5% is US$2.6 B", context={"discount_rate_pct": 5}),
]
costs = [
 C("sustaining", "Mining", 4.1, "Mining US$ billion 4.1 Processing US$ billion 4.9", **B),
 C("sustaining", "Processing", 4.9, "Processing US$ billion 4.9 Site general", l1="process", l2="general", **B),
 C("sustaining", "Site general and administrative", 0.6, "Site general and administrative US$ billion 0.6", l1="onsite_infra", **B),
 C("sustaining", "Total Capital", 9.7, "Total Capital US$ billion 9.7", is_total=True, tolerance_pct=5, **B),
 C("opex", "Mining (LOM)", 7.1, "Mining US$ billion 7.1 Processing US$ billion 10.8", l1="mining", **B),
 C("opex", "Processing (LOM)", 10.8, "Processing US$ billion 10.8 General", l1="processing", l2="other", **B),
 C("opex", "General and administrative (LOM)", 4.1, "General and administrative US$ billion 4.1 Total Operating", l1="ga", **B),
 C("opex", "Total Operating Costs (LOM)", 22.0, "Total Operating Costs US$ billion 22.0", is_total=True, tolerance_pct=5, **B),
 C("opex", "Mining", 7.06, "Mining US$/t mined 7.06", multiplier="", basis_unit="per_t_mined"),
 C("opex", "Process", 10.72, "Process US$/t milled 10.72", l1="processing", l2="other", **U),
 C("opex", "G&A", 4.11, "G&A US$/t milled 4.11", l1="ga", **U),
]
print("cadia", save(rid, rep, fs, facts, costs, near=37))
# ---------------- Lihir
rid = "2026-02-19_newmont-corp-de_ex-96-3"
rep = dict(base, project="Lihir", title="Lihir Operations Papua New Guinea Technical Report Summary",
           primary_commodity="Au", by_products=[], country="Papua New Guinea", region="New Ireland", mine_type="open_pit")
fs = dict(unit_ops=["primary_jaw", "sag_mill", "pebble_crush", "ball_mill", "flotation", "pox", "cil", "elution_ew"],
          quote="The plant upgrade added primary jaw crushers, another grinding circuit (HGO2), another autoclave (AC4), and oxygen plant, as well as a second CIL circuit.")
facts = [
 F("throughput_mtpa", 11.5, "Mt/a", "The nominal plant capacity was 11–12 Mt/a; however, actual throughput was about 9–10 Mt/a.", statistic="design",
   context={"note": "midpoint of the stated nominal 11–12 Mt/a after the 2013 MOPU expansion; actual 9–10 Mt/a"}),
 F("head_grade_lom", 2.26, "g/t", "Tonnage treated Mt 220.2 Gold grade g/t 2.26", metal="Au", statistic="lom_average"),
 F("metal_price", 2000, "USD/oz", "Metal price, gold US$/oz 2,000 Tonnage treated", metal="Au"),
 F("npv_after_tax", 2000, "MUSD", "Net Present Value US$ billion 2.0", context={"discount_rate_pct": 10}),
 F("exchange_rate", 4.00, "PGK/USD", "Exchange rate US dollar : PNG kina 1:4.00", context={"pair": "PGK per USD"}),
]
costs = [
 C("sustaining", "Mining (sustaining)", 0.6, "Mining (sustaining) US$ billion 0.6", **B),
 C("sustaining", "Processing (sustaining)", 0.7, "Processing (sustaining) US$ billion 0.7", l1="process", l2="general", **B),
 C("sustaining", "General and administrative (sustaining)", 0.4, "General and administrative (sustaining) US$ billion 0.4", l1="onsite_infra", **B),
 C("growth", "Development capital", 0.5, "Development capital US$ billion 0.5", l1="other", **B),
 C("opex", "Mining cost", 21.61, "Mining cost US$/t ore milled 21.61", l1="mining", **U),
 C("opex", "Ore treatment", 37.37, "Ore treatment US$/t ore milled 37.37", l1="processing", l2="other", **U),
 C("opex", "G&A", 14.03, "G&A US$/t ore milled 14.03", l1="ga", **U),
 C("opex", "Total Site Operating Costs", 73.01, "Total Site Operating Costs US$/t ore milled 73.01", is_total=True, **U),
]
print("lihir", save(rid, rep, fs, facts, costs, near=37))
# ---------------- Ahafo South
rid = "2026-02-19_newmont-corp-de_ex-96-4"
rep = dict(base, project="Ahafo South", title="Ahafo Complex Ghana Technical Report Summary (Ahafo South figures)",
           primary_commodity="Au", by_products=[], country="Ghana", region="Ahafo", mine_type="open_pit_and_underground")
fs = dict(unit_ops=["sag_mill", "pebble_crush", "ball_mill", "cil", "elution_ew"],
          quote="The thickener feed is pumped through 13 carbon-in-leach (CIL) tanks.")
facts = [
 F("throughput_mtpa", 10, "Mt/a", "The LOM plan assumes an average 10 Mt/a throughput rate from 2026–2037.", statistic="lom_average"),
 F("grind_p80_um", 106, "µm", "This is followed by closed-circuit ball milling to a P80 size of 106 µm for Line 1.", statistic="design"),
 F("head_grade_lom", 1.56, "g/t", "Milled ore Tonnage M tonnes 81 Gold grade g/t 1.56", metal="Au", statistic="lom_average"),
 F("metal_price", 2000, "USD/oz", "Table 19-1: Cashflow Summary Table, Ahafo South Item Unit Value Metal prices Gold US$/oz 2,000", metal="Au"),
 F("npv_after_tax", 500, "MUSD", "The NPV8% for Ahafo South is $0.5 B", context={"discount_rate_pct": 8}),
]
q1 = "Table 18-1: Capital Cost Estimate Area Unit Ahafo South Ahafo North Ahafo Complex"
costs = [
 C("sustaining", "Mining, open pit", 0.2, "Mining, open pit US$ billion 0.2 0.3 0.5", **B),
 C("sustaining", "Mining, underground", 0.2, "Mining, underground US$ billion 0.2 0.3 0.5", **B),
 C("sustaining", "Process", 0.3, "Process US$ billion 0.3 0.3 0.6", l1="process", l2="general", **B),
 C("sustaining", "Total (Ahafo South)", 0.7, "Total US$ billion 0.7 0.9 1.6", is_total=True, tolerance_pct=15, **B),
 C("opex", "Open pit mining costs", 4.37, "Open pit mining costs US$/t mined 4.37 3.27 3.59", multiplier="", basis_unit="per_t_mined"),
 C("opex", "Processing costs", 16.93, "Processing costs US$/t processed 16.93 18.16 17.48", l1="processing", l2="other", **U),
 C("opex", "G&A costs", 8.63, "G&A costs US$/t processed 8.63 11.41 9.87", l1="ga", **U),
]
print("ahafo", save(rid, rep, fs, facts, costs, near=37))
