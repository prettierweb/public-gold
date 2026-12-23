# usage: python3 -I drop.py notices.csv ; who drove the Oct 2025 drop: compare Jul-Sep and Oct-Dec 2025 by gap size, and big addresses
import sys,io,contextlib
src=open('recount.py').read()
with contextlib.redirect_stdout(io.StringIO()): exec(src)
A=[r for r in K if D.date(2025,7,1)<=r['d']<=D.date(2025,9,30)];B=[r for r in K if D.date(2025,10,1)<=r['d']<=D.date(2025,12,31)]
for n,X in(('Q3',A),('Q4',B)):
    b=C.Counter(min(int(r['a']/r['l']*10),20) for r in X);print(n,len(X),{k/10:round(100*b[k]/len(X),1) for k in sorted(b)})
    print(' by FY2025 limits held', sum(r['a']<=L(2,r['b']) for r in X)/len(X))
u=[r for r in K if r['a']<=r['l'] and r['d'].year>=2024]
c=C.Counter(r['ad'] for r in u);print('2024+ low',len(u),'addresses',len(c),'one-only',sum(v==1 for v in c.values()))
# 5+ bedroom assumption
print('5+BR low',sum(r['b']>4 for r in K if r['a']<=r['l']),'of',sum(r['b']>4 for r in K))
