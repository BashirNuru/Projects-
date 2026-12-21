"""
clean.py - Load, validate and tidy the IRENA Off-grid Renewable Energy Statistics 2025 extract.

The raw extract mixes three kinds of rows that must not be summed together:
  * headline indicators (e.g. "Other off-grid solar PV", "Solar pumps")
  * "of which" breakdowns of a headline (e.g. "Other off-grid solar PV (of which health)")
  * derived aggregates that IRENA adds for convenience (e.g. "Solar lights and solar home
    systems (SHS)", "Total biogas production")
Adding them all double counts capacity. This script labels every indicator with a role so
that the analysis only ever sums non-overlapping building blocks.

Usage:
    python src/clean.py            # reads data/raw/, writes data/processed/
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "IRENA_OFGStats_Extract_2025.xlsx"
OUT = ROOT / "data" / "processed"

# --------------------------------------------------------------------------------------
# Indicator dictionary: Technology -> (short name, theme, role, parent headline)
#   role = "headline"   : additive building block, safe to sum within its theme/unit
#          "component"  : an "of which" split of a headline (do not add to the headline)
#          "aggregate"  : derived total that duplicates headlines (do not add)
# theme = electricity_capacity | cooking_capacity | electricity_access | cooking_access | biogas
# --------------------------------------------------------------------------------------
INDICATORS = {
    # ---- Off-grid electricity capacity (MW)
    "Solar home systems (SHS 11-50 W)":  ("SHS 11-50 W", "electricity_capacity", "headline", None),
    "Solar home systems (SHS >50 W)":    ("SHS >50 W", "electricity_capacity", "headline", None),
    "Solar lights (<11 W)":              ("Solar lights <11 W", "electricity_capacity", "headline", None),
    "Solar mini-grids":                  ("Solar mini-grids", "electricity_capacity", "headline", None),
    "Solar pumps":                       ("Solar pumps", "electricity_capacity", "headline", None),
    "Other off-grid solar PV":           ("Other solar PV", "electricity_capacity", "headline", None),
    "Hydropower":                        ("Hydropower", "electricity_capacity", "headline", None),
    "Onshore wind energy":               ("Onshore wind", "electricity_capacity", "headline", None),
    "Other solid biofuels (electricity)": ("Solid biofuels", "electricity_capacity", "headline", None),
    "Biogas (electricity)":              ("Biogas power", "electricity_capacity", "headline", None),
    "Solar lights and solar home systems (SHS)": ("Lights + SHS (derived)", "electricity_capacity", "aggregate", None),
    "Solar pumps (agriculture)":         ("Pumps: agriculture", "electricity_capacity", "component", "Solar pumps"),
    "Solar pumps (public water supply)": ("Pumps: public water", "electricity_capacity", "component", "Solar pumps"),
    # ---- Cooking-related capacity (MW) - kept apart from electricity
    "Solar cookers":                     ("Solar cookers", "cooking_capacity", "headline", None),
    "Ethanol cookers":                   ("Ethanol cookers", "cooking_capacity", "headline", None),
    # ---- Access, thousand people
    "Number of people using solar lights (<11 W)":  ("Solar lights <11 W", "electricity_access", "headline", None),
    "Number of people using SHS (11-50 W)":          ("SHS 11-50 W", "electricity_access", "headline", None),
    "Number of people using SHS (>50 W)":            ("SHS >50 W", "electricity_access", "headline", None),
    "Number of people connected to solar mini-grids (Tier 1)":  ("Mini-grid Tier 1", "electricity_access", "headline", None),
    "Number of people connected to solar mini-grids (Tier 2+)": ("Mini-grid Tier 2+", "electricity_access", "headline", None),
    "Number of people connected to hydropower":      ("Hydropower", "electricity_access", "headline", None),
    "Number of people using biogas electricity":     ("Biogas power", "electricity_access", "headline", None),
    "Number of people using biogas for cooking":     ("Biogas cooking", "cooking_access", "headline", None),
    "Number of people served by solar cookers":      ("Solar cookers", "cooking_access", "headline", None),
    "Number of people served by ethanol cookers":    ("Ethanol cookers", "cooking_access", "headline", None),
    # ---- Biogas production (thousand m3)
    "Total biogas production":                       ("Total biogas", "biogas", "aggregate", None),
    "Production of biogas for cooking":              ("Cooking", "biogas", "headline", None),
    "Production of biogas for agriculture":          ("Agriculture", "biogas", "headline", None),
    "Production of biogas for industry":             ("Industry", "biogas", "headline", None),
    "Production of biogas for commercial and public services": ("Commercial/public", "biogas", "headline", None),
    "Production of biogas for off-grid electricity": ("Electricity", "biogas", "headline", None),
}
# All "Other off-grid solar PV (of which X)" rows are components of "Other solar PV"
for use in ["agriculture", "commercial/public", "communication", "education", "health", "industry",
            "multi-purpose", "not specified", "public lighting", "residential", "tourism"]:
    INDICATORS[f"Other off-grid solar PV (of which {use})"] = (
        f"PV: {use}", "electricity_capacity", "component", "Other solar PV")

RENAME = {"UN Sub-region": "subregion", "IRENA Label": "label", "ISO Code": "iso3",
          "Group Technology": "tech_group", "Sub-Technology": "sub_tech", "Technology": "technology",
          "DataType": "data_type", "Value": "value", "Unit": "unit", "Year": "year",
          "Region": "region", "Country": "country", "Flow": "flow"}


def load_raw(path=RAW) -> pd.DataFrame:
    return pd.read_excel(path, sheet_name="data")


def clean(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (tidy dataframe, data-quality log)."""
    log = []
    df = raw.rename(columns=RENAME).drop(columns=["Product Code", "Ptype", "Publication"])
    log.append(("raw rows", len(df)))

    unknown = set(df.technology) - set(INDICATORS)
    assert not unknown, f"Unmapped indicators: {unknown}"
    meta = pd.DataFrame.from_dict(INDICATORS, orient="index",
                                  columns=["indicator", "theme", "role", "parent"])
    df = df.join(meta, on="technology")

    # 1. Missing values (all are the derived Lights+SHS aggregate for 2023-24)
    na = df.value.isna()
    log.append(("missing values (dropped)", int(na.sum())))
    log.append(("  of which derived aggregate rows", int((na & (df.role == "aggregate")).sum())))
    df = df[~na]

    # 2. Negative values: physically impossible stocks (Kiribati 2009 reporting artefact)
    neg = df.value < 0
    log.append(("negative values (set to 0, flagged)", int(neg.sum())))
    df["flag_negative"] = neg
    df.loc[neg, "value"] = 0.0

    # 3. Duplicates
    keys = ["iso3", "technology", "year"]
    dup = df.duplicated(keys)
    log.append(("duplicate country-indicator-year rows", int(dup.sum())))
    df = df[~dup]

    # 4. Friendlier country names ("Bahamas (the)" -> "Bahamas")
    df["country"] = df["country"].str.replace(r"\s*\(the\)$", "", regex=True)
    df["country"] = df["country"].replace({
        "Bolivia (Plurinational State of)": "Bolivia",
        "Venezuela (Bolivarian Republic of)": "Venezuela",
        "Iran (Islamic Republic of)": "Iran",
        "Lao People's Democratic Republic": "Lao PDR",
        "Micronesia (Federated States of)": "Micronesia",
        "United Republic of Tanzania": "Tanzania",
        "Democratic Republic of the Congo": "DR Congo",
        "Syrian Arab Republic": "Syria",
        "Republic of Moldova": "Moldova",
        "Viet Nam": "Vietnam",
    })
    df["year"] = df["year"].astype(int)
    log.append(("clean rows", len(df)))
    log.append(("countries", df.iso3.nunique()))
    log.append(("years", f"{df.year.min()}-{df.year.max()}"))
    return df.reset_index(drop=True), pd.DataFrame(log, columns=["check", "result"])


def build_tables(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """Analysis-ready wide/long tables built only from additive (headline) indicators."""
    h = df[df.role == "headline"]
    cap = h[h.theme == "electricity_capacity"]
    acc = h[h.theme == "electricity_access"]
    tables = {
        "capacity_long": cap[["region", "subregion", "country", "iso3", "tech_group",
                              "indicator", "year", "value"]].rename(columns={"value": "mw"}),
        "access_long": acc[["region", "subregion", "country", "iso3", "tech_group",
                            "indicator", "year", "value"]].rename(columns={"value": "thousand_people"}),
        "country_year_summary": (
            cap.groupby(["region", "country", "iso3", "year"]).value.sum().rename("offgrid_mw").to_frame()
            .join(acc.groupby(["region", "country", "iso3", "year"]).value.sum().rename("people_served_k"))
            .reset_index()
        ),
    }
    return tables


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    tidy, qlog = clean(load_raw())
    tidy.to_csv(OUT / "offgrid_tidy.csv", index=False)
    qlog.to_csv(OUT / "data_quality_log.csv", index=False)
    for name, t in build_tables(tidy).items():
        t.to_csv(OUT / f"{name}.csv", index=False)
    meta = pd.DataFrame.from_dict(INDICATORS, orient="index",
                                  columns=["indicator", "theme", "role", "parent"])
    meta.rename_axis("irena_technology").to_csv(OUT / "indicator_dictionary.csv")
    print(qlog.to_string(index=False))
