"""Compile the survey evidence workbook into tidy, coded CSV files.

Usage: python src/build_dataset.py data/raw/ai_policy_survey_evidence_kenya.xlsx data/processed
"""
import re
import sys
from pathlib import Path

import pandas as pd

SURVEY_IDS = {
    "KNCCI–Akili AI, AI Readiness in Kenya": "KNCCI2026",
    "Zoho, The AI Privacy Equation": "ZOHO2025",
    "Zoho / WorldWideWorx data privacy survey": "ZOHO_WWW",
    "GeoPoll, Connected & Concerned": "GEOPOLL2026",
    "Cambridge / YouGov, Humans at the heart of education": "CAMBRIDGE2025",
    "Stadi Analytics student survey": "STADI",
    "Digital Global Update (cited by Citizen Digital)": "DIGITAL2025",
}
SURVEY_TITLES = {
    "KNCCI2026": "AI Readiness in Kenya 2026", "ZOHO2025": "The AI Privacy Equation: Youthful Innovation Meets Privacy Leadership in Kenya",
    "ZOHO_WWW": "Data privacy survey", "GEOPOLL2026": "Connected & Concerned: Cybersecurity and Data Protection in Kenya",
    "CAMBRIDGE2025": "Humans at the heart of education", "STADI": "Student AI use survey", "DIGITAL2025": "Digital Global Update Report",
}
# Evidence-quality rubric (0 = weak, 1 = partial, 2 = strong), scored from the Surveys sheet
QUALITY = {
    #               sample known, date known, representativeness, independence of sponsor
    "KNCCI2026":     (2, 2, 0, 1),   # n=214 convenience sample at summits; chamber + AI firm
    "ZOHO2025":      (1, 2, 0, 0),   # "360+" respondents; vendor-commissioned
    "ZOHO_WWW":      (0, 0, 0, 0),   # n and date not given; vendor-commissioned
    "GEOPOLL2026":   (2, 2, 1, 2),   # n=1,813 mobile panel, skews young/urban; independent research firm
    "CAMBRIDGE2025": (2, 2, 1, 1),   # n=1,084 YouGov poll; education publisher sponsor
    "STADI":         (0, 0, 0, 2),   # n and date not given; independent research firm
    "DIGITAL2025":   (0, 1, 1, 2),   # secondary citation only
}
UNIT = {"KNCCI2026": "Organisations", "ZOHO2025": "Organisations", "ZOHO_WWW": "Organisations",
        "GEOPOLL2026": "Adults", "CAMBRIDGE2025": "Adults", "STADI": "University students",
        "DIGITAL2025": "Internet users"}


def sample_n(respondents):
    m = re.search(r"([\d,]+)\+?", str(respondents))
    return float(m.group(1).replace(",", "")) if m else float("nan")


def value_type(note, indicator):
    note = str(note or "")
    if "derived" in note.lower() or "(derived)" in indicator:
        return "Derived"
    if "lower bound" in note.lower():
        return "Lower bound"
    if re.search(r"\d+ in \d+", note):
        return "Rounded fraction"
    return "Reported"


def main(xlsx, outdir):
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    x = pd.read_excel(xlsx, sheet_name=None)
    ind = x["Indicators"].rename(columns={"Theme": "theme", "Indicator": "indicator", "Value (%)": "value_pct",
                                          "Survey": "survey", "Year": "year", "Respondents": "respondents", "Note": "note"})
    ind["survey_id"] = ind.survey.map(SURVEY_IDS)
    assert ind.survey_id.notna().all(), ind.loc[ind.survey_id.isna(), "survey"].unique()
    ind["unit"] = ind.survey_id.map(UNIT)
    ind["sample_n"] = ind.respondents.map(sample_n)
    ind["value_type"] = [value_type(n, i) for n, i in zip(ind.note, ind.indicator)]
    ind["year"] = ind.year.astype("Int64")
    ind.insert(0, "indicator_id", [f"IND{i:02d}" for i in range(1, len(ind) + 1)])
    cols = ["indicator_id", "theme", "indicator", "value_pct", "value_type", "unit", "survey_id", "survey", "year",
            "respondents", "sample_n", "note"]
    ind[cols].to_csv(outdir / "indicators.csv", index=False)

    sv = x["Surveys"].rename(columns=str.lower).rename(columns={"fieldwork / published": "fieldwork"})
    sv.insert(0, "survey_id", sv.survey.map({v: k for k, v in SURVEY_TITLES.items()}))
    assert sv.survey_id.notna().all(), sv.loc[sv.survey_id.isna(), "survey"].tolist()
    q = pd.DataFrame(QUALITY, index=["q_sample_known", "q_date_known", "q_representative", "q_independent"]).T
    sv = sv.merge(q, left_on="survey_id", right_index=True)
    sv["quality_score"] = sv[q.columns].sum(axis=1)            # 0-8
    sv["indicators_in_dataset"] = sv.survey_id.map(ind.survey_id.value_counts()).fillna(0).astype(int)
    sv.to_csv(outdir / "surveys.csv", index=False)

    x["Policy context"].rename(columns=str.lower).to_csv(outdir / "policy_context.csv", index=False)
    print(f"indicators: {len(ind)} rows · surveys: {len(sv)} · policy context: {len(x['Policy context'])}")
    print(ind.value_type.value_counts().to_string())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
