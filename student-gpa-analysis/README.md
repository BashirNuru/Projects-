# What Drives Student GPA? A Data Science and GIS Project

**Author:** Bashir Omondi Nuru

This project analyses 250 synthetic student records to test whether study hours, sleep, attendance, stress and social media use influence GPA. It also includes a geospatial (GIS) workflow mapped onto Kenya's 47 counties.

## Key findings
- **GPA is about 96% explained by exam scores.** It closely matches `(0.4 × midterm + 0.6 × final) / 10`.
- **Lifestyle factors explain about 4%.** Stress is the only one with a significant (weak, negative) link to GPA (r ≈ −0.18). Study hours, sleep, attendance, assignments, social media, age and gender show no significant effect.
- **Early-warning prediction fails on this data.** Lifestyle-only models score at or near a test R² of 0. The likely cause is how the synthetic data was generated, not evidence about real students.
- **GIS:** Student locations are **simulated** (the dataset has none). Moran's I confirms there is no spatial clustering, as expected. The pipeline is ready to run on real geocoded data.

## Files
| File | Contents |
|---|---|
| `student_gpa_analysis.ipynb` | Full notebook with outputs: cleaning, EDA, hypothesis tests, regression, machine learning, GIS |
| `student_gpa_analysis.html` | The same notebook as a web page, viewable without Python |
| `interactive_gpa_map.html` | Interactive Folium map: county choropleth, tooltips and a student-points layer |
| `student_academic_performance.csv` | Original dataset |
| `student_performance_clean.csv` | Cleaned data with engineered features |
| `kenya_counties.geojson` | Kenya county (ADM1) boundaries from geoBoundaries, CC BY 4.0 |

## How to run
```bash
pip install pandas numpy matplotlib seaborn scipy statsmodels scikit-learn geopandas folium mapclassify libpysal esda jupyter
jupyter notebook student_gpa_analysis.ipynb
```
Keep all files in the same folder.

## Methods
Descriptive statistics · Pearson and Spearman correlation · Welch's t-test · ANOVA and Kruskal-Wallis · OLS regression with diagnostics · linear regression and random forest with 5-fold cross-validation · spatial join · choropleth mapping · Global and Local Moran's I · Folium web mapping.

## Limitations
The data is synthetic and cross-sectional, and some measures are self-reported. The locations used in the GIS section are randomly generated. None of the findings should be treated as evidence about real students or real Kenyan counties.
