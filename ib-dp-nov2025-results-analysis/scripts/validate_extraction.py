"""Arithmetic checks on the CSVs extracted from the IB DP November 2025 bulletin."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
ok = True
def check(name, cond):
    global ok
    print(("PASS " if cond else "FAIL ") + name); ok &= bool(cond)

s = pd.read_csv(RAW / "subject_grades_2025.csv")
pct = [f"pct_{k}" for k in ["N", 1, 2, 3, 4, 5, 6, 7]]
check("104 subject rows", len(s) == 104)
check("subject grade % sum to 100 ± 0.35", ((s[pct].sum(axis=1) - 100).abs() <= 0.35).all())
g = s[pct[1:]].to_numpy(); implied = (g * np.arange(1, 8)).sum(1) / g.sum(1)
check("published mean = implied mean ± 0.06", (np.abs(implied - s.mean_grade) <= 0.06).all())
grp = pd.read_csv(RAW / "subject_group_grades_2025.csv").set_index("subject_group").students
diff = grp - s.groupby("subject_group").students.sum()
check("group totals reconcile (gaps only from <10-student subjects)", diff.between(0, 6 * 9).all())
c = pd.read_csv(RAW / "students_by_country_2025.csv")
check("134 countries", len(c) == 134)
r = pd.read_csv(RAW / "students_by_region.csv").query("year == 2025").set_index("region").students
agg = c.groupby("region").agg(n=("students", "sum"), k=("suppressed_lt10", "sum"))
check("country counts reconcile with region totals", ((r - agg.n) >= agg.k).all() and ((r - agg.n) <= 9 * agg.k).all())
check("regional students sum to 23,006", r.sum() == 23006)
d = pd.read_csv(RAW / "diplomas_awarded_by_region.csv").query("year == 2025").diplomas_awarded.sum()
check("2025 diplomas by region = 13,780 awarded", d == 13780)
sch = pd.read_csv(RAW / "schools_by_region.csv").groupby("year").schools.sum()
yoy = pd.read_csv(RAW / "year_on_year_growth.csv").set_index("year").schools
check("schools by region match year-on-year totals", (sch == yoy).all())
sys.exit(0 if ok else 1)
