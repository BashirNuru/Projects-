# IB Diploma Programme — November 2025 Results Analysis (CRISP-DM)

An end-to-end data project on the **IB Diploma Programme Final Statistical Bulletin, November 2025 session**:
extracting the tables from a scanned PDF, cleaning them, and analysing **how the three IB regions compare** and
**which subjects perform well or poorly**, following the **CRISP-DM** methodology.

![Best and worst subjects](images/10_best_worst_subjects_SPI.png)

## Project structure
```
ib-dp-nov2025-results-analysis/
├── data/
│   ├── raw/                 # 21 tables transcribed from the bulletin (CSV)
│   ├── processed/           # cleaned & derived tables written by the notebook
│   ├── ib_dp_nov2025_all_tables_long.csv   # all tables combined in one tidy CSV
│   └── README.md            # data dictionary and source
├── notebooks/
│   └── IB_DP_November_2025_CRISP_DM.ipynb  # the full analysis (executed, with outputs)
├── images/                  # 18 charts exported by the notebook
├── scripts/
│   ├── build_raw_csvs.py        # writes data/raw from the transcribed tables
│   ├── combine_csvs.py          # builds the single combined CSV
│   └── validate_extraction.py   # arithmetic checks on the extracted data
├── requirements.txt
├── LICENSE
└── README.md
```

## CRISP-DM phases
1. **Business understanding**: questions on overall results, regional differences and subject performance; stakeholders; success criteria.
2. **Data understanding**: data dictionary, quality checks (grade % sum to 100, published means match distributions, totals reconcile), first look at trends.
3. **Data preparation**: cleaned subject names, HL/SL split, derived metrics (% grades 6–7, % grades 1–3, grade SD), region metrics (yield, growth, students per school).
4. **Modelling & analysis**: region comparison with a chi-square test; a **Subject Performance Index** (composite of mean grade, % top grades and % low grades); HL vs SL (Wilcoxon test); size vs grade (Spearman); **K-means clustering** of grade profiles.
5. **Evaluation**: rank-robustness checks and limitations.
6. **Deployment**: exported data, charts and recommendations.

## Key findings
**Overall**
* 23,006 students from 1,501 schools in 134 countries. Diploma pass rate **74.3%**, mean **29.4 points**, mean grade **4.7**.
* Results have stabilised after the post-pandemic reset (pass rate 87.2% in 2021 → 72.4% in 2023 → 74.3% in 2025).
* 907 students reached 24–29 points but were not awarded the diploma because of failing conditions.

**Regions** (the bulletin gives counts, not grades, by region)
| | Africa, Europe & Middle East | Americas | Asia-Pacific |
|---|---|---|---|
| Students 2025 | 3,726 | 11,169 | 8,111 |
| Schools 2025 | 651 | 437 | 413 |
| Diplomas awarded | 2,261 | 5,507 | 6,012 |
| Diplomas per 100 registered students | 61 | **49** | **74** |
| Students per school | 5.7 | 25.6 | 19.6 |
| Student growth 2021–25 (CAGR) | **25%** | 5.5% | 6.5% |

* **Asia-Pacific** has the highest diploma yield and produces 44% of diplomas from 35% of students.
* **The Americas** is the largest region but has the lowest yield.
* **Africa, Europe & Middle East** is growing fastest, through many very small November cohorts.

![Regions](images/06_region_shares_and_diploma_yield.png)

**Subjects**
* **Best:** Chinese B SL & HL (mean 6.5), Tamil B SL (6.2), Theatre HL (5.9), Mandarin ab initio SL (5.9), Sports, Exercise & Health Science HL (5.6), Spanish B SL (5.6). Best group: **Language Acquisition (5.2)**.
* **Weakest:** Maths Applications & Interpretation SL (3.6, 52% of grades at 1–3), Biology SL (3.8), Computer Science SL (3.8), Maths Analysis & Approaches SL (3.9), Physics SL, Design Technology SL, ESS SL (4.0), Chemistry SL (4.1). Dance SL is an outlier (2.6, small cohort). Weakest groups: **Interdisciplinary (4.0)** and **Mathematics (4.1)**.
* **HL beats SL** in 27 of 44 subjects offered at both levels (Wilcoxon p < 0.001). The gap is largest in sciences and maths, most likely because students choose HL in their strongest subjects.

![Subject groups](images/09_subject_groups.png)

## Data extraction
The bulletin PDF is a scan with no text layer. Tables were OCR'd with Tesseract and then **every value was checked by eye** against the page images.
`scripts/validate_extraction.py` confirms that every subject's grade percentages sum to 100, that each published mean grade
matches its distribution, and that country, region and subject-group totals reconcile.

## How to run
```bash
git clone https://github.com/BashirNuru/ib-dp-nov2025-results-analysis.git
cd ib-dp-nov2025-results-analysis
pip install -r requirements.txt
python scripts/validate_extraction.py
jupyter notebook notebooks/IB_DP_November_2025_CRISP_DM.ipynb
```

## Limitations
* The bulletin does not publish grades or pass rates by region, so regional performance is measured as diploma yield.
* The November session is dominated by a few southern-hemisphere systems (Peru, Australia, Singapore, Argentina, Ecuador hold 57% of students) and is not representative of the May session.
* Aggregate data only: no adjustment for prior attainment or school effects.

## Source & licence
Data: *The IB Diploma Programme Final Statistical Bulletin, November 2025 Assessment Session*, © International Baccalaureate Organization 2026.
This repository contains a transcription of the published statistics for analysis. Code is released under the MIT License (see `LICENSE`).
