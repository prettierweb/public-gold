# usage: python3 -I recount.py CSV ; independent recount. Input: LAHD notices.csv (last-modified 2026-12-23) or Controller sheet first.csv
import csv,sys,datetime as D,collections as C,statistics as S
T=[('2023-03-27',(1534,1747,2222,2888,3170)),('2023-10-01',(1777,2006,2544,3263,3600)),('2024-10-01',(1856,2081,2625,3335,3698)),
('2025-10-01',(1863,2085,2601,3298,3672)),('2026-05-21',(2079,2328,2903,3681,4098)),('2026-10-01',(2151,2402,2964,3760,4208))]
T=[(D.date.fromisoformat(a),b) for a,b in T]
def dt(s):
    for f in('%m-%d-%Y','%m/%d/%Y','%Y-%m-%d'):
        try:return D.datetime.strptime(s.strip()[:10],f).date()
        except ValueError:pass
def idx(d): return max(i for i,(a,_) in enumerate(T) if d>=a)
def L(i,b): t=T[i][1]; return t[b] if b<5 else t[4]*(1+.15*(b-4))
rows=[{(k or '').strip():(v or '').strip() if isinstance(v,str) else v for k,v in r.items()} for r in csv.DictReader(open(sys.argv[1],encoding='utf-8-sig',errors='replace'))]
print('rows',len(rows)); K=[];mis=C.Counter()
for r in rows:
    if 'Non-payment of rent' not in r['Cause']: continue
    d=dt(r['Notice Date'])
    if not d or not T[0][0]<=d<=D.date(2026,12,23): mis['date']+=1;continue
    try:a=float(r['Rent Owed'].replace('$','').replace(',',''))
    except: mis['noamt']+=1;continue
    if a<=0: mis['zero']+=1;continue
    if not r['Bedroom'].isdigit(): mis['nobr',d.year]+=1;continue
    b=int(r['Bedroom']);i=idx(d)
    K.append(dict(d=d,a=a,b=b,i=i,l=L(i,b),only=r['Cause']=='Non-payment of rent',t=r['Notice Type'],ad=r['Address'].upper(),apn=r['Apn'],rec=dt(r['Date Received'])))
print(mis)
def tab(n,R,k,u=lambda r:r['a']<=r['l']):
    c=C.Counter(k(r) for r in R);x=C.Counter(k(r) for r in R if u(r))
    print(n,{q:(x[q],c[q],round(100*x[q]/c[q],1)) for q in sorted(c)},'ALL',sum(x.values()),len(R),round(100*sum(x.values())/len(R),1))
Y=lambda r:r['d'].year
tab('main',K,Y); tab('strictly below',K,Y,lambda r:r['a']<r['l']); tab('only-cause',[r for r in K if r['only']],Y)
tab('to Apr 30 2026',[r for r in K if r['d']<=D.date(2026,4,30)],Y)
tab('by limit period',K,lambda r:r['i'])
tab('forgiving: under lowest limit within 1 bedroom smaller AND prior limit',K,Y,lambda r:r['a']<=L(max(r['i']-1,0),max(r['b']-1,0)))
tab('under studio limit',K,Y,lambda r:r['a']<=L(r['i'],0))
tab('under half',K,Y,lambda r:r['a']<=r['l']/2)
tab('type',K,lambda r:r['t'])
tab('category other cause',[r for r in K if not r['only']],Y)
tab('month',[r for r in K if r['d']>=D.date(2025,1,1)],lambda r:r['d'].strftime('%Y-%m'))
tab('month by RECEIVED 2025H2',[r for r in K if r['rec'] and D.date(2025,7,1)<=r['rec']<=D.date(2026,1,31)],lambda r:r['rec'].strftime('%Y-%m'))
tab('day Sep15-Oct31 2025, weekly',[r for r in K if D.date(2025,8,25)<=r['d']<=D.date(2025,11,15)],lambda r:r['d'].strftime('%G-W%V'))
tab('Oct 2025+ 10 Day',[r for r in K if r['t']=='10 Day'],Y)
u=[r for r in K if r['a']<=r['l'] and r['i']]
print('under now but over earlier limit',C.Counter(Y(r) for r in u if r['a']>L(r['i']-1,r['b'])))
