import json,csv,sys,datetime
from collections import Counter as C
I=sys.argv[1]
f=open(I+'/nation.csv',encoding='utf-8-sig',newline='');print(f.readline().strip());R=list(csv.DictReader(f))
P=[r for r in R if r['Hazard Potential Classification']=='High' and r['Condition Assessment'] in('Poor','Unsatisfactory')]
print(len(R),len(P),C(r['EAP Prepared'] for r in P),'dup fedid',len(P)-len({r['Federal ID'] for r in P}))
N=[r for r in P if r['EAP Prepared']=='No']
print('by state',C(r['State'] for r in N).most_common(12), len({r['State'] for r in N}))
print('No with EAP revision date',sum(bool(r['EAP Last Revision Date'].strip()) for r in N))
print([k for k in R[0] if 'EAP' in k or 'Operational' in k or 'Updated' in k])
for s in['North Carolina','New Mexico','Texas','South Carolina']:
  q=[r for r in N if r['State']==s];print(s,'updated',C(r['Data Last Updated'][:7] for r in q).most_common(6),C(r['Operational Status'] for r in q).most_common(6),C(r['Enforcement Pending/Ongoing'] if 'Enforcement Pending/Ongoing' in r else '' for r in q))
S=[]
for o in(0,2000,4000,6000): S+=[x['attributes'] for x in json.load(open(f'{I}/nc_{o}.json'))['features']]
print('state rows',len(S),'uniq NID_ID',len({s['NID_ID'] for s in S if s['NID_ID']}), 'keys',list(S[0]))
byf={};bys={}
for s in S:
  if s['NID_ID']: byf.setdefault(s['NID_ID'],[]).append(s)
  if s['STATE_ID']: bys.setdefault(s['STATE_ID'],[]).append(s)
d=lambda t:datetime.datetime.fromtimestamp(t/1000,datetime.timezone.utc).date().isoformat() if isinstance(t,(int,float)) else t
for w in('No','Yes'):
  t=C();
  for r in P:
    if r['State']!='North Carolina' or r['EAP Prepared']!=w: continue
    a=byf.get(r['Federal ID'],[]);b=bys.get(r['State or Federal Agency ID'],[])
    if len(a)!=1 or len(b)!=1 or a[0] is not b[0]: print('ID ODDITY',w,r['Dam Name'],r['Federal ID'],r['State or Federal Agency ID'],[(x['Dam_Name'],x['NID_ID'],x['STATE_ID'],x['EAP'],x['DAM_STATUS'])for x in a+b])
    m=(a or b)
    if not m: t['nomatch']+=1;continue
    m=m[0]; t[(m['EAP'],m['DAM_STATUS'],m['DAM_HAZARD_POTENTIAL_DESCRIPTI'],m['CONDITION_ASSESSMENT'])]+=1
    if w=='No' and m['EAP']!='No': print(r['Dam Name'],r['Federal ID'],m['EAP'],d(m['EAP_DATE']),m['DAM_STATUS'],r['Data Last Updated'])
  print(w,sum(t.values()));[print('  ',v,k) for k,v in t.most_common()]
Q=[s for s in S if s['DAM_HAZARD_POTENTIAL_DESCRIPTI']=='High' and s['CONDITION_ASSESSMENT'] in('Poor','Unsatisfactory') and s['DAM_STATUS']=='IMPOUNDING']
print('state only',C(s['EAP'] for s in Q));print('statuses',C(s['DAM_STATUS'] for s in S))
print('sectag No',C(r['Built Under the Authority of the Secretary of Agriculture'] for r in N))
print([(r['Dam Name'],r['Federal ID'],r['EAP Prepared'],r['EAP Last Revision Date'],r['Data Last Updated']) for r in R if r['State']=='Rhode Island' and 'andy' in r['Dam Name']])
print('No + EAP date:');[print('  ',r['State'],r['Dam Name'],r['Federal ID'],r['EAP Last Revision Date']) for r in N if r['EAP Last Revision Date'].strip()]
T=[r for r in N if r['Built Under the Authority of the Secretary of Agriculture']!='Yes' and r['State Regulated Dam']=='Yes' and r['Primary Owner Type']!='Federal'];print('upper bound',len(T))
