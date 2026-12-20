# Generative AI Use and Student Outcomes

An analysis of 50,000 student records. It looks at how the amount and purpose of generative AI use, and students' prompting skill, relate to GPA change, skill retention, exam anxiety and burnout risk.

Tools: Python, pandas, SciPy, statsmodels, scikit-learn, matplotlib

![GPA change and skill retention by type of AI use and prompting skill](figures/04_use_case_and_prompt_skill.png)

## Key findings

- **Purpose matters more than hours.** Students who mainly used AI for direct answers had the smallest GPA gain (+0.13) and the lowest skill retention (73.7 out of 100). Students who mainly used it for debugging had the largest (+0.25 and 78.1). This held in every major and every year of study.
- **Prompting skill goes with better retention.** Advanced prompters scored 82.1 on skill retention and beginners 71.1.
- **Moderate use goes with the biggest GPA gains.** Gains rose up to about 8–10 hours of AI use a week and then fell. Students using AI for more than 20 hours a week gained least.
- **Traditional study time had the strongest link with GPA gains** (r = 0.38).
- **Heavy use goes with burnout.** 57% of heavy users (over 12 hours a week) were at high burnout risk, compared with 10% of light users. Heavy users also reported more exam anxiety and more dependence on AI.
- **Institutional policy made little difference to grades.** Students at strict-ban institutions reported slightly more anxiety and burnout.

These are associations, not causes. See the limitations section below.

![Exam anxiety, AI dependency and burnout risk by usage band](figures/05_wellbeing_by_usage.png)

## Data
`data/ai_student_impact_dataset.csv` has 50,000 rows (one per student) and 16 columns. It has no missing values.

| Column | Description |
|---|---|
| Student_ID | Unique student identifier |
| Major_Category | Arts, Business, Humanities, Medical or STEM |
| Year_of_Study | Freshman, Sophomore, Junior, Senior or Graduate |
| Pre_Semester_GPA | GPA before the semester (0–4) |
| Weekly_GenAI_Hours | Hours per week spent using generative AI tools |
| Primary_Use_Case | Main use: debugging, drafting, ideation, summarising or direct answers |
| Prompt_Engineering_Skill | Beginner, Intermediate or Advanced |
| Tool_Diversity | Number of AI tools used (1–5) |
| Paid_Subscription | Whether the student pays for an AI tool |
| Traditional_Study_Hours | Hours per week of study without AI |
| Perceived_AI_Dependency | Self-rated dependence on AI (1–10) |
| Institutional_Policy | Strict ban, allowed with citation, or actively encouraged |
| Anxiety_Level_During_Exams | Self-rated exam anxiety (1–10) |
| Post_Semester_GPA | GPA after the semester (0–4) |
| Skill_Retention_Score | Skill retention score (0–100) |
| Burnout_Risk_Level | Low, Medium or High |

## Research questions
1. Is more weekly AI use linked to higher or lower GPA gains?
2. Does the purpose of AI use matter more than the amount?
3. Is heavy AI use linked to exam anxiety, dependency and burnout?
4. Are institutional AI policies linked to different outcomes?

## Method
| Step | What was done |
|---|---|
| Data preparation | Range and duplicate checks; new variables for GPA change, AI share of study time and usage bands |
| Exploratory analysis | Distributions, correlation matrix, group comparisons, checks by major and year of study |
| Statistical tests | ANOVA and Kruskal–Wallis (η²), chi-square (Cramér's V), Welch t-tests (Cohen's d) |
| Regression | OLS on GPA change and skill retention, controlling for starting GPA, major and year; squared term for AI hours |
| Classification | Logistic regression and random forest predicting high burnout risk (ROC AUC 0.80); permutation importance |
| Clustering | K-means on usage variables, giving three user profiles |

![Regression coefficients for GPA change](figures/06_regression_coefficients.png)

## Recommendations
1. Teach prompting and AI-literacy skills.
2. Encourage AI for debugging, idea generation and feedback rather than for finished answers.
3. Keep time for traditional independent study.
4. Treat very heavy AI use as a possible sign of burnout risk.
5. Prefer guided-use policies to outright bans.

## Limitations
- The data is observational, so the results show associations, not causes.
- The dataset has no missing values and may be simulated. Check its source before treating the results as evidence about real students.
- Hours, dependency and anxiety are self-reported.
- The GPA model explains about 27% of the variation.

## Repository structure
```
├── data/ai_student_impact_dataset.csv
├── notebooks/ai_student_impact_analysis.ipynb   # full analysis with outputs
├── figures/                                     # charts (PNG)
├── requirements.txt
├── LICENSE
└── README.md
```

## How to run
```bash
git clone https://github.com/BashirNuru/Projects-.git
cd "Projects-/AI AND EDUCATION/ai-student-impact-analysis"
pip install -r requirements.txt
cd notebooks
jupyter notebook ai_student_impact_analysis.ipynb
```

## Licence
The code is released under the MIT Licence (see `LICENSE`). The dataset is subject to the terms of its original source.

## Author
Bashir Omondi Nuru · [GitHub](https://github.com/BashirNuru)
