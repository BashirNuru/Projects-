"""Build the clean CSVs from the IB May 2026 Final Statistical Bulletin.

The bulletin PDF has no text layer. Headline tables were transcribed from the page
images; the subject and country tables were OCR'd (ocr_tables.py) and corrected here.
Usage: python src/build_data.py <folder holding subj_raw.csv and country_raw.csv>
"""
import sys, pathlib, numpy as np, pandas as pd
raw = pathlib.Path(sys.argv[1]); out = pathlib.Path(__file__).resolve().parents[1] / "data"
Y = [2022, 2023, 2024, 2025, 2026]

annual = {
 "DP": dict(schools=[2928,3040,3176,3240,3292], registered=[107804,110663,116449,122740,131547],
   final_year=[88766,91442,96726,102242,105406], per_school=[30.3,30.1,30.5,31.6,32.0],
   pass_rate=[86.1,80.0,80.5,81.9,83.1], mean_grade=[5.1,4.8,4.9,4.9,4.9],
   standard_award=[58.5,53.2,53.4,54.5,56.0], bilingual_award=[27.6,26.8,27.1,27.4,27.0],
   anticipated=[19024,19188,19691,20448,26110], main_category=[87725,90373,94486,99967,103029], retake=[1055,1102,2272,2325,2408]),
 "CP": dict(schools=[236,252,281,311,335], registered=[5668,5943,7722,8328,10214],
   final_year=[4894,4786,6429,6936,7906], per_school=[20.7,19.0,22.9,22.3,23.6],
   pass_rate=[81.4,75.2,74.9,76.2,78.8], mean_grade=[4.1,3.8,3.7,3.7,3.8],
   standard_award=[70.8,66.7,65.2,70.3,77.2], bilingual_award=[10.6,8.5,9.8,5.9,1.6],
   anticipated=[774,1155,1291,1390,2302], main_category=[4890,4780,6420,6932,7903], retake=[4,8,11,6,9])}
a = pd.concat([pd.DataFrame(dict(programme=p, year=Y, **v)) for p, v in annual.items()])
a.insert(0, "key", a.programme + "-" + a.year.astype(str)); a.to_csv(out/"programme_annual.csv", index=False)

pd.DataFrame(dict(year=Y, schools=[3090,3189,3323,3400,3442], students=[173880,179922,192866,202102,209606],
  students_per_school=[56.3,56.4,58.0,59.4,60.9], dp_students=annual["DP"]["registered"], cp_students=annual["CP"]["registered"],
  course_students=[60408,63316,68695,71034,67845])).to_csv(out/"overall_annual.csv", index=False)

pd.DataFrame(dict(year=Y, mean_total_points=[32.0,30.2,30.3,30.6,30.9], mean_points_awarded_only=[33.8,32.7,32.7,32.8,33.0],
  pts_0_23=[10.9,16.1,15.5,14.5,13.4], pts_24_29=[23.1,28.3,28.8,27.7,27.3], pts_30_34=[27.8,26.9,26.9,27.6,27.6],
  pts_35_39=[23.5,19.8,19.5,20.4,21.1], pts_40_45=[14.7,8.9,9.3,9.8,10.7],
  core_0=[17.6,22.1,19.6,17.8,14.7], core_1=[24.7,26.7,25.2,24.6,24.4], core_2=[44.6,41.4,43.8,45.3,48.2], core_3=[13.1,9.7,11.4,12.2,12.7],
  mean_core_points=[1.5,1.4,1.5,1.5,1.6], diplomas_IBAEM=[29537,29346,32747,35526,37247], diplomas_IBA=[29499,26464,26741,28002,29379],
  diplomas_IBAP=[17424,17356,18402,20190,20929])).to_csv(out/"dp_points_annual.csv", index=False)

ee = [("Studies in language and literature",3033,6022,8530,3392,118,152,21247),("Language acquisition",705,1503,2762,1171,9,20,6170),
 ("Individuals and societies",4754,13519,18908,8464,318,288,46251),("Sciences",2063,6622,7705,1811,52,85,18338),
 ("Mathematics",458,1304,1454,318,6,23,3563),("The arts",915,1648,2457,965,64,63,6112),("Interdisciplinary",207,616,1005,395,25,15,2263)]
G = list("ABCDEN")
e = pd.DataFrame(ee, columns=["subject_group"]+G+["total"]); e.to_csv(out/"dp_extended_essay_2026.csv", index=False)
assert (e[G].sum(axis=1) == e.total).all() and e.total.sum() == 103944
c = pd.DataFrame([("DP","DP Extended Essay",12135,31234,42821,16516,592,646,103944),("DP","DP Theory of Knowledge",9956,43085,44088,6868,96,680,104773),
 ("CP","CP Reflective Project",676,2063,3344,1462,170,192,7907)], columns=["programme","component"]+G+["total"])
assert (c[G].sum(axis=1) == c.total).all()
for g in G: c["pct_"+g] = (100*c[g]/c.total).round(1)
c["pct_AB"] = (100*(c.A+c.B)/c.total).round(1); c.to_csv(out/"core_grades_2026.csv", index=False)

prof = [("Schools","IB Africa, Europe and Middle East",36.5,24.5),("Schools","IB Americas",44.3,60.0),("Schools","IB Asia-Pacific",19.1,15.5),
 ("Students","IB Africa, Europe and Middle East",32.8,12.5),("Students","IB Americas",49.3,83.4),("Students","IB Asia-Pacific",17.9,4.1),
 ("Legal status","State schools",39.6,59.7),("Legal status","Private schools",60.4,40.3),("Gender","Female",54.3,53.4),("Gender","Male",45.2,45.3),
 ("Category","Anticipated",19.8,22.5)]
pd.DataFrame(prof, columns=["dimension","group","dp_pct","cp_pct"]).to_csv(out/"profile_2026.csv", index=False)
pd.DataFrame([("Students",131547,10214),("Student subjects",634839,22838),("Subjects",218,74),("Countries",151,43),("Schools",3292,335),
 ("First languages",181,103),("First nationalities",210,128)], columns=["measure","dp","cp"]).to_csv(out/"scale_2026.csv", index=False)
pd.DataFrame(dict(cohort_size=["<=10","11-20","21-40","41-60","61-80","81-100","101-200",">200"],y2022=[459,512,738,405,286,211,369,110],
 y2023=[465,548,771,422,304,178,385,116],y2024=[491,526,812,444,318,214,379,139],y2025=[495,532,808,463,316,214,423,149],
 y2026=[508,491,834,487,306,229,429,158])).to_csv(out/"schools_by_cohort_size.csv", index=False)
pd.DataFrame(dict(year=Y,schools_IBAEM=[1116,1169,1231,1287,1303],schools_IBA=[1428,1434,1477,1482,1499],schools_IBAP=[546,586,615,631,640],
 students_IBAEM=[42086,43513,47387,49850,51403],students_IBA=[110157,114123,121874,126676,131627],students_IBAP=[21637,22286,23605,25576,26576])).to_csv(out/"regions_annual.csv", index=False)

# --- subjects: corrections read from the page images (OCR reads some 5s as 9s)
s = pd.read_csv(raw/"subj_raw.csv").drop(columns=["y","s","m","bad"])
s["subject"] = s.subject.replace({"FILIPINALIT SL":"FILIPIN A LIT SL","INDONES ALAL HL":"INDONES A LAL HL","INDONES ALAL SL":"INDONES A LAL SL","SHONAA: LITERATURE SL":"SHONA A: LITERATURE SL"})
for n, col, v in [("BOSNIAN A: LITERATURE HL","mean_grade",5.2),("DANISH A: LITERATURE HL","mean_grade",5.3),("ENGLISH A: LANGUAGE AND LITERATURE SL","mean_grade",5.0),
 ("FILIPIN A LIT SL","mean_grade",5.2),("FINNISH A: LITERATURE SL","mean_grade",5.0),("ITALIAN A: LANGUAGE AND LITERATURE HL","mean_grade",5.2),
 ("NORWEGIAN A: LITERATURE HL","mean_grade",5.4),("PORTUGUESE A: LITERATURE SL","mean_grade",5.2),("RUSSIAN A: LANGUAGE AND LITERATURE HL","pct_7",5.2),
 ("FINNISH B HL","pct_6",57.7),("GERMAN B HL","mean_grade",5.5),("INDONESIAN B HL","mean_grade",5.7),("PORTUGUESE B SL","mean_grade",5.5),
 ("RUSSIAN B SL","pct_7",53.5),("SPORTS EX SCI SL","pct_N",5.3),("MATH APPS HL","students",8512)]:
    assert (s.subject == n).sum() == 1, n; s.loc[s.subject == n, col] = v
P = ["pct_N"]+[f"pct_{i}" for i in range(1,8)]
s["students"] = s.students.astype(int); s["level"] = s.subject.str[-2:]
s = s[["bulletin_page","subject_group","subject","level","students","mean_grade"]+P] if "bulletin_page" in s else s.rename(columns={"page":"bulletin_page"})[["bulletin_page","subject_group","subject","level","students","mean_grade"]+P]
g = s[P].fillna(0); assert ((g.sum(axis=1)-100).abs() < .45).all()
q = g.iloc[:,1:]; assert (((q*np.arange(1,8)).sum(axis=1)/q.sum(axis=1)-s.mean_grade).abs() < .076).all()
printed = pd.Series({"Studies in language and literature":155711,"Language acquisition":117305,"Individuals and societies":184716,"Sciences":150256,"Mathematics":122404,"The arts":28235,"Interdisciplinary":25753})
gap = printed - s.groupby("subject_group").students.sum(); print("Printed group total minus listed subjects:\n", gap)
assert (gap[["Individuals and societies","Sciences","Mathematics","The arts","Interdisciplinary"]] == 0).all()
s.to_csv(out/"subjects_2026_all_students.csv", index=False)
pd.DataFrame([("Studies in language and literature",155711,4.9,2.2,0.0,1.0,7.4,24.6,35.5,24.0,5.2),("Language acquisition",117305,5.2,1.5,.1,1.4,7.4,18.2,27.6,30.8,13.0),
 ("Individuals and societies",184716,4.8,2.4,.3,3.6,9.9,23.5,29.9,22.9,7.5),("Sciences",150256,4.6,2.0,1.1,6.1,18.4,22.9,21.5,17.5,10.6),
 ("Mathematics",122404,4.4,2.2,2.2,8.9,16.6,24.0,22.2,15.2,8.8),("The arts",28235,4.3,3.8,.4,4.0,20.2,30.2,24.3,13.0,4.1),
 ("Interdisciplinary",25753,4.4,2.8,.9,6.6,19.8,24.7,24.6,15.3,5.3)],columns=["subject_group","students","mean_grade"]+P).to_csv(out/"subject_groups_2026_all_students.csv", index=False)

k = pd.read_csv(raw/"country_raw.csv")
k["country"] = k.country.replace({"FlJI":"FIJI","CURACAO":"CURAÇAO","COTE D'IVOIRE":"CÔTE D'IVOIRE","TURKIYE":"TÜRKIYE"})
k["suppressed"] = k.students.str.contains("<")
k["students"] = pd.to_numeric(k.students.str.replace(",","").where(~k.suppressed)).astype("Int64")
k.loc[k.country == "CZECHIA","students"] = 562
print("Region total minus listed countries:\n", pd.Series({"IB Africa, Europe and Middle East":51403,"IB Americas":131627,"IB Asia-Pacific":26576})-k.groupby("region").students.sum(), k.groupby("region").suppressed.sum())
assert len(k) == 152
k.to_csv(out/"countries_2026_all_students.csv", index=False)

# --- internal consistency of the headline tables
assert ((a.standard_award+a.bilingual_award-a.pass_rate).abs() < .16).all()
assert ((a.final_year/a.schools-a.per_school).abs() < .06).all()
assert (a.anticipated+a.main_category+a.retake == a.registered).all()
print("All checks passed", len(s), "subjects", len(k), "countries")
