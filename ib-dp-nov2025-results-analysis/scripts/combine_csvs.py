"""Combine every table in data/raw/ into ONE tidy (long-format) CSV:
data/ib_dp_nov2025_all_tables_long.csv

Columns: table, year, region, subject_group, subject, category, metric, value, value_text
- one row per single number in the bulletin
- `category` holds whatever other dimension the table has (grade, points band, cohort size, country, ...)
- `value_text` keeps the published text when a value is suppressed ("<10")
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "ib_dp_nov2025_all_tables_long.csv"
DIMS = {"year", "region", "subject_group", "subject", "subject_subgroup"}
CAT_COLS = ["category", "grade", "points_band", "result", "cohort_size", "working_language", "language",
            "country", "dimension", "group", "region_code"]

frames = []
for f in sorted(RAW.glob("*.csv")):
    df = pd.read_csv(f)
    table = f.stem
    if table == "students_by_country_2025":
        df = df.rename(columns={"students_published": "value_text"}).drop(columns=["suppressed_lt10"])
        df["metric"] = "students"
        df["value"] = df.pop("students")
        df = df.rename(columns={"country": "category"})
        df["year"] = 2025
    else:
        if table == "session_overview_2025":
            df = df.drop(columns=["unit"]).assign(year=2025, table=table)
            frames.append(df); continue
        if table == "distribution_shares_2025":
            df["category"] = df.pop("dimension") + ": " + df.pop("group")
        if table == "subject_grades_2025":
            df["subject_group"] = df["subject_group"] + " / " + df.pop("subject_subgroup")
        cats = [c for c in CAT_COLS if c in df.columns]
        if len(cats) > 1:  # merge several descriptive columns into one
            df["category"] = df[cats].astype(str).agg(" | ".join, axis=1); df = df.drop(columns=[c for c in cats if c != "category"])
        elif cats and cats[0] != "category":
            df = df.rename(columns={cats[0]: "category"})
        id_vars = [c for c in df.columns if c in DIMS or c == "category"]
        val_vars = [c for c in df.columns if c not in id_vars]
        # wide year columns (e.g. "2021") become the year dimension
        if all(v.isdigit() for v in val_vars):
            df = df.melt(id_vars=id_vars, value_vars=val_vars, var_name="year", value_name="value")
            df["metric"] = {"total_points_grouped": "pct_students"}.get(table, "count")
        else:
            df = df.melt(id_vars=id_vars, value_vars=val_vars, var_name="metric", value_name="value")
    df["table"] = table
    if "year" not in df and table.endswith("_2025"):
        df["year"] = 2025
    frames.append(df)

long = pd.concat(frames, ignore_index=True)
cols = ["table", "year", "region", "subject_group", "subject", "category", "metric", "value", "value_text"]
for c in cols:
    if c not in long: long[c] = pd.NA
long = long[cols]
long["year"] = pd.to_numeric(long["year"]).astype("Int64")
long["value_text"] = long["value_text"].fillna(long["value"].map(lambda v: "" if pd.isna(v) else f"{v:g}"))
sup = (long.table == "points_by_result_2025") & long.category.eq("35-39 | Diploma not awarded") & long.metric.eq("students")
long.loc[sup, "value_text"] = "<10"
long.to_csv(OUT, index=False)
print(OUT, long.shape)
print(long.groupby("table").size().to_string())
