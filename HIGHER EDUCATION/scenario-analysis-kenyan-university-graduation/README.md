# Scenario Analysis of Graduation from Kenyan Universities: Completion, Gender, Region, Course and Jobs

A data science project by **Bashir Omondi Nuru**. It asks who graduates from Kenyan universities, how many finish on time, and how that links to jobs. It then tests what would change under different scenarios. The data come from the Commission for University Education (CUE), the Kenya National Bureau of Statistics (KNBS) and universities' own graduation lists.

![Scenarios](figures/scenarios.png)

## Key findings

| Question | Answer | Strength of evidence |
|---|---|---|
| 1. Graduation rate, on time and late | **Nationally, 71.5%** of fourth-years graduated within the next year (2025). In lists from three universities, **75% of 3,532 graduates finished on time**: Tharaka 92%, Kenya Methodist 82%, Egerton 63%. | Estimate nationally; measured at three universities |
| 2. Gender | **Women**: 20.8 graduates per 100 enrolled, against 19.0 for men. They lead at every level. | Direct |
| 3. University ranking | **Egerton and Moi** rank high on both CUE and KNBS enrolment. **Gretsa** leads on CUE figures alone. Kenyatta's rank depends on the source. | Proxy, 2023 only |
| 4. Region and course | **Nairobi** (30.5% of graduates). The largest course group nationally is **Education Arts** (17.1%). | Direct for each; no data combine them |
| 5. Private and public | **Private is higher in all three years on KNBS enrolment**, but only in 2025 on CUE enrolment. | Direct, but sources disagree |
| 6. Courses finishing within time | Measured at Egerton: **Law (95%), Geography (83%) and Actuarial Science (80%)** are best. **Medicine (1%) and General Science (11%)** are worst. | Measured at one university |
| 7. Employment | **Education** has the most formal jobs. **Engineering and Agriculture** have the fewest graduates competing for each job. | Indirect |
| 8. 2020 to 2026 | Public enrolment rose **43%**. Graduates for every university are published **for 2023 only**. | Direct for enrolment |
| 9. Scenarios | Raising completion to 80% would add about **13,700** bachelor's graduates a year. Closing the gender gap would add about **6,200**. | What-if calculation |

## Scenarios

| Theme | If this had happened in 2025 | Result |
|---|---|---|
| Completion | Fourth-years finished at the 2024 rate (88%) | **26,468 more** bachelor's graduates (+23%) |
| Completion | The rate slipped to 65% | **10,357 fewer** (-9%) |
| Public and private | Public universities returned to their 2024 rate | **24,293 more** public graduates (+30%) |
| Course | Courses with an index below 80 rose to 80 | **8,181 more** graduates a year (+7%), led by Agriculture |
| Gender | Men graduated at the women's rate | **6,213 more** male graduates (+9%) |
| Region | Every region reached the national share of degree holders | **217,699 more** degree holders needed, most in Eastern and Coast (2019 base) |
| Jobs | 10% of education graduates studied engineering or agriculture | Education eases from 8.7 to 7.9 graduates per 100 better-paid jobs. Engineering and Agriculture rise, but only to 2.1 and 3.2 |

**Main point.** Getting final-year students to finish would add far more graduates than closing the gender gap or raising weak courses.

**Limits**
- These are what-if calculations, **not forecasts**.
- **Do not add them together.** The completion and public university scenarios largely count the same students.
- The 2024 rate may itself be too high, because the year-of-study data are uneven. The middle scenario (13,655 more) is the safer figure to quote.
- The jobs scenario assumes that graduates work in the industry that matches their course.

## Time to degree

Three universities publish graduation lists whose registration numbers show the admission year. Counting 3,532 bachelor's graduates by admission year gives a direct measure of who finished on time. No names or registration numbers are stored here.

![Time to degree](figures/q1_time_to_degree.png)

## Methods

Data extraction from PDF reports with checks against published totals; rates per 100 enrolled; next-year completion of fourth-years; completion index by course; time-to-degree distributions; Kaplan-Meier function ready for full student records; Mann-Whitney and Spearman tests; sensitivity checks on enrolment source and course length; what-if scenarios.

## Project structure

```
data/        17 CSV files, including student_records_template.csv
notebooks/   kenyan_university_graduation_scenarios.ipynb (full analysis, already run)
figures/     14 charts
outputs/     HTML copy of the analysis, and an Excel workbook with editable scenarios
```

Main files: `universities_2020_2026.csv` (77 universities by year, gaps marked), `enrolment_by_public_university.csv`, `time_to_degree.csv`, `counties.csv` (all 47 counties), `courses.csv`, `jobs_by_industry_2025.csv`.

## Run it

```bash
pip install -r requirements.txt
jupyter notebook notebooks/kenyan_university_graduation_scenarios.ipynb
```

## Limits

- Time to degree covers graduates of three universities, not a national sample. Students who dropped out do not appear.
- Graduates for every university are published for 2023 only. Other years are marked `Not published` or `One ceremony only`.
- KNBS and CUE count students differently, so some comparisons are shown both ways.
- Course lengths, university regions and the match between courses and industries are my own assumptions.
- Some figures were read from web pages and PDFs by an automated tool. Check them against the originals before reuse.

## Sources

- CUE, University Statistics Report 2025; University Statistics 2024/2025; University Statistics 2022/2023; Employability of Graduates in Kenya (June 2026). https://www.cue.or.ke
- KNBS, 2009 Census Analytical Report on Education.
- KNBS, 2019 Census Volume IV, from the rKenyaCensus package. https://github.com/Shelmith-Kariuki/rKenyaCensus
- KNBS, Economic Survey 2026: Facts and Figures. https://www.knbs.or.ke
- The Kenya Times, wage employment by industry and income, 2025. https://thekenyatimes.com/jobs-careers/list-of-sectors-where-kenyans-earn-more-than-ksh100000-monthly/
- University of Nairobi, 73rd and 74th graduation ceremonies. https://www.uonbi.ac.ke
- Kenya News Agency, on postgraduate completion. https://www.kenyanews.go.ke/delays-by-post-graduates-to-complete-studies-on-time-a-concern-says-vc/
- CUEA journal article citing Matheka (2020), on PhD completion. https://journal.cuea.edu/ojs1/index.php/cjhss/article/download/94/46/283
- KNBS, Economic Surveys 2023, 2024 and 2025: Table 15.15 (enrolment by university) and health graduates by course.
- Stats Kenya, 2025/26 enrolment from the Economic Survey 2026. https://statskenya.co.ke
- Egerton, Tharaka and Kenya Methodist universities: provisional graduation lists (2026, 2025, 2024).
- University ceremony reports: listed row by row in `universities_2020_2026.csv`.
- Mureithi, Karanjah and Njui, survival analysis of undergraduate persistence. https://www.scribd.com/document/382691836/12-1526985793-22-05-2018-pdf
