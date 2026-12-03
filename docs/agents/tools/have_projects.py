"""Print the projects already in the database (commodity, name, country, latest effective date, study levels),
one per line, tab-separated. Search agents read this list so they skip what we already have.
Usage: python docs/agents/tools/have_projects.py > <scratch>/have_projects.txt"""
import pathlib, sqlite3
db = sqlite3.connect(str(pathlib.Path(__file__).resolve().parents[3] / "data" / "benchmark.db"))
for row in db.execute("SELECT p.primary_commodity, p.name, p.country, max(r.effective_date), group_concat(DISTINCT r.study_level) "
                      "FROM projects p JOIN reports r ON r.project_id = p.id GROUP BY p.id ORDER BY 1, 2"):
    print("\t".join(str(x) for x in row))
