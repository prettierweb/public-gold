import csv,sys,json,datetime
from collections import Counter as C
I=sys.argv[1]
f=open(I+'/nation.csv',encoding='utf-8-sig',newline='');f.readline();R=list(csv.DictReader(f))
F={}
for o in(0,2000,4000,6000):
  for x in json.load(open(f'{I}/nc_{o}.json'))['features']: F[x['attributes']['NID_ID']]=x['attributes']
y=lambda t:datetime.datetime.fromtimestamp(t/1000,datetime.timezone.utc).year if isinstance(t,(int,float)) else t
K=[(r,F[r['Federal ID']]) for r in R if r['State']=='North Carolina' and r['EAP Prepared']=='No' and r['Hazard Potential Classification']=='High' and r['Condition Assessment'] in('Poor','Unsatisfactory')]
k=[(r,a) for r,a in K if a['EAP']=='No' and a['DAM_STATUS']=='IMPOUNDING' and a['DAM_HAZARD_POTENTIAL_DESCRIPTI']=='High' and a['CONDITION_ASSESSMENT'] in('Poor','Unsatisfactory')]
print(len(k),'owner',C(r['Primary Owner Type'] for r,a in k),'state reg',C(r['State Regulated Dam'] for r,a in k),'sectag',C(r['Built Under the Authority of the Secretary of Agriculture'] for r,a in k))
print('last insp',sorted(C(y(a['LAST_INSPECTION_DATE']) for r,a in k).items(),key=str));print('hazard yr',sorted(C(y(a['HAZARD_DATE']) for r,a in k).items(),key=str))
print('EAP_DATE present on No',sum(bool(a['EAP_DATE']) for r,a in k),'NOD',C((bool(a['NOD_DATE']),a['NOD_RESOLVED']) for r,a in k),'DSO',C((bool(a['DSO_DATE']),a['DSO_RESOLVED']) for r,a in k))
