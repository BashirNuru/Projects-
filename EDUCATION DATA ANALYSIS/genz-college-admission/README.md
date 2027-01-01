# Gen Z College Admission: What Gets Applicants Admitted?

**Author:** Bashir Omondi Nuru

A data science project on 1,000,000 applicant records. It asks which parts of an application are linked to admission, whether background matters, and how well admission can be predicted.

## Key findings

| Question | Answer |
|---|---|
| What matters most? | High school GPA, then SAT score, then interview, essay and recommendation scores |
| What makes no difference? | ACT score, family income, social media hours, age, gender and state |
| How well can admission be predicted? | Test ROC AUC of 0.88 with a 12-feature logistic regression |
| Did complex models do better? | No. Random forest and gradient boosting scored slightly lower |

![Admission-rate gap by feature](figures/feature_gaps.png)

**Important:** the data appears to be simulated. GPA, SAT and ACT scores are unrelated to each other, which does not happen with real students. The findings describe this dataset, not real college admissions.

## Method

1. Data quality checks: missing values, duplicates, realistic relationships
2. Exploratory analysis of admission rates by feature
3. Chi-square tests and effect sizes for gender and state
4. Five models compared on a 60/20/20 train, validation and test split
5. Cut-off chosen on validation data, because only 12% of applicants were rejected
6. Calibration, feature importance and a check of results by gender

## Results on the test set

| Cut-off | Accuracy | Balanced accuracy | Rejected applicants found | Admitted applicants found |
|---|---|---|---|---|
| 50% | 89.8% | 64.3% | 31.0% | 97.7% |
| 89% | 77.5% | 79.7% | 82.6% | 76.8% |

Always predicting "admitted" gives 88.1% accuracy, so accuracy alone is misleading here. At the 89% cut-off, about one in three flagged applicants was actually rejected, so the model suits flagging applications for review, not making decisions.

## Project structure

```
data/        10,000-row sample (put the full CSV here to rerun the notebook)
notebooks/   admission_analysis.ipynb, the full analysis with outputs
src/         predict.py, which scores new applicants
models/      trained model and its settings
figures/     charts
reports/     result tables and the Excel dashboard
```

## Run it

```
pip install -r requirements.txt
jupyter notebook notebooks/admission_analysis.ipynb
python src/predict.py data/sample_10000.csv predictions.csv
```

The notebook needs the full file saved as `data/genz_college_admission_prediction.csv`. It is 83 MB, so it is not included.
