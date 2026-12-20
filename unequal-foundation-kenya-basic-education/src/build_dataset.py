"""
Build a tidy county-level dataset from tables extracted from the
2024 Kenya Basic Education School Census Report (KNBS, published Nov 2026).

Usage:  python src/build_dataset.py
Output: data/processed/county_indicators.csv
        data/processed/validation_report.txt
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"

# Former provinces - used only as a regional grouping for colour/labels.
REGION = {
    "Coast": ["Mombasa", "Kwale", "Kilifi", "Tana River", "Lamu", "Taita/Taveta"],
    "North Eastern": ["Garissa", "Wajir", "Mandera"],
    "Eastern": ["Marsabit", "Isiolo", "Meru", "Tharaka-Nithi", "Embu", "Kitui",
                "Machakos", "Makueni"],
    "Central": ["Nyandarua", "Nyeri", "Kirinyaga", "Murang'a", "Kiambu"],
    "Rift Valley": ["Turkana", "West Pokot", "Samburu", "Trans Nzoia", "Uasin Gishu",
                    "Elgeyo/Marakwet", "Nandi", "Baringo", "Laikipia", "Nakuru",
                    "Narok", "Kajiado", "Kericho", "Bomet"],
    "Western": ["Kakamega", "Vihiga", "Bungoma", "Busia"],
    "Nyanza": ["Siaya", "Kisumu", "Homa Bay", "Migori", "Kisii", "Nyamira"],
    "Nairobi": ["Nairobi City"],
}
COUNTY_TO_REGION = {c: r for r, cs in REGION.items() for c in cs}


def read(name: str) -> pd.DataFrame:
    df = pd.read_csv(RAW / name, thousands=",")
    df["County"] = df["County"].str.replace("’", "'", regex=False).str.strip()
    return df


def split(df):
    return df[df.County != "Kenya"].copy(), df[df.County == "Kenya"].copy()


def validate(log):
    """Reconcile county rows against the national row for each table."""
    ok = True
    schools = read("t2_2_schools_by_county.csv")
    for col in ["PrePrimary", "Primary", "Junior", "Secondary"]:
        log.append(f"T2.2 {col}: county sum = {schools[col].sum():,}")

    enr, ke = split(read("t4_2_enrolment_by_county.csv"))
    for col in ["PrePrimary", "Primary", "Junior", "Secondary", "PreVocational", "International"]:
        diff = enr[col].sum() - ke[col].iloc[0]
        ok &= diff == 0
        log.append(f"T4.2 {col}: county sum - national = {diff}")
    comp = enr[["PrePrimary", "Primary", "Junior", "Secondary",
                "PreVocational", "International"]].sum(axis=1)
    bad = enr.loc[comp != enr.AllLevels, "County"].tolist()
    log.append(f"T4.2 printed 'All Levels' differs from component sum in: {bad} "
               "(source inconsistency; total recomputed from components)")

    for f in ["t9_5_primary_lighting_energy.csv", "t8_3_primary_water.csv"]:
        c, _ = split(read(f))
        m = c.merge(schools[["County", "Primary"]], on="County")
        same = (m.Schools == m.Primary).all() and len(m) == 47
        ok &= same
        log.append(f"{f}: primary school counts match T2.2 for all 47 counties = {same}")

    for f in ["t10_12_primary_internet.csv", "t10_8_primary_computers.csv"]:
        c, k = split(read(f))
        w = (c.Total_n * c.Total_pct).sum() / c.Total_n.sum()
        ok &= abs(w - k.Total_pct.iloc[0]) < 0.1
        log.append(f"{f}: school-weighted county % = {w:.1f} vs national {k.Total_pct.iloc[0]}")
    own, k = split(read("t2_5_schools_by_ownership.csv"))
    for col in own.columns[1:]:
        diff = own[col].sum() - k[col].iloc[0]
        ok &= diff == 0
    lv = own.merge(schools, on="County")
    same = ((lv.PP_Public + lv.PP_Private == lv.PrePrimary) & (lv.Pri_Public + lv.Pri_Private == lv.Primary)
            & (lv.Jun_Public + lv.Jun_Private == lv.Junior) & (lv.Sec_Public + lv.Sec_Private == lv.Secondary)).all()
    ok &= same
    log.append(f"T2.5 ownership: all columns sum to national; public+private by level match T2.2 = {same}")
    net, _ = split(read("t10_12_primary_internet.csv"))
    d = (own.merge(net, on="County").eval("Pri_Public - Public_n")).abs().sum()
    log.append(f"T2.5 vs T10.12: {d} primary schools classified differently as public/private "
               "(source inconsistency; T2.5 used for ownership counts)")
    intl, k = split(read("t2_7_international_schools.csv"))
    ok &= intl.International.sum() == k.International.iloc[0]
    log.append(f"T2.7 international schools: {len(intl)} counties, sum = {intl.International.sum()} "
               f"vs national {k.International.iloc[0]} (other counties have none)")
    return ok


def build() -> pd.DataFrame:
    schools = read("t2_2_schools_by_county.csv")
    enr, _ = split(read("t4_2_enrolment_by_county.csv"))
    ltr, _ = split(read("t5_6_5_7_learner_teacher_ratio.csv"))
    energy, _ = split(read("t9_5_primary_lighting_energy.csv"))
    net, _ = split(read("t10_12_primary_internet.csv"))
    comp, _ = split(read("t10_8_primary_computers.csv"))
    water, _ = split(read("t8_3_primary_water.csv"))
    wash, _ = split(read("t8_8_primary_handwashing.csv"))
    meals, _ = split(read("t11_33_primary_meals.csv"))

    df = pd.DataFrame({"County": schools.County})
    df["region"] = df.County.map(COUNTY_TO_REGION)

    df = df.merge(schools[["County", "Primary", "Junior", "Secondary"]]
                  .rename(columns={"Primary": "primary_schools",
                                   "Junior": "junior_schools",
                                   "Secondary": "secondary_schools"}), on="County")
    enr = enr.fillna(0)
    enr["total_enrolment"] = enr[["PrePrimary", "Primary", "Junior", "Secondary",
                                  "PreVocational", "International"]].sum(axis=1)
    df = df.merge(enr[["County", "PrePrimary", "Primary", "Junior", "Secondary", "total_enrolment"]]
                  .rename(columns={"PrePrimary": "enrol_preprimary", "Primary": "enrol_primary",
                                   "Junior": "enrol_junior", "Secondary": "enrol_secondary"}),
                  on="County")
    df["learners_per_primary_school"] = (df.enrol_primary / df.primary_schools).round(0)

    df = df.merge(ltr[["County", "PP_Pub_CG_BoM", "Pri_Pub_TSC", "Pri_Pub_TSC_BoM", "Pri_Priv",
                       "Jun_Pub_TSC_BoM", "Sec_Pub_TSC_BoM"]]
                  .rename(columns={"PP_Pub_CG_BoM": "ltr_preprimary_public",
                                   "Pri_Pub_TSC": "ltr_primary_public_tsc_only",
                                   "Pri_Pub_TSC_BoM": "ltr_primary_public",
                                   "Pri_Priv": "ltr_primary_private",
                                   "Jun_Pub_TSC_BoM": "ltr_junior_public",
                                   "Sec_Pub_TSC_BoM": "ltr_secondary_public"}), on="County")

    energy["solar_any_pct"] = energy.SolarSystem_pct + energy.SolarLamp_pct
    df = df.merge(energy[["County", "Grid_pct", "SolarSystem_pct", "SolarLamp_pct",
                          "solar_any_pct", "None_pct"]]
                  .rename(columns={"Grid_pct": "pri_grid_pct",
                                   "SolarSystem_pct": "pri_solar_system_pct",
                                   "SolarLamp_pct": "pri_solar_lamp_pct",
                                   "solar_any_pct": "pri_solar_any_pct",
                                   "None_pct": "pri_no_lighting_pct"}), on="County")

    df = df.merge(net[["County", "Total_pct", "Public_pct", "Public_n", "Private_n"]]
                  .rename(columns={"Total_pct": "pri_internet_pct",
                                   "Public_pct": "pri_internet_public_pct",
                                   "Public_n": "primary_public_n",
                                   "Private_n": "primary_private_n"}), on="County")
    df["pri_private_share_pct"] = (100 * df.primary_private_n / df.primary_schools).round(1)
    df = df.merge(comp[["County", "Total_pct", "Public_pct"]]
                  .rename(columns={"Total_pct": "pri_computers_pct",
                                   "Public_pct": "pri_computers_public_pct"}), on="County")
    df = df.merge(water[["County", "Improved_pct"]]
                  .rename(columns={"Improved_pct": "pri_improved_water_pct"}), on="County")
    df = df.merge(wash[["County", "Public_n_with", "Private_n_with", "Public_pct"]]
                  .rename(columns={"Public_pct": "pri_handwash_public_pct"}), on="County")
    df["pri_handwash_pct"] = (100 * (df.Public_n_with + df.Private_n_with)
                              / df.primary_schools).round(1)
    df = df.drop(columns=["Public_n_with", "Private_n_with"])
    df = df.merge(meals[["County", "Total_Yes", "Public_Yes"]]
                  .rename(columns={"Total_Yes": "pri_meals_pct",
                                   "Public_Yes": "pri_meals_public_pct"}), on="County")
    own, _ = split(read("t2_5_schools_by_ownership.csv"))
    own = own.rename(columns={"All": "schools_all_levels", "Public": "schools_public",
                              "Private": "schools_private"})
    df = df.merge(own, on="County")
    df["private_share_pct"] = (100 * df.schools_private / df.schools_all_levels).round(1)
    for lvl, name in [("PP", "preprimary"), ("Pri", "primary"), ("Jun", "junior"), ("Sec", "secondary")]:
        df[f"private_share_{name}_pct"] = (100 * df[f"{lvl}_Private"]
                                           / (df[f"{lvl}_Public"] + df[f"{lvl}_Private"])).round(1)
    intl, _ = split(read("t2_7_international_schools.csv"))
    df = df.merge(intl.rename(columns={"International": "international_schools"}), on="County", how="left")
    df["international_schools"] = df.international_schools.fillna(0).astype(int)
    df["enrol_international"] = df.County.map(enr.set_index("County").International).fillna(0).astype(int)
    df = df.merge(net[["County", "Private_pct"]].rename(columns={"Private_pct": "pri_internet_private_pct"}), on="County")
    df = df.merge(comp[["County", "Private_pct"]].rename(columns={"Private_pct": "pri_computers_private_pct"}), on="County")
    df = df.merge(wash[["County", "Private_pct"]].rename(columns={"Private_pct": "pri_handwash_private_pct"}), on="County")
    df = df.merge(meals[["County", "Private_Yes"]].rename(columns={"Private_Yes": "pri_meals_private_pct"}), on="County")
    assert len(df) == 47 and df.isna().sum().sum() == 0, "merge lost counties or created gaps"
    return df


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    log = []
    passed = validate(log)
    log.append(f"ALL CHECKS PASSED: {passed}")
    (OUT / "validation_report.txt").write_text("\n".join(log) + "\n")
    print("\n".join(log))
    df = build()
    df.to_csv(OUT / "county_indicators.csv", index=False)
    print(f"\nWrote {len(df)} counties x {df.shape[1]} columns -> data/processed/county_indicators.csv")
