"""Does the supplier link survive other cutoffs, and does EPA's live database agree with the download?"""
import zipfile,csv,io,collections,pandas as pd,json,urllib.request
z=zipfile.ZipFile("data/raw/sdwa/SDWA_latest.zip"); csv.field_size_limit(10**9)
rd=lambda n: csv.DictReader(io.TextIOWrapper(z.open(n),encoding="latin1"))
S={r["PWSID"]:r for r in rd("SDWA_PUB_WATER_SYSTEMS.csv") if r["PWS_ACTIVITY_CODE"]=="A"}
d=pd.read_csv("data/clean/water_repeat.csv").set_index("pwsid"); dbp=d.rule.str.contains("Disinfection Byproducts|Disinfectants")
buy=collections.defaultdict(set); sole=collections.defaultdict(set)
for r in rd("SDWA_FACILITIES.csv"):
    s=r["SELLER_PWSID"].strip(); p=r["PWSID"]
    if s and s!=p and r["FACILITY_ACTIVITY_CODE"]=="A" and p in S and S[p]["PWS_TYPE_CODE"]=="CWS" and s in S and r["AVAILABILITY_CODE"] in("P",""): buy[p].add(s)
def go(name,R,B=buy,excl=()):
    T=collections.defaultdict(lambda:[0,0,0,0])
    for p,ss in B.items():
        if S[p]["PRIMACY_AGENCY_CODE"] in excl: continue
        T[S[p]["PRIMACY_AGENCY_CODE"]][(0 if p in R else 1)+(0 if ss&R else 2)]+=1
    a,b,c,e=[sum(t[i] for t in T.values()) for i in range(4)]
    o=sum(t[0]*t[3]/sum(t) for t in T.values())/sum(t[1]*t[2]/sum(t) for t in T.values())
    print(f"{name:48s} {a}/{a+b} = {a/(a+b):.1%}   vs {c}/{c+e} = {c/(c+e):.1%}   adjusted odds {o:.1f}")
for k in(3,4,5,6,8): go(f"byproduct failures in {k}+ years",{p for p in d.index if d.years[p]>=k and dbp[p]})
R={p for p in d.index if d.years[p]>=5 and dbp[p]}
go("3+ years since 2022",{p for p in d.index if d.since2022[p]>=3 and dbp[p]}); go("5+ years, without Oklahoma",R,excl=("OK",))
one={p:s for p,s in buy.items() if len(s)==1 and S[p]["PRIMARY_SOURCE_CODE"] in("SWP","GWP","GUP")}; go("5+ years, towns with one supplier only",R,one)
N={p for p in d.index if d.years[p]>=5 and not dbp[p]}; go("PLACEBO: other rules (mostly own-well problems)",N)
for p in ("OK1021607",*[q for q in buy if "OK1021607" in buy[q] and q in R][:2]):
    try:
        v=json.load(urllib.request.urlopen(f"https://data.epa.gov/efservice/VIOLATION/PWSID/{p}/JSON",timeout=60)); v=[{k.lower():w for k,w in r.items()} for r in v]
        y={str(r["compl_per_begin_date"])[:4] for r in v if r.get("is_health_based_ind")=="Y"}; y={q for q in y if q>="2016"}
        print("live check",p,S[p]["PWS_NAME"],"download says",d.years[p],"years; live says",len(y),sorted(y))
    except Exception as e: print("live check failed",p,repr(e)[:150])
