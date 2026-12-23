"""Do repeat failures cluster behind shared upstream water suppliers?"""
import zipfile,csv,io,collections,pandas as pd,random
z=zipfile.ZipFile("data/raw/sdwa/SDWA_latest.zip"); csv.field_size_limit(10**9)
rd=lambda n: csv.DictReader(io.TextIOWrapper(z.open(n),encoding="latin1"))
S={r["PWSID"]:r for r in rd("SDWA_PUB_WATER_SYSTEMS.csv") if r["PWS_ACTIVITY_CODE"]=="A"}
CWS={p for p,r in S.items() if r["PWS_TYPE_CODE"]=="CWS"}
buy=collections.defaultdict(set)
for r in rd("SDWA_FACILITIES.csv"):
    s=r["SELLER_PWSID"].strip()
    if s and s!=r["PWSID"] and r["FACILITY_ACTIVITY_CODE"]=="A" and r["PWSID"] in CWS and s in S and r["AVAILABILITY_CODE"] in("P",""): buy[r["PWSID"]].add(s)
print("community systems buying water year round",len(buy))
d=pd.read_csv("data/clean/water_repeat.csv").set_index("pwsid"); dbp=d.rule.str.contains("Disinfection Byproducts|Disinfectants")
R={p for p in d.index if d.years[p]>=5 and dbp[p]}; print("repeat byproduct failures (5+ yrs)",len(R),"of them buyers",len(R&set(buy)))
src=collections.Counter(S[p]["PRIMARY_SOURCE_CODE"] for p in R); print("source type",src); print("all CWS source type",collections.Counter(S[p]["PRIMARY_SOURCE_CODE"] for p in CWS))
kids=collections.defaultdict(set)
for p,ss in buy.items():
    for s in ss: kids[s].add(p)
rows=[]
for s,k in kids.items():
    b=k&R
    if b: rows.append(dict(supplier=s,name=S[s]["PWS_NAME"],state=S[s]["PRIMACY_AGENCY_CODE"],buyers=len(k),failing=len(b),people=sum(int(S[p]["POPULATION_SERVED_COUNT"] or 0) for p in b),supplier_years=int(d.years.get(s,0)) if s in d.index else 0,supplier_repeat=s in R))
u=pd.DataFrame(rows).sort_values(["failing","people","supplier"],ascending=[False,False,True])
print("suppliers behind at least one",len(u)); print(u.head(25).to_string())
for k in(2,3,5):
    q=u[u.failing>=k]; cov=set().union(*[kids[s]&R for s in q.supplier]) if len(q) else set(); print(f"suppliers with {k}+ failing buyers: {len(q)}, covering {len(cov)} systems, {sum(int(S[p]['POPULATION_SERVED_COUNT'] or 0) for p in cov):,} people")
# chance test: shuffle failure among buyers within the same state
random.seed(1); by=collections.defaultdict(list)
for p in buy: by[S[p]["PRIMACY_AGENCY_CODE"]].append(p)
RB=R&set(buy); obs=sum(1 for s,k in kids.items() if len(k&RB)>=3); sims=[]
for _ in range(500):
    F=set()
    for st,l in by.items(): F|=set(random.sample(l,sum(p in RB for p in l)))
    sims.append(sum(1 for s,k in kids.items() if len(k&F)>=3))
print("suppliers with 3+ failing buyers: observed",obs,"by chance within state: mean",sum(sims)/500,"max",max(sims))
