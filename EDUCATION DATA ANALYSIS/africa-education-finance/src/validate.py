"""Compare extracted values with the numbers printed in the report.

Writes data/processed/validation.csv: one row per printed figure, with the
extracted value, the gap and whether it falls inside the rounding tolerance.
"""
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).resolve().parents[1] / "data" / "processed"
rd = lambda n: pd.read_csv(D / f"{n}.csv")
rows = []


def chk(kind, item, page, printed, extracted, tol):
    rows.append(dict(kind=kind, item=item, page=page, printed=printed, extracted=round(float(extracted), 2),
                     gap=round(float(extracted) - printed, 2), tolerance=tol,
                     match=bool(abs(extracted - printed) <= tol + 1e-9)))


f1 = rd("fig01_total_spending_by_source").pivot(index="year", columns="source", values="usd_bn")
printed = {"Government": [86, 90, 94, 96, 99, 103, 101, 109, 106, 109],
           "Households": [32, 34, 36, 37, 39, 39, 40, 42, 41, 42], "Aid": [5, 5, 4, 5, 5, 5, 5, 5, 7, 7]}
for s, v in printed.items():
    for y, p in zip(f1.index, v):
        chk("chart label", f"Fig 1 {s} {y} (US$bn)", 2, p, f1.loc[y, s], .7)
for y, p in {2018: 147, 2019: 156, 2020: 154, 2021: 159}.items():
    chk("text", f"Total spending {y} (US$bn)", 2, p, f1.loc[y].sum(), .7)

f2 = rd("fig02_spending_index").pivot_table(index="series", columns="year", values="index_2012_100")
for s, p in dict(COMESA=147, EAC=151, ECCAS=122, ECOWAS=127, IGAD=157, SADC=122, CENSAD=135, UMA=119, Central=148,
                 Northern=133, Southern=116, Western=127, Africa=130, Eastern=154).items():
    chk("chart label", f"Fig 2 {s} index 2021", 3, p, f2.loc[s, 2021], .7)
f3 = rd("fig03_spending_shares_by_rec").pivot(index="rec", columns="source", values="share_pct")
for r, s, p in [("ECCAS", "Government", 49), ("UMA", "Government", 72), ("SADC", "Government", 76), ("ECCAS", "Households", 43),
                ("ECCAS", "Aid", 8), ("SADC", "Households", 21), ("SADC", "Aid", 3)]:
    chk("text", f"{r} {s} share (%)", 3, p, f3.loc[r, s], .7)
f4 = rd("fig04_spending_pct_gdp").pivot_table(index="series", columns="year", values="pct_gdp")
for s, p in dict(Central=2.9, Eastern=3.3, Northern=3.9, Southern=6.6, Western=3.5, Africa=3.7, UMA=4.0, COMESA=3.7,
                 CENSAD=3.4, ECCAS=2.9, ECOWAS=3.6, IGAD=3.0, SADC=5.3).items():
    chk("chart label", f"Fig 4 {s} 2021 (% GDP)", 5, p, f4.loc[s, 2021], .06)
f5 = rd("fig05_spending_per_capita").pivot_table(index=["statistic", "series"], columns="year", values="usd_2021")
for st, d in {"median": dict(Central=72, Eastern=89, Northern=446, Southern=186, Western=91, Africa=98),
              "mean": dict(Central=142, Eastern=165, Northern=452, Southern=1018, Western=147, Africa=434)}.items():
    for s, p in d.items():
        chk("chart label", f"Fig 5 {st} {s} 2021 (US$)", 6, p, f5.loc[(st, s), 2021], 1.5)
for st, s, p in [("median", "Africa", 84), ("median", "Central", 61), ("mean", "Central", 158), ("mean", "Eastern", 125),
                 ("mean", "Northern", 410), ("mean", "Southern", 834), ("mean", "Western", 155), ("mean", "Africa", 406)]:
    chk("chart label", f"Fig 5 {st} {s} 2012 (US$)", 6, p, f5.loc[(st, s), 2012], 1.5)
f6 = rd("fig06_spending_vs_learning")
x = np.log(f6.spend_per_child_usd)
b, a = np.polyfit(x, f6.lays, 1)
chk("chart label", "Fig 6 slope", 7, .8384, b, .01)
chk("chart label", "Fig 6 intercept", 7, 1.1162, a, .01)
chk("chart label", "Fig 6 R-squared", 7, .4564, np.corrcoef(x, f6.lays)[0, 1] ** 2, .01)
chk("text", "Fig 6 number of countries", 7, 45, len(f6), 0)
f7 = rd("fig07_aid_by_level_ssa").groupby("year").usd_bn.sum()
chk("text", "Sub-Saharan aid 2020 (US$bn)", 8, 5.6, f7[2020], .06)
chk("text", "Sub-Saharan aid 2021 (US$bn)", 8, 4.5, f7[2021], .06)
chk("text", "Sub-Saharan aid change 2014-21 (%)", 8, 42, (f7[2021] / f7[2014] - 1) * 100, 1)
chk("text", "Sub-Saharan aid change 2020-21 (%)", 8, -23, (f7[2021] / f7[2020] - 1) * 100, 1)
f8 = rd("fig08_aid_by_donor").pivot(index="donor", columns="period", values="usd_bn")
for d, p in {"World Bank/IDA": 1.0, "United States": .5, "Germany": .3, "France": .3, "United Kingdom": .2, "EU": .2, "Canada": .1}.items():
    chk("chart label", f"Fig 8 {d} 2019-21 (US$bn)", 9, p, f8.loc[d, "2019-21"], .06)
chk("text", "UK aid change since mid-2010s (%)", 9, -43, (f8.loc["United Kingdom", "2019-21"] / f8.loc["United Kingdom", "2014-16"] - 1) * 100, 2)
f9 = rd("fig09_household_share").set_index(["country", "year", "group"]).share_of_consumption_pct
for c, y, g, p in [("Ethiopia", 2019, "Total", 1.7), ("Ethiopia", 2022, "Total", 1.3), ("Tanzania", 2015, "Total", 3.1),
                   ("Tanzania", 2021, "Total", 1.1), ("Burkina Faso", 2014, "Total", 1.9), ("Burkina Faso", 2019, "Total", 2.3),
                   ("Ghana", 2013, "Total", 5.9), ("Ghana", 2017, "Total", 8.2), ("Nigeria", 2016, "Total", 4.8),
                   ("Nigeria", 2019, "Total", 5.9), ("Burkina Faso", 2019, "Urban", 3.5), ("Burkina Faso", 2019, "Rural", 1.7),
                   ("Nigeria", 2019, "Poorest", 4.2), ("Côte d'Ivoire", 2019, "Poorest", 2.5), ("Côte d'Ivoire", 2019, "Richest", 1.7)]:
    chk("text", f"{c} {y} {g} household share (%)", 11, p, f9[(c, y, g)], .06)
f10 = rd("fig10_household_spending_by_level").pivot(index="country_year", columns="level", values="share_pct")
chk("text", "Burkina Faso primary + secondary (%)", 11, 96, f10.loc["Burkina Faso 2019", ["Primary", "Secondary"]].sum(), .7)
chk("text", "Ghana primary + secondary (%)", 11, 70, f10.loc["Ghana 2017", ["Primary", "Secondary"]].sum(), .7)
chk("text", "Ghana pre-primary (%)", 11, 12, f10.loc["Ghana 2017", "Pre-primary"], .7)
chk("text", "Ghana tertiary (%)", 11, 18, f10.loc["Ghana 2017", "Tertiary"], .7)
for r, p in {"SADC": 9, "EAC": 8.5, "ECCAS": -7.3}.items():
    chk("text", f"{r} spending change 2020-21 (%)", 2, p, (f2.loc[r, 2021] / f2.loc[r, 2020] - 1) * 100, .7)
t = rd("table01_benchmarks")
rated = t[t.share_of_gdp.isin(["Above 4%", "Below 4%"])]
chk("text", "Countries with 2020-23 data", 5, 42, len(rated), 0)
chk("text", "Countries meeting both benchmarks", 5, 12, ((rated.share_of_gdp == "Above 4%") & (rated.share_of_public_expenditure == "Above 15%")).sum(), 0)
chk("text", "Countries meeting neither benchmark", 5, 16, ((rated.share_of_gdp == "Below 4%") & (rated.share_of_public_expenditure == "Below 15%")).sum(), 0)

v = pd.DataFrame(rows)
v.to_csv(D / "validation.csv", index=False)
print(f"{v.match.sum()} of {len(v)} printed figures reproduced")
print(v[~v.match].to_string(index=False))
