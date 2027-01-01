# Data science projects by Bashir Omondi Nuru

Education data, exam results, AI in education, energy access and CO2 emissions, analysed mainly with Python. Projects are grouped into four folders. Projects inside this repository open in place; the others link to their own repositories.

| Folder | What it covers | Projects |
|---|---|---|
| 🤖 [AI AND EDUCATION](AI%20AND%20EDUCATION/) | How AI is used in teaching and learning, whether schools are ready for it, and how AI policy is being implemented | 5 |
| 🎓 [EDUCATION DATA ANALYSIS](EDUCATION%20DATA%20ANALYSIS/) | Exam results, educational equity, school resources and education spending in Kenya, Africa, the UK and the world | 15 |
| 🏛️ [HIGHER EDUCATION](HIGHER%20EDUCATION/) | University enrolment, graduation, time to degree and links to jobs | 1 |
| ⚡ [ENERGY ACCESS](ENERGY%20ACCESS/) | Electricity access, off-grid renewable energy and CO2 emissions, with a focus on Kenya and East Africa | 3 |

## 🤖 AI and Education

| Project | What it answers | Methods |
|---|---|---|
| [Generative AI use and student outcomes](AI%20AND%20EDUCATION/ai-student-impact-analysis/) | How do the amount and purpose of generative AI use, and prompting skill, relate to GPA change, skill retention, anxiety and burnout in 50,000 students? | Effect-size testing, OLS with a quadratic term, logistic regression, random forest, k-means |
| [Digital readiness and AI adoption in Kenyan schools](AI%20AND%20EDUCATION/kenya-school-digital-readiness/) | How ready are public schools for digital learning across Kenya's 47 counties, and could they adopt AI by 2030 through online, offline or teacher-mediated routes? (2024 KNBS School Census, Chapter 10) | PDF extraction and validation, composite index with PCA sensitivity check, k-means, intervention sizing, scenario analysis |
| [From strategy to practice: AI policy implementation in Kenya](AI%20AND%20EDUCATION/kenya-ai-governance-survey-evidence/) | How wide is the gap between AI adoption and AI governance in Kenyan organisations, and what does it mean for schools? (7 surveys, 2025–2026) | Evidence compilation and coding, evidence-quality scoring, Wilson confidence intervals, gap metrics |
| [AI use in education across ten countries: trends and a data-quality audit](AI%20AND%20EDUCATION/ai-use-in-education-global/) | What does a ten-country dataset say about AI use by students, teachers and schools in 2015–2026, do China and the United States differ, and can the data be trusted? (1,360 records; data appears simulated) | Detrended correlation, nested OLS with Holm correction, paired comparison, simulation, benchmarking against OECD and RAND surveys |
| [Student study habits, AI use and exam scores](AI%20AND%20EDUCATION/student-habits-ai-and-exam-scores/) | Does the purpose of AI use matter more than the hours, can study habits predict exam scores, and what does generous marking hide? (5,000 simulated students) | Welch ANOVA with Holm correction, OLS with robust errors, nested cross-validation of six models, prediction intervals, error checks by group, early-support alert |

## 🎓 Education Data Analysis

| Project | What it answers | Methods |
|---|---|---|
| [KJSEA RESULTS 2026 - WHO IS BEING LEFT BEHIND](EDUCATION%20DATA%20ANALYSIS/kjsea-results-2026-who-is-being-left-behind/) | Which Grade 9 learners and counties are falling behind in Kenya's 2026 KJSEA, and where should interventions go first? | PDF extraction and validation, indirect age standardisation, k-means, weighted priority index with sensitivity test |
| [Unequal Foundation – County Disparities in Kenya's Basic Education Resources](EDUCATION%20DATA%20ANALYSIS/unequal-foundation-kenya-basic-education/) | How unevenly are teachers, electricity, internet, water and public, private and international schools spread across Kenya's 47 counties, and which counties need investment first? (2024 KNBS School Census) | PDF extraction and validation, choropleth mapping, composite index with PCA robustness check, k-means, Spearman correlation |
| [What drives student GPA? Academic, lifestyle and GIS analysis](EDUCATION%20DATA%20ANALYSIS/student-gpa-analysis/) | Do study hours, sleep, stress, attendance or social media predict GPA, and how is GPA built? Includes a Kenya county GIS workflow (simulated locations) | Hypothesis tests, OLS, random forest, cross-validation, GeoPandas, Moran's I, Folium |
| [Gen Z college admission: what gets applicants admitted?](EDUCATION%20DATA%20ANALYSIS/genz-college-admission/) | Which parts of an application are most strongly linked to admission, do gender, state or family income matter, and how well can admission be predicted? (1,000,000 records; data appears simulated) | EDA, chi-square with Cramér's V, logistic regression, random forest, gradient boosting, cut-off tuning, calibration, Excel dashboard |
| [Who gets the grades? A-level attainment in England](https://github.com/BashirNuru/a-level-attainment-analysis) | How big is the disadvantage gap, and what predicts results and value added across 1,533 schools? | Time series, non-parametric tests, weighted least squares, k-means |
| [IB Diploma November 2025 results](https://github.com/BashirNuru/ib-dp-nov2025-results-analysis) | How do the three IB regions compare, and which subjects do well or badly? | PDF extraction, CRISP-DM, chi-square, Wilcoxon, clustering |
| [Progress of the IB Diploma and Career-related Programmes, 2022–2026](EDUCATION%20DATA%20ANALYSIS/ib-dp-cp-progress-2022-2026/) | How have the IB Diploma and Career-related Programmes grown since 2022, how do their results compare, and is the CP catching up? (May 2026 IB bulletin, 5 sessions) | OCR extraction and validation, growth indexing, two-proportion tests, growth decomposition, scenario range |
| [KCSE 2025 analysis](https://github.com/BashirNuru/kcse-2025-analysis) | Where are Kenya's gender, age and school-type gaps in KCSE? | PDF extraction, validation, chi-square, OLS, k-means, PCA |
| [Public education spending in Africa](https://github.com/BashirNuru/africa-education-spending-analysis) | How many of Africa's 54 countries meet the 4–6% of GDP education benchmark, and do regions differ? | UNESCO UIS data, data-quality checks, Kruskal-Wallis, Mann-Whitney, Wilcoxon |
| [Who pays for education in Africa, and what does the money buy?](EDUCATION%20DATA%20ANALYSIS/africa-education-finance/) | Who funded the growth in education spending since 2012, which countries meet the benchmarks, and how closely is spending tied to learning? (World Bank and UNESCO EFW 2023, 45 countries in the learning model) | Data extraction from PDF vector charts and validation, trend tests, OLS with bootstrap and cross-validation, concentration index |
| [Early childhood, private schooling and STEM in Africa](https://github.com/BashirNuru/africa-early-childhood-private-schooling-stem) | How does Africa compare with the world on pre-primary enrolment, private schooling and the STEM gender gap? Does private provision fill the early-childhood gap? | UNESCO UIS SDMX data (225 countries), data cleaning, Mann-Whitney, Wilcoxon, Spearman, gender parity index |
| [World Status of Education](https://github.com/BashirNuru/world-education-analytics) | Where does the world stand on completion, out-of-school children, learning, equity and finance, and what predicts completion? (UNESCO UIS 2026, 217 economies, 2000–2025) | Data engineering, EDA, clustering typology, LightGBM with SHAP, conformal prediction |
| [IB vs Cambridge IGCSE/A Level in Africa](https://github.com/BashirNuru/africa-ib-cambridge-curricula) | How far do the IB and Cambridge curricula reach into African school systems compared with national curricula? (219 IB schools in 40 countries) | Multi-source data compilation with source tracking, comparative analysis |
| [Cambridge IGCSE June 2026 results](https://github.com/BashirNuru/igcse-june-2026-results) | How do 58 IGCSE subjects compare on pass rates, top grades and ungraded shares, and how have 23 subjects changed since 2024? | PDF extraction to tidy CSVs, subject comparison, grading-scale comparison, trend analysis |
| [State of Basic Education in Kenya: audit FY2024/25](https://github.com/BashirNuru/kenya-basic-education-audit-2025) | How does Kenya fund and deliver public basic education, according to the Auditor-General's report? (Kshs 92.8 bn of capitation on unverified enrolment) | OCR extraction of a 194-page scanned report, page-referenced dataset, financial analysis |

## 🏛️ Higher Education

| Project | What it answers | Methods |
|---|---|---|
| [Scenario Analysis of Graduation from Kenyan Universities: Completion, Gender, Region, Course and Jobs](HIGHER%20EDUCATION/scenario-analysis-kenyan-university-graduation/) | Who graduates from Kenyan universities and how many finish on time, how do gender, region, course and public or private status matter, and what would change under different scenarios? (CUE and KNBS, 77 universities, 47 counties, 2020–2026) | PDF extraction and validation, time-to-degree analysis, completion index, Mann-Whitney, Spearman, what-if scenarios |

## ⚡ Energy Access

| Project | What it answers | Methods |
|---|---|---|
| [Offgrid renewable in the Global South, 2000–2024](ENERGY%20ACCESS/offgrid-renewable-in-the-global-south/) | How fast have off-grid renewables grown, who do they serve, and how does Kenya compare in East Africa? (IRENA data, 152 countries) | Data cleaning of an indicator hierarchy, CAGR, HHI concentration, access-quality index, k-means, PCA, log-linear projection |
| [From global CO2 emissions to Kenyan households](ENERGY%20ACCESS/co2-emissions-and-kenyan-households/) | Who emits the most CO2, which countries are past their peak, and where is Kenya heading? Includes a household energy survey ready for fieldwork (220 countries, 1750–2020) | Stata, Julia, KoboToolbox, Gini, OLS with robust errors, k-means, rolling validation, simulation |
| [Access to electricity, 1990–2024](https://github.com/BashirNuru/Electricity-access) | Which countries will miss SDG 7.1, and how does Kenya compare in East Africa? | World Bank data, EDA, trend projection |

## 🧪 Other data science coursework

| Project | What it answers | Methods |
|---|---|---|
| [Predicting forest-fire size](https://github.com/BashirNuru/forest-fires-regression) | Can weather readings predict how big a fire will get? | OLS, Ridge, Lasso, logistic regression, cross-validation |
| [Aviation accidents analysis](https://github.com/BashirNuru/aviation-accidents-analysis) | Which aircraft makes and models are least likely to be destroyed, or to leave occupants seriously hurt, in an accident? | Data cleaning, EDA (Moringa School project) |
| [SQL summative lab](https://github.com/BashirNuru/Moringa-Assignments) | Business questions answered with SQL queries on a sales database | SQL, SQLite, pandas (Moringa School project) |
