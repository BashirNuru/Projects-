# KJSEA RESULTS 2026 - WHO IS BEING LEFT BEHIND

An analysis of the Kenya Junior School Education Assessment (KJSEA) results for 1.2 million Grade 9 learners. The goal is to find where the learning gaps are largest and where interventions should go first.

**Author:** Bashir Omondi Nuru · **Tools:** Python, pandas, scikit-learn, matplotlib · **Data:** KNEC, *2026 KJSEA Assessment Essential Statistics*

![Overage learners by county](figures/05_county_overage.png)

## The question

Kenya's first Competency-Based Curriculum (CBC) cohorts are moving from junior school into senior-school pathways. KJSEA results decide where they go. This project asks:

1. Which learning areas are weakest, and which got worse between 2025 and 2026?
2. Which groups of learners are falling behind: by gender, by age, by disability?
3. Which counties should be prioritised for support?

## Data

The data comes from seven tables in KNEC's 2026 Essential Statistics: candidates by gender, county, age and school type; performance by learning area, gender and age; and performance of learners with disabilities. The tables were extracted from the PDF into CSV files and checked against KNEC's national totals. See [`data/DATA_NOTES.txt`](data/DATA_NOTES.txt).

**Key limitation:** KNEC does not publish results by county. County performance here is *modelled* from each county's age mix and is labelled as an estimate throughout.

## Methods

| Step | Technique |
|---|---|
| Data validation | Checked that county tables add up to KNEC's national totals; documented two discrepancies in KNEC's own figures |
| Trend analysis | Changes between 2025 and 2026 at each achievement level (EE / ME / AE / BE) |
| Equity gaps | Girls-minus-boys gap by learning area; participation by gender in each county |
| Modelled county performance | **Indirect age standardisation:** each county's share in each age band × the national pass rate for that band |
| County typology | K-means clustering on standardised county features (overage share, growth, private share, gender parity) |
| Prioritisation | Weighted composite index, with a **1,000-run sensitivity test** on the weights |

## Key insights

**1. Maths has a growing group of learners at the very bottom.** The share *below* expectations doubled, from 12.7% to 25.2% (about 300,000 learners). Only 31% meet expectations. This directly threatens the STEM pathway in senior school.

![Maths and Science achievement levels](figures/02_maths_science_levels.png)

**2. The fall in Integrated Science may come from the assessment rather than the learners.** The share meeting expectations fell 13 points, and the share exceeding them fell from 32.5% to 14.6%. A change this large in one year more likely reflects a change in how the assessment is set or graded than in what learners know.

**3. Age is the strongest risk marker in the data.** Learners aged 14–15, the expected age, score highest. Learners aged 18+ score 22–40 points lower in nine of ten learning areas. In English, 23.5% of those aged 18+ meet expectations against 62.5% of those aged 14–15. Overall, 41% of candidates are 16 or older, and the number aged 18+ more than doubled in one year, to 88,330.

![Performance by age](figures/04_age_gradient.png)

**4. Overage learners are concentrated in particular counties.** In Garissa, 39% of candidates are 18 or older; in Nyeri, under 1% are. On age mix alone, Garissa's modelled English rate is 37% against 58% in Nyeri.

**5. The counties with the greatest need are also growing fastest.** Kilifi's candidates rose 36% in a year, and Garissa's 30%. Across counties, the share aged 18+ and growth move together (Spearman ρ = 0.53). That puts more pressure on classrooms, teachers and senior-school places exactly where learning gaps are widest.

![Growth vs overage](figures/06_growth_vs_overage.png)

**6. Boys are behind in languages; girls are missing in the north-east.** Girls outperform boys in every learning area, most in Kiswahili (+11.8 pp) and English (+9.5 pp). But in Mandera only 65 girls sat for every 100 boys, and in Wajir and Garissa about 80.

**7. Private schools matter most in the most remote counties.** The private share of candidates is 46% in Garissa and 34% in Turkana, close to Nairobi's 35%. These are probably community and faith-based schools filling gaps in public provision. Any intervention in these counties has to include them.

**8. Learners with disabilities trail the national rate by 13–25 points in every learning area.** Deaf learners do worst in language-heavy subjects (13% meet expectations in English), and only 10% met expectations in Kenyan Sign Language itself.

## County typology

| Group | Counties | Profile |
|---|---|---|
| **A. Arid north** | Garissa, Mandera, Turkana | Highest overage (71% aged 16+), fewest girls, high private share |
| **B. Coast and Wajir** | Kilifi, Kwale, Lamu, Wajir | High overage (66%), fastest growth (+24%) |
| **C. Moderate overage** | 21 counties in western, Nyanza, north Rift and lower eastern Kenya | 47% aged 16+ |
| **D. Mostly on-age** | 19 counties in central Kenya, the cities and the south Rift | 27% aged 16+ |

The groups overlap (silhouette ≈ 0.28), so read them as broad types rather than sharp categories.

## Priority counties

![Priority index](figures/07_priority_index.png)

The index weights modelled learning need (40%), share aged 18+ (25%), growth (20%) and the girls' participation gap (15%). **Garissa, Mandera, Kilifi, Kwale, Turkana, Wajir, Lamu and Tana River** rank in the top ten under 100% of 1,000 random weightings, so their ranking doesn't depend on the weights chosen. Busia and Homa Bay are borderline. Full ranking: [`outputs/county_priority_index.csv`](outputs/county_priority_index.csv).

## Recommended interventions

| Area | What the data shows | Intervention | Where first |
|---|---|---|---|
| **Overage learners** | 41% aged 16+; those aged 18+ score 22–40 pp lower | Accelerated and catch-up classes grouped by level, not age ("Teaching at the Right Level"); track progress by age band | Groups A and B; Busia, Homa Bay, Migori |
| **Late entry and repetition** | Overage shares this high point to late school entry and repeated grades years earlier | Push on-time Grade 1 entry; screen learning in the early grades (Grades 3 and 6) so learners get help before falling a grade behind | Arid and semi-arid (ASAL) and Coast counties |
| **Foundational maths** | 25% below expectations, doubled in one year | Structured maths lessons using teacher guides and frequent short checks of learning; extra training for junior-school maths teachers | All counties, with intensive support in the top 15 |
| **STEM pathway readiness** | Science top grades more than halved; maths only 31% meet expectations | KNEC to publish how it sets and grades the assessment each year; bridging courses before Grade 10 STEM placement | National |
| **Boys' literacy** | Boys 9.5–11.8 pp behind girls in languages | Reading programmes, mentoring and book clubs aimed at boys | National, with a focus on Group C |
| **Girls' access** | 65–81 girls sat per 100 boys in the north-east | Bursaries, school meals, girls' boarding places, community action on early marriage | Mandera, Wajir, Garissa, Turkana |
| **Capacity in fast-growing counties** | Kilifi +36%, Garissa +30%, Lamu +25% | Plan teacher posts and senior-school places from projected cohort sizes | Kilifi, Garissa, Lamu, Wajir, Mandera |
| **Special needs** | 13–25 pp gaps; deaf learners weakest in language | Teachers trained in Kenyan Sign Language; accessible test formats; support from Educational Assessment and Resource Centres (EARCs) | National |
| **Data** | No county or school results published | KNEC to release anonymised results by county and learning area, so counties can be held accountable | National |

## Limitations and next steps

- County performance is modelled from age mix only. Real results will also reflect poverty, language and teacher supply.
- The data is aggregated, so it shows associations, not causes.
- Next steps: join with KNBS county poverty rates and TSC teacher-to-pupil ratios; validate the model if KNEC releases county results; and fit a multilevel model if school-level data becomes available.

## Repository

```
├── data/                 # CSV extracts of KNEC Tables 1–7 + DATA_NOTES.txt
├── notebooks/
│   └── kjsea_2026_analysis.ipynb   # full, executed analysis
├── figures/              # charts used above
├── outputs/              # county features and priority index
├── build_notebook.py     # regenerates the notebook
└── requirements.txt
```

**Run it:** `pip install -r requirements.txt`, then open `notebooks/kjsea_2026_analysis.ipynb`.

## Source

Kenya National Examinations Council (2026). *2026 KJSEA Assessment Essential Statistics*, Tables 1–7. https://www.knec.ac.ke/wp-content/uploads/2026/12/2026_KJSEA_Essenstial_Statistics.pdf
