TASK: find publicly posted technical reports for metal-mining projects, so a benchmarking database can grow. You only FIND and VERIFY links; you do not extract data.

WHAT COUNTS
- A technical report: NI 43-101, JORC (ASX feasibility / pre-feasibility / scoping study announcement with the full study summary, usually 30-200 pages), or SEC S-K 1300 technical report summary.
- It must contain project economics or operating costs: a PEA / scoping study, PFS, FS, or an operating-mine report with capital and operating costs. Resource-only or exploration reports do NOT count.
- Projects whose primary commodity is in YOUR COMMODITIES below.

WHERE TO LOOK (allowed sources only)
- The company's own website (technical reports / investors / projects pages) and its PDF links.
- ASX announcement PDFs (announcements.asx.com.au/asxpdf/... or www.asx.com.au/asxpdf/...) for ASX-listed companies.
- SEC EDGAR is already fully covered: do not return sec.gov links.
- NOT allowed: SEDAR+ (and anything that circumvents its bot protection), mirrors or aggregators (minedocs, miningdataonline, weblink, Scribd, docplayer, studylib, any document-sharing site), anything behind a login, CAPTCHA or paywall. If a site blocks automated access, skip it; never try to get around it.
- Do not include personal or identifying information about anyone in search queries.

ALREADY IN THE DATABASE
<a list of projects already in the database: run docs/agents/tools/have_projects.py> lists commodity, project, country, effective date of our latest report, study levels. Also skip every URL already in reports/catalog.csv (grep it) and in reports/_candidates/*.csv.
A project already in the database counts only if you find a NEWER economic study (later effective date, or a higher study level) than the one listed.

HOW
1. Brainstorm candidate projects for your commodities: development projects with recent PEA/PFS/FS (2015 or later preferred), and operating mines whose owners post technical reports. Think across regions (Australia, Canada, USA, Latin America, Africa, Europe, Asia).
2. Use WebSearch to find the company page that hosts the report, then WebFetch that page to read the PDF link. Prefer the company's "technical reports" page.
3. VERIFY each link: WebFetch the PDF URL itself and confirm it loads and is the report (title page / table of contents mention the project and the study). Mark verified = yes only if you saw that. Links that fail or redirect to an HTML page are dropped.
4. Aim for 20-30 verified rows. Quality over quantity: one row per project (the latest economic study).

OUTPUT (two files)
a) CSV at the path given below, header exactly:
url,issuer,project,commodity,ore_type,standard,study_level,report_date,effective_date,source_page,verified,notes
- commodity: one of Au, Cu, Ni, Fe, Ag, Zn, Li, PGM (Zn covers zinc-lead). study_level: PEA, PFS, FS or operating. standard: NI 43-101, JORC or S-K 1300.
- dates ISO (YYYY-MM-DD) when known, else blank. notes: one short line (flowsheet / why it matters). Quote fields containing commas.
b) YAML issuer list at the path given below, one line per company:
- { name: <company>, site: <homepage>, commodity: <code>, projects: [<names>], pages: [<page(s) where the reports are listed>] }

FINISH with: number of verified rows per commodity, and sites that blocked you (skipped).

PER ROUND: append YOUR COMMODITIES, the CSV path (reports/_candidates/<round>.csv) and the YAML path (reports/_candidates/<round>_issuers.yaml).
