# Data

## Source
Kenya National Bureau of Statistics (2026). *2024 Kenya Basic Education School Census Report.*
https://www.knbs.or.ke/wp-content/uploads/2026/11/2024-Kenya-School-Census-Report.pdf

Table numbers below (e.g. T9.5) refer to tables in that report.

## Folders
- `raw/` — one CSV per report table (11 tables), as extracted from the PDF (thousands separators may remain).
- `processed/county_indicators.csv` — tidy table, one row per county (built by `src/build_dataset.py`).
- `processed/county_index_and_profiles.csv` — School Resource Index, ranks and cluster profile per county.
- `processed/counties_with_indicators.geojson` — county boundaries joined to the indicators.
- `processed/validation_report.txt` — reconciliation of county figures against national totals.
- `geo/counties.geojson` — county boundaries from mikelmaron/kenya-election-data on GitHub.

## Data dictionary: `county_indicators.csv`
Percentages are of primary schools unless stated. TSC = Teachers Service Commission;
BoM = Board of Management.

| Column | Description |
|---|---|
| `County` | County name as spelled in the census report |
| `region` | Former province (grouping only) |
| `primary_schools` | Number of primary schools (T2.2) |
| `junior_schools` | Number of junior schools (T2.2) |
| `secondary_schools` | Number of secondary schools (T2.2) |
| `enrol_preprimary` | Pre-primary enrolment (T4.2) |
| `enrol_primary` | Primary enrolment (T4.2) |
| `enrol_junior` | Junior school enrolment (T4.2) |
| `enrol_secondary` | Secondary enrolment (T4.2) |
| `total_enrolment` | All levels, recomputed from components (T4.2) |
| `learners_per_primary_school` | enrol_primary / primary_schools |
| `ltr_preprimary_public` | Learners per teacher, public pre-primary, county govt + BoM teachers (T5.6) |
| `ltr_primary_public_tsc_only` | Learners per teacher, public primary, TSC teachers only (T5.6) |
| `ltr_primary_public` | Learners per teacher, public primary, TSC + BoM teachers (T5.6) |
| `ltr_primary_private` | Learners per teacher, private primary (T5.6) |
| `ltr_junior_public` | Learners per teacher, public junior, TSC + BoM teachers (T5.7) |
| `ltr_secondary_public` | Learners per teacher, public secondary, TSC + BoM teachers (T5.7) |
| `pri_grid_pct` | % primary schools whose main lighting is the national grid (T9.5) |
| `pri_solar_system_pct` | % lit mainly by a solar panel system (T9.5) |
| `pri_solar_lamp_pct` | % lit mainly by solar lamps/torches (T9.5) |
| `pri_solar_any_pct` | Solar system + solar lamp |
| `pri_no_lighting_pct` | % with no lighting source (T9.5) |
| `pri_internet_pct` | % primary schools with internet (T10.12) |
| `pri_internet_public_pct` | % public primary schools with internet (T10.12) |
| `primary_public_n` | Number of public primary schools (T10.12) |
| `primary_private_n` | Number of private primary schools (T10.12) |
| `pri_private_share_pct` | Private schools as % of primary schools |
| `pri_computers_pct` | % primary schools using computers for teaching (T10.8) |
| `pri_computers_public_pct` | Same, public schools only (T10.8) |
| `pri_improved_water_pct` | % primary schools whose main drinking water source is improved (T8.3) |
| `pri_handwash_public_pct` | % public primary schools with handwashing facility with soap and water (T8.8) |
| `pri_handwash_pct` | Same, all primary schools (public + private counts from T8.8) |
| `pri_meals_pct` | % primary schools providing meals to day scholars (T11.33) |
| `pri_meals_public_pct` | Same, public schools only (T11.33) |
| `schools_all_levels`, `schools_public`, `schools_private` | Schools across the four levels by ownership (T2.5) |
| `PP_Public` … `Sec_Private` | Schools by level and ownership: PP = pre-primary, Pri = primary, Jun = junior, Sec = secondary (T2.5) |
| `private_share_pct` | Private schools as % of all schools (T2.5) |
| `private_share_preprimary_pct` … `private_share_secondary_pct` | Private share by level (T2.5) |
| `international_schools` | Number of international schools; 0 where the county is not listed (T2.7) |
| `enrol_international` | International-curriculum enrolment (T4.2) |
| `pri_internet_private_pct`, `pri_computers_private_pct`, `pri_handwash_private_pct`, `pri_meals_private_pct` | Private primary schools' values for the matching indicators (T10.12, T10.8, T8.8, T11.33) |
