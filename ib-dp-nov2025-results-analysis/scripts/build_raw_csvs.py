"""Write the tables transcribed from the IB DP Final Statistical Bulletin (November 2025)
to tidy CSV files in data/raw/.

The bulletin PDF is a scanned document (no text layer). Tables were OCR'd with Tesseract,
then every value was checked by eye against 200-250 dpi page renders. Subject rows are also
validated arithmetically (see scripts/validate_extraction.py).
Page numbers below refer to the bulletin's printed page numbers.
"""
from pathlib import Path
import io
import pandas as pd

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
YEARS = [2021, 2022, 2023, 2024, 2025]
REGIONS = ["IB Africa, Europe and Middle East", "IB Americas", "IB Asia-Pacific"]
REGION_CODES = {"IB Africa, Europe and Middle East": "IBAEM", "IB Americas": "IBA", "IB Asia-Pacific": "IBAP"}


def save(df, name):
    df.to_csv(RAW / name, index=False)
    print(f"{name:45s} {df.shape}")


# p3 Session overview -------------------------------------------------------
save(pd.DataFrame([
    ("students", 23006, "count"), ("student_subjects", 103399, "count"),
    ("subjects", 77, "count"), ("countries", 134, "count"), ("schools", 1501, "count"),
    ("mean_grade_all_subjects", 4.6, "grade 1-7"), ("first_languages", 111, "count"),
    ("first_nationalities", 170, "count"),
    ("dp_pass_rate", 74.3, "%"), ("dp_mean_grade", 4.7, "grade 1-7"), ("dp_mean_total_points", 29.4, "points 0-45"),
], columns=["metric", "value", "unit"]), "session_overview_2025.csv")

save(pd.DataFrame([
    ("gender", "F", 52.7), ("gender", "M", 47.2), ("gender", "X", 0.1),
    ("category", "Anticipated", 5.0), ("category", "Course", 14.3), ("category", "Diploma", 65.1), ("category", "Retake", 15.7),
    ("school_legal_status", "Private", 76.3), ("school_legal_status", "State", 23.7),
], columns=["dimension", "group", "pct"]), "distribution_shares_2025.csv")
# note: Anticipated (5.0%) and X (0.1%) are unlabelled in the chart; they are 100 minus the labelled shares.

save(pd.DataFrame({"region": REGIONS, "region_code": [REGION_CODES[r] for r in REGIONS],
                   "pct_of_schools": [43.4, 29.1, 27.5], "pct_of_students": [16.2, 48.5, 35.3]}),
     "region_share_2025.csv")

# p4-p8 DP diploma results trend ------------------------------------------
save(pd.DataFrame({
    "year": YEARS,
    "dp_diploma_results_students": [13003, 13824, 16187, 17514, 18551],
    "pass_rate_pct": [87.2, 82.0, 72.4, 73.1, 74.3],
    "mean_grade": [5.2, 4.9, 4.6, 4.7, 4.7],
    "diploma_awarded_pct": [58.9, 52.6, 45.2, 46.7, 47.3],
    "bilingual_diploma_awarded_pct": [28.3, 29.5, 27.2, 26.4, 27.0],
    "mean_total_points": [32.3, 31.0, 29.1, 29.3, 29.4],
    "mean_core_points": [1.6, 1.5, 1.4, 1.5, 1.6],
    "awarded_mean_grade": [5.4, 5.2, 5.1, 5.1, 5.1],
    "awarded_mean_total_points": [34.0, 33.1, 32.1, 32.2, 32.2],
}), "diploma_results_by_year.csv")

save(pd.DataFrame({"year": YEARS,
                   "core_0_pct": [16.8, 17.1, 19.5, 16.7, 14.4], "core_1_pct": [24.1, 25.6, 27.1, 27.4, 25.8],
                   "core_2_pct": [43.5, 43.8, 42.8, 44.4, 47.3], "core_3_pct": [15.7, 13.5, 10.6, 11.5, 12.5]}),
     "core_points_distribution.csv")

tp = pd.DataFrame({"points_band": ["0-23", "24-29", "30-34", "35-39", "40-45"],
                   "2021": [10.1, 26.7, 24.7, 18.6, 19.8], "2022": [14.7, 30.4, 23.2, 16.2, 15.5],
                   "2023": [23.2, 33.0, 19.5, 14.1, 10.2], "2024": [22.0, 33.8, 19.7, 13.9, 10.6],
                   "2025": [20.7, 34.0, 20.2, 14.3, 10.9]})
save(tp.melt(id_vars="points_band", var_name="year", value_name="pct_students"), "total_points_grouped.csv")

save(pd.DataFrame([
    ("0-10", "Diploma not awarded", 95, 2.0), ("11-19", "Diploma not awarded", 993, 20.8),
    ("20-23", "Diploma not awarded", 2758, 57.8), ("24-29", "Diploma not awarded", 907, 19.0),
    ("30-34", "Diploma not awarded", 17, 0.4), ("35-39", "Diploma not awarded", None, None),
    ("24-29", "Diploma awarded", 5392, 39.1), ("30-34", "Diploma awarded", 3725, 27.0),
    ("35-39", "Diploma awarded", 2647, 19.2), ("40-45", "Diploma awarded", 2016, 14.6),
], columns=["points_band", "result", "students", "pct_of_result"]), "points_by_result_2025.csv")
# 35-39 not awarded is published as "<10" (suppressed).

dr = pd.DataFrame({"year": YEARS,
                   "IB Africa, Europe and Middle East": [1106, 1488, 1830, 2094, 2261],
                   "IB Americas": [5276, 4960, 4726, 4987, 5507],
                   "IB Asia-Pacific": [4952, 4890, 5158, 5720, 6012]})
save(dr.melt(id_vars="year", var_name="region", value_name="diplomas_awarded"), "diplomas_awarded_by_region.csv")

save(pd.DataFrame({"year": YEARS, "schools": [916, 1124, 1340, 1427, 1501],
                   "schools_pct_change": [None, 22.7, 19.2, 6.5, 5.2],
                   "students": [16814, 18068, 20266, 21806, 23006],
                   "students_pct_change": [None, 7.5, 12.2, 7.6, 5.5],
                   "avg_students_per_school": [18.4, 16.1, 15.1, 15.3, 15.3],
                   "diploma_2nd_year_students": [13003, 13824, 16187, 17514, 18551],
                   "avg_diploma_2nd_year_students_per_school": [14.4, 12.5, 12.4, 12.5, 12.5]}),
     "year_on_year_growth.csv")

# p10-p11 Extended essay & TOK ---------------------------------------------
save(pd.DataFrame([
    ("STUDIES IN LANGUAGE AND LITERATURE", 566, 1388, 1340, 300, 5, 10),
    ("LANGUAGE ACQUISITION", 115, 366, 713, 333, 4, 10),
    ("INDIVIDUALS AND SOCIETIES", 648, 1791, 2408, 714, 7, 33),
    ("SCIENCES", 412, 989, 1077, 243, 4, 7),
    ("MATHEMATICS", 105, 325, 380, 80, 1, 8),
    ("THE ARTS", 187, 275, 301, 78, 1, 2),
    ("INTERDISCIPLINARY", 25, 71, 139, 59, 5, 2),
], columns=["subject_group", "A", "B", "C", "D", "E", "N"]), "extended_essay_by_group_2025.csv")

save(pd.DataFrame([("A", 1256), ("B", 5928), ("C", 6947), ("D", 1204), ("E", 14), ("N", 70)],
                  columns=["grade", "students"]), "theory_of_knowledge_2025.csv")
save(pd.DataFrame([("ENGLISH", 7790), ("SPANISH", 6958), ("JAPANESE", 389), ("KOREAN", 112),
                   ("CHINESE", 72), ("FRENCH", 18), ("GERMAN", 10)], columns=["language", "students"]),
     "theory_of_knowledge_by_language_2025.csv")

# p12-p18 Subjects ----------------------------------------------------------
save(pd.DataFrame([
    ("STUDIES IN LANGUAGE AND LITERATURE", 18536, 4.9, 1.2, 0.0, 0.3, 5.5, 26.4, 40.0, 22.4, 4.2),
    ("LANGUAGE ACQUISITION", 16801, 5.2, 1.0, 0.0, 0.6, 7.4, 19.8, 27.8, 29.5, 13.9),
    ("INDIVIDUALS AND SOCIETIES", 22969, 4.7, 1.4, 0.1, 3.1, 13.7, 28.5, 27.3, 17.8, 8.0),
    ("SCIENCES", 21501, 4.4, 1.9, 0.9, 9.3, 23.1, 20.3, 15.9, 14.7, 13.8),
    ("MATHEMATICS", 17331, 4.1, 1.8, 2.3, 17.5, 21.6, 18.5, 15.5, 13.2, 9.5),
    ("THE ARTS", 3713, 4.6, 1.5, 0.0, 2.3, 14.1, 34.7, 26.2, 14.3, 6.8),
    ("INTERDISCIPLINARY", 2542, 4.0, 1.8, 0.5, 9.9, 25.3, 30.8, 18.8, 9.5, 3.4),
], columns=["subject_group", "students", "mean_grade", "pct_N", "pct_1", "pct_2", "pct_3", "pct_4", "pct_5", "pct_6", "pct_7"]),
     "subject_group_grades_2025.csv")

# subject-level table was transcribed separately (104 rows); see subject_grades_2025.csv
subj = pd.read_csv(Path(__file__).with_name("subject_grades_2025_transcribed.csv"))
save(subj, "subject_grades_2025.csv")

save(pd.DataFrame([
    ("AFRIKAANS A: LITERATURE SL", "STUDIES IN LANGUAGE AND LITERATURE"),
    ("FRENCH A: LITERATURE HL", "STUDIES IN LANGUAGE AND LITERATURE"),
    ("GERMAN A: LITERATURE HL", "STUDIES IN LANGUAGE AND LITERATURE"),
    ("SISWATI A: LITERATURE HL", "STUDIES IN LANGUAGE AND LITERATURE"),
    ("SISWATI A: LITERATURE SL", "STUDIES IN LANGUAGE AND LITERATURE"),
    ("INDONESIAN B HL", "LANGUAGE ACQUISITION"),
], columns=["subject", "subject_group"]), "subjects_fewer_than_10_students_2025.csv")

# p19-p20 Schools & students -------------------------------------------------
cs = pd.DataFrame({"cohort_size": ["<=10", "11-20", "21-40", "41-60", "61-80", "81-100", "101-200", ">200"],
                   "2021": [586, 102, 102, 52, 29, 27, 11, 7], "2022": [768, 122, 107, 46, 26, 37, 11, 7],
                   "2023": [949, 126, 130, 49, 34, 30, 15, 7], "2024": [1008, 139, 125, 65, 39, 25, 18, 8],
                   "2025": [1042, 163, 132, 68, 39, 33, 16, 8]})
save(cs.melt(id_vars="cohort_size", var_name="year", value_name="schools"), "schools_by_cohort_size.csv")

sr = pd.DataFrame({"year": YEARS, "IB Africa, Europe and Middle East": [339, 474, 590, 641, 651],
                   "IB Americas": [311, 335, 393, 420, 437], "IB Asia-Pacific": [266, 315, 357, 366, 413]})
save(sr.melt(id_vars="year", var_name="region", value_name="schools"), "schools_by_region.csv")

eng = [675, 851, 1031, 1102, 1146]; spa = [229, 257, 292, 303, 331]; tot = [916, 1124, 1340, 1427, 1501]
sl = pd.DataFrame({"year": YEARS, "English": eng, "Spanish": spa,
                   "French": [t - e - s for t, e, s in zip(tot, eng, spa)]})
save(sl.melt(id_vars="year", var_name="working_language", value_name="schools"), "schools_by_working_language.csv")
# French bars are unlabelled in the bulletin: derived as total schools minus English minus Spanish.

sc = pd.DataFrame({"category": ["Course", "Anticipated", "Diploma", "Retake"],
                   "2021": [2923, 855, 11730, 1306], "2022": [3364, 864, 11743, 2097],
                   "2023": [3115, 946, 13201, 3004], "2024": [3190, 1087, 13956, 3573],
                   "2025": [3279, 1152, 14971, 3604]})
save(sc.melt(id_vars="category", var_name="year", value_name="students"), "students_by_category.csv")

st = pd.DataFrame({"year": YEARS, "IB Africa, Europe and Middle East": [1515, 2171, 3059, 3617, 3726],
                   "IB Americas": [9005, 9480, 10187, 10449, 11169], "IB Asia-Pacific": [6294, 6417, 7020, 7740, 8111]})
save(st.melt(id_vars="year", var_name="region", value_name="students"), "students_by_region.csv")

# p21-p22 Students by country ---------------------------------------------
cty = pd.read_csv(Path(__file__).with_name("students_by_country_transcribed.txt"), sep="|",
                  names=["region", "country", "students_published"])
cty["students"] = pd.to_numeric(cty.students_published, errors="coerce").astype("Int64")
cty["suppressed_lt10"] = cty.students.isna()
save(cty, "students_by_country_2025.csv")
