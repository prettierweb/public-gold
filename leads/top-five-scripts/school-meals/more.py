import sys;sys.path.insert(0,'.')
from ref import *
S={r['CEID']:r for r in load('elig.xlsx',0,'TypeOfOrg')}
print(next(iter(S.values())))
for i in('00531','01028','01151'):print(S.get(i))
for r in S.values():
    if any(x in r.get('CEName','') for x in('ALIEF','AMARILLO','CROWLEY','SHELDON','JARRELL','HURST')):print(r)
I=[r for r in rows if r['pr'] in('Pricing','Reduced Charge Waived') and r['cepf']!='Y']
for r in I:
    if r['ce'][:5] in('SHELD','HURST','JARRE','ALIEF')and int(r['k'][1])%4==1:print(r['ce'],r['s'],r['isp'],{x:y for x,y in O[r['k']].items() if 'isp' in x or 'pricing' in x or 'cep' in x})
print('bkfst free',sum(O[r['k']].get('breakfastpricing')=='Non-Pricing - Universal Free' for r in I))
Q=[r for r in I if not r['cur'] and r['L'] and r['free']<.995]
G=[r for r in Q if not(r['fe'] and r['isp']>r['fe']+.5) or r['s'].endswith('XX')]
T=[r for r in Q if r['ce'].split()[0] not in('SHELDON','JARRELL','HURST-EULESS-BEDFORD')]
show('138',Q);show('minus three districts',T);show('strict',G)
print('margin <65',sum(r['isp']<65 for r in Q), 'strict',sum(r['isp']<65 for r in G))
for L in(Q,T,G):t=sum(r['L'] for r in L);print([round(sum(f(r) for r in L)/t,3) for f in(lambda r:r['L']*r['free'],lambda r:r['red'],lambda r:r['paid'])],sum(r['paid'] for r in L),t)
print([ (r['s'],r['e'],r['isp'],r['fe'],C[r['k']][0]['enrollmentqty']) for r in Q if r['ce']=='HUMBLE ISD'])
print(len({r['k'][0] for r in rows}),Counter(r['ce'] for r in G))
