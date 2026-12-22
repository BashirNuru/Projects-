# AI use in education across ten countries, 2015–2026: trends and a data-quality audit

An analysis of 1,360 country-month records on AI use by students, teachers and schools. It describes the trends, tests what explains them, and then asks whether the data can be trusted. **It cannot be treated as real-world evidence: the file appears to be simulated.** Showing how that was found is the main purpose of the project.

*Bashir Omondi Nuru · Python · pandas · SciPy · statsmodels · matplotlib*

![Five rules and a random-number generator reproduce the file](figures/05_rules_reproduce.png)

## Research questions

| # | Question |
|---|---|
| RQ1 | How has AI use by students, teachers and schools changed since 2015? |
| RQ2 | Is there an urban–rural gap, and is it closing? |
| RQ3 | Do country, government policy, curriculum, AI tool or internet access explain differences in use? |
| RQ4 | Does the file look like measured data, and does it agree with published surveys? |
| RQ5 | Do China and the United States differ? |

## Key findings

**RQ1 · Use rises in a straight line.** Student AI use goes from 5% in 2015 to 61% in January–April 2026, about five points every year. There is no jump after ChatGPT's launch in November 2022.

![AI use by students, teachers and schools](figures/01_trend.png)

**RQ2 · The rural gap does not close.** Rural students trail urban students by about 12.5 points from 2017 onwards.

**RQ3 · Nothing except the year matters.** The year alone explains 96–98% of the variation. None of 18 tests of other factors is significant after Holm correction. Teacher and student use correlate at 0.97, but at 0.00 once the shared yearly trend is removed.

![Correlation before and after removing the yearly trend](figures/04_trend_removed.png)

**RQ4 · The file appears to be simulated.**
- Five simple rules, such as "5 points a year plus a random 0 to 10", describe every row.
- ChatGPT is named as the top tool in 240 country-months before it was launched.
- Each country's AI policy status changes about 89 times in 136 months.
- Internet access never changes in any country over 11 years.

| Survey | Group | Survey figure | This file |
|---|---|---|---|
| OECD TALIS 2024 | Lower-secondary teachers, international | 37% | 49.1% |
| RAND 2025 | Students, United States | 54% | 55.2% |
| RAND 2025 | English, maths and science teachers, United States | 53% | 54.3% |

**RQ5 · China and the United States are level here, but not in real surveys.** None of 14 comparisons shows a reliable difference. In OECD TALIS 2024, 54% of Shanghai teachers had used AI in their work, compared with 43% of US teachers. Shanghai does not represent the whole of China.

![China and the United States](figures/06_china_us.png)

## Method

| Step | What was done |
|---|---|
| Validation | Checks for missing values, duplicates, incomplete panels and impossible values |
| Trend and gap analysis | Yearly means and year-on-year change; urban–rural gap |
| Country comparison | 2025 means with 95% confidence intervals |
| Trend removal | Correlations before and after subtracting yearly means |
| Regression | Nested OLS models with F-tests for six factors and three outcomes, Holm-corrected |
| Data-quality audit | Rule fitting, timeline checks, and a copy simulated from the rules alone |
| Paired comparison | Month-by-month China–US differences with t intervals; chi-square tests for tools and policy |
| External check | Comparison with OECD, RAND and CEPR survey figures |

## Data

| File | Contents |
|---|---|
| `data/ai_education_usage_global_2015_2026.csv` | Main dataset: 1,360 rows, 10 countries, January 2015 to April 2026 |
| `data/survey_benchmarks.csv` | Three published survey figures, with links |
| `data/china_us_surveys.csv` | Survey figures for China and the United States, with links |

<details>
<summary>Columns in the main dataset</summary>

The source file has no documentation, so these descriptions are inferred from the column names and values.

| Column | Description |
|---|---|
| `year`, `month` | Period |
| `country`, `region` | Country and world region |
| `student_ai_usage_pct` | Students using AI, % |
| `teacher_ai_usage_pct` | Teachers using AI, % |
| `schools_ai_adoption_pct` | Schools that have adopted AI, % |
| `avg_daily_ai_usage_min` | Average daily AI use, minutes |
| `top_ai_tool` | ChatGPT, Google Gemini, Khanmigo or Microsoft Copilot |
| `internet_penetration_pct` | Internet penetration, % |
| `education_index` | Education index, 0 to 1 |
| `government_ai_policy` | None, Draft or Active. Read with `keep_default_na=False`, or pandas treats "None" as missing |
| `urban_ai_usage_pct`, `rural_ai_usage_pct` | Urban and rural AI use, % |
| `ai_in_curriculum` | Yes or No |
| `gender_gap_ai_usage_pct` | Gender gap in AI use; the direction is not stated |

</details>

## Limitations
- The origin of the main dataset is not documented. Nothing here should be quoted as a fact about real students, teachers or countries.
- Finding no effect of policy or internet access means this file holds no information about them, not that they do not matter.
- The surveys define AI use differently and cover different groups, so the comparisons test plausibility only.
- 2026 covers January to April.

## Next step
Repeat RQ3 and RQ5 on the OECD TALIS 2024 teacher microdata, which records real AI use by country.

## Repository structure
```
├── data/                                        # main dataset and survey figures
├── notebooks/ai_use_in_education_global.ipynb   # full analysis with outputs
├── figures/                                     # charts (PNG)
├── requirements.txt
├── LICENSE
└── README.md
```

## How to run
```bash
git clone https://github.com/BashirNuru/Projects-.git
cd "Projects-/AI AND EDUCATION/ai-use-in-education-global"
pip install -r requirements.txt
cd notebooks
jupyter notebook ai_use_in_education_global.ipynb
```

## Sources
- OECD, *Results from TALIS 2024*, country notes: [Shanghai (China)](https://www.oecd.org/en/publications/results-from-talis-2024-country-notes_e127f9e2-en/shanghai-china_52daa5ab-en.html) and [United States](https://www.oecd.org/en/publications/results-from-talis-2024-country-notes_e127f9e2-en/united-states_66573a34-en.html)
- European Commission, [summary of the OECD Digital Education Outlook 2026](https://digital-skills-jobs.europa.eu/en/latest/news/oecd-digital-education-outlook-2026-how-generative-ai-can-support-learning-when-used)
- RAND, [*AI Use in Schools Is Quickly Increasing but Guidance Lags Behind*](https://www.rand.org/t/RRA4180-1) (2025) and [homework survey](https://www.rand.org/news/press/2026/03/student-use-of-ai-for-homework-rises-as-concerns-grow.html) (2026)
- CEPR, [*The generative AI learning penalty in secondary school*](https://cepr.org/voxeu/columns/generative-ai-learning-penalty-secondary-school) (2026)

## Licence
The code is released under the MIT Licence (see `LICENSE`). The dataset is subject to the terms of its original source.

## Author
Bashir Omondi Nuru · [GitHub](https://github.com/BashirNuru)
