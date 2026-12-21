"""Builds notebooks/kjsea_2026_analysis.ipynb from the cells below."""
import nbformat as nbf

cells = []
def md(s): cells.append(nbf.v4.new_markdown_cell(s.strip()))
def code(s): cells.append(nbf.v4.new_code_cell(s.strip()))

md("""
# KJSEA RESULTS 2026 - WHO IS BEING LEFT BEHIND

**Author:** Bashir Omondi Nuru
**Data:** Kenya National Examinations Council (KNEC), *2026 KJSEA Assessment Essential Statistics*, Tables 1–7
**Question:** Where are the biggest learning gaps at the end of junior school, which learners and counties are most affected, and where should interventions go first?

KNEC does not publish results by county, so county-level performance in this notebook is **modelled** from each county's age profile (indirect standardisation). It is labelled as an estimate wherever it appears.
""")

md("## 1. Setup and data loading")
code("""
import pandas as pd, numpy as np, matplotlib.pyplot as plt
from pathlib import Path
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

DATA, FIG, OUT = Path('../data'), Path('../figures'), Path('../outputs')
FIG.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)

BLUE, ORANGE, AQUA, GREY = '#257de0', '#f47230', '#00b894', '#9c9c9c'
plt.rcParams.update({'figure.dpi': 110, 'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.grid': True, 'grid.color': '#e6e6e6', 'grid.linewidth': 0.8,
                     'axes.axisbelow': True, 'font.size': 10, 'axes.titleweight': 'bold'})

gender = pd.read_csv(DATA/'02_candidates_by_county_gender_2025_2026.csv')
age    = pd.read_csv(DATA/'03_candidates_by_county_age_2026.csv')
school = pd.read_csv(DATA/'04_centres_candidates_by_county_school_type_2026.csv')
perf   = pd.read_csv(DATA/'05_performance_by_learning_area_gender_2025_2026.csv')
byage  = pd.read_csv(DATA/'06_meeting_or_above_by_age_2026.csv')
disab  = pd.read_csv(DATA/'07a_disability_meeting_or_above_2026.csv')
print(gender.shape, age.shape, school.shape, perf.shape, byage.shape, disab.shape)
""")

md("## 2. Data quality checks\nEvery county table should add up to the national row. Rows corrected during extraction carry a `note`.")
code("""
counties = lambda d: d[d.county != 'National']
checks = {
  'Table 2 girls 2026':  (counties(gender).female_2026.sum(), gender.query("county=='National'").female_2026.item()),
  'Table 2 total 2026':  (counties(gender).total_2026.sum(),  gender.query("county=='National'").total_2026.item()),
  'Table 2 total 2025':  (counties(gender).total_2025.sum(),  gender.query("county=='National'").total_2025.item()),
  'Table 3 age bands':   (counties(age)[['age_13_below','age_14_15','age_16_17','age_18_above']].sum().sum(), 1202720),
  'Table 4 centres':     (counties(school).total_centres.sum(), school.query("county=='National'").total_centres.item()),
}
qc = pd.DataFrame(checks, index=['sum_of_counties','national']).T
qc['gap'] = qc.sum_of_counties - qc.national
qc
""")
md("Table 2 reconciles exactly. KNEC's age table carries a 100-learner gap (traced to Bungoma). It is too small to affect any result below.")

md("## 3. National picture: what changed between 2025 and 2026?")
code("""
main = ['English','Kiswahili','Mathematics','Integrated Science','Agriculture','Social Studies',
        'Christian Religious Education','Islamic Religious Education','Creative Arts and Sports','Pre-Technical Studies']
p = perf[perf.learning_area.isin(main)]
w = p.pivot(index='learning_area', columns='year', values='meeting_or_above_pct')
w['change_pp'] = w[2026] - w[2025]
be = p.pivot(index='learning_area', columns='year', values='BE_pct')
w['BE_2025'], w['BE_2026'] = be[2025], be[2026]
w = w.sort_values('change_pp')
w.round(2)
""")
code("""
fig, ax = plt.subplots(figsize=(8, 5))
y = np.arange(len(w))
ax.hlines(y, w[2025], w[2026], color='#cccccc', lw=2)
ax.scatter(w[2025], y, s=55, color=GREY, label='2025', zorder=3)
ax.scatter(w[2026], y, s=55, color=BLUE, label='2026', zorder=3)
for i, (a, b, c) in enumerate(zip(w[2025], w[2026], w.change_pp)):
    ax.text(max(a, b) + 1.2, i, f'{c:+.1f} pp', va='center', fontsize=9, color='#444')
ax.set_yticks(y, w.index); ax.set_xlim(25, 92)
ax.set_xlabel('% of learners meeting or exceeding expectations')
ax.set_title('Six of ten learning areas fell between 2025 and 2026')
ax.legend(loc='upper right', frameon=False)
fig.tight_layout(); fig.savefig(FIG/'01_change_2025_2026.png', bbox_inches='tight')
""")
code("""
lv = perf[perf.learning_area.isin(['Mathematics','Integrated Science'])].set_index(['learning_area','year'])[['BE_pct','AE_pct','ME_pct','EE_pct']]
fig, ax = plt.subplots(figsize=(8, 3.6))
cols = {'BE_pct':'#ec4647','AE_pct':'#f2a600','ME_pct':'#84b9f3','EE_pct':'#1757ac'}
names = {'BE_pct':'Below','AE_pct':'Approaching','ME_pct':'Meeting','EE_pct':'Exceeding'}
labels = [f'{s}  {y}' for s, y in lv.index]
left = np.zeros(len(lv))
for c in cols:
    ax.barh(labels, lv[c], left=left, color=cols[c], edgecolor='white', linewidth=2, label=names[c])
    for i, v in enumerate(lv[c]):
        if v > 6: ax.text(left[i] + v/2, i, f'{v:.0f}%', ha='center', va='center', fontsize=8.5,
                         color='white' if c in ('BE_pct','EE_pct') else '#191919')
    left += lv[c].values
ax.invert_yaxis(); ax.set_xlim(0, 100); ax.grid(False)
ax.set_title('Maths: the share below expectations doubled. Science: top marks more than halved')
ax.legend(ncol=4, frameon=False, loc='upper center', bbox_to_anchor=(0.5, -0.08))
fig.tight_layout(); fig.savefig(FIG/'02_maths_science_levels.png', bbox_inches='tight')
""")
md("""
**Insight 1.** Maths is the weakest area and is getting worse at the bottom. The share of learners *below* expectations rose from 12.7% to 25.2%. That is roughly 300,000 learners, up from about 143,000. Only 31% now meet expectations, which feeds directly into the STEM pathway in senior school.

**Insight 2.** Integrated Science fell 13 points, and the share *exceeding* expectations fell from 32.5% to 14.6%. A drop this sharp in a single year is more likely a change in the assessment (item difficulty or cut scores) than a collapse in learning. KNEC should publish its standard-setting method so that year-on-year comparisons can be trusted.
""")

md("## 4. Gender: girls ahead everywhere, boys' literacy the main gap")
code("""
g = perf[(perf.year == 2026) & perf.learning_area.isin(main)].copy()
g['gap_pp'] = g.female_meeting_or_above_pct - g.male_meeting_or_above_pct
g = g.sort_values('gap_pp')
fig, ax = plt.subplots(figsize=(8, 4.6))
ax.barh(g.learning_area, g.gap_pp, color=BLUE, height=0.6)
for i, v in enumerate(g.gap_pp): ax.text(v + 0.2, i, f'{v:.1f}', va='center', fontsize=9)
ax.set_xlabel('Girls minus boys, percentage points (share meeting expectations or above)')
ax.set_title('Girls outperform boys in every learning area; the gap is widest in languages')
fig.tight_layout(); fig.savefig(FIG/'03_gender_gap.png', bbox_inches='tight')
g[['learning_area','female_meeting_or_above_pct','male_meeting_or_above_pct','gap_pp']].round(2)
""")
code("""
gc = counties(gender).copy()
gc['girls_per_100_boys'] = 100 * gc.female_2026 / gc.male_2026
gc.sort_values('girls_per_100_boys')[['county','female_2026','male_2026','girls_per_100_boys']].head(6).round(1)
""")
md("""
**Insight 3.** Girls lead in all ten main areas. The gaps are largest in Kiswahili (11.8 pp) and English (9.6 pp) and smallest in Maths (2.6 pp). Boys' reading and writing is the clearest gender problem.

**Insight 4.** The participation picture is reversed in the north-east. For every 100 boys sitting the assessment, there were only about 65 girls in Mandera, 80 in Wajir and 81 in Garissa. In those counties, getting girls to reach and sit Grade 9 is the issue.
""")

md("## 5. Age: the overage penalty")
code("""
b = byage[byage.learning_area.isin(main)].set_index('learning_area')
b.columns = ['13 & below','14–15','16–17','18+']
b['penalty_14_15_vs_18'] = b['14–15'] - b['18+']
b.sort_values('penalty_14_15_vs_18', ascending=False).round(1)
""")
code("""
sel = ['English','Kiswahili','Mathematics','Integrated Science','Social Studies']
fig, ax = plt.subplots(figsize=(8, 4.4))
pal = [BLUE, ORANGE, AQUA, '#f2a600', '#ee7fac']
x = np.arange(4)
for s, c in zip(sel, pal):
    ax.plot(x, b.loc[s, ['13 & below','14–15','16–17','18+']], marker='o', ms=7, lw=2, color=c)
    ax.text(3.08, b.loc[s, '18+'], s, va='center', fontsize=9, color='#191919')
ax.set_xticks(x, ['13 & below','14–15\\n(expected age)','16–17','18+'])
ax.set_xlim(-0.2, 3.9); ax.set_ylabel('% meeting or exceeding expectations')
ax.set_title('Results peak at the expected age and fall steeply for older learners')
fig.tight_layout(); fig.savefig(FIG/'04_age_gradient.png', bbox_inches='tight')
""")
md("""
**Insight 5.** Learners aged 14–15 do best in every main area except IRE. In nine of ten areas, learners aged 18 and over score 22–40 points lower: in English 23.5% meet expectations against 62.5%, and in Maths 17.2% against 39.4%. With 41% of candidates aged 16 or over, **being overage is the single strongest risk marker in the published data**. Age most likely stands in for late school entry, repetition, interrupted schooling and poverty, so it signals where help is needed rather than causing low scores itself.

**Insight 6.** The number of learners aged 18+ more than doubled in a year, from 37,638 to 88,330 (Nation, citing KNEC). Some of this may come from learners returning to school or being re-enrolled, which is welcome. But it creates a large group that needs catch-up support.
""")

md("## 6. Counties: building a county profile")
code("""
c = counties(age).merge(counties(gender), on='county', suffixes=('','_g')).merge(counties(school), on='county', suffixes=('','_s'))
c['n'] = c[['age_13_below','age_14_15','age_16_17','age_18_above']].sum(axis=1)
for k in ['age_13_below','age_14_15','age_16_17','age_18_above']: c['sh_'+k] = c[k] / c.n
c['pct_16_plus'] = 100 * (c.sh_age_16_17 + c.sh_age_18_above)
c['pct_18_plus'] = 100 * c.sh_age_18_above
c['growth_pct'] = 100 * (c.total_2026 / c.total_2025 - 1)
c['private_pct'] = 100 * c.private_candidates / (c.public_candidates + c.private_candidates)
c['girls_per_100_boys'] = 100 * c.female_2026 / c.male_2026
c['learners_per_centre'] = c.total_2026 / c.total_centres
""")
md("""
### 6.1 Modelled county performance (indirect age standardisation)
KNEC publishes no results by county. We can, however, estimate what each county *would* score if its learners in each age band performed at the national rate for that band:

$$\\widehat{ME^+}_{county} = \\sum_{a} \\text{share}_{county,a} \\times ME^+_{national,a}$$

This captures only differences in **age mix**. Real county results will also differ because of teachers, poverty, language and school quality, so these figures are a screening tool, not a measured result.
""")
code("""
bands = ['age_13_below','age_14_15','age_16_17','age_18_above']
rates = byage.set_index('learning_area')
for s, col in [('Mathematics','est_maths'), ('English','est_english'), ('Kiswahili','est_kiswahili'), ('Integrated Science','est_science')]:
    r = rates.loc[s].values
    c[col] = sum(c['sh_'+bnd] * r[i] for i, bnd in enumerate(bands))
cols = ['county','n','pct_16_plus','pct_18_plus','est_maths','est_english']
c.sort_values('est_english')[cols].head(10).round(1)
""")
code("""
top = c.sort_values('pct_16_plus', ascending=True)
fig, ax = plt.subplots(figsize=(8, 10))
ax.barh(top.county, top.pct_16_plus - top.pct_18_plus, color='#84b9f3', height=0.7, label='Aged 16–17')
ax.barh(top.county, top.pct_18_plus, left=top.pct_16_plus - top.pct_18_plus, color='#1757ac', height=0.7, label='Aged 18+')
nat = 100 * (406242 + 88330) / 1202820
ax.axvline(nat, color='#191919', lw=1, ls='--'); ax.text(nat + 0.8, 1, f'National {nat:.0f}%', fontsize=9)
ax.set_xlabel('% of Grade 9 candidates aged 16 or over'); ax.set_ylim(-0.6, len(top) - 0.4)
ax.set_title('Overage learners are concentrated in the Coast,\\nthe north and western Kenya', loc='left')
ax.legend(frameon=False, loc='lower right')
fig.tight_layout(); fig.savefig(FIG/'05_county_overage.png', bbox_inches='tight')
""")
md("""
**Insight 7.** Overage learners are concentrated in the Coast (Kwale, Kilifi, Tana River, Lamu), the north-east and north (Garissa, Mandera, Turkana, Wajir) and parts of western and Nyanza (Busia, Homa Bay, Siaya, Migori). In Garissa, 39% of candidates are 18 or older, compared with about 1% in Nyeri. On age mix alone, Garissa's modelled English rate is 37% against 58% in Nyeri: a 21-point gap before any differences in teaching or poverty are counted.
""")

md("### 6.2 Growth, private schooling and overage")
code("""
corr_vars = ['pct_16_plus','pct_18_plus','growth_pct','private_pct','girls_per_100_boys','learners_per_centre']
cm = c[corr_vars].corr(method='spearman').round(2)
cm
""")
code("""
fig, ax = plt.subplots(figsize=(7.5, 5))
ax.scatter(c.pct_18_plus, c.growth_pct, s=np.sqrt(c.n) * 1.4, color=BLUE, alpha=0.75, edgecolor='white', linewidth=1.5)
for _, r in c.iterrows():
    if r.growth_pct > 15 or r.pct_18_plus > 15 or r.growth_pct < -2:
        ax.annotate(r.county, (r.pct_18_plus, r.growth_pct), xytext=(5, 3), textcoords='offset points', fontsize=8.5)
ax.axhline(100 * (1202720 / 1130587 - 1), color='#191919', lw=1, ls='--')
ax.set_xlabel('% of candidates aged 18+ (2026)'); ax.set_ylabel('Change in candidates, 2025 to 2026 (%)')
ax.set_title('Fast-growing counties are also the ones with the most overage learners')
fig.tight_layout(); fig.savefig(FIG/'06_growth_vs_overage.png', bbox_inches='tight')
""")
md("""
**Insight 8.** Counties with more overage learners also grew fastest (Spearman ρ = 0.53 between the share aged 18+ and growth). Kilifi's candidates rose 36% in one year, and Garissa, Lamu, Mandera and Wajir rose 17–31%. So the counties with the greatest learning need are also adding learners fastest, which strains classrooms, teachers and senior-school places.

**Insight 9.** Private schooling is not mainly a wealth story at county level. Garissa (46%) and Turkana (34%) have private shares close to Nairobi's (35%). This probably reflects faith-based, community and low-cost private schools filling gaps in public provision. Those schools need to be part of any intervention plan.
""")

md("## 7. Clustering counties into intervention groups")
code("""
feats = ['pct_16_plus','pct_18_plus','growth_pct','private_pct','girls_per_100_boys']
X = StandardScaler().fit_transform(c[feats])
scores = {k: silhouette_score(X, KMeans(k, n_init=20, random_state=42).fit_predict(X)) for k in range(2, 7)}
print({k: round(v, 3) for k, v in scores.items()})
""")
md("""k = 2 scores best but only separates the most extreme counties from the rest. I use k = 4 because the groups are easier to act on. Its silhouette (~0.28) shows the groups overlap, so treat them as broad types, not sharp categories.""")
code("""
K = 4
km = KMeans(K, n_init=50, random_state=42).fit(X)
c['cluster'] = km.labels_
prof = c.groupby('cluster')[feats + ['est_english','est_maths']].mean().round(1)
prof['counties'] = c.groupby('cluster').county.apply(lambda s: ', '.join(sorted(s)))
prof.sort_values('pct_16_plus')
""")
code("""
# Name clusters by their profile so labels are stable across runs
order = prof.sort_values('pct_16_plus').index.tolist()
def label(i):
    r = prof.loc[i]
    if r.girls_per_100_boys < 90: return 'A. Arid north: highest overage, fewest girls, high private share'
    if r.pct_16_plus > 55: return 'B. Coast and Wajir: high overage, fastest growth'
    if r.pct_16_plus < 35: return 'D. Mostly on-age cohorts (central, urban, south Rift)'
    return 'C. Moderate overage (western, Nyanza, north Rift, lower eastern)'
c['group'] = c.cluster.map({i: label(i) for i in order})
c.groupby('group').agg(counties=('county', lambda s: ', '.join(sorted(s))), learners=('n','sum'),
                       pct_16_plus=('pct_16_plus','mean'), est_english=('est_english','mean')).round(1)
""")

md("## 8. A county priority index")
md("""
The index combines four standardised signals, each scaled 0–1 across counties:

| Signal | Why it matters | Weight |
|---|---|---|
| Modelled English + Maths shortfall | expected learning need | 0.40 |
| Share aged 18+ | learners at highest risk, and with the least time left in school | 0.25 |
| Growth in candidates | pressure on capacity | 0.20 |
| Girls' participation gap | equity in access | 0.15 |

The weights are a judgement call; the sensitivity check below shows how stable the top of the ranking is.
""")
code("""
def mm(s): return (s - s.min()) / (s.max() - s.min())
c['sig_need']   = mm(-(c.est_english + c.est_maths))
c['sig_18']     = mm(c.pct_18_plus)
c['sig_growth'] = mm(c.growth_pct)
c['sig_girls']  = mm((100 - c.girls_per_100_boys).clip(lower=0))
W = dict(sig_need=.40, sig_18=.25, sig_growth=.20, sig_girls=.15)
c['priority_index'] = sum(c[k] * v for k, v in W.items())
c['rank'] = c.priority_index.rank(ascending=False).astype(int)

# sensitivity: 1,000 random weightings drawn from a Dirichlet around the base weights
rng = np.random.default_rng(1)
S = np.stack([c[list(W)].values @ rng.dirichlet(np.array(list(W.values())) * 20) for _ in range(1000)])
ranks = (-S).argsort(1).argsort(1) + 1
c['top10_share'] = (ranks <= 10).mean(0).round(2)
pri = c.sort_values('rank')[['rank','county','priority_index','top10_share','pct_18_plus','growth_pct','girls_per_100_boys','est_english','est_maths','group']]
pri.head(12).round(2)
""")
code("""
t = pri.head(15).iloc[::-1]
fig, ax = plt.subplots(figsize=(8, 6))
ax.barh(t.county, t.priority_index, color=BLUE, height=0.65)
for i, (v, s) in enumerate(zip(t.priority_index, t.top10_share)):
    ax.text(v + 0.01, i, f'{v:.2f}   (top 10 in {s:.0%} of weightings)', va='center', fontsize=8.5, color='#444')
ax.set_xlim(0, 1.05); ax.set_xlabel('Priority index (0–1)')
ax.set_title('Fifteen counties to target first', loc='left')
fig.tight_layout(); fig.savefig(FIG/'07_priority_index.png', bbox_inches='tight')
pri.to_csv(OUT/'county_priority_index.csv', index=False)
c.to_csv(OUT/'county_features.csv', index=False)
""")

md("## 9. Learners with disabilities")
code("""
d = disab.set_index('learning_area')[['hearing_impairment_pct','low_vision_pct','physical_disability_pct','visual_impairment_pct','total_pct']]
d['all_learners_pct'] = perf[perf.year == 2026].set_index('learning_area').meeting_or_above_pct
d['gap_vs_all'] = d.total_pct - d.all_learners_pct
d.round(1)
""")
md("""
**Insight 10.** Learners with disabilities trail the national rate by 13–25 points in every learning area. Deaf learners (hearing impairment) do worst in the language-heavy subjects: 13% meet expectations in English and 11% in CRE. Kenyan Sign Language results look very weak: 10% met expectations in 2026, and 36% were below expectations. The 2025 comparison figure is unreliable because KNEC's printed total doesn't match its own counts.
""")

md("## 10. Limitations")
md("""
- **No county performance data.** County performance is modelled from age mix only. It will understate gaps where poverty, language or teacher shortages matter, and overstate them where overage learners do relatively well.
- **Ecological data.** All figures are aggregates, so nothing here proves that age *causes* lower scores.
- **Comparability between years.** The size of the Integrated Science and Maths shifts points to possible changes in the assessment itself.
- **Extraction.** The tables were read from KNEC's PDF and checked against the national totals. Known discrepancies are documented in `data/DATA_NOTES.txt`.

**Next steps:** request county-by-learning-area results from KNEC; join with KNBS poverty rates, TSC teacher-to-pupil ratios and the KIHBS; and, with school-level data, fit a multilevel model of learners within schools within counties.
""")

nb = nbf.v4.new_notebook(); nb.cells = cells
nb.metadata['kernelspec'] = {'name': 'python3', 'display_name': 'Python 3', 'language': 'python'}
nbf.write(nb, 'notebooks/kjsea_2026_analysis.ipynb')
print('written', len(cells), 'cells')
