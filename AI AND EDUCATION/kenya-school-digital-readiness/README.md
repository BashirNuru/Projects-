# How ready are Kenyan schools for digital learning?

**A county-level data science analysis of technology readiness in Kenya's basic education institutions, using the 2024 Kenya School Census (KNBS).**

*Bashir Omondi Nuru · Python · pandas · scikit-learn · matplotlib*

![Devices vs internet in public primary schools](figures/02_s1_device_connectivity_gap.png)

---

## 1. Context

Kenya's Competency-Based Education (CBE) reforms, the Digital Literacy Programme and plans for digital learning all assume that schools can use technology. Until recently there was no complete picture of whether they can: the last national school census was in 2007.

The **2024 Kenya School Census**, run by the Kenya National Bureau of Statistics (KNBS) with the Ministry of Education, enumerated **121,717 basic learning institutions** (pre-primary, primary, junior, pre-vocational and secondary; public and private) in all 47 counties between May and September 2024. Chapter 10 of the report measures ICT infrastructure: telephones, TV and radio for teaching, computers, projectors, internet access, connection type, online-safety measures and secure storage of equipment.

Nationally, the headline figures are stark:

| Indicator (all schools) | Share |
|---|---|
| Use computers or tablets for teaching | 29.8% |
| Have a functional projector | 26.5% |
| Have internet | 19.7% |
| Have a computer laboratory | 6.4% |
| Connected schools with no online-safety measure | 13.8% |

National averages hide where the gaps are. **This project asks which counties, school levels and types of school are ready for digital learning, which are not, and how many schools each intervention would need to reach.**

## 2. Scenarios and research questions

| # | Scenario | Question |
|---|---|---|
| S1 | **Devices without connectivity** | Where do public schools have learning devices but no internet? |
| S2 | **The junior-school cliff** | How sharply does device access fall from primary to junior school, the CBE level where digital skills matter most? |
| S3 | **Public–private complementarity** | Do public and private schools have opposite technology strengths? |
| S4 | **Regional inequality** | How unequal are counties, and do they fall into distinct readiness types? |
| S5 | **Connection quality** | Which schools rely on mobile data rather than fixed broadband? |
| S6 | **Safeguarding lag** | Is online-safety provision keeping pace with connectivity? |
| S7 | **Sizing the interventions** | How many public schools would each intervention need to reach, and where? |
| S8 | **Embracing AI** | Could public schools adopt AI by 2030, and by which route: online, offline or through teachers? |

## 3. Data

| File | Contents | Source table(s) |
|---|---|---|
| `data/raw/national_by_level.csv` | All indicators by ownership × level (18 rows) | 10.1, 10.3, 10.5, 10.7, 10.9, 10.11, 10.13, 10.16, 10.21 |
| `data/raw/county_access.csv` | Phone, TV, radio, computers, projector, internet: county × level × ownership (576 rows) | 10.2, 10.4, 10.6, 10.8, 10.10, 10.12 |
| `data/raw/county_connection_type.csv` | Mobile vs fixed broadband among connected schools | 10.14, 10.15 |
| `data/raw/county_online_safety.csv` | Six online-safety measures among connected schools | 10.17–10.20 |
| `data/raw/county_ict_storage.csv` | Safe storage of ICT equipment | 10.22 |
| `data/processed/county_public_readiness.csv` | County features, dimension scores, Digital Readiness Index, readiness type | derived |
| `data/processed/intervention_sizing_public_schools.csv` | Estimated number of public schools per intervention, by county | derived |
| `data/processed/ai_adoption_pathways.csv` | Schools on each AI track, lead pathway and illustrative KDEAP allocation, by county | derived |

**Source:** Kenya National Bureau of Statistics (2026). *2024 Kenya School Census Report*, Chapter 10: ICT Infrastructure, pp. 349–396. Licensed CC BY-NC 4.0. The report is available from [knbs.or.ke](https://www.knbs.or.ke/).

### Validation and known issues in the published tables
Every county table was checked against the national row: county school counts add up exactly. Three problems in the published report are handled explicitly:

1. **Table 10.20** (secondary online safety) prints the public figures in the *Total* columns. County secondary totals are rebuilt as the school-weighted average of public and private (flag `total_derived`). The rebuilt national figure matches Table 10.16 (46.4% sensitisation).
2. **Table 10.22** (safe storage), pre-primary: public + private ≠ total in 38 of 47 counties, so the columns appear shifted. These rows are flagged `counts_consistent = False` and left out of the analysis.
3. Internet access is **19.6%** in the report's key findings but **19.7%** in Table 10.11. The table value is used.

## 4. Methods

1. **Extraction** (`src/extract_tables.py`): text is extracted from the Chapter 10 PDF with `pdftotext`, rows are anchored on the 47 county names, and the totals are validated.
2. **Descriptive analysis** by level and ownership (S1–S3, S5, S6).
3. **Digital Readiness Index (DRI)** for public schools (primary, junior and secondary combined, weighted by number of schools), built from four dimensions:

   | Dimension | Indicators |
   |---|---|
   | Devices | % using computers/tablets for teaching; % with a functional projector |
   | Connectivity | % with internet; % of connected schools on fixed broadband |
   | Safeguarding | % of connected schools with at least one online-safety measure |
   | Communication | % with a dedicated telephone device |

   Indicators measured only among connected schools are shrunk towards the national value, `(n·x + 30·national)/(n + 30)`, so counties with only a few connected schools do not get extreme scores by chance. Indicators are min–max scaled to 0–100 and averaged with equal weights. **Sensitivity:** an alternative index using PCA weights agrees with the equal-weight ranking at Spearman ρ = 0.71.
4. **Readiness types:** k-means clustering of counties on the standardised dimension scores, with k chosen by silhouette score (k = 4, silhouette ≈ 0.30, so the types are gradients rather than sharply separated groups).
5. **Intervention sizing:** percentages converted to estimated numbers of public schools (see S7).
6. **AI adoption scenario (S8):** public primary, junior and secondary schools are placed on three tracks (online, offline, teacher-mediated) from their internet and device figures. Each county's lead pathway is the track most over-represented relative to the national mix. An illustrative scenario adds the 2026 KDEAP junior-school rollout.

## 5. Key findings

**S1 · Devices without connectivity.** 81.3% of public primary schools use learning devices, largely government-issued tablets, but only 19.3% have internet. The gap exceeds 75 percentage points in Nyamira (96.0% vs 14.2%), Nandi (89.4% vs 11.0%), Nyandarua, Makueni and Homa Bay. Most of these devices can only run content preloaded onto them.

**S2 · The junior-school cliff.** Device use falls from 81.3% of public primary schools to 10.7% of public junior schools. The median county drop is 71 percentage points, and in **18 of 47 counties fewer than 5% of public junior schools use any learning device** (Marsabit 0.0%, Nyamira 0.5%, Wajir 0.9%).

![Junior cliff](figures/03_s2_junior_cliff.png)

**S3 · Public–private complementarity.** Public schools lead on devices (33.3% vs 22.4%) and projectors (33.5% vs 11.6%); private schools lead on internet (30.5% vs 14.6%), telephones (34.9% vs 8.9%), TV and radio. Each sector lacks what the other has.

**S4 · Regional inequality and readiness types.** The index ranges from **86 in Mombasa** and 83 in Nairobi City to **23 in Wajir**. Four readiness types emerge:

| Type | Counties |
|---|---|
| Connected leaders (5) | Mombasa, Nairobi City, Kiambu, Nakuru, Embu |
| Equipped but under-connected (5) | Taita/Taveta, Nyeri, Tharaka-Nithi, Laikipia, Kitui |
| Devices, little connectivity, weak safeguards (17) | e.g. Murang'a, Meru, Machakos, Nandi, Makueni, Nyamira, Turkana, Kilifi, Vihiga |
| Least equipped (20) | e.g. Mandera, Wajir, Garissa, Marsabit, Isiolo, Tana River, West Pokot, Kisumu, Homa Bay |

![Readiness types](figures/06_s4_readiness_types.png)

**S5 · Connection quality.** Among connected schools, 38.0% of public schools use mobile broadband against 20.9% of private ones, rising to 45.5% of connected public primary schools. In Nyamira, Baringo and Samburu over 80% of connected public primary schools rely on mobile data.

**S6 · Safeguarding lag.** Among connected schools, 13.8% have no online-safety measure, rising to 18.1% of secondary and 23.1% of pre-primary schools. Only 14.2% have a way to report harm to children online.

**S7 · Sizing the interventions (public schools, estimates).**

| Intervention | Schools |
|---|---|
| A · Connect primary schools that have devices but no internet (lower bound) | ~15,100 |
| B · Equip junior schools that use no learning devices | 18,571 |
| C · Put safeguards in connected schools with none | ~1,850 |

Kitui, Makueni, Homa Bay and Kakamega have the largest numbers of schools for A and B combined.

![Intervention sizing](figures/08_s7_intervention_sizing.png)

### S8 · Can public schools embrace AI? A three-track scenario to 2030
*Illustrative scenario, not a forecast.* Since the census, Kenya has launched its **National AI Strategy 2025–2030**, with education among its priority sectors [1, 2]. In July 2026 the Ministry of Education began distributing **10,382 laptops and smart boards to junior schools** under the World Bank-supported Kenya Digital Economy Acceleration Project (KDEAP) [3, 4]. Teacher AI training is also under way [4, 5]. AI needs power, devices, connectivity, trained teachers and safeguards, so public schools are likely to adopt it at three speeds:

| Track | Census definition | How AI arrives | Public schools (2024) |
|---|---|---|---|
| 1 · Online AI | has internet | online AI tutors, lesson planning, CBE assessment support | ~10,600 (19%) |
| 2 · Offline AI | devices, no internet | small models on tablets or a school server | ~16,300 (30%) |
| 3 · Teacher-mediated AI | neither | teachers' phones for planning and differentiation | ~27,900 (51%) |

![AI adoption tracks](figures/09_s8_ai_adoption_tracks.png)

**Lead pathway by county:**
- *Online AI* (18): e.g. Nairobi City, Mombasa, Kiambu, Nakuru, Taita/Taveta, Kirinyaga.
- *Offline AI* (13): e.g. Nyamira, Nandi, Makueni, Homa Bay, Kitui, Baringo, Turkana.
- *Teacher-mediated AI* (16): e.g. Mandera, Wajir, Marsabit, Garissa, Tana River, Samburu, Lamu.

**The junior-school wildcard.** If each KDEAP kit reaches a different public junior school that had no devices, device presence in public junior schools rises from **10.7% to about 61%**, and about 10,400 schools move into *teacher-led classroom AI*. One laptop and one board per school is still teacher-centred, not learner-centred.

**Risks.** About 1,850 connected public schools have no online-safety measure, 45.5% of connected public primary schools rely on mobile data, and a online-only rollout would mainly benefit counties that are already ahead. Kenya's 2026 AI policy adds data protections [6].

## 6. Policy implications
- **Connect what is already equipped.** In the "devices without connectivity" counties, the cheapest gain is connectivity for schools that already hold devices. Where connectivity is far off, offline content servers are an interim step.
- **Close the junior-school cliff.** Junior schools often share sites with primary schools; device-sharing and timetabling arrangements could reach junior learners quickly while dedicated provision is planned.
- **Build partnerships across sectors.** Public device strength and private connectivity strength suggest shared connectivity hubs or zonal arrangements.
- **Make safeguarding part of every connection.** Every school connection should come with an online-safety package: filtering, sensitisation and a reporting route.
- **Target by readiness type, not one national programme.** Each of the four types needs a different intervention mix.
- **Plan AI by track.** Use online AI where schools are connected, offline AI where tablets already exist, and teacher-facing AI elsewhere, with safeguarding and data protection in every track.

## 7. Limitations
- County aggregates only: KNBS has not released school-level microdata, so the S7 estimates rest on simple assumptions (A assumes connected schools also hold devices).
- "Computers for teaching" includes learners' tablets; it measures device presence, not working labs or ratios of learners to devices.
- The index is **relative**: 100 means best among Kenyan counties, not fully ready.
- Weighting is by schools, not learners.
- The AI scenario (S8) is illustrative: tracks are estimated from county percentages, and the KDEAP allocation is an assumption, not the Ministry's distribution list. Electricity, teachers' AI skills and the condition of devices are not in this dataset.

## 8. Next steps
- **Add electricity** (Chapter 9, Tables 9.1–9.13): test whether off-grid and solar-powered schools lag on connectivity, which is central to any plan for connected schools in arid and semi-arid (ASAL) counties.
- Weight by enrolment to show how many learners each gap affects.
- Map the index and readiness types by county (choropleth).
- Request school-level microdata from KNBS for school-level modelling.

## References (AI scenario)
1. EY Tax News, "Kenya releases the National AI Strategy 2025-2030", 30 Oct 2025. https://taxnews.ey.com/news/2025-2193-kenya-releases-the-national-ai-strategy-2025-2030
2. Business Daily, "Kenya targets health, education sectors with new AI strategy". https://www.businessdailyafrica.com/bd/corporate/technology/kenya-targets-health-education-sectors-with-new-ai-strategy-4986842
3. Kenyans.co.ke, "Kenya Begins AI Education Push as Govt Digitises 10,382 Junior Schools", 2026. https://www.kenyans.co.ke/news/125171-kenya-begins-ai-education-push-govt-digitises-10382-junior-schools
4. Capital FM, "AI is already in Kenya's classrooms. Is the education system ready?", Aug 2026. https://capitalfm.africa/ai-is-already-in-kenyas-classrooms-is-the-education-system-ready/
5. Kenya News Agency, "CEMASTEA drives AI readiness in schools through scaled teacher training programme", Dec 2026. https://www.kenyanews.go.ke/cemastea-drives-ai-readiness-in-schools-through-scaled-teacher-training-programme/
6. The Star, "State tightens rules on AI use of Kenyans' data", 24 Jul 2026. https://www.the-star.co.ke/news/2026-07-24-state-tightens-rules-on-ai-use-of-kenyans-data

## 9. Reproduce

```bash
pip install -r requirements.txt          # also needs poppler (pdftotext) for step 1
python src/extract_tables.py path/to/chapter10.pdf data/raw   # optional: CSVs are already included
jupyter notebook notebooks/01_digital_readiness_analysis.ipynb
```

## Repository structure
```
├── data/
│   ├── raw/          # tidy CSVs extracted from Chapter 10
│   └── processed/    # readiness index, types, intervention sizing
├── figures/          # charts used in this README
├── notebooks/
│   └── 01_digital_readiness_analysis.ipynb
├── src/
│   └── extract_tables.py
├── requirements.txt
└── README.md
```

*Data © Kenya National Bureau of Statistics, used under CC BY-NC 4.0. Code by Bashir Omondi Nuru, MIT License (see `LICENSE`); the MIT licence covers the code only, not the KNBS data.*
