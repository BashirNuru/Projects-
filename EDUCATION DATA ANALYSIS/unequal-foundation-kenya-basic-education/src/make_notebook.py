"""Generate notebooks/kenya_school_census_analysis.ipynb (then execute with nbconvert)."""
from pathlib import Path
import nbformat as nbf

nb = nbf.v4.new_notebook()
C = []
md = lambda s: C.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: C.append(nbf.v4.new_code_cell(s.strip()))

md("""
# Unequal Foundation – County Disparities in Kenya's Basic Education Resources

**Data:** *2024 Kenya Basic Education School Census Report*, Kenya National Bureau of Statistics
(KNBS) with the Ministry of Education, published November 2026. Nine county-level tables were
extracted from the PDF (see `data/raw/`) and reconciled against the report's national totals
(`data/processed/validation_report.txt`).

**Questions**
1. How unevenly are teachers, electricity, digital infrastructure and WASH facilities spread
   across Kenya's 47 counties?
2. Where is solar filling the gap left by the national grid in schools?
3. Can counties be grouped into distinct *resource profiles* to guide targeted investment?
4. Does the school-meals programme reach the counties with the weakest resource base?

**Methods:** descriptive statistics, Spearman correlation, a composite School Resource Index
(min-max normalised, equal weights, checked against PCA weights), PCA, k-means clustering
(k chosen by silhouette score) and choropleth mapping.

*Scope note:* infrastructure indicators refer to **primary schools** (public and private
combined unless stated) so that every county is measured on the same school population.
""")

code("""
import json, warnings
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
import geopandas as gpd
from scipy.stats import spearmanr
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
warnings.filterwarnings("ignore")

ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
FIG = ROOT / "figures"; FIG.mkdir(exist_ok=True)
df = pd.read_csv(ROOT / "data/processed/county_indicators.csv")

BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"figure.dpi": 110, "savefig.dpi": 160, "font.size": 10,
    "axes.edgecolor": "#bbbbbb", "axes.labelcolor": INK2, "xtick.color": INK2,
    "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": .6, "axes.axisbelow": True})
print(df.shape); df.head()
""")

md("## 1. The national picture")
code("""
national = {
  "Primary schools": df.primary_schools.sum(),
  "Primary learners": df.enrol_primary.sum(),
  "Junior school learners": df.enrol_junior.sum(),
  "Secondary learners": df.enrol_secondary.sum(),
}
w = df.primary_schools
wavg = lambda c: round((df[c] * w).sum() / w.sum(), 1)
national.update({
  "% primary schools on grid": wavg("pri_grid_pct"),
  "% using any solar for lighting": wavg("pri_solar_any_pct"),
  "% with no lighting source": wavg("pri_no_lighting_pct"),
  "% with internet": wavg("pri_internet_pct"),
  "% with improved water": wavg("pri_improved_water_pct"),
  "% with handwashing (soap+water)": wavg("pri_handwash_pct"),
})
pd.Series(national).to_frame("Kenya, 2024")
""")

code("""
ind = {"ltr_primary_public": "Learners per teacher, public primary",
       "ltr_junior_public": "Learners per teacher, public junior",
       "pri_grid_pct": "% on national grid", "pri_no_lighting_pct": "% no lighting",
       "pri_internet_pct": "% with internet", "pri_improved_water_pct": "% improved water",
       "pri_handwash_pct": "% handwashing", "pri_meals_public_pct": "% public schools with meals"}
spread = df[list(ind)].agg(["min", "median", "max"]).T
spread["max/min"] = (spread["max"] / spread["min"]).round(1)
spread["lowest"] = [df.loc[df[c].idxmin(), "County"] for c in ind]
spread["highest"] = [df.loc[df[c].idxmax(), "County"] for c in ind]
spread.index = ind.values(); spread
""")

md("""
## 2. How the indicators are distributed

Histograms show the spread of each indicator across the 47 counties. The dashed line is the
county median and the solid line is the national value (all schools pooled). Indicators where a
higher value is *worse* (learner-teacher ratios, schools with no lighting) are drawn in orange.
""")
code("""
dist = [("enrol_primary", "Primary enrolment", None, BLUE),
        ("learners_per_primary_school", "Learners per primary school", None, BLUE),
        ("ltr_primary_public", "Learners per teacher, public primary", 26, ORANGE),
        ("ltr_junior_public", "Learners per teacher, public junior", 59, ORANGE),
        ("pri_grid_pct", "% primary schools on national grid", 74.5, BLUE),
        ("pri_solar_any_pct", "% lit by solar (system or lamp)", 9.0, BLUE),
        ("pri_no_lighting_pct", "% with no lighting source", 15.8, ORANGE),
        ("pri_internet_pct", "% with internet", 26.5, BLUE),
        ("pri_computers_public_pct", "% public schools using computers", 81.3, BLUE),
        ("pri_improved_water_pct", "% with improved drinking water", 89.8, BLUE),
        ("pri_handwash_pct", "% with handwashing (soap + water)", 55.5, BLUE),
        ("pri_meals_public_pct", "% public schools serving meals", 43.0, BLUE)]
fig, axes = plt.subplots(4, 3, figsize=(13, 13))
for ax, (c, title, nat, col) in zip(axes.flat, dist):
    ax.hist(df[c], bins=12, color=col, edgecolor="white", linewidth=1.2, alpha=.9)
    ax.axvline(df[c].median(), color=INK2, ls="--", lw=1)
    if nat is not None: ax.axvline(nat, color=INK, lw=1.2)
    ax.set_title(title, loc="left", fontsize=10, color=INK); ax.set_ylabel("counties")
    ax.text(.98, .95, f"median {df[c].median():,.0f}\\nmin {df[c].min():,.0f}  max {df[c].max():,.0f}",
            transform=ax.transAxes, ha="right", va="top", fontsize=8, color=INK2)
    if c == "enrol_primary": ax.xaxis.set_major_formatter(lambda x, _: f"{x/1000:.0f}k")
fig.suptitle("Distribution of indicators across Kenya's 47 counties (dashed = county median, solid = national)",
             x=.01, ha="left", fontsize=12, color=INK)
plt.tight_layout(); plt.savefig(FIG / "00a_indicator_distributions.png"); plt.show()
""")
code("""
skew = df[[c for c, *_ in dist]].agg(["mean", "median", "std", "skew"]).T.round(2)
skew["coef_of_variation_%"] = (100 * skew["std"] / skew["mean"]).round(1)
skew.index = [t for _, t, *_ in dist]
skew.sort_values("coef_of_variation_%", ascending=False)
""")
md("""
The coefficient of variation ranks indicators by how unequal they are between counties.
Lighting gaps, solar use and enrolment vary most; access to improved water varies least.

### Distribution by region

Box plots group counties by former province. Each dot is a county.
""")
code("""
regions = (df.groupby("region").pri_grid_pct.median().sort_values().index.tolist())
fig, axes = plt.subplots(2, 2, figsize=(13, 9))
for ax, (c, title, col) in zip(axes.flat, [
        ("pri_grid_pct", "% primary schools on national grid", BLUE),
        ("pri_internet_pct", "% primary schools with internet", BLUE),
        ("ltr_junior_public", "Learners per teacher, public junior", ORANGE),
        ("pri_handwash_pct", "% with handwashing (soap + water)", BLUE)]):
    data = [df.loc[df.region == r, c] for r in regions]
    bp = ax.boxplot(data, vert=False, widths=.55, patch_artist=True, showfliers=False,
                    medianprops=dict(color=INK, lw=1.5), whiskerprops=dict(color="#999999"),
                    capprops=dict(color="#999999"), boxprops=dict(edgecolor="#999999"))
    for b in bp["boxes"]: b.set_facecolor(col); b.set_alpha(.25)
    rng = np.random.default_rng(1)
    for i, vals in enumerate(data, start=1):
        ax.scatter(vals, i + rng.uniform(-.12, .12, len(vals)), s=26, color=col,
                   edgecolor="white", linewidth=1, zorder=3)
    ax.set_yticks(range(1, len(regions) + 1), regions); ax.grid(axis="y", visible=False)
    ax.set_title(title, loc="left", color=INK, fontsize=11)
fig.suptitle("Regional distribution: North Eastern trails on power, internet and handwashing; the Coast has the most stretched junior schools",
             x=.01, ha="left", fontsize=12, color=INK)
plt.tight_layout(); plt.savefig(FIG / "00b_regional_boxplots.png"); plt.show()
""")

md("""
## 3. Mapping the distribution

County boundaries are joined to the indicator table. The reference map shows county names; the
small multiples then map each indicator on its own scale. Blue ramps mean higher is better;
orange ramps mean higher is worse. Darker is always "more".
""")
code("""
from matplotlib.colors import LinearSegmentedColormap, ListedColormap
from matplotlib.patches import Patch
BLUES = LinearSegmentedColormap.from_list("b", ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
ORANGES = LinearSegmentedColormap.from_list("o", ["#fde3d3", "#f9b48c", "#f47230", "#c4521a", "#8a3410"])

g = gpd.read_file(ROOT / "data/geo/counties.geojson")
g = g[g.COUNTY_NAM.notna()]  # one unnamed feature in the source file
fix = {"ELEGEYO-MARAKWET": "Elgeyo/Marakwet", "THARAKA - NITHI": "Tharaka-Nithi",
       "TAITA TAVETA": "Taita/Taveta", "NAIROBI": "Nairobi City", "MURANG'A": "Murang'a"}
g["County"] = g.COUNTY_NAM.map(lambda s: fix.get(s, s.title()))
g = g.dissolve(by="County", as_index=False)[["County", "geometry"]]
assert set(g.County) == set(df.County), set(g.County) ^ set(df.County)
gm = g.merge(df, on="County", how="left")

region_cols = dict(zip(sorted(df.region.unique()),
    ["#cce3fd", "#fde3d3", "#c9f0e6", "#fbe8b3", "#e9dcfb", "#d9f2d0", "#f8d7e6", "#e6e6e6"]))
fig, ax = plt.subplots(figsize=(10, 11))
gm.plot(ax=ax, color=gm.region.map(region_cols), edgecolor="white", linewidth=.8)
gm.boundary.plot(ax=ax, color="#9c9c9c", linewidth=.3)
for _, r in gm.iterrows():
    pt = r.geometry.representative_point()
    small = r.geometry.area < 0.15
    ax.annotate(r.County.replace("/", "/\\n") if not small else r.County, (pt.x, pt.y),
                ha="center", va="center", fontsize=5.5 if small else 7.5, color=INK)
ax.legend(handles=[Patch(color=v, label=k) for k, v in region_cols.items()], frameon=False,
          loc="upper right", title="Former province", fontsize=8)
ax.axis("off"); ax.set_title("Kenya's 47 counties", loc="left", color=INK, fontsize=13)
plt.tight_layout(); plt.savefig(FIG / "00c_reference_map.png"); plt.show()
""")
code("""
maps = [("enrol_primary", "Primary enrolment", BLUES),
        ("learners_per_primary_school", "Learners per primary school", ORANGES),
        ("ltr_primary_public", "Learners per teacher, public primary", ORANGES),
        ("ltr_junior_public", "Learners per teacher, public junior", ORANGES),
        ("pri_grid_pct", "% on national grid", BLUES),
        ("pri_solar_any_pct", "% lit by solar", BLUES),
        ("pri_no_lighting_pct", "% with no lighting", ORANGES),
        ("pri_internet_pct", "% with internet", BLUES),
        ("pri_computers_public_pct", "% public schools using computers", BLUES),
        ("pri_improved_water_pct", "% improved drinking water", BLUES),
        ("pri_handwash_pct", "% handwashing (soap + water)", BLUES),
        ("pri_meals_public_pct", "% public schools serving meals", BLUES)]
fig, axes = plt.subplots(3, 4, figsize=(17, 15))
for ax, (c, title, cmap) in zip(axes.flat, maps):
    gm.plot(c, ax=ax, cmap=cmap, edgecolor="white", linewidth=.4, legend=True,
            legend_kwds={"shrink": .55, "orientation": "horizontal", "pad": .01})
    hi, lo = gm.loc[gm[c].idxmax()], gm.loc[gm[c].idxmin()]
    ax.set_title(title, loc="left", color=INK, fontsize=11, pad=18)
    ax.text(0, 1.0, f"High: {hi.County} ({hi[c]:,.0f})   Low: {lo.County} ({lo[c]:,.0f})",
            transform=ax.transAxes, fontsize=8, color=INK2, va="bottom")
    ax.axis("off")
fig.suptitle("Spatial distribution of school resources, primary level, 2024", x=.01, ha="left",
             fontsize=14, color=INK)
plt.tight_layout(); plt.savefig(FIG / "00d_indicator_maps.png", bbox_inches="tight"); plt.show()
""")
code("""
# Where are the learners? Bubble size = total enrolment (all levels), colour = % schools with no lighting
fig, ax = plt.subplots(figsize=(9, 10))
gm.plot(ax=ax, color="#f3f3f3", edgecolor="#bbbbbb", linewidth=.5)
pts = gm.copy(); pts["geometry"] = gm.geometry.representative_point()
sc = ax.scatter(pts.geometry.x, pts.geometry.y, s=pts.total_enrolment / 1500,
                c=pts.pri_no_lighting_pct, cmap=ORANGES, edgecolor="white", linewidth=1.5, alpha=.9)
for _, r in pts.nlargest(6, "total_enrolment").iterrows():
    ax.annotate(r.County, (r.geometry.x, r.geometry.y), fontsize=8, color=INK,
                xytext=(0, -14), textcoords="offset points", ha="center")
for _, r in pts.nlargest(4, "pri_no_lighting_pct").iterrows():
    ax.annotate(r.County, (r.geometry.x, r.geometry.y), fontsize=8, color=INK,
                xytext=(0, 12), textcoords="offset points", ha="center")
cb = plt.colorbar(sc, ax=ax, shrink=.5); cb.set_label("% primary schools with no lighting")
for n in [200_000, 600_000, 1_200_000]:
    ax.scatter([], [], s=n / 1500, color="#cccccc", edgecolor="white", label=f"{n/1e6:.1f}M learners")
ax.legend(frameon=False, loc="lower left", labelspacing=1.8, borderpad=1.2, title="Enrolment")
ax.axis("off")
ax.set_title("Most learners are in the populous, grid-lit west and centre; unlit schools cluster in the sparse north",
             loc="left", color=INK, fontsize=11)
plt.tight_layout(); plt.savefig(FIG / "00e_enrolment_bubble_map.png"); plt.show()
""")
md("""
### Interactive map

Run the cell below in Jupyter to get a zoomable map: hover over a county to see its values.
It is also saved as `figures/interactive_map.html`, which opens in any browser
(GitHub does not render interactive maps inside notebooks).
""")
code("""
cols = ["County", "region", "enrol_primary", "ltr_primary_public", "ltr_junior_public",
        "pri_grid_pct", "pri_solar_any_pct", "pri_no_lighting_pct", "pri_internet_pct",
        "pri_improved_water_pct", "pri_handwash_pct", "pri_meals_public_pct"]
m = gm[cols + ["geometry"]].explore(column="pri_internet_pct", cmap="Blues", tooltip=cols,
        legend_kwds={"caption": "% primary schools with internet"}, tiles="CartoDB positron",
        style_kwds={"color": "white", "weight": 1, "fillOpacity": .8})
m.save(FIG / "interactive_map.html")
m
""")

md("""
## 4. Public, private and international schools

Ownership counts come from Table 2.5 (schools by county, ownership type and level) and
international schools from Table 2.7. Kenya has 121,407 basic-education schools across the four
levels: 82,558 public and 38,849 private, plus 156 international schools that are counted
separately.
""")
code("""
levels = [("PP", "Pre-primary"), ("Pri", "Primary"), ("Jun", "Junior"), ("Sec", "Secondary")]
nat = pd.DataFrame({"level": [n for _, n in levels],
                    "public": [df[f"{l}_Public"].sum() for l, _ in levels],
                    "private": [df[f"{l}_Private"].sum() for l, _ in levels]})
nat["total"] = nat.public + nat.private
nat["% private"] = (100 * nat.private / nat.total).round(1)
nat.loc[len(nat)] = ["All levels", nat.public.sum(), nat.private.sum(), nat.total.sum(),
                     round(100 * nat.private.sum() / nat.total.sum(), 1)]
print("International schools:", df.international_schools.sum(), "in",
      (df.international_schools > 0).sum(), "counties;",
      f"{df.enrol_international.sum():,} learners")
nat
""")
code("""
PUB, PRIV, INTL = BLUE, ORANGE, "#6a4ce2"
fig, axes = plt.subplots(1, 2, figsize=(13, 4.2), gridspec_kw={"width_ratios": [1.4, 1]})
ax = axes[0]; d = nat.iloc[:4]
ax.barh(d.level, d.public, color=PUB, label="Public", height=.6)
ax.barh(d.level, d.private, left=d.public, color=PRIV, label="Private", height=.6,
        edgecolor="white", linewidth=2)
for i, r in d.reset_index().iterrows():
    ax.text(r.total + 400, i, f"{r['% private']:.0f}% private", va="center", fontsize=9, color=INK2)
ax.invert_yaxis(); ax.grid(axis="y", visible=False); ax.set_xlabel("Number of schools")
ax.xaxis.set_major_formatter(lambda x, _: f"{x/1000:.0f}k"); ax.set_xlim(0, 52000)
ax.legend(frameon=False, loc="lower right")
ax.set_title("Private provision is concentrated in the early years", loc="left", color=INK, fontsize=11)
ax = axes[1]
lab = df[df.international_schools > 0].sort_values("international_schools")
ax.barh(lab.County, lab.international_schools, color=INTL, height=.65)
for i, v in enumerate(lab.international_schools):
    ax.text(v + 1, i, str(v), va="center", fontsize=8, color=INK2)
ax.grid(axis="y", visible=False); ax.tick_params(axis="y", labelsize=8)
ax.set_xlabel("International schools")
ax.set_title(f"Nairobi holds {lab.international_schools.max() / 156:.0%} of the 156 international schools",
             loc="left", color=INK, fontsize=11)
plt.tight_layout(); plt.savefig(FIG / "00f_ownership_national.png"); plt.show()
""")
md("### Distribution of public and private schools across counties")
code("""
d = df.sort_values("private_share_pct")
fig, ax = plt.subplots(figsize=(8, 10.5))
ax.barh(d.County, d.schools_public, color=PUB, label="Public", height=.75)
ax.barh(d.County, d.schools_private, left=d.schools_public, color=PRIV, label="Private",
        height=.75, edgecolor="white", linewidth=1)
for i, r in enumerate(d.itertuples()):
    ax.text(r.schools_all_levels + 60, i, f"{r.private_share_pct:.0f}%", va="center", fontsize=7, color=INK2)
ax.tick_params(axis="y", labelsize=8); ax.grid(axis="y", visible=False)
ax.set_xlabel("Number of schools, all four levels (label = % private)")
ax.legend(frameon=False, loc="lower right")
ax.set_title("Counties sorted by private share: Nairobi is 91% private, West Pokot and Wajir 9%", loc="left",
             color=INK, fontsize=11)
plt.tight_layout(); plt.savefig(FIG / "00g_public_private_by_county.png"); plt.show()
""")
code("""
fig, axes = plt.subplots(1, 2, figsize=(13, 4.5))
ax = axes[0]
cols = [f"private_share_{n}_pct" for n in ["preprimary", "primary", "junior", "secondary"]]
bp = ax.boxplot([df[c] for c in cols], tick_labels=["Pre-primary", "Primary", "Junior", "Secondary"],
                patch_artist=True, showfliers=False, widths=.5,
                medianprops=dict(color=INK, lw=1.5), boxprops=dict(edgecolor="#999999"),
                whiskerprops=dict(color="#999999"), capprops=dict(color="#999999"))
for b in bp["boxes"]: b.set_facecolor(PRIV); b.set_alpha(.25)
rng = np.random.default_rng(2)
for i, c in enumerate(cols, start=1):
    ax.scatter(i + rng.uniform(-.12, .12, 47), df[c], s=18, color=PRIV, edgecolor="white", linewidth=.8, zorder=3)
ax.set_ylabel("% of schools that are private (each dot = county)")
ax.set_title("Private share by level across counties", loc="left", color=INK, fontsize=11)
ax.grid(axis="x", visible=False)
ax = axes[1]
regions_p = df.groupby("region").private_share_pct.median().sort_values().index.tolist()
data = [df.loc[df.region == r, "private_share_pct"] for r in regions_p]
bp = ax.boxplot(data, vert=False, patch_artist=True, showfliers=False, widths=.55,
                medianprops=dict(color=INK, lw=1.5), boxprops=dict(edgecolor="#999999"),
                whiskerprops=dict(color="#999999"), capprops=dict(color="#999999"))
for b in bp["boxes"]: b.set_facecolor(PRIV); b.set_alpha(.25)
for i, v in enumerate(data, start=1):
    ax.scatter(v, i + rng.uniform(-.12, .12, len(v)), s=24, color=PRIV, edgecolor="white", linewidth=1, zorder=3)
ax.set_yticks(range(1, len(regions_p) + 1), regions_p); ax.grid(axis="y", visible=False)
ax.set_xlabel("% private (all levels)")
ax.set_title("Private share by former province", loc="left", color=INK, fontsize=11)
plt.tight_layout(); plt.savefig(FIG / "00h_private_share_distribution.png"); plt.show()
""")
md("### Maps: where public, private and international schools are")
code("""
gm = g.merge(df, on="County", how="left")
fig, axes = plt.subplots(2, 3, figsize=(17, 13))
specs = [("schools_public", "Public schools (number)", BLUES),
         ("schools_private", "Private schools (number)", ORANGES),
         ("private_share_pct", "% of schools that are private", ORANGES),
         ("private_share_primary_pct", "% of primary schools that are private", ORANGES),
         ("private_share_secondary_pct", "% of secondary schools that are private", ORANGES)]
for ax, (c, title, cmap) in zip(axes.flat, specs):
    gm.plot(c, ax=ax, cmap=cmap, edgecolor="white", linewidth=.4, legend=True,
            legend_kwds={"shrink": .55, "orientation": "horizontal", "pad": .01})
    hi, lo = gm.loc[gm[c].idxmax()], gm.loc[gm[c].idxmin()]
    ax.set_title(title, loc="left", color=INK, fontsize=11, pad=18)
    ax.text(0, 1.0, f"High: {hi.County} ({hi[c]:,.0f})   Low: {lo.County} ({lo[c]:,.0f})",
            transform=ax.transAxes, fontsize=8, color=INK2, va="bottom")
    ax.axis("off")
ax = axes.flat[5]
gm.plot(ax=ax, color="#f3f3f3", edgecolor="#bbbbbb", linewidth=.4)
has = gm[gm.international_schools > 0].copy()
has["geometry"] = has.geometry.representative_point()
from adjustText import adjust_text
has = has.sort_values("international_schools", ascending=False)  # small bubbles drawn on top
ax.scatter(has.geometry.x, has.geometry.y, s=60 * np.sqrt(has.international_schools), color=INTL,
           alpha=.75, edgecolor="white", linewidth=1.2, zorder=3)
texts = [ax.text(r.geometry.x, r.geometry.y, f"{r.County} {r.international_schools}", fontsize=7.5,
                 color=INK, zorder=4) for _, r in has.iterrows()]
adjust_text(texts, x=has.geometry.x.values, y=has.geometry.y.values, ax=ax,
            expand=(1.4, 1.6), arrowprops=dict(arrowstyle="-", color="#888888", lw=.6))
ax.set_title("International schools (bubble area ∝ √number)", loc="left", color=INK, fontsize=11, pad=18)
ax.text(0, 1.0, "31 counties have none", transform=ax.transAxes, fontsize=8, color=INK2, va="bottom")
ax.axis("off")
fig.suptitle("Ownership of schools by county, 2024", x=.01, ha="left", fontsize=14, color=INK)
plt.tight_layout(); plt.savefig(FIG / "00i_ownership_maps.png", bbox_inches="tight"); plt.show()
""")
md("""
### How different are public and private primary schools?

National values from the census tables (Tables 5.6, 8.8, 10.8, 10.12, 11.33). Public schools are
ahead on computers (largely the government's digital learning programme) but behind on internet,
handwashing and meals.
""")
code("""
cmp = pd.DataFrame({
    "indicator": ["% with internet", "% using computers for teaching", "% handwashing (soap+water)",
                  "% serving meals to day scholars", "Learners per teacher"],
    "public":  [19.3, 81.3, 44.2, 43.0, 26],
    "private": [38.4, 40.3, 74.3, 79.3, 24]})
fig, ax = plt.subplots(figsize=(8, 3.6))
d = cmp.iloc[:4]; y = np.arange(len(d))
ax.hlines(y, d.public, d.private, color="#cccccc", lw=2)
ax.scatter(d.public, y, s=70, color=PUB, label="Public", zorder=3, edgecolor="white", linewidth=1.5)
ax.scatter(d.private, y, s=70, color=PRIV, label="Private", zorder=3, edgecolor="white", linewidth=1.5)
for i, r in d.reset_index().iterrows():
    ax.text(r.public, i + .22, f"{r.public:.0f}", ha="center", fontsize=8, color=INK2)
    ax.text(r.private, i + .22, f"{r.private:.0f}", ha="center", fontsize=8, color=INK2)
ax.set_yticks(y, d.indicator); ax.grid(axis="y", visible=False); ax.set_xlim(0, 100)
ax.set_xlabel("% of primary schools, Kenya"); ax.legend(frameon=False, loc="lower right")
ax.set_title("Public vs private primary schools, national", loc="left", color=INK, fontsize=11)
plt.tight_layout(); plt.savefig(FIG / "00j_public_vs_private.png"); plt.show()
cmp
""")
code("""
gaps = pd.DataFrame({
    "Internet": df.pri_internet_private_pct - df.pri_internet_public_pct,
    "Computers": df.pri_computers_private_pct - df.pri_computers_public_pct,
    "Handwashing": df.pri_handwash_private_pct - df.pri_handwash_public_pct,
    "Meals": df.pri_meals_private_pct - df.pri_meals_public_pct})
fig, axes = plt.subplots(1, 4, figsize=(15, 3.6), sharey=True)
for ax, c in zip(axes, gaps):
    ax.hist(gaps[c], bins=12, color=np.where(gaps[c].median() > 0, PRIV, PUB).item(),
            edgecolor="white", linewidth=1.2)
    ax.axvline(0, color=INK, lw=1)
    ax.set_title(f"{c}: private ahead in {(gaps[c] > 0).sum()} of 47", loc="left", color=INK, fontsize=10)
    ax.set_xlabel("Private minus public (percentage points)")
axes[0].set_ylabel("counties")
plt.tight_layout(); plt.savefig(FIG / "00k_public_private_gaps.png"); plt.show()
print("Largest private advantage in internet:",
      df.loc[gaps.Internet.idxmax(), "County"], round(gaps.Internet.max(), 1), "pts")
print("Counties where public schools are MORE connected:",
      df.loc[gaps.Internet < 0, "County"].tolist())
""")
code("""
rho_i, p_i = spearmanr(df.private_share_pct, df.pri_internet_pct)
rho_s, p_s = spearmanr(df.private_share_pct, df.pri_no_lighting_pct)
print(f"Private share vs % primary schools with internet: rho = {rho_i:.2f} (p = {p_i:.3f})")
print(f"Private share vs % primary schools with no lighting: rho = {rho_s:.2f} (p = {p_s:.3f})")
print("International schools are in counties with private share median",
      df.loc[df.international_schools > 0, "private_share_pct"].median(), "% vs",
      df.loc[df.international_schools == 0, "private_share_pct"].median(), "% elsewhere")
""")

md("""
## 5. Teachers: the junior-school squeeze

Learner-to-teacher ratios use TSC plus Board-of-Management teachers in public schools.
Junior school (Grades 7–9) is the newest tier of the Competency-Based Curriculum, and its
staffing is far thinner than either primary or secondary.
""")
code("""
d = df.sort_values("ltr_junior_public")
fig, ax = plt.subplots(figsize=(8, 10))
y = np.arange(len(d))
ax.hlines(y, d.ltr_primary_public, d.ltr_junior_public, color="#cccccc", lw=1.5)
ax.scatter(d.ltr_primary_public, y, s=34, color=BLUE, label="Public primary", zorder=3,
           edgecolor="white", linewidth=1.5)
ax.scatter(d.ltr_junior_public, y, s=34, color=ORANGE, label="Public junior", zorder=3,
           edgecolor="white", linewidth=1.5)
ax.set_yticks(y, d.County, fontsize=8); ax.grid(axis="y", visible=False)
ax.set_xlabel("Learners per teacher (TSC + BoM teachers)")
ax.set_title("Junior schools carry roughly twice the learner load of primary", loc="left",
             color=INK, fontsize=12)
ax.legend(frameon=False, loc="lower right")
plt.tight_layout(); plt.savefig(FIG / "01_learner_teacher_ratio.png"); plt.show()
print("Median ratio - primary:", df.ltr_primary_public.median(),
      "| junior:", df.ltr_junior_public.median(), "| secondary:", df.ltr_secondary_public.median())
""")

md("""
## 6. Energy: where solar fills the grid gap

Main source of lighting energy in primary schools (Table 9.5). "Any solar" combines
solar-panel systems and solar-charged lamps or lanterns.
""")
code("""
d = df.sort_values("pri_grid_pct")
cols = [("pri_grid_pct", "National grid", BLUE), ("pri_solar_system_pct", "Solar system", "#f2a600"),
        ("pri_solar_lamp_pct", "Solar lamp/torch", ORANGE), ("pri_no_lighting_pct", "None", "#9c9c9c")]
fig, ax = plt.subplots(figsize=(8, 10)); left = np.zeros(len(d))
for c, lab, col in cols:
    ax.barh(d.County, d[c], left=left, color=col, label=lab, edgecolor="white", linewidth=1, height=.75)
    left += d[c].values
ax.set_xlim(0, 100); ax.set_ylim(-0.6, len(d) - 0.4); ax.set_xlabel("% of primary schools (main lighting source)")
ax.tick_params(axis="y", labelsize=8); ax.grid(axis="y", visible=False)
ax.legend(ncol=4, frameon=False, loc="upper left", bbox_to_anchor=(0, 1.04), fontsize=8)
ax.set_title("Off-grid counties lean on solar, but many schools have no light at all",
             loc="left", color=INK, fontsize=12, pad=24)
plt.tight_layout(); plt.savefig(FIG / "02_lighting_energy.png"); plt.show()

rho, p = spearmanr(df.pri_grid_pct, df.pri_solar_any_pct)
print(f"Grid vs solar share: Spearman rho = {rho:.2f} (p = {p:.1e})")
print("Counties where solar >= 25% of primary schools:",
      df.loc[df.pri_solar_any_pct >= 25, "County"].tolist())
""")

md("### Does electricity predict connectivity?")
code("""
df["electrified_pct"] = df.pri_grid_pct + df.pri_solar_system_pct
rho, p = spearmanr(df.electrified_pct, df.pri_internet_pct)
fig, ax = plt.subplots(figsize=(7, 5))
ax.scatter(df.electrified_pct, df.pri_internet_pct, s=50, color=BLUE, edgecolor="white", linewidth=1.5)
for _, r in df.iterrows():
    if r.pri_internet_pct > 44 or r.electrified_pct < 45 or r.County in ("Kitui", "Baringo"):
        ax.annotate(r.County, (r.electrified_pct, r.pri_internet_pct), fontsize=8, color=INK2,
                    xytext=(4, 3), textcoords="offset points")
ax.set_xlabel("% primary schools with grid or solar-system electricity")
ax.set_ylabel("% primary schools with internet")
ax.set_title(f"Power is necessary but not sufficient for connectivity (Spearman ρ = {rho:.2f})",
             loc="left", color=INK, fontsize=11)
plt.tight_layout(); plt.savefig(FIG / "03_electricity_vs_internet.png"); plt.show()
""")

md("""
## 7. A composite School Resource Index (SRI)

Seven indicators, each min-max scaled to 0–100 across counties (ratios inverted so that
higher always means better resourced), then averaged with equal weights.
""")
code("""
spec = {"electrified_pct": +1, "pri_internet_pct": +1, "pri_computers_public_pct": +1,
        "pri_improved_water_pct": +1, "pri_handwash_pct": +1,
        "ltr_primary_public": -1, "ltr_junior_public": -1}
X = df[list(spec)].copy()
norm = (X - X.min()) / (X.max() - X.min()) * 100
for c, s in spec.items():
    if s < 0: norm[c] = 100 - norm[c]
df["SRI"] = norm.mean(axis=1).round(1)
df["SRI_rank"] = df.SRI.rank(ascending=False).astype(int)

# Robustness: PCA-weighted index (|PC1 loadings|) on the same oriented indicators
Z = StandardScaler().fit_transform(norm)
pca = PCA().fit(Z)
wts = np.abs(pca.components_[0]); wts /= wts.sum()
df["SRI_pca"] = (norm * wts).sum(axis=1)
rho, _ = spearmanr(df.SRI, df.SRI_pca)
print(f"PC1 explains {pca.explained_variance_ratio_[0]:.0%} of variance; "
      f"rank agreement equal-weight vs PCA-weight: rho = {rho:.3f}")
print(pd.Series(wts, index=spec).round(3).sort_values(ascending=False).to_string())
df.sort_values("SRI", ascending=False)[["County", "region", "SRI", "SRI_rank"]].reset_index(drop=True)
""")

code("""
d = df.sort_values("SRI")
med = df.SRI.median()
fig, ax = plt.subplots(figsize=(8, 10))
ax.barh(d.County, d.SRI, color=np.where(d.SRI < med, ORANGE, BLUE), height=.7)
ax.axvline(med, color=INK2, lw=1, ls="--"); ax.text(med + 1, 0.2, f"median {med:.0f}", color=INK2, fontsize=8)
ax.tick_params(axis="y", labelsize=8); ax.grid(axis="y", visible=False)
ax.set_xlabel("School Resource Index (0 = least resourced county on every indicator)")
ax.set_title("School Resource Index, primary-level infrastructure and staffing", loc="left",
             color=INK, fontsize=12)
plt.tight_layout(); plt.savefig(FIG / "04_school_resource_index.png"); plt.show()
""")

md("## 8. County resource profiles (k-means clustering)")
code("""
feats = list(spec)
Zc = StandardScaler().fit_transform(df[feats])
scores = {k: silhouette_score(Zc, KMeans(k, n_init=50, random_state=42).fit_predict(Zc))
          for k in range(2, 7)}
print("Silhouette by k:", {k: round(v, 3) for k, v in scores.items()})
K = 3  # see note below
km = KMeans(K, n_init=50, random_state=42).fit(Zc)
df["cluster_raw"] = km.labels_
order = df.groupby("cluster_raw").SRI.mean().sort_values(ascending=False).index
names = ["Staffed & electrified", "Connected, teacher-stretched", "Off-grid & under-resourced"]
df["profile"] = df.cluster_raw.map({c: names[i] for i, c in enumerate(order)})
prof = df.groupby("profile")[feats + ["SRI", "pri_meals_public_pct"]].mean().round(1).loc[names]
prof.insert(0, "counties", df.profile.value_counts()[names])
prof
""")
md("""
*Note on k:* silhouette scores are modest for every k (0.20–0.31), which is expected for
47 counties on a continuum. k = 3 is kept because it yields three interpretable profiles;
the cell below shows how the k = 2 and k = 4 solutions map onto it, so the choice is transparent.
""")
code("""
alt = pd.DataFrame({"profile (k=3)": df.profile,
    "k=2": KMeans(2, n_init=50, random_state=42).fit_predict(Zc),
    "k=4": KMeans(4, n_init=50, random_state=42).fit_predict(Zc)})
print(pd.crosstab(alt["profile (k=3)"], alt["k=2"]))
print()
print(pd.crosstab(alt["profile (k=3)"], alt["k=4"]))
""")
code("""
for p in names:
    print(f"{p}: " + ", ".join(sorted(df.loc[df.profile == p, "County"])))
""")

code("""
P = PCA(2).fit(Zc); pcs = P.transform(Zc)
colors = dict(zip(names, [BLUE, AQUA, ORANGE]))
fig, ax = plt.subplots(figsize=(7.5, 5.5))
for p in names:
    m = df.profile == p
    ax.scatter(pcs[m, 0], pcs[m, 1], s=55, color=colors[p], label=p, edgecolor="white", linewidth=1.5)
for i, r in df.iterrows():
    if abs(pcs[i, 0]) < 1.4 and abs(pcs[i, 1]) < 1.4: continue  # label outliers only
    ax.annotate(r.County, pcs[i], fontsize=7, color=INK2, xytext=(3, 2), textcoords="offset points")
ax.set_xlabel(f"PC1 ({P.explained_variance_ratio_[0]:.0%} of variance)")
ax.set_ylabel(f"PC2 ({P.explained_variance_ratio_[1]:.0%})")
ax.legend(frameon=False); ax.set_title("Counties in indicator space", loc="left", color=INK, fontsize=12)
plt.tight_layout(); plt.savefig(FIG / "05_pca_clusters.png"); plt.show()
""")

md("## 9. Mapping the index and profiles")
code("""
gm = g.merge(df, on="County", how="left")
assert gm.SRI.notna().all() and len(gm) == 47
gm.to_file(ROOT / "data/processed/counties_with_indicators.geojson", driver="GeoJSON")

from matplotlib.colors import LinearSegmentedColormap, ListedColormap
seq = LinearSegmentedColormap.from_list("b", ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
fig, axes = plt.subplots(1, 3, figsize=(15, 6))
for ax, (col, title) in zip(axes, [("SRI", "School Resource Index"),
                                   ("pri_solar_any_pct", "% primary schools lit by solar"),
                                   ("ltr_junior_public", "Learners per teacher, public junior")]):
    gm.plot(col, ax=ax, cmap=seq, edgecolor="white", linewidth=.6, legend=True,
            legend_kwds={"shrink": .6})
    ax.set_title(title, loc="left", color=INK); ax.axis("off")
plt.tight_layout(); plt.savefig(FIG / "06_maps.png"); plt.show()

fig, ax = plt.subplots(figsize=(6, 6.5))
cm = ListedColormap([BLUE, AQUA, ORANGE])
gm["pcode"] = gm.profile.map({n: i for i, n in enumerate(names)})
gm.plot("pcode", ax=ax, cmap=cm, edgecolor="white", linewidth=.6, vmin=0, vmax=2)
from matplotlib.patches import Patch
ax.legend(handles=[Patch(color=colors[n], label=n) for n in names], frameon=False, loc="lower left")
ax.axis("off"); ax.set_title("County resource profiles (k-means, k = 3)", loc="left", color=INK)
plt.tight_layout(); plt.savefig(FIG / "07_profile_map.png"); plt.show()
""")

md("""
## 10. Is school feeding reaching the right counties?

If meal provision in public primary schools is well targeted, it should be *higher* where the
resource base is weaker — the opposite of most other indicators.
""")
code("""
rho, p = spearmanr(df.SRI, df.pri_meals_public_pct)
print(f"SRI vs % public primary schools serving meals: Spearman rho = {rho:.2f} (p = {p:.3f})")
print(df.groupby("profile").pri_meals_public_pct.mean().loc[names].round(1).to_string())
fig, ax = plt.subplots(figsize=(7, 5))
for n in names:
    m = df.profile == n
    ax.scatter(df.SRI[m], df.pri_meals_public_pct[m], s=50, color=colors[n], label=n,
               edgecolor="white", linewidth=1.5)
for _, r in df.iterrows():
    if r.pri_meals_public_pct < 7.5 or r.pri_meals_public_pct > 97 or r.SRI > 75:
        ax.annotate(r.County, (r.SRI, r.pri_meals_public_pct), fontsize=7, color=INK2,
                    xytext=(3, 2), textcoords="offset points")
ax.set_xlabel("School Resource Index"); ax.set_ylabel("% public primary schools serving meals")
ax.legend(frameon=False, fontsize=8, loc="lower left")
ax.set_title(f"School meals do concentrate in low-resource counties (ρ = {rho:.2f})",
             loc="left", color=INK, fontsize=11)
plt.tight_layout(); plt.savefig(FIG / "08_meals_vs_sri.png"); plt.show()
""")

code("""
out = df[["County", "region", "profile", "SRI", "SRI_rank", "SRI_pca"] + feats +
         ["pri_solar_any_pct", "pri_no_lighting_pct", "pri_meals_public_pct"]]
out.sort_values("SRI_rank").to_csv(ROOT / "data/processed/county_index_and_profiles.csv", index=False)
out.sort_values("SRI_rank").head(10)
""")

md("""
## 11. Limitations

* Tables were extracted from the published PDF; every county column used here reconciles to
  the report's national totals, but cell-level transcription should be spot-checked against
  the PDF before citation.
* County averages hide large within-county gaps (e.g. urban vs rural sub-counties).
* The SRI is descriptive. Equal weights are a choice; the PCA-weighted version is reported as a
  robustness check, not as a "true" weighting.
* Ratios are learners per teacher, not per *trained subject* teacher, and do not capture
  class sizes or multi-grade teaching.
* Tables 2.5 and 10.12 classify 74 primary schools differently as public or private; Table 2.5 is used for ownership counts.
* Nandi has one international school in Table 2.7 but no international enrolment in Table 4.2.
* The census is a single year (2024), so this is a cross-section, not a trend.
""")

nb["cells"] = C
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
out = Path(__file__).resolve().parents[1] / "notebooks" / "kenya_school_census_analysis.ipynb"
out.parent.mkdir(exist_ok=True)
nbf.write(nb, out)
print("wrote", out)
