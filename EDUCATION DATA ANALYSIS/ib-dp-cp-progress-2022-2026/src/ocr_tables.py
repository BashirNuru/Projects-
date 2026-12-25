"""OCR of the subject and country tables. Needs tesseract; first run:\npdftoppm -r 300 -gray -f 20 -l 33 bulletin.pdf h\n"""
import cv2,pytesseract,re,numpy as np,pandas as pd
from pytesseract import Output
S=2480/824
def words(f,x0,x1,y0,y1,psm=6,num=False):
    im=cv2.imread(f,0)[int(y0*S):int(y1*S),int(x0*S):int(x1*S)]
    im=np.where(im>205,255,im).astype('uint8')
    im=cv2.copyMakeBorder(cv2.resize(im,None,fx=1.4,fy=1.4,interpolation=cv2.INTER_CUBIC),30,30,30,30,cv2.BORDER_CONSTANT,value=255)
    cfg=f'--psm {psm}'+(' -c tessedit_char_whitelist=0123456789.,<' if num else '')
    d=pytesseract.image_to_data(im,config=cfg,output_type=Output.DICT)
    o=[]
    for i,t in enumerate(d['text']):
        if t.strip(): o.append(((d['top'][i]+d['height'][i]/2-30)/1.4/S+y0,(d['left'][i]-30)/1.4/S+x0,t.strip()))
    return o
G=[(338,410),(410,457),(457,502),(502,544),(544,588),(588,626),(626,664),(664,703),(703,742),(742,782)]
T=[(20,411,1100,'Studies in language and literature'),(21,107,1090,'Studies in language and literature'),(22,107,1070,'Studies in language and literature'),(23,107,400,'Studies in language and literature'),
(24,106,144,'Language acquisition'),(24,343,587,'Language acquisition'),(25,106,840,'Language acquisition'),(26,106,540,'Individuals and societies'),(27,106,388,'Sciences'),(27,722,797,'Mathematics'),(28,106,313,'The arts'),(28,623,728,'Interdisciplinary')]
C=['students','mean_grade','pct_N']+[f'pct_{i}' for i in range(1,8)]
R=[]
for p,y0,y1,g in T:
    f=f'h-{p:02d}.pgm'
    st=words(f,340,408,y0,y1,num=True)
    if y1-y0<120: st=words(f,340,408,y0,y1,psm=11,num=True)
    if not st: print('EMPTY',p); continue
    ys=sorted(w[0] for w in st)
    rows=[dict(page=p-2,y=y,subject_group=g,subject=[]) for y in ys]
    near=lambda y:min(rows,key=lambda r:abs(r['y']-y))
    for w in st: near(w[0])['students']=w[2]
    for (a,b),c in list(zip(G,C))[1:]:
        for w in words(f,a+1,b-1,y0,y1,num=True):
            r=near(w[0]); r[c]=w[2] if abs(r['y']-w[0])<8 else r.get(c,'')
    for w in words(f,46,337,y0,y1):
        c=[r for r in rows if r['y']<=w[0]+8]; (c[-1] if c else rows[0])['subject'].append(w)
    for r in rows:
        ls={}
        for w in sorted(r['subject']): 
            k=next((k for k in ls if abs(k-w[0])<8),w[0]); ls.setdefault(k,[]).append(w)
        r['subject']=' '.join(w[2] for k in sorted(ls) for w in sorted(ls[k],key=lambda w:w[1]))
    R+=rows
d=pd.DataFrame(R)[['page','y','subject_group','subject']+C]
def n(x,c):
    if not isinstance(x,str): return np.nan
    x=x.replace(',','').strip('.')
    if c=='students': return float(x.replace('.','') or 'nan')
    if '.' not in x and len(x)>1: x=x[:-1]+'.'+x[-1]
    try:return float(x)
    except: return np.nan
for c in C: d[c]=d[c].map(lambda x:n(x,c))
g=d[C[2:]].fillna(0); d['s']=g.sum(axis=1)
w=np.arange(1,8); q=g.iloc[:,1:]
d['m']=(q*w).sum(axis=1)/q.sum(axis=1)
d['bad']=((d.s-100).abs()>.45)|((d.m-d.mean_grade).abs()>.075)|d.students.isna()
d.to_csv('subj_raw.csv',index=False)
print(len(d),d.bad.sum()); print(d.groupby('subject_group').students.agg(['sum','size']))
pd.set_option('display.width',250,'display.max_rows',400,'display.max_columns',30,'display.max_colwidth',50)
print(d[d.bad].drop(columns=['y','subject_group','bad']).to_string())
print('\n'.join(f'{i} {a} {int(b) if b==b else b}' for i,(a,b) in enumerate(zip(d.subject,d.students))))
# countries
K=[(32,46,303,305,396,170,765,'IB Americas'),(32,420,677,679,770,170,685,'IB Asia-Pacific'),(33,46,304,306,397,115,1031,'IB Africa, Europe and Middle East'),(33,422,678,680,771,115,1016,'IB Africa, Europe and Middle East')]
O=[]
for p,a,b,c,e,y0,y1,rg in K:
    f=f'h-{p:02d}.pgm'; nn=sorted(words(f,c+1,e,y0,y1,num=True)); nm=words(f,a,b,y0,y1)
    rows=[[y,t,[]] for y,_,t in nn]
    for w in nm:
        c2=[r for r in rows if r[0]<=w[0]+8]; (c2[-1] if c2 else rows[0])[2].append(w)
    for r in rows: O.append((rg,' '.join(w[2] for w in sorted(r[2],key=lambda w:(round(w[0]/9),w[1]))),r[1]))
c=pd.DataFrame(O,columns=['region','country','students']); c.to_csv('country_raw.csv',index=False)
c['v']=pd.to_numeric(c.students.str.replace('[,.]','',regex=True),errors='coerce')
print(c.groupby('region').v.agg(['sum','size'])); print('; '.join(f'{a}={b}' for a,b in zip(c.country,c.students)))
