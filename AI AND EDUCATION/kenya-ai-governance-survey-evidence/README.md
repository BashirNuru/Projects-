# From strategy to practice: how far has AI policy implementation reached in Kenya?

**A synthesis of survey evidence on AI adoption, AI governance and data protection in Kenya, 2025–2026, with implications for schools.**

*Bashir Omondi Nuru · Python · pandas · matplotlib*

![Adoption vs governance](figures/02_rq1_adoption_vs_governance.png)

---

## 1. Context

Kenya has moved quickly on AI policy:

| Date | Milestone |
|---|---|
| Nov 2019 | Data Protection Act in force |
| Mar 2025 | National AI Strategy 2025–2030 launched |
| Jan 2026 | Over 15,000 organisations registered with the Office of the Data Protection Commissioner (ODPC) |
| Jul 2026 | First national AI policy: the Kenya Artificial Intelligence and Other Emerging Technologies Policy |
| Jul 2026 | 10,382 laptops and smart boards for junior schools (KDEAP); over 62,000 teachers trained in ICT integration |

Policy on paper is not the same as policy in practice. This project compiles the survey evidence available in December 2026 to ask **how far AI policy implementation has reached inside organisations and among the public, and what that implies for schools.**

## 2. Research questions

| # | Question |
|---|---|
| RQ1 | How wide is the gap between AI adoption and AI governance in Kenyan organisations? |
| RQ2 | Is data protection governance more mature than AI governance, and do written policies translate into practice? |
| RQ3 | What barriers hold implementation back? |
| RQ4 | Does the public know and trust the rules? |
| RQ5 | What does this mean for schools, and what evidence is missing? |

## 3. Data

37 indicators compiled from 7 published surveys and reports:

| Survey | Producer | Fieldwork | Respondents | Quality (0–8) |
|---|---|---|---|---|
| AI Readiness in Kenya 2026 | KNCCI and Akili AI | Oct 2026 | 214 organisations | 5 |
| The AI Privacy Equation | Zoho (Arion Research) | Published Nov 2025 | 360+ business professionals | 3 |
| Data privacy survey | WorldWideWorx for Zoho | Not stated | Not stated | 0 |
| Connected & Concerned | GeoPoll | Apr 2026 | 1,813 adults aged 18–50 | 7 |
| Humans at the heart of education | Cambridge and YouGov | Aug–Sep 2025 | 1,084 adults | 6 |
| Student AI use survey | Stadi Analytics | Not stated | University students | 2 |
| Digital Global Update | via Citizen Digital | 2025 | Internet users 16+ | 4 |

![Evidence quality](figures/01_evidence_quality.png)

| File | Contents |
|---|---|
| `data/raw/ai_policy_survey_evidence_kenya.xlsx` | Source workbook: indicators, surveys, policy context, with links |
| `data/processed/indicators.csv` | 37 coded indicators: theme, value, value type (reported, rounded, lower bound, derived), unit, survey, sample size |
| `data/processed/indicators_with_ci.csv` | The same, with 95% Wilson confidence intervals where the sample size is known |
| `data/processed/surveys.csv` | Survey metadata, caveats, sources and evidence-quality scores |
| `data/processed/policy_context.csv` | Policy milestones and administrative figures |
| `data/processed/proposed_school_ai_indicators.csv` | Proposed indicators for a school-level AI policy survey |

## 4. Methods
1. **Compilation and coding** (`src/build_dataset.py`): each figure is tagged by theme, unit (organisations, adults, students) and value type. Six figures were reported as fractions ("3 in 4"), two as lower bounds ("more than 9 in 10") and one is derived (organisations with an AI policy = 100 − 75).
2. **Evidence-quality scoring:** each survey is scored 0–2 on sample size known, date known, representativeness and independence of sponsor.
3. **Uncertainty:** 95% Wilson confidence intervals where the sample size is known. They assume random sampling, which none of these surveys used, so they are a **minimum** estimate of uncertainty.
4. **Gap metrics:** the adoption–governance gap (percentage points, same survey) and the implementation ratio (share of organisations with a policy that apply it strictly).

## 5. Key findings

**RQ1 · Adoption is near-universal; governance is not.** In the KNCCI survey, 99% of organisations use AI, but only about 25% have a formal AI policy and 20% have someone responsible for AI risks: a gap of about **74 percentage points**. Only 30% could detect and respond to an AI incident, and 37% give staff structured AI training.

**RQ2 · Data protection is ahead of AI governance, but practice lags policy.** 94% of organisations in Zoho's survey have privacy officers or teams, and 77% of businesses in an earlier Zoho-commissioned survey have documented data protection policies, compared with 25% with an AI policy. But only 56% apply their data policies strictly: about **73% of policy-holders** implement them.

![Data protection vs AI governance](figures/03_rq2_data_protection_vs_ai.png)

**RQ3 · Skills and cost are the barriers.** Lack of technical expertise (48.8%), high costs (43.2%) and untrained staff (40.9%) lead the list; 63% of organisations in the KNCCI survey give no structured AI training.

**RQ4 · The public knows the law but does not fully trust it.** 73% of adults have heard of the Data Protection Act, but only 36% understand well how companies use their data and 47% trust companies with it. Only 14% learned about data protection from government campaigns.

![Public trust](figures/06_rq4_public_trust.png)

**RQ5 · Schools are an evidence gap.** No Kenyan survey measures AI policy in schools. The organisational pattern (adoption first, governance later) suggests that, without deliberate action, teachers and learners will use AI before schools have policies, responsible staff, training or incident procedures. The project proposes nine **school-level indicators** that mirror the organisational ones, so the same gap can be measured in schools.

| Dimension | Proposed school indicator |
|---|---|
| Adoption | Teachers using AI for planning, marking or teaching; learners using AI for schoolwork |
| Governance | Written AI acceptable-use policy; named staff member responsible for AI and data protection; ODPC registration |
| Capacity | Teachers trained in AI use and ethics |
| Safeguarding | Content filtering and online-safety measures; procedure to report AI-related harm |
| Data protection | Parents informed how learner data is used by AI tools |

## 6. Implications
- **Close the adoption–governance gap with simple first steps:** a named person responsible for AI, a short acceptable-use policy and basic staff training cost little and reach the three weakest areas.
- **Build on data protection:** organisations, including schools, already have privacy officers and data policies; extending these to AI is faster than building AI governance from scratch.
- **Measure practice, not paper:** monitoring should ask whether policies are applied, not only whether they exist.
- **Invest in public understanding:** awareness of the law is high but understanding is low, and government campaigns reach few people.
- **Survey schools:** a school-level baseline is needed before AI tools spread further through KDEAP and teacher training.

## 7. Limitations
- **Not nationally representative:** the organisational surveys use convenience or self-selected samples.
- **Cross-survey comparisons are indicative only:** different samples, dates and question wordings.
- **Rounded and bounded values** may differ from the true figures by a few points.
- **Vendor sponsorship:** two organisational surveys were commissioned by a software company.
- **Baseline, not evaluation:** most fieldwork predates the July 2026 AI policy.
- **Secondary reporting:** most figures come from press coverage, not the full reports.

## 8. Related project
[Digital readiness and AI adoption in Kenyan schools](../kenya-school-digital-readiness/): county-level analysis of the 2024 KNBS School Census, including a three-track scenario for how AI could reach public schools.

## 9. Reproduce
```bash
pip install -r requirements.txt
python src/build_dataset.py data/raw/ai_policy_survey_evidence_kenya.xlsx data/processed
jupyter notebook notebooks/ai_policy_implementation_kenya.ipynb
```

## Sources
- KNCCI and Akili AI, *AI Readiness in Kenya 2026*, reported by TechTrends Kenya, 19 Nov 2026. https://techtrendske.co.ke/2026/11/19/ai-adoption-kenya-organisations-readiness-report/ and AllAfrica, 26 Nov 2026. https://allafrica.com/stories/202611260510.html
- Zoho, *The AI Privacy Equation*, reported by The Star, 4 Nov 2025. https://www.the-star.co.ke/sasa/technology/2025-11-04-how-kenyas-young-leaders-are-powering-africas-fastest-ai-adoption and https://www.the-star.co.ke/news/2025-11-04-kenyan-businesses-investing-more-in-ai-for-customer-service-report
- WorldWideWorx for Zoho, data privacy survey, reported by Nation. https://nation.africa/kenya/business/technology/why-data-privacy-is-still-a-minefield-for-kenyan-companies-3437266
- GeoPoll, *Connected & Concerned*, April 2026. https://www.geopoll.com/blog/connected-concerned-cybersecurity-data-protection-in-kenya-report/
- Cambridge and YouGov, *Humans at the heart of education*, reported by The Star, 6 Dec 2025. https://www.the-star.co.ke/news/2025-12-06-survey-ai-tops-list-of-threats-kenyan-schools-must-prepare-for
- Stadi Analytics, student AI survey, reported by The EastAfrican via GhanaWeb. https://mobile.ghanaweb.com/GhanaHomePage/africa/Alarm-as-AI-replaces-studying-for-Kenyan-university-students-2013761
- Policy milestones: see `data/processed/policy_context.csv` for each source link.

*Survey figures © their publishers, compiled from public reporting for research and education. Code by Bashir Omondi Nuru, MIT License (see `LICENSE`).*
