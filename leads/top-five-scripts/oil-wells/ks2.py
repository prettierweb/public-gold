"""Second Kansas match: allows leading zeros/punctuation differences and matches lease letters + number tokens; also reports lease-level cover.
usage: python3 -I ks2.py REPORT.txt PLUGGED.csv"""
import sys,re,csv,collections,random
def lk(s): return re.sub(r'[^A-Z]','',s.upper())
def nm(s): return re.sub(r'(?<![0-9])0+','',re.sub(r'[^A-Z0-9]','',s.upper()))
P=[]
for r in csv.DictReader(open(sys.argv[2])):
    if r['state'].strip()=='KS' and r['Program']=='State':P.append((nm(r['county']),r['name'].strip()))
cur=None;inv=[]
for l in open(sys.argv[1]):
    m=re.search(r'Priority\s+(1A|1B|1C|2)\s+Wells',l)
    if m:cur=m[1];continue
    if cur and re.match(r'^\s*[1-4]\s',l):
        c=re.split(r'\s{2,}',l.strip());inv.append((cur,nm(c[1]),c[2],c[3]))
def full(c,s): return c+'|'+''.join(sorted(nm(s)))
I=collections.defaultdict(list)
for i in inv:I[full(i[1],i[2]+i[3])].append(i[0])
pc=collections.Counter(full(c,s) for c,s in P);hit=collections.Counter()
for k,n in pc.items():
    if len(set(I.get(k,[])))==1: hit[I[k][0]]+=min(n,len(I[k]))
N=collections.Counter(i[0] for i in inv);print({c:(N[c],hit[c],round(100*hit[c]/N[c],1)) for c in sorted(N)},'matched',sum(hit.values()),'of',len(P))
L={(i[1],lk(i[2])) for i in inv};print('plugged wells whose county+lease letters are on list:',sum((c,lk(s)) in L or (c,lk(re.sub(r'\s+\S+$','',s))) in L for c,s in P))
random.seed(1);print(random.sample([p for p in P if full(*p) not in I],14))
