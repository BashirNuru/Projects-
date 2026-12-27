# Who pays for education in Africa, and what does the money buy?

A data science project by **Bashir Omondi Nuru**, built from the *Education Finance Watch 2023: Special Edition for the African Union Year of Education 2024* (World Bank and UNESCO).

The report publishes its findings as charts, with no data file. This project recovers the numbers behind all 11 figures and Table 1, checks them against the printed values, and tests the report's main claims.

![Spending and learning](figures/07_spending_and_learning.png)

## Key findings

| Question | Finding |
|---|---|
| **Growth** | Real spending rose 30%, from US$123bn (2012) to US$159bn (2021). Governments supplied 64% of the increase, households 29%, aid 8%. |
| **COVID-19** | Spending ran about US$6bn below its 2012-19 trend in both 2020 and 2021. Both values are inside the 95% prediction interval, so the shortfall is plausible but not proven. |
| **Effort** | No AU region shows a significant trend in spending as a share of GDP. Spending per child rose clearly only in Western Africa (US$59 to US$91). |
| **Benchmarks** | 12 of 41 countries meet both international benchmarks and 16 meet neither. Kenya is one of nine that pass 15% of the budget but miss 4% of GDP. |
| **Learning** | Countries spending twice as much per child average 0.58 more learning-adjusted years of schooling (95% interval 0.34 to 0.81). The slope falls 30% without three high performers. |
| **Aid** | The World Bank's share of aid from the seven donors shown rose from 21% to 38% between 2014-16 and 2019-21. |
| **Equity** | The richest fifth received 64% of public tertiary spending in Côte d'Ivoire (2019) and 54% in Ghana (2017). |

## How the data was extracted

The charts are vector drawings, so each line, bar and marker has exact coordinates in the PDF. `src/extract.py` converts these to data values using the axis ticks. `src/validate.py` compares them with 129 printed figures: **122 match within rounding**. Refitting the report's own regression on the recovered points gives R² = 0.456, against 0.4564 published. The seven mismatches are cases where the report's text or label disagrees with its own chart or table; the notebook lists them.

## Methods

Log-linear trend with prediction intervals; Mann-Kendall and Theil-Sen trend tests with Holm correction; Fisher's exact test; OLS with robust (HC3) errors, bootstrap intervals, Cook's distance and leave-one-out cross-validation; Herfindahl-Hirschman index; concentration indices from Lorenz curves.

## Project structure

```
data/processed/   12 tidy CSV files, plus validation.csv
notebooks/        education_finance_analysis.ipynb (full analysis, already run)
src/              extract.py, validate.py, style.py
figures/          10 charts
outputs/          key_results.csv
report/           written report (Word)
```

## Run it

```bash
pip install -r requirements.txt
python src/extract.py path/to/EFW2023-Africa-edition.pdf   # optional: CSVs are included
python src/validate.py
jupyter notebook notebooks/education_finance_analysis.ipynb
```

The report PDF is not included. Download it from https://doi.org/10.54676/FBHB3925.

## Limits

Values are read from charts and carry small rounding error. Series have only ten yearly points. Many of the report's own figures are imputed. The learning model has one predictor and shows association, not cause.

## Source and licence

The World Bank and UNESCO (2024). *Education Finance Watch 2023: Special Edition for the African Union Year of Education 2024.* Washington D.C., Paris: The World Bank and UNESCO. Licensed CC BY-SA 3.0 IGO.

This is an adaptation of an original work by The World Bank and UNESCO. Views and opinions expressed in the adaptation are the sole responsibility of the author or authors of the adaptation and are not endorsed by The World Bank and UNESCO. The data and figures here are shared under the same CC BY-SA 3.0 IGO licence.
