# Offgrid Renewable in the Global South, 2000–2024

**An end-to-end data analytics project on IRENA's *Off-grid Renewable Energy Statistics 2025***

*Bashir Omondi Nuru · Python · pandas · matplotlib · scikit-learn*

![Off-grid capacity by technology](figures/01_capacity_by_technology.png)

## Summary

About 666 million people still lived without electricity in 2023, most of them in rural Sub-Saharan Africa. For many of them, the first light, phone charge or water pump comes from **off-grid renewables**: solar lanterns, solar home systems (SHS), mini-grids, solar pumps, micro-hydro and biogas.

This project cleans and analyses **53,004 records covering 152 countries from 2000 to 2024** to find out how off-grid renewables have grown, who they serve, what they power, and where they are heading.

### Key findings

| # | Finding |
|---|---------|
| 1 | Off-grid renewable capacity grew **≈7× from 1.5 GW (2000) to 11.1 GW (2024)**, an 8.6% CAGR. Solar grew from 12 MW to ≈4.1 GW. |
| 2 | **Capacity ≠ impact.** Asia holds ≈78% of capacity (biomass power, solar pumps), but **Africa holds ≈77% of the 86 million people served.** |
| 3 | **Access can be lost.** People served **peaked at ≈97 M in 2015**, then fell as first-generation lanterns retired faster than they were replaced. |
| 4 | **Quality is rising.** The share served by higher-tier solutions (SHS >50 W, Tier 2+ mini-grids, hydro) rose from ≈25% (2015) to ≈37% (2024). |
| 5 | **Nigeria (11.4 M), Mozambique (10.4 M) and Kenya (9.8 M)** serve the most people. Kenya leads East Africa by a wide margin. |
| 6 | Solar for **schools (≈48 MW) and clinics (≈40 MW)** is small but high-impact; ≈47% of "other" off-grid PV has *no recorded end-use*. |
| 7 | Growth **slowed to ≈2% in 2024** (from 12% in 2022). On the 2017–24 trend, off-grid solar reaches only **≈9 GW globally (≈2.1 GW in Africa) by 2030**. |
| 8 | k-means clustering finds **six country profiles**: household-solar markets, institutional PV, hydro-based, agro-industrial bio-power, mini-grid pioneers, and solar-irrigation economies. |

![People served](figures/05_people_served.png)

## Questions answered

1. How fast has off-grid capacity grown, and which technologies drove it?
2. How has the off-grid solar market changed (lanterns → SHS → mini-grids → pumps)?
3. Where is capacity located, and how concentrated is it?
4. How many people are served, and is the *quality* of access improving?
5. What is off-grid solar used for beyond households (health, education, agriculture)?
6. What role do renewables play in clean cooking?
7. **Deep dive:** how does Kenya compare with its East African neighbours?
8. Can countries be grouped into off-grid "profiles"? (k-means + PCA)
9. Where could off-grid solar be by 2030 on current trends? (log-linear projection)

## Repository structure

```
├── data/
│   ├── raw/IRENA_OFGStats_Extract_2025.xlsx      # original IRENA extract
│   └── processed/                                 # outputs of src/clean.py
│       ├── offgrid_tidy.csv                       # full clean dataset with indicator roles
│       ├── capacity_long.csv                      # additive electricity capacity (MW)
│       ├── access_long.csv                        # additive electricity access (thousand people)
│       ├── country_year_summary.csv               # MW + people served per country-year
│       ├── country_clusters_2024.csv              # k-means profile per country
│       ├── indicator_dictionary.csv               # role/theme of all 42 indicators
│       └── data_quality_log.csv
├── notebooks/offgrid_renewable_in_the_global_south.ipynb    # main analysis (executed, with outputs)
├── reports/offgrid_renewable_in_the_global_south.html       # notebook as a standalone web page
├── figures/                                       # 13 publication-ready charts
├── src/
│   ├── clean.py                                   # cleaning + indicator hierarchy
│   └── viz.py                                     # shared chart style
└── requirements.txt
```

## Method

**1. Data cleaning (`src/clean.py`).** The raw file mixes *headline* indicators, *"of which"* breakdowns and *derived totals*, so summing the `Value` column double counts. Each of the 42 indicators gets a **role** (headline / component / aggregate) and a **theme** (electricity capacity, cooking capacity, electricity access, cooking access, biogas). Only headline indicators are ever summed. The hierarchy is checked in the notebook (for example, the derived *Lights + SHS* total equals its parts to 100.0%). Other fixes:

| Issue | Rows | Treatment |
|---|---|---|
| Missing values | 42 | All in a derived aggregate; dropped |
| Negative stocks | 3 | Kiribati 2009 artefact; set to 0 and flagged |
| Mixed units | — | Analyses run within one unit (MW, people, m³) |
| Cooking devices recorded as capacity | — | Kept separate from electricity MW |

**2. Exploratory and descriptive analysis.** Trends, CAGRs by period, regional and country rankings, concentration (top-N share, Herfindahl-Hirschman Index), and an access-quality index based on the Multi-Tier Framework.

**3. Clustering.** Countries with ≥1 MW (n = 105) are described by their 2024 technology-mix shares plus log capacity and log people served. The features are standardised, k is chosen by silhouette score (best: k = 6), and the clusters are shown with PCA.

**4. Projection.** A log-linear trend on 2017–2024 solar capacity, extended to 2030 with a widening ~95% band. This is an extrapolation, not a forecast.

## Selected charts

| | |
|---|---|
| ![](figures/03_regions.png) | ![](figures/06_access_quality.png) |
| ![](figures/10_east_africa.png) | ![](figures/08_productive_uses.png) |
| ![](figures/12_clusters.png) | ![](figures/13_projection.png) |

## Recommendations

* **Track the tier of access, not just connections.** Lantern-led gains can disappear within 3–5 years.
* **Finance replacement and upgrade cycles** (lantern → SHS → mini-grid), not only first access.
* **Solarise rural schools and clinics.** The capacity needed is small and the return is high; better end-use reporting would make planning easier.
* **Kenya:** build on the PAYGo base to push higher-tier SHS and productive-use mini-grids.

## Limitations

Household-product figures are largely **modelled from sales data and assumed lifetimes**. Access indicators may overlap (one household, several products). Zeros can mean "none" or "not reported". The projection ignores policy and price shocks.

## How to run

```bash
pip install -r requirements.txt
python src/clean.py                       # rebuild data/processed/
jupyter notebook notebooks/offgrid_renewable_in_the_global_south.ipynb
```

## Data source

IRENA (2025), *Off-grid renewable energy statistics 2025*, International Renewable Energy Agency, Abu Dhabi.
https://www.irena.org/Publications/2025/Dec/Off-grid-Renewable-Energy-Statistics-2025

Context figures on global electricity and clean-cooking access come from *Tracking SDG 7: The Energy Progress Report 2025* (IEA, IRENA, UNSD, World Bank, WHO).

## Next steps

* Join with World Bank WDI (population, electrification rate) to get off-grid access **per unelectrified person**.
* Choropleth maps with GeoPandas.
* An interactive Streamlit or Power BI dashboard.
