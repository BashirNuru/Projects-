# From global CO2 emissions to Kenyan households

*Bashir Omondi Nuru · Stata · KoboToolbox · Julia*

![Largest historical emitters](figures/02_top_emitters.png)

## Summary

Country data shows what whole nations emit, but not what happens inside a home. This project analyses CO2 emissions for **220 countries and territories from 1750 to 2020**, then sets up a household energy survey in KoboToolbox so that Kenyan homes can be compared with the national figure.

**Status:** the country analysis is complete. The survey form is ready, but fieldwork has not started, so there are no household findings yet.

## Key findings

| # | Finding |
|---|---------|
| 1 | The source column is a **running total since 1750**, not annual emissions. Yearly differences are needed before any analysis. |
| 2 | World emissions rose from **5.9 to 36.0 billion tonnes** a year between 1950 and 2019. |
| 3 | The **United States** produced 25% of all CO2 since 1750; **China** now produces about 30% of annual emissions. |
| 4 | **Three countries emit half** of the world's CO2, and 19 emit 80% (2016–2020 average). |
| 5 | **44 of 107 large emitters** are at least 10% below their peak. Some fell through economic collapse, not climate policy. |
| 6 | **Kenya** emits about 0.32 tonnes per person a year, against 15.4 in the United States, and about 81% less than its population and area predict. |
| 7 | From 2000 to 2019, emissions grew 3.0% a year in Kenya and about 8.5% in Ethiopia and Tanzania. |
| 8 | Kenya's simulated median for 2030 is **23.1 million tonnes**, with a wide 95% range of 9.8 to 50.5. |

![East Africa](figures/03_east_africa.png)

## Methods

- **Stata:** cleaning, panel setup, Gini coefficient, log-log OLS with robust errors, train/test forecast, survey cleaning, logit model for solar use
- **Julia:** peak detection, k-means clustering of emission paths, rolling forecast validation, 20,000 simulated futures (standard library only)
- **KoboToolbox:** XLSForm with consent, skip logic, range checks and a CO2 calculation on the phone

## How to run

**Julia** (tested with 1.13.6, no packages needed):

```
julia julia/co2_analysis.jl
```

**Stata** (14 or newer), from this folder:

```
do do/00_master.do
```

The Stata scripts have not yet been run in Stata. The guide lists the values they should produce, calculated separately in Python. The Julia scripts have been run from start to finish.

## Files

| Path | Contents |
|---|---|
| [`CO2_Kobo_Stata_Project_Guide.docx`](CO2_Kobo_Stata_Project_Guide.docx) | Step-by-step guide, results and limitations |
| [`do/`](do/) | Stata scripts 00 to 05 |
| [`julia/`](julia/) | Julia scripts and results, including `report.html` (download it to view) |
| [`kobo/`](kobo/) | Survey form to upload to KoboToolbox |
| [`data/raw/co2_emission_by_countries.csv`](data/raw/co2_emission_by_countries.csv) | Country data, unchanged |
| [`data/raw/kobo_export_TEST_SIMULATED.csv`](data/raw/kobo_export_TEST_SIMULATED.csv) | **200 invented interviews**, used only to test the scripts |

## Limitations

- Population is for 2022 only, so per-person values suit recent years, not history.
- Totals above 100 billion tonnes are rounded to the nearest billion, so single years for the United States, China and Russia are unreliable. Averages are used instead.
- There is no income, energy or sector data. The results describe patterns, not causes.
- The Kenyan grid emission factor in the survey (UNFCCC ASB0050-2020) expired in December 2023 and probably overstates household emissions.
- The CSV does not name its original publisher.
