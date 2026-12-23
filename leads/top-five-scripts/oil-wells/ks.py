"""Rough Kansas check: match KCC's published well-by-priority inventory (report year given) to Interior's Kansas plugged wells by
county + lease + well number, unique keys only. usage: python3 -I ks.py REPORT.txt PLUGGED.csv"""
import sys,re,csv,collections
n=lambda s:re.sub(r'[^A-Z0-9]','',s.upper().replace('‐','-').replace('#',''))
pl=collections.Counter(n(r['county'])+n(r['name']) for r in csv.DictReader(open(sys.argv[2])) if r['state'].strip()=='KS' and r['Program']=='State')
cur=None;inv=[];bad=0
for l in open(sys.argv[1]):
    m=re.search(r'Priority\s+(1A|1B|1C|2|IA|IB|IC|II)\s+Wells',l,re.I)
    if m: cur={'IA':'1A','IB':'1B','IC':'1C','II':'2'}.get(m[1].upper(),m[1].upper());continue
    c=[x for x in re.split(r'\s{2,}',l.strip()) if x]
    if cur and re.match(r'^[1-4]\s',l.strip()) :
        if len(c)>=4: inv.append((cur,n(c[1])+n(c[2])+n(c[3]),n(c[1])))
        else: bad+=1
print('inventory',len(inv),'unparsed',bad,collections.Counter(x[0] for x in inv))
k=collections.Counter(x[1] for x in inv);hit=collections.Counter();N=collections.Counter()
for c,q,_ in inv:
    N[c]+=1
    if k[q]==1 and pl.get(q)==1: hit[c]+=1
print('unique plugged keys',sum(v==1 for v in pl.values()),'of',sum(pl.values()));print({c:(N[c],hit[c],round(100*hit[c]/N[c],1)) for c in sorted(N)},'matched',sum(hit.values()))
