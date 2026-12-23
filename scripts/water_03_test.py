"""Do towns that buy water fail more often when their supplier fails too? Compared inside each state."""
import zipfile,csv,io,collections,pandas as pd,random,math
z=zipfile.ZipFile("data/raw/sdwa/SDWA_latest.zip"); csv.field_size_limit(10**9)
rd=lambda n: csv.DictReader(io.TextIOWrapper(z.open(n),encoding="latin1"))
S={r["PWSID"]:r for r in rd("SDWA_PUB_WATER_SYSTEMS.csv") if r["PWS_ACTIVITY_CODE"]=="A"}
d=pd.read_csv("data/clean/water_repeat.csv").set_index("pwsid"); dbp=d.rule.str.contains("Disinfection Byproducts|Disinfectants")
R={p for p in d.index if d.years[p]>=5 and dbp[p]}
buy=collections.defaultdict(set)
for r in rd("SDWA_FACILITIES.csv"):
    s=r["SELLER_PWSID"].strip(); p=r["PWSID"]
    if s and s!=p and r["FACILITY_ACTIVITY_CODE"]=="A" and p in S and S[p]["PWS_TYPE_CODE"]=="CWS" and s in S and r["AVAILABILITY_CODE"] in("P",""): buy[p].add(s)
st=lambda p:S[p]["PRIMACY_AGENCY_CODE"]
T=collections.defaultdict(lambda:[0,0,0,0])
for p,ss in buy.items():
    e=bool(ss&R); f=p in R; T[st(p)][(0 if f else 1)+(0 if e else 2)]+=1
a,b,c,e=[sum(t[i] for t in T.values()) for i in range(4)]
print(f"supplier fails repeatedly: {a} of {a+b} buyers fail ({a/(a+b):.1%}); supplier does not: {c} of {c+e} ({c/(c+e):.1%})")
num=sum(t[0]*t[3]/sum(t) for t in T.values()); den=sum(t[1]*t[2]/sum(t) for t in T.values()); print("odds ratio adjusted for state (Mantel-Haenszel)",round(num/den,1))
for k in ("OK","TX","LA","KY","KS","WV","PA"): 
    t=T[k]; print(k,f"supplier fails: {t[0]}/{t[0]+t[1]}  supplier ok: {t[2]}/{t[2]+t[3]}")
# permutation inside state, reshuffling which SUPPLIERS are the failing ones, keeps clusters intact
sup=collections.defaultdict(set)
for p,ss in buy.items():
    for s in ss: sup[st(s)].add(s)
random.seed(2); sims=[]
for _ in range(1000):
    F=set()
    for k,l in sup.items(): F|=set(random.sample(sorted(l),len(l&R)))
    sims.append(sum(1 for p in buy if p in R and buy[p]&F))
print("failing buyers with a failing supplier: observed",a,"chance mean",sum(sims)/1000,"max of 1000",max(sims))
F={s for s in set().union(*buy.values()) if s in R}; g=[s for s in F if any(p in R and s in buy[p] for p in buy)]
cov={p for p in buy if p in R and buy[p]&F}; ppl=lambda q:sum(int(S[x]["POPULATION_SERVED_COUNT"] or 0) for x in q)
print("failing suppliers with a failing buyer",len(g),"-> failing buyers",len(cov),f"{ppl(cov):,} people; suppliers' own customers {ppl(g):,}")
ok=[s for s in g if st(s)=="OK"]; co={p for p in cov if st(p)=="OK"}; print("Oklahoma: suppliers",len(ok),"buyers",len(co),f"{ppl(co):,}","OK repeat systems",sum(st(p)=="OK" for p in R))
pd.DataFrame([dict(supplier=s,name=S[s]["PWS_NAME"],state=st(s),failing_buyers=len([p for p in cov if s in buy[p]]),buyers=sum(s in v for v in buy.values()),buyer_people=ppl([p for p in cov if s in buy[p]])) for s in g]).sort_values(["failing_buyers","supplier"],ascending=[False,True]).to_csv("data/clean/water_upstream.csv",index=False)
