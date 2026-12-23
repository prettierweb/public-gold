import csv,sys,json
from collections import Counter as C
I=sys.argv[1]
f=open(I+'/nation.csv',encoding='utf-8-sig',newline='');f.readline();R=list(csv.DictReader(f))
bad=lambda r:r['Hazard Potential Classification']=='High' and r['Condition Assessment'] in('Poor','Unsatisfactory')
M=[r for r in R if r['State']=='Maryland']
print('MD high all',C((r['EAP Prepared'],bool(r['EAP Last Revision Date'])) for r in M if r['Hazard Potential Classification']=='High'))
print('MD bad',C((r['EAP Prepared'],bool(r['EAP Last Revision Date']),r['Source Agency'],r['Data Last Updated']) for r in M if bad(r)))
print('all states, all high No with date',C(r['State'] for r in R if r['Hazard Potential Classification']=='High' and r['EAP Prepared']=='No' and r['EAP Last Revision Date']).most_common(8))
F={}
for o in(0,2000,4000,6000):
  for x in json.load(open(f'{I}/nc_{o}.json'))['features']: F[x['attributes']['NID_ID']]=x['attributes']
print('NC Yes/state No:')
for r in R:
  if r['State']=='North Carolina' and bad(r) and r['EAP Prepared']=='Yes' and F.get(r['Federal ID'],{'EAP':'nomatch'})['EAP'] in('No','nomatch'):
    print(r['Dam Name'],r['Federal ID'],'| src',r['Source Agency'],'| statereg',r['State Regulated Dam'],'| owner',r['Primary Owner Type'],'| fedreg',r.get('Federally Regulated Dam'),r.get('Federal Agency Involvement Regulatory','')[:60])
N=[r for r in R if bad(r) and r['EAP Prepared']=='No'];print('owner',C(r['Primary Owner Type'] for r in N),'source',C(r['Source Agency'] for r in N if r['State'] in('North Carolina','New Mexico','Texas','South Carolina','Maryland')))
