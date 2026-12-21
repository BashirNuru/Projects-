"""Extract Chapter 10 (ICT Infrastructure) tables from the KNBS 2024 Kenya School Census report.

Usage:
    python src/extract_tables.py path/to/chapter10.pdf data/raw

The PDF is the 48-page Chapter 10 extract (report pages 349-396). Page numbers
below are positions within that extract. Requires poppler's `pdftotext`.
"""
import re
import subprocess
import sys
from pathlib import Path

import pandas as pd

COUNTIES = ["Kenya", "Mombasa", "Kwale", "Kilifi", "Tana River", "Lamu", "Taita/Taveta", "Garissa", "Wajir",
            "Mandera", "Marsabit", "Isiolo", "Meru", "Tharaka-Nithi", "Embu", "Kitui", "Machakos", "Makueni",
            "Nyandarua", "Nyeri", "Kirinyaga", "Murang'a", "Kiambu", "Turkana", "West Pokot", "Samburu",
            "Trans Nzoia", "Uasin Gishu", "Elgeyo/Marakwet", "Nandi", "Baringo", "Laikipia", "Nakuru", "Narok",
            "Kajiado", "Kericho", "Bomet", "Kakamega", "Vihiga", "Bungoma", "Busia", "Siaya", "Kisumu",
            "Homa Bay", "Migori", "Kisii", "Nyamira", "Nairobi City"]
LEVELS = ["Pre-primary", "Primary", "Junior", "Secondary"]
OWNERSHIP = ["Total", "Public", "Private"]
NUM = re.compile(r"^(\d{1,3}(,\d{3})+|\d+(\.\d+)?)$")


def page_text(pdf, first, last):
    out = subprocess.run(["pdftotext", "-q", "-raw", "-f", str(first), "-l", str(last), str(pdf), "-"],
                         capture_output=True, text=True, check=True).stdout
    return out.replace("\u2019", "'")


def county_pattern(name):
    special = {"Taita/Taveta": r"Taita[\s/\-]*Taveta", "Homa Bay": r"Homa\s*[Bb]ay",
               "Nairobi City": r"Nairobi\s*City|Nairobi(?=\s+\d)"}
    if name in special:
        return special[name]
    return r"[\s/\-]*".join(map(re.escape, re.split(r"[ /\-]", name)))


def county_rows(pdf, first, last, n_values):
    """Return {county: [n_values numbers]} by anchoring on each county name."""
    text = page_text(pdf, first, last)
    rows = {}
    for c in COUNTIES:
        for m in re.finditer(r"(?<![A-Za-z])(?:" + county_pattern(c) + r")(?![A-Za-z])", text):
            vals = []
            for tok in text[m.end():].split():
                if not NUM.match(tok):
                    break
                vals.append(float(tok.replace(",", "")))
                if len(vals) == n_values:
                    break
            if len(vals) == n_values:
                rows[c] = vals
                break
        if c not in rows:
            raise ValueError(f"County {c} not found on pages {first}-{last}")
    return rows


def national_rows(pdf, page, n_values, start):
    """Rows for Total/Public/Private x level from a national table."""
    labels = ["Total", "Pre-primary", "Primary", "Junior", "Pre-vocational", "Secondary"] * 3
    labels[6], labels[12] = "Public", "Private"
    toks = page_text(pdf, page, page)
    toks = toks[re.search(start, toks).start():].split()
    out, j = [], 0
    for k, lab in enumerate(labels):
        alts = ("Pre-vocational", "Prevocational") if lab == "Pre-vocational" else (lab,)
        while toks[j] not in alts:
            j += 1
        j += 1
        vals = []
        while j < len(toks) and NUM.match(toks[j]) and len(vals) < n_values:
            vals.append(float(toks[j].replace(",", "")))
            j += 1
        ownership = OWNERSHIP[k // 6]
        level = "All levels" if lab in OWNERSHIP else lab
        out.append([ownership, level] + vals)
    return out


def clean_name(c):
    return "Kenya (national)" if c == "Kenya" else c


def check_sums(rows, step, label):
    """County school counts must add to the Kenya row. Returns list of mismatching column indexes."""
    bad = []
    for i in range(0, len(rows["Kenya"]), step):
        s = sum(v[i] for c, v in rows.items() if c != "Kenya")
        if abs(s - rows["Kenya"][i]) > 0.5:
            bad.append(i)
    print(f"{label}: sum check {'OK' if not bad else 'mismatch in columns ' + str(bad)}")
    return bad


def main(pdf, outdir):
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    # ---- National tables (by ownership x level)
    spec = {"phone": (3, 7, "Total 121,717"), "tv": (7, 7, "Total 121,717"), "radio": (10, 7, "Total 121,717"),
            "computers": (13, 5, "Total 121,717"), "projector": (17, 5, "Total 121,717"),
            "internet": (21, 6, "Total 121,717"), "connection": (25, 5, "Total 23,966"),
            "safety": (32, 7, "Total 23,965"), "storage": (46, 5, "Total 47,016")}
    nat = {k: national_rows(pdf, p, n, s) for k, (p, n, s) in spec.items()}
    national = pd.DataFrame({
        "ownership": [r[0] for r in nat["phone"]], "level": [r[1] for r in nat["phone"]],
        "schools": [r[2] for r in nat["phone"]],
        "phone_pct": [r[4] for r in nat["phone"]], "tv_pct": [r[4] for r in nat["tv"]],
        "radio_pct": [r[4] for r in nat["radio"]], "computers_pct": [r[4] for r in nat["computers"]],
        "projector_pct": [r[4] for r in nat["projector"]], "internet_pct": [r[4] for r in nat["internet"]],
        "schools_with_internet": [r[2] for r in nat["connection"]],
        "mobile_broadband_pct": [r[4] for r in nat["connection"]],
        "fixed_broadband_pct": [r[6] for r in nat["connection"]],
        "safety_sensitisation_pct": [r[3] for r in nat["safety"]],
        "safety_filtering_pct": [r[4] for r in nat["safety"]],
        "safety_monitoring_pct": [r[5] for r in nat["safety"]],
        "safety_reporting_pct": [r[6] for r in nat["safety"]],
        "safety_other_pct": [r[7] for r in nat["safety"]],
        "safety_none_pct": [r[8] for r in nat["safety"]],
        "schools_holding_ict": [r[2] for r in nat["storage"]],
        "safe_storage_pct": [r[4] for r in nat["storage"]],
    })
    national.to_csv(outdir / "national_by_level.csv", index=False)

    # ---- County access tables (24 values: 4 levels x 3 ownership x [schools, %])
    access_pages = {"phone_pct": (4, 5), "tv_pct": (8, 9), "radio_pct": (11, 12), "computers_pct": (15, 16),
                    "projector_pct": (19, 20), "internet_pct": (23, 24)}
    acc = {k: county_rows(pdf, a, b, 24) for k, (a, b) in access_pages.items()}
    for k, v in acc.items():
        check_sums(v, 2, f"county {k}")
    recs = []
    for c in COUNTIES:
        for li, lv in enumerate(LEVELS):
            for oi, ow in enumerate(OWNERSHIP):
                b = li * 6 + oi * 2
                rec = {"county": clean_name(c), "level": lv, "ownership": ow, "schools": acc["phone_pct"][c][b]}
                rec.update({k: acc[k][c][b + 1] for k in access_pages})
                recs.append(rec)
    pd.DataFrame(recs).to_csv(outdir / "county_access.csv", index=False)

    # ---- Connection type (18 values: 2 levels x 3 ownership x [n, mobile %, fixed %])
    conn = {"10.14": county_rows(pdf, 26, 28, 18), "10.15": county_rows(pdf, 29, 31, 18)}
    for k, v in conn.items():
        check_sums(v, 3, f"connection {k}")
    recs = []
    for c in COUNTIES:
        for li, lv in enumerate(LEVELS):
            v = conn["10.14" if li < 2 else "10.15"][c]
            off = (li % 2) * 9
            for oi, ow in enumerate(OWNERSHIP):
                n, mob, fix = v[off + oi * 3: off + oi * 3 + 3]
                recs.append({"county": clean_name(c), "level": lv, "ownership": ow,
                             "schools_with_internet": n, "mobile_broadband_pct": mob, "fixed_broadband_pct": fix})
    pd.DataFrame(recs).to_csv(outdir / "county_connection_type.csv", index=False)

    # ---- Online safety (21 values: 3 ownership x [n, 6 mechanisms])
    mech = ["sensitisation_pct", "filtering_pct", "monitoring_pct", "reporting_pct", "other_pct", "none_pct"]
    saf = {lv: county_rows(pdf, a, b, 21) for lv, (a, b) in
           zip(LEVELS, [(33, 35), (36, 38), (39, 41), (43, 45)])}
    for k, v in saf.items():
        check_sums(v, 7, f"safety {k}")
    recs = []
    for c in COUNTIES:
        for lv in LEVELS:
            v = saf[lv][c]
            parts = {ow: v[oi * 7: oi * 7 + 7] for oi, ow in enumerate(OWNERSHIP)}
            derived = False
            if lv == "Secondary":
                # KNBS Table 10.20 prints the Public figures in the Total columns: rebuild Total.
                p, q = parts["Public"], parts["Private"]
                n = p[0] + q[0]
                parts["Total"] = [n] + [round((p[0] * p[j] + q[0] * q[j]) / n, 1) if n else 0.0 for j in range(1, 7)]
                derived = True
            for ow in OWNERSHIP:
                rec = {"county": clean_name(c), "level": lv, "ownership": ow, "schools_with_internet": parts[ow][0]}
                rec.update(dict(zip(mech, parts[ow][1:])))
                rec["total_derived"] = derived and ow == "Total"
                recs.append(rec)
    pd.DataFrame(recs).to_csv(outdir / "county_online_safety.csv", index=False)

    # ---- Safe storage (24 values)
    sto = county_rows(pdf, 47, 48, 24)
    check_sums(sto, 2, "storage 10.22")
    recs = []
    for c in COUNTIES:
        v = sto[c]
        for li, lv in enumerate(LEVELS):
            b = li * 6
            consistent = abs(v[b] - (v[b + 2] + v[b + 4])) < 0.5
            for oi, ow in enumerate(OWNERSHIP):
                recs.append({"county": clean_name(c), "level": lv, "ownership": ow,
                             "schools_holding_ict": v[b + oi * 2], "safe_storage_pct": v[b + oi * 2 + 1],
                             "counts_consistent": consistent})
    pd.DataFrame(recs).to_csv(outdir / "county_ict_storage.csv", index=False)
    print("Wrote", sorted(p.name for p in outdir.glob("*.csv")))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
