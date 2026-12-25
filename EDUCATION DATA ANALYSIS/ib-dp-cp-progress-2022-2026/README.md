# Progress of the IB Diploma and Career-related Programmes, 2022–2026

A comparison of growth, results and reach in the IB Diploma Programme (DP) and Career-related Programme (CP), using the IB's *Final Statistical Bulletin, May 2026 Assessment Session*.

**[Read the simple one-page version](https://htmlpreview.github.io/?https://github.com/BashirNuru/Projects-/blob/main/EDUCATION%20DATA%20ANALYSIS/ib-dp-cp-progress-2022-2026/index.html)**

## Main findings

| May session | DP 2022 | DP 2026 | CP 2022 | CP 2026 |
|---|---|---|---|---|
| Registered students | 107,804 | 131,547 (+22.0%) | 5,668 | 10,214 (+80.2%) |
| Final-year students | 88,766 | 105,406 (+18.7%) | 4,894 | 7,906 (+61.5%) |
| Schools | 2,928 | 3,292 (+12.4%) | 236 | 335 (+41.9%) |
| Pass rate | 86.1% | 83.1% | 81.4% | 78.8% |
| Mean grade | 5.1 | 4.9 | 4.1 | 3.8 |

- CP is growing faster, but DP is about 13 times larger and added more students.
- Both pass rates have risen since 2023, when the IB returned to pre-pandemic grading standards. Neither is back to its 2022 level.
- The DP–CP pass-rate gap (4.8 points in 2023, 4.3 in 2026) has not clearly narrowed.
- CP bilingual certificates fell from 9.8% of final-year students in 2024 to 1.6% in 2026. The bulletin does not explain why.

![Growth](figures/1_growth_index.png)
![Results](figures/2_results.png)

## Contents
- `index.html` – one-page summary in plain language
- `notebooks/ib_dp_cp_progress_analysis.ipynb` – full analysis
- `IB_DP_CP_data.xlsx` – all extracted tables in one workbook, with a comparison sheet
- `data/` – 12 clean CSV files extracted from the bulletin
- `figures/` – exported figures
- `src/` – extraction and checking code

Run with `pip install -r requirements.txt`, then open the notebook.

## Limits
Five sessions from one bulletin, rounded figures, no student-level data. Subject and country tables combine DP, CP and course students, so they cannot compare the programmes.

## Source
International Baccalaureate Organization (2026). *The IB Diploma Programme and Career-Related Programme Final Statistical Bulletin, May 2026 Assessment Session.* Data © IBO.

**Author:** Bashir Omondi Nuru
