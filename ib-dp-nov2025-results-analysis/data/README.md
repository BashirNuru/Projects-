# Data

**Source:** *The IB Diploma Programme Final Statistical Bulletin — November 2025 Assessment Session*,
© International Baccalaureate Organization 2026. Published by the IB at ibo.org (search "DP statistical bulletin").
The PDF itself is not included in this repository. Save it in `data/raw/` if you want it alongside the CSVs (it is git-ignored).

## `ib_dp_nov2025_all_tables_long.csv`
Every table below combined into one tidy file (1,590 rows, one per published number).
Columns: `table, year, region, subject_group, subject, category, metric, value, value_text`.
`value_text` keeps the value as published (e.g. `<10` where the IB suppresses small counts).

## `raw/` — tables transcribed from the bulletin
| File | Content | Bulletin page |
|---|---|---|
| `session_overview_2025.csv` | headline counts and DP results | 3 |
| `distribution_shares_2025.csv` | % by gender, registration category, school legal status | 3 |
| `region_share_2025.csv` | % of schools and students by region | 3 |
| `diploma_results_by_year.csv` | pass rate, mean grade, points, bilingual % (2021–25) | 4–8 |
| `core_points_distribution.csv` | % with 0–3 core points | 5 |
| `total_points_grouped.csv` | % of candidates per points band | 6 |
| `points_by_result_2025.csv` | students per points band, awarded vs not | 7 |
| `diplomas_awarded_by_region.csv` | diplomas awarded per region (2021–25) | 8 |
| `year_on_year_growth.csv` | schools, students, growth | 9 |
| `extended_essay_by_group_2025.csv` | EE grades A–E/N by subject group | 10 |
| `theory_of_knowledge_2025.csv`, `theory_of_knowledge_by_language_2025.csv` | TOK grades and language | 11 |
| `subject_group_grades_2025.csv` | grade distribution per subject group | 12 |
| `subject_grades_2025.csv` | grade distribution per subject (104 subjects, ≥10 students) | 13–17 |
| `subjects_fewer_than_10_students_2025.csv` | subjects excluded from the tables | 18 |
| `schools_by_cohort_size.csv`, `schools_by_region.csv`, `schools_by_working_language.csv` | schools | 19 |
| `students_by_category.csv`, `students_by_region.csv` | students | 20 |
| `students_by_country_2025.csv` | students per country (`<10` kept as missing) | 21–22 |

Notes: blank cells in the subject tables mean no student received that grade (stored as 0.0).
Unlabelled chart segments (French-language schools, Anticipated %, gender X %) are derived as total minus the labelled parts.

## `processed/` — produced by the notebook
`subjects_clean_2025.csv`, `subject_grade_distribution_long_2025.csv`, `subject_performance_ranking_2025.csv`,
`hl_vs_sl_comparison_2025.csv`, `region_year_metrics.csv`, `region_summary_2025.csv`.
