import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
from pipeline.extract.compose import F, C, save
rid = "2023-09-21_northern-dynasty-minerals-ltd_ex-99-1"
rep = dict(project="Pebble", title="Pebble Project NI 43-101 Technical Report Update and Preliminary Economic Assessment", standard="NI 43-101",
           study_level="PEA", effective_date="2023-08-21", effective_date_quote="Effective Date: August 21, 2023",
           primary_commodity="Cu", by_products=["Au", "Mo", "Ag", "Re"], country="USA", region="Alaska", mine_type="open_pit",
           project_status="study", currency="USD", cost_base_year=2023)
fs = dict(unit_ops=["sag_mill", "pebble_crush", "ball_mill", "flotation", "regrind"],
          quote="two 42 ft diameter x 27 ft effective grinding length (EGL) SAG mills each with 30 MW gearless drive")
facts = [
 F("throughput_tpd", 180000, "st/d", "The proposed processing plant is designed to process mineralized feed material at a rate of 180,000 tons per day.", statistic="design",
   context={"note": "short tons"}),
 F("grind_p80_um", 135, "µm", "adjusted to an increased primary grind size (from 125 µm to 135 µm)", statistic="design"),
 F("strip_ratio", 0.12, "t:t", "for a low life-of-mine strip ratio of waste to mineralized material of 0.12:1", statistic="lom_average"),
 F("npv_after_tax", 2233, "MUSD", "Post – Tax NPV at 7% $M 2,233", context={"discount_rate_pct": 7}),
 F("irr_after_tax", 16.2, "%", "Post – Tax IRR % 16.2"),
 F("payback_years", 4.6, "years", "Post – Tax Payback Period years 4.6"),
]
P = dict(page=53)
costs = [
 C("initial_capex", "Open Pit Mining", 415.2, "Open Pit Mining 415.2 192.7 607.9", **P),
 C("initial_capex", "Process Plant", 910.6, "Process Plant 910.6 n/a 910.6", l1="process", l2="general", **P),
 C("initial_capex", "Earthworks, Tailings and Water Management", 651.3, "Earthworks, Tailings and Water Management 651.3 842.9 1,494.2", l1="tailings_water", **P),
 C("initial_capex", "Site General", 127.6, "Site General 127.6 n/a 127.6", l1="onsite_infra", **P),
 C("initial_capex", "Water Treatment Plants", 315.5, "Water Treatment Plants 315.5 n/a 315.5", l1="tailings_water", **P),
 C("initial_capex", "On-Site Infrastructure", 251.7, "On-Site Infrastructure 251.7 n/a 251.7", **P),
 C("initial_capex", "Power Supply", 702.6, "Power Supply 702.6 n/a 702.6", l1="offsite_infra", **P),
 C("initial_capex", "Natural Gas Line", 505.3, "Natural Gas Line 505.3 n/a 505.3", l1="offsite_infra", **P),
 C("initial_capex", "Marine Terminal Site", 253.5, "Marine Terminal Site 253.5 n/a 253.5", l1="offsite_infra", **P),
 C("initial_capex", "Ferry", 54.3, "Ferry 54.3 n/a 54.3", l1="offsite_infra", **P),
 C("initial_capex", "External Access Roads", 507.4, "External Access Roads 507.4 18.4 525.8", l1="offsite_infra", **P),
 C("initial_capex", "Total Directs", 4694.9, "Total Directs 4,694.9 1,054.1 5,749.0", is_subtotal=True, **P),
 C("initial_capex", "Indirect Costs", 917.9, "Indirect Costs 917.9 99.9 1,017.8", l1="indirects", **P),
 C("initial_capex", "Owner's Costs", 353.0, "Owner's Costs 353.0 10.0 363.0", **P),
 C("initial_capex", "Contingency", 806.8, "Contingency 806.8 129.1 936.0", **P),
 C("initial_capex", "Total", 6772.6, "Total 6,772.6", is_total=True, **P),
]
U = dict(multiplier="", basis_unit="per_t_milled", per_short_ton=True, page=54)
costs += [
 C("opex", "General & Administrative", 0.97, "General & Administrative 62.5 0.97", l1="ga", **U),
 C("opex", "Open Pit Mining", 1.97, "Open Pit Mining 127.2 1.97", l1="mining", **U),
 C("opex", "Mineralized Material Handling & Process Plant", 4.99, "Mineralized Material Handling & Process Plant 321.7 4.99", l1="processing", l2="other", **U),
 C("opex", "Tailings Operation & Maintenance", 0.22, "Tailings Operation & Maintenance 14.4 0.22", l1="tailings_water", **U),
 C("opex", "Water Treatment Plant", 0.38, "Water Treatment Plant 24.6 0.38", l1="tailings_water", **U),
 C("opex", "Marine Facilities", 0.52, "Marine Facilities 33.3 0.52", l1="offsite", l2="transport", **U),
 C("opex", "Ferry", 0.22, "Ferry 13.9 0.22", l1="offsite", l2="transport", **U),
 C("opex", "Access Road", 0.25, "Access Road 1 16.3 0.25", l1="offsite", l2="transport", **U),
 C("opex", "Infrastructure Lease", 4.44, "Infrastructure Lease 286.5 4.44", l1="other", **U),
 C("opex", "Total", 13.95, "Total 900.3 13.95", is_total=True, **U),
]
print(save(rid, rep, fs, facts, costs))
