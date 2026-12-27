"""Extract every table and chart in the EFW 2023 Africa edition to tidy CSVs.

The report's charts are vector drawings, so the line, bar and marker coordinates
stored in the PDF can be converted back to data values using the axis ticks.
Usage: python src/extract.py path/to/EFW2023-Africa-edition.pdf
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import pdfplumber

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "processed"

# Series colours as stored in the PDF (RGB, 0-1)
NAVY, ORANGE, ORANGE2 = (.05, .30, .54), (.96, .54, .19), (.95, .51, .24)
YELLOW, GREY, SKY = (.97, .81, .21), (.61, .63, .64), (.16, .64, .86)
GREEN, BLUE, BLACK = (.25, .71, .35), (.27, .45, .73), (0, 0, 0)
INK, MIDBLUE = (.10, .09, .11), (.33, .60, .83)
YEARS = list(range(2012, 2022))


def rgb(obj, key):
    v = obj.get(key)
    return tuple(v) if isinstance(v, (tuple, list)) and len(v) == 3 else None


def same(a, b, tol=.012):
    return a is not None and all(abs(x - y) <= tol for x, y in zip(a, b))


def axis(px0, v0, px1, v1):
    """Linear map from page coordinate to data value."""
    return lambda p: v0 + (np.asarray(p, float) - px0) * (v1 - v0) / (px1 - px0)


def lines(page, box, series, ymap, xs, xname="year", value="value"):
    """Read polylines inside box=(x0, x1, top, bottom)."""
    rows = []
    for name, colour in series.items():
        hit = [c for c in page.curves if same(rgb(c, "stroking_color"), colour)
               and c["x0"] >= box[0] and c["x1"] <= box[1]
               and c["top"] >= box[2] and c["bottom"] <= box[3] and len(c["pts"]) == len(xs)]
        if len(hit) != 1:
            raise ValueError(f"{name}: expected 1 line, found {len(hit)}")
        rows += [{"series": name, xname: x, value: float(ymap(p[1]))}
                 for x, p in zip(xs, sorted(hit[0]["pts"]))]
    return pd.DataFrame(rows)


def bars(page, box, colours):
    rows = []
    for r in page.rects:
        if not (r["x0"] >= box[0] and r["x1"] <= box[1] and r["top"] >= box[2] and r["bottom"] <= box[3]):
            continue
        for name, cols in colours.items():
            if any(same(rgb(r, "non_stroking_color"), c) for c in cols):
                rows.append({"part": name, "x0": r["x0"], "x1": r["x1"], "top": r["top"], "bottom": r["bottom"]})
    return pd.DataFrame(rows)


def fig1(pdf):
    b = bars(pdf.pages[1], (350, 570, 460, 577), {"Government": [NAVY], "Households": [ORANGE], "Aid": [YELLOW]})
    scale = 180 / (576.6 - 452.8)          # axis labels 0 and 180
    b["usd_bn"] = (b.bottom - b.top) * scale
    b["year"] = b.x0.rank(method="dense").astype(int) + 2011
    return b[["year", "part", "usd_bn"]].rename(columns={"part": "source"}).sort_values(["source", "year"])


def fig2(pdf):
    p = pdf.pages[2]
    rec = dict(CENSAD=BLACK, COMESA=GREY, EAC=BLUE, ECCAS=ORANGE, ECOWAS=SKY, IGAD=GREEN, SADC=NAVY, UMA=YELLOW)
    reg = dict(Africa=BLACK, Central=SKY, Eastern=ORANGE2, Northern=GREY, Southern=YELLOW, Western=NAVY)
    a = lines(p, (70, 260, 255, 420), rec, axis(412.9, 100, 263.4, 160), YEARS, value="index_2012_100")
    b = lines(p, (70, 260, 450, 615), reg, axis(605.6, 100, 456.0, 160), YEARS, value="index_2012_100")
    return pd.concat([a.assign(grouping="REC"), b.assign(grouping="AU region")])


def fig3(pdf):
    b = bars(pdf.pages[2], (354, 559, 112, 215), {"Government": [NAVY], "Households": [ORANGE], "Aid": [YELLOW]})
    names = ["SADC", "UMA", "CENSAD", "COMESA", "EAC", "ECOWAS", "IGAD", "ECCAS"]
    b["rec"] = [names[int(i) - 1] for i in b.top.rank(method="dense")]
    b["share_pct"] = (b.x1 - b.x0) / (558.4 - 354.1) * 100
    printed = {"SADC": (38, 11, 1), "UMA": (18, 6, 1), "CENSAD": (56, 24, 5), "COMESA": (31, 13, 3),
               "EAC": (9, 4, 1), "ECOWAS": (24, 13, 2), "IGAD": (11, 6, 1), "ECCAS": (5, 5, 1)}
    idx = {"Government": 0, "Households": 1, "Aid": 2}
    b["usd_bn_printed"] = [printed[r][idx[s]] for r, s in zip(b.rec, b.part)]
    return b[["rec", "part", "share_pct", "usd_bn_printed"]].rename(columns={"part": "source"}).sort_values(["rec", "source"])


def fig4(pdf):
    p = pdf.pages[4]
    rec = dict(CENSAD=GREY, COMESA=ORANGE, ECCAS=SKY, ECOWAS=GREEN, IGAD=NAVY, SADC=INK, UMA=YELLOW)
    reg = dict(Africa=INK, Central=SKY, Eastern=ORANGE, Northern=GREY, Southern=YELLOW, Western=NAVY)
    a = lines(p, (60, 210, 395, 690), rec, axis(685.0, 2, 400.8, 7), YEARS, value="pct_gdp")
    b = lines(p, (335, 480, 395, 690), reg, axis(684.2, 2, 400.3, 7), YEARS, value="pct_gdp")
    return pd.concat([a.assign(grouping="REC"), b.assign(grouping="AU region")])


def fig5(pdf):
    p = pdf.pages[5]
    reg = dict(Africa=INK, Central=NAVY, Eastern=ORANGE2, Northern=GREY, Southern=YELLOW, Western=MIDBLUE)
    a = lines(p, (80, 235, 315, 630), reg, axis(628.3, 0, 320.4, 600), YEARS, value="usd_2021")
    b = lines(p, (354, 508, 315, 630), reg, axis(628.1, 0, 320.2, 1200), YEARS, value="usd_2021")
    return pd.concat([a.assign(statistic="median"), b.assign(statistic="mean")])


def fig6(pdf):
    p = pdf.pages[6]
    xmap, ymap = axis(355.5, 0, 543.2, 4), axis(430.6, 0, 125.7, 10)
    pts = []

    def add(region, cx, cy):
        if not (cx > 480 and cy > 355):      # skip legend symbols
            pts.append({"region": region, "spend_per_child_usd": 10 ** float(xmap(cx)), "lays": float(ymap(cy))})

    for c in p.curves:
        if c["fill"] and c["x1"] - c["x0"] > 5:
            for region, col in {"Central": SKY, "Eastern": ORANGE2, "Southern": YELLOW}.items():
                if same(rgb(c, "non_stroking_color"), col):
                    add(region, (c["x0"] + c["x1"]) / 2, (c["top"] + c["bottom"]) / 2)
    # Star and cross markers are drawn as separate strokes that share a centre
    for region, col in {"Northern": GREY, "Western": NAVY}.items():
        seen = []
        for l in p.lines:
            if same(rgb(l, "stroking_color"), col) and l["x1"] - l["x0"] < 7 and l["bottom"] - l["top"] < 7:
                cx, cy = (l["x0"] + l["x1"]) / 2, (l["top"] + l["bottom"]) / 2
                if not any(abs(cx - a) < .1 and abs(cy - b) < .1 for a, b in seen):
                    seen.append((cx, cy))
                    add(region, cx, cy)
    df = pd.DataFrame(pts).sort_values(["region", "spend_per_child_usd"]).reset_index(drop=True)
    df.insert(0, "point_id", [f"P{i + 1:02d}" for i in range(len(df))])
    return df


def fig7(pdf):
    b = bars(pdf.pages[7], (352, 560, 304, 501), {"Basic": [NAVY], "Secondary": [ORANGE2], "Post-secondary": [YELLOW]})
    b = b[b.x1 - b.x0 > 5].copy()
    b["usd_bn"] = (b.bottom - b.top) * 6 / (500.0 - 304.0)
    b["year"] = b.x0.rank(method="dense").astype(int) + 2009
    return b[["year", "part", "usd_bn"]].rename(columns={"part": "level"}).sort_values(["level", "year"])


def fig8(pdf):
    d = {"World Bank/IDA": BLACK, "United States": ORANGE, "Germany": (.60, .61, .61), "France": YELLOW,
         "United Kingdom": NAVY, "EU": GREEN, "Canada": SKY}
    return lines(pdf.pages[8], (345, 560, 200, 360), d, axis(356.5, 0, 233.1, 1),
                 ["2004-06", "2009-11", "2014-16", "2019-21"], "period", "usd_bn").rename(columns={"series": "donor"})


def fig9(pdf):
    p = pdf.pages[9]
    grid = sorted({round(l["top"], 1) for l in p.lines if l["x1"] - l["x0"] > 400 and 380 < l["top"] < 620})
    ymap = axis(grid[-1], 0, grid[0], 10)
    assert len(grid) == 6, grid
    dots = {}
    for c in p.curves:
        if 4.5 < c["x1"] - c["x0"] < 6 and c["top"] > 380:
            for wave, col in {1: NAVY, 2: ORANGE}.items():
                if not c["fill"] and c["stroke"] and same(rgb(c, "stroking_color"), col):
                    cx, cy = (c["x0"] + c["x1"]) / 2, (c["top"] + c["bottom"]) / 2
                    if not (cx < 170 and cy < 440):      # skip legend
                        dots[(wave, round(cx, 1))] = float(ymap(cy))
    cats = ["Rural", "Total", "Urban", "Poorest", "Poorer", "Middle", "Richer", "Richest"]
    waves = {"Burkina Faso": (2014, 2019), "Côte d'Ivoire": (2015, 2019), "Ethiopia": (2019, 2022),
             "Tanzania": (2015, 2021), "Nigeria": (2016, 2019), "Ghana": (2013, 2017)}
    rows = []
    for w in (1, 2):
        vals = [v for (ww, x), v in sorted(dots.items()) if ww == w]
        assert len(vals) == 48, (w, len(vals))
        for i, v in enumerate(vals):
            country = list(waves)[i // 8]
            rows.append({"country": country, "wave": w, "year": waves[country][w - 1],
                         "group": cats[i % 8], "dimension": "Location" if i % 8 < 3 else "Wealth",
                         "share_of_consumption_pct": v})
    return pd.DataFrame(rows)


def fig10(pdf):
    b = bars(pdf.pages[10], (358, 556, 123, 244),
             {"Pre-primary": [NAVY], "Primary": [ORANGE], "Secondary": [GREY], "Tertiary": [YELLOW]})
    names = ["Burkina Faso 2019", "Nigeria 2019", "Côte d'Ivoire 2019", "Ghana 2017", "Ethiopia 2022", "Tanzania 2021"]
    b["country_year"] = [names[int(np.argmin([abs(x - q) for q in (358.3, 394.9, 431.3, 467.9, 504.4, 540.9)]))] for x in b.x0]
    b["share_pct"] = (b.bottom - b.top) / (243.1 - 123.6) * 100
    return b[["country_year", "part", "share_pct"]].rename(columns={"part": "level"}).sort_values(["country_year", "level"])


def fig11(pdf):
    p = pdf.pages[11]
    panels = {("Côte d'Ivoire", 2015): (66, 270, 118, 285), ("Côte d'Ivoire", 2019): (344, 549, 118, 285),
              ("Ghana", 2013): (70, 274, 339, 506), ("Ghana", 2017): (343, 550, 339, 506)}
    out = []
    for (country, year), box in panels.items():
        prim = ORANGE2 if (country, year) == ("Côte d'Ivoire", 2019) else ORANGE
        s = {"Pre-primary": SKY, "Primary": prim, "Secondary": GREY, "Tertiary": YELLOW}
        eq = [c for c in p.curves if same(rgb(c, "stroking_color"), INK) and c["x0"] >= box[0]
              and c["x1"] <= box[1] and c["top"] >= box[2] and c["bottom"] <= box[3]][0]
        d = lines(p, box, s, axis(eq["bottom"], 0, eq["top"], 100), [0, 20, 40, 60, 80, 100],
                  "cum_population_pct", "cum_spending_pct").rename(columns={"series": "level"})
        out.append(d.assign(country=country, year=year))
    return pd.concat(out)[["country", "year", "level", "cum_population_pct", "cum_spending_pct"]]


def table1():
    """Table 1 (p. 4), transcribed. Income groups are the report's own."""
    t = {("Above 15%", "Below 4%"): {
            "Low": "Chad, D. R. Congo, Ethiopia, Gambia, Sierra Leone", "Lower middle": "Benin, Congo, Kenya, Zimbabwe"},
         ("Above 15%", "Above 4%"): {
            "Low": "Burkina Faso, Burundi, Mali, Mozambique",
            "Lower middle": "Cabo Verde, Eswatini, Morocco, Sao Tome and Principe, Senegal",
            "Upper middle": "Botswana, Namibia, South Africa"},
         ("Below 15%", "Below 4%"): {
            "Low": "Central African Republic, Liberia, Madagascar, South Sudan, Togo, Uganda",
            "Lower middle": "Angola, Cameroon, Comoros, Côte d'Ivoire, Ghana, Guinea, Mauritania, United Republic of Tanzania, Zambia",
            "Upper middle": "Gabon"},
         ("Below 15%", "Above 4%"): {"Low": "Niger, Rwanda", "Lower middle": "Algeria, Lesotho"},
         ("Data before 2020", "Data before 2020"): {
            "Low": "Malawi, Somalia", "Lower middle": "Djibouti, Egypt, Tunisia", "High": "Seychelles"},
         ("No data", "No data"): {
            "Low": "Eritrea, Sudan, Guinea-Bissau", "Lower middle": "Nigeria", "Upper middle": "Equatorial Guinea, Libya"}}
    return pd.DataFrame([{"country": c, "income_group": g, "share_of_public_expenditure": b, "share_of_gdp": q}
                         for (b, q), groups in t.items() for g, cs in groups.items() for c in cs.split(", ")])


JOBS = {"fig01_total_spending_by_source": fig1, "fig02_spending_index": fig2, "fig03_spending_shares_by_rec": fig3,
        "fig04_spending_pct_gdp": fig4, "fig05_spending_per_capita": fig5, "fig06_spending_vs_learning": fig6,
        "fig07_aid_by_level_ssa": fig7, "fig08_aid_by_donor": fig8, "fig09_household_share": fig9,
        "fig10_household_spending_by_level": fig10, "fig11_lorenz_curves": fig11}


def main(pdf_path):
    OUT.mkdir(parents=True, exist_ok=True)
    with pdfplumber.open(pdf_path) as pdf:
        for name, job in JOBS.items():
            df = job(pdf).reset_index(drop=True)
            num = df.select_dtypes("float").columns
            df[num] = df[num].round(3)
            df.to_csv(OUT / f"{name}.csv", index=False)
            print(f"{name}: {len(df)} rows")
    t = table1()
    t.to_csv(OUT / "table01_benchmarks.csv", index=False)
    print(f"table01_benchmarks: {len(t)} rows")


if __name__ == "__main__":
    main(sys.argv[1])
