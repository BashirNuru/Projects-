# Unequal Foundation – County Disparities in Kenya's Basic Education Resources

![Python](https://img.shields.io/badge/Python-3.10%2B-blue) ![License: MIT](https://img.shields.io/badge/License-MIT-green) ![Data: KNBS 2024 School Census](https://img.shields.io/badge/Data-KNBS%202024%20School%20Census-orange)

A county-level data science project built on the **2024 Kenya Basic Education School Census**
(Kenya National Bureau of Statistics with the Ministry of Education, published November 2026).
It covers 121,407 schools and 17.8 million learners. Census tables were extracted from the PDF
report, validated, and used to measure how unevenly teachers, electricity, digital infrastructure,
water and sanitation are spread across Kenya's 47 counties.

![Spatial distribution of school resources](figures/00d_indicator_maps.png)

## Questions

1. How unequal is the distribution of school resources across counties?
2. Where is solar power filling the gap left by the national grid in schools?
3. Can counties be grouped into distinct resource profiles to target investment?
4. Does the school-meals programme reach the counties with the weakest resource base?

## Key findings

| # | Finding |
|---|---------|
| 1 | **Junior schools are badly understaffed.** Public junior schools (Grades 7–9) have a median of **63 learners per teacher**, against 25 in public primary and 23 in public secondary. Kirinyaga (132) and Marsabit (116) are the extremes. |
| 2 | **Solar substitutes for the grid.** 74.5% of primary schools light classrooms from the national grid, 9.0% from solar and **15.8% have no lighting source**. Grid and solar shares are almost perfectly inverse across counties (Spearman ρ = −0.90). In nine counties, mostly arid and semi-arid, at least a quarter of primary schools rely on solar. Turkana relies mainly on solar lamps and torches rather than installed systems. |
| 3 | **Power is necessary but not sufficient for internet.** Only 26.5% of primary schools have internet. Electrification and connectivity correlate only moderately (ρ = 0.46), so many electrified rural counties remain offline. |
| 4 | **A School Resource Index ranges from 80.6 (Nyeri) to 23.4 (Turkana).** The equal-weight index and a PCA-weighted version rank counties almost identically (ρ = 0.95). |
| 5 | **Three county profiles emerge:** *Staffed & electrified* (24 counties, mainly the central highlands, western Kenya and Nyanza), *Connected but teacher-stretched* (9, the urban and peri-urban counties including Nairobi, Mombasa, Kiambu and Nakuru) and *Off-grid & under-resourced* (14, the northern and eastern arid counties plus Kwale, Lamu, Kitui, Baringo and Narok). The off-grid group is the most stable: a 2-cluster solution separates exactly those 14 counties. |
| 6 | **Private schooling is mostly an early-years, urban phenomenon.** 32% of all schools are private: 38% at pre-primary and primary level, 22% at junior and 12% at secondary. Nairobi is 91% private; West Pokot and Wajir are about 9%. Counties with more private schools also have more connected primary schools (ρ = 0.63). |
| 7 | **Public and private schools differ in different ways.** Private primary schools are ahead on internet (38% vs 19%), handwashing (74% vs 44%) and meals (79% vs 43%). Public schools lead on computers for teaching (81% vs 40%). Private schools have better handwashing in every one of the 47 counties. |
| 8 | **International schools are highly concentrated.** 105 of the 156 international schools (67%) are in Nairobi, and 31 counties have none. |
| 9 | **School meals are targeted fairly well.** 77.9% of public primary schools serve meals in the off-grid profile, against 33.9% in the staffed-and-electrified profile (ρ = −0.35 between the index and meal provision). |

## Notebook outline

1. The national picture
2. How the indicators are distributed (histograms, variation, regional box plots)
3. Mapping the distribution (reference map, 12 choropleths, bubble map, interactive map)
4. Public, private and international schools (national and county distributions, ownership maps, public–private gaps)
5. Teachers: the junior-school squeeze
6. Energy: where solar fills the grid gap
7. A composite School Resource Index
8. County resource profiles (k-means)
9. Mapping the index and profiles
10. Is school feeding reaching the right counties?
11. Limitations

## Repository structure

```
├── data/
│   ├── README.md     # source and data dictionary
│   ├── raw/          # 11 tables extracted from the census PDF (one CSV per report table)
│   ├── processed/    # tidy county dataset, index + profiles, validation report, GeoJSON
│   └── geo/          # Kenya county boundaries (source below)
├── notebooks/
│   ├── kenya_school_census_analysis.ipynb   # full analysis, executed with outputs
│   └── kenya_school_census_analysis.html    # same notebook, viewable in any browser
├── src/
│   ├── build_dataset.py   # cleaning, validation and merging
│   └── make_notebook.py   # generates the analysis notebook
├── figures/          # all charts and maps (PNG) + interactive_map.html
├── requirements.txt
├── LICENSE           # MIT (code); census data remain attributable to KNBS
└── CITATION.cff
```

## Source tables used

| File | Report table |
|------|--------------|
| `t2_2_schools_by_county.csv` | 2.2 Distribution of Schools by County and Level |
| `t2_5_schools_by_ownership.csv` | 2.5 Number of Schools by County, Ownership Type and Level |
| `t2_7_international_schools.csv` | 2.7 Number of International Schools by County |
| `t4_2_enrolment_by_county.csv` | 4.2 Total Enrolment by School Level and County |
| `t5_6_5_7_learner_teacher_ratio.csv` | 5.6 & 5.7 Learner-to-Teacher Ratio by Ownership Type and County |
| `t8_3_primary_water.csv` | 8.3 Main Source of Drinking Water in Primary Schools |
| `t8_8_primary_handwashing.csv` | 8.8 Handwashing Facilities with Soap and Water (primary columns) |
| `t9_5_primary_lighting_energy.csv` | 9.5 Primary Schools by Main Source of Energy for Lighting |
| `t10_8_primary_computers.csv` | 10.8 Schools Using Computers for Pedagogical Purposes (primary) |
| `t10_12_primary_internet.csv` | 10.12 Schools with Internet Access (primary) |
| `t11_33_primary_meals.csv` | 11.33 Provision of Meals for Day Scholars in Primary Schools |

## Data validation

`src/build_dataset.py` reconciles every extracted county column with the report's national row:

* All enrolment columns, by level, sum exactly to the national totals.
* School counts in Tables 9.5 and 8.3 match Table 2.2 for all 47 counties.
* School-weighted county percentages for internet (26.5%) and computers (65.8%) reproduce the national figures.
* Ownership counts (Table 2.5) sum to the national totals, and public plus private equals the Table 2.2 count at every level in every county. International schools (Table 2.7) sum to 156.
* **Source inconsistencies noted:** Tables 2.5 and 10.12 classify 74 primary schools differently as public or private (Table 2.5 is used for ownership). Nandi has one international school in Table 2.7 but no international enrolment in Table 4.2.
* in Table 4.2 the printed "All Levels" totals for Meru, Kitui, Bomet and Kisii exceed the sum of their components by 783 learners in total. The national total has the same 783 gap. Totals are recomputed from components.

See `data/processed/validation_report.txt`.

## Methods

* **School Resource Index (SRI):** seven primary-level indicators (electrification by grid or solar system, internet, computers in public schools, improved water, handwashing, and learner–teacher ratios in public primary and public junior schools). Each indicator is min-max scaled to 0–100, ratios are inverted, and the scaled values are averaged with equal weights.
* **Robustness check:** PCA-derived weights (|PC1 loadings|); PC1 explains 42% of variance.
* **Clustering:** k-means on standardised indicators (k = 3, 50 initialisations). Silhouette scores for k = 2–6, plus cross-tabulations against the k = 2 and k = 4 solutions, are reported in the notebook.
* **Correlation:** Spearman rank correlation, chosen because there are only 47 counties and several indicators are skewed.
* **Distributions:** histograms of 12 indicators with county median and national value, coefficient of variation, and box plots by former province.
* **Mapping:** reference map of the 47 counties, 12 small-multiple choropleths (blue = higher is better, orange = higher is worse), an enrolment bubble map, and an interactive hover map (`figures/interactive_map.html`).

## Reproduce

```bash
git clone https://github.com/BashirNuru/Projects-.git
cd Projects-/unequal-foundation-kenya-basic-education
pip install -r requirements.txt
python src/build_dataset.py
python src/make_notebook.py
jupyter nbconvert --to notebook --execute --inplace notebooks/kenya_school_census_analysis.ipynb
```

## Limitations

* The tables were extracted from a PDF. County columns reconcile to the national totals, but individual cells should be spot-checked against the report before citation.
* County averages hide differences within counties, such as between urban and rural sub-counties.
* The index is descriptive. Its weights are a modelling choice, not a measure of educational outcomes.
* The data cover a single year (2024), so the analysis is a cross-section, not a trend.

## Next steps

* Add sub-county analysis using Table 2.1 (constituency level).
* Add poverty and population-density covariates from the 2019 Kenya Population and Housing Census to model the drivers of resource gaps.
* Assess solar-for-schools suitability by combining the energy tables with solar irradiance data.

## Licence

Code is released under the MIT licence. The census statistics belong to the Kenya National Bureau of Statistics; please cite KNBS as the data source.

## Sources

* Kenya National Bureau of Statistics (2026). *2024 Kenya Basic Education School Census Report.* https://www.knbs.or.ke/wp-content/uploads/2026/11/2024-Kenya-School-Census-Report.pdf
* County boundaries: [mikelmaron/kenya-election-data](https://github.com/mikelmaron/kenya-election-data), `data/counties.geojson`

---
*Author: Bashir Omondi Nuru · Data Science & AI, Moringa School*
