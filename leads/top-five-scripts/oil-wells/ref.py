"""Referee check, written fresh. Inputs: DIG=oil-wells-dig/data (plugged_202609.csv Interior layer Sept 2026, usgs2022.bin USGS 2022 list,
blocks_*.csv 2020 census blocks), BL=oil-wells-blind/data/ca_rank_g.json (CalGEM Feb 2023 tiers).
Within-state: share of plugged vs. not plugged wells with >=100 homes within 1 km. Ranges resample 10 km clusters.
usage: python3 -I ref.py DIG BL LIB"""
import sys;DIG,BL,LIB=sys.argv[1:4];sys.path.insert(0,LIB)
import csv,glob,json,re,numpy as np
from scipy.spatial import cKDTree
R=6371.0088;rng=np.random.default_rng(7)
def xyz(la,lo):
    la,lo=np.radians(la),np.radians(lo);return R*np.c_[np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)]
B=np.array([[float(z) for z in r[1:5]] for f in glob.glob(DIG+'/blocks_*.csv') for r in csv.reader(open(f))]);T=cKDTree(xyz(B[:,2],B[:,3]))
homes=lambda la,lo,r=1.:np.array([B[i,1].sum() for i in T.query_ball_point(xyz(la,lo),r)])
FULL=dict(TX='Texas',PA='Pennsylvania',OH='Ohio',KY='Kentucky',LA='Louisiana',WY='Wyoming',OK='Oklahoma',MI='Michigan',CO='Colorado',CA='California',KS='Kansas',IL='Illinois',IN='Indiana',NE='Nebraska',WV='West Virginia',NM='New Mexico',MT='Montana',AR='Arkansas')
def k(s):
    d=re.sub(r'\D','',s.split('.')[0]);d='0'+d if len(d) in(9,11,13) else d;return d[:10] if len(d) in(10,12,14) else None
def f(x):
    try:return float(x)
    except:return np.nan
P={};O={}
for r in csv.DictReader(open(DIG+'/plugged_202609.csv')):
    if r['Program']=='State' and np.isfinite(f(r['y'])) and f(r['y'])>18: P.setdefault(r['state'].strip(),[]).append((k(r['us_well_id']),f(r['y']),f(r['x'])))
for r in csv.DictReader(open(DIG+'/usgs2022.bin',encoding='utf-8-sig')): O.setdefault(r['State'],[]).append((k(r['Well identifier']),f(r['Latitude']),f(r['Longitude'])))
def ci(h,isp,g):
    G,ix=np.unique(g,axis=0,return_inverse=True);ix=ix.ravel();n=len(G);a=np.bincount(ix,isp*h,n);b=np.bincount(ix,isp*1.,n);c=np.bincount(ix,(~isp)*h,n);d=np.bincount(ix,(~isp)*1.,n);o=[]
    for _ in range(2000):
        w=np.bincount(rng.integers(0,n,n),minlength=n)
        if (w*b).sum() and (w*d).sum(): o.append((w*a).sum()/(w*b).sum()-(w*c).sum()/(w*d).sum())
    return np.round(100*np.percentile(o,[2.5,97.5]),1)
tot=[0,0,0.,0.];mh=[0,0]
print('state | on 2022 list and plugged n, %100+homes | on list not plugged n, % | diff 95% | plugged NOT on 2022 list n, %100+')
for s,F in FULL.items():
    p=[x for x in P[s]];o=[x for x in O[F]];pla=np.array([x[1] for x in p]);plo=np.array([x[2] for x in p]);ola=np.array([x[1] for x in o]);olo=np.array([x[2] for x in o])
    ids={x[0] for x in p if x[0]};d=cKDTree(xyz(pla,plo)).query(xyz(ola,olo))[0];isp=np.array([x[0] in ids if x[0] else False for x in o])|(d<.03)
    oid={x[0] for x in o if x[0]};d2=cKDTree(xyz(ola,olo)).query(xyz(pla,plo))[0];new=~(np.array([x[0] in oid if x[0] else False for x in p])|(d2<.03))
    h=homes(ola,olo)>=100;hn=homes(pla,plo)>=100;g=np.c_[np.floor(ola/.09),np.floor(olo/.11)]
    print(s,int(isp.sum()),round(100*h[isp].mean(),1),'|',int((~isp).sum()),round(100*h[~isp].mean(),1),'|',ci(h,isp,g),'|',int(new.sum()),round(100*hn[new].mean(),1) if new.any() else '-','| all plugged',len(p),round(100*hn.mean(),1))
    n=isp.sum();
    if s!='CA': tot[0]+=n;tot[1]+=h[isp].sum();tot[2]+=n*h[~isp].mean()
print('all but CA: matched plugged',tot[0],'100+ homes %',round(100*tot[1]/tot[0],2),'expected from same-state unplugged %',round(100*tot[2]/tot[0],2))
J=json.load(open(BL+'/ca_rank_g.json'))['features'];ids={x[0] for x in P['CA']}
J=[j for j in J if j.get('geometry') and isinstance(j['geometry'].get('x'),(int,float))]
t=np.array([str(j['attributes']['S_2_Well_Tier']) for j in J]);isp=np.array([str(j['attributes']['API'])[:10] in ids for j in J])
print('CA tiers all plugged',len(ids),{a:(int((t==a).sum()),int((isp&(t==a)).sum())) for a in sorted(set(t))})
ok=np.isin(t,list('12345'));top=np.isin(t,['1','2']);x=np.array([j['geometry']['x'] for j in J]);y=np.array([j['geometry']['y'] for j in J])
g=np.c_[np.floor(y/.09),np.floor(x/.11)]
print('CA top-two-tier share: plugged',round(100*top[ok&isp].mean(),1),'not plugged',round(100*top[ok&~isp].mean(),1),'diff 95%',ci(top[ok],isp[ok],g[ok]))
