"""Estimate the admission chance for applicants in a CSV file.

Usage (from the project folder): python src/predict.py applicants.csv predictions.csv
"""
import json
import sys
from pathlib import Path

import joblib
import pandas as pd

MODELS = Path(__file__).resolve().parents[1] / "models"


def main(source, target):
    model = joblib.load(MODELS / "admission_model.joblib")
    card = json.loads((MODELS / "model_card.json").read_text())
    data = pd.read_csv(source)
    missing = [c for c in card["coef"] if c not in data]
    if missing:
        sys.exit(f"Missing columns: {', '.join(missing)}")
    data["admission_chance"] = model.predict_proba(data)[:, 1].round(4)
    data["prediction"] = ["Likely admitted" if p >= card["cutoff"] else "Review closely"
                          for p in data["admission_chance"]]
    data.to_csv(target, index=False)
    print(f"Saved {len(data):,} predictions to {target}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
