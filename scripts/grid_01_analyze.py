"""Audit 7: did the value of local wires and equipment added per customer rise while ordinary outage minutes got worse?
  python scripts/grid_01_analyze.py          offline. Works out data/clean/grid_utilities.csv from two small tables in this repo, checks every stated number, and only then writes it
  python scripts/grid_01_analyze.py --pudl   first rebuilds those two tables from the original files, and stops if anything differs
The two tables are data/clean/grid_yearly.csv (one row per utility and year) and data/clean/grid_prices.csv (yearly price indexes).
Originals: EIA Form 861 and FERC Form 1 as published by PUDL (Catalyst Cooperative), and price indexes from FRED. Addresses and fingerprints are in audits/07-power-grid/sources.csv.
This compares two periods. It cannot show that spending caused outages, that money was wasted, or what happened to bills."""
import csv,functools,io,json,os,sys,zipfile
import numpy as np,pandas as pd
A="audits/07-power-grid/"; R="data/raw/07-power-grid/"; C="data/clean/"; YEARS=range(2013,2026); E,L=range(2013,2017),range(2022,2026)
YEARLY,PRICES,TABLE=C+"grid_yearly.csv",C+"grid_prices.csv",C+"grid_utilities.csv"
INDEXES=dict(cpi="CPIAUCSL",gdp="GDPDEF",construction="WPUIP2310001",transformers="PCU335311335311",cpi_unadjusted="CPIAUCNS")
# The eight utilities the audit names: PUDL id -> dollars before, after, change %, minutes before, after, change %, change % with GDP prices, with transformer prices
NAMED={146:("AES Indiana",166,567,241.4,53.9,90.6,68.3,247.7,146.6),113:("Entergy Texas",269,744,176.1,175.3,319.9,82.5,181.2,99.7),
 244:("Pacific Gas and Electric",362,877,142.4,110.6,248.8,125.0,146.8,75.7),274:("Public Service Company of New Mexico",165,396,139.9,77.05,108.615,41.0,144.3,74.1),
 263:("Portland General Electric",240,551,129.8,81.8,115.5,41.3,134.0,66.4),109:("Entergy Mississippi",288,621,115.2,196.9,341.1,73.2,119.1,55.5),
 204:("Nevada Power",152,283,86.3,37.3,52.8,41.7,89.7,34.5),17499:("ComEd",405,389,-4.0,67.8,36.6,-46.0,-2.2,-30.9)}
# Portland's battery storage inside its local additions, by year, in dollars. Left out to see what changes
PORTLAND=263; STORAGE={2013:351741,2014:33192,2015:2283,2016:-2283,2019:8258,2020:5924,2021:1151347,2022:27130,2023:1658159,2024:184162485}
COMED=17499; PNM=274; bad=[]
def check(ok,what):
    if not ok: bad.append(what); print("MISMATCH",what)
def near(got,want,places,what): check(abs(got-want)<=.5*10**-places+1e-9,f"{what}: got {got:.4f}, stated {want}")
def save(d,p):
    d.to_csv(p+".part",index=False,lineterminator="\n"); os.replace(p+".part",p)

# 1. Only with --pudl: original files -> the two small tables
def originals():
    from audit_tools import download,have,sha
    S={r["file"]:r for r in csv.DictReader(open(A+"sources.csv",encoding="utf8"))}
    need=[f for f in S if f.endswith(".parquet") or f[:-4] in INDEXES.values()]
    for f in need:
        if not have(R+f): download(R+f,S[f]["url"],170)
        if sha(R+f)!=S[f]["sha256"]: sys.exit(f"CHANGED since we read it: {f}. Nothing was written.")
    rd=lambda t,**k: pd.read_parquet(R+t+".parquet",**k); year=lambda d:pd.to_datetime(d.report_date).dt.year
    e=rd("core_pudl__assn_eia_pudl_utilities")[["utility_id_eia","utility_id_pudl"]]; f=rd("core_pudl__assn_ferc1_pudl_utilities")[["utility_id_ferc1","utility_id_pudl"]]; k=["utility_id_pudl","year"]
    r=rd("core_eia861__yearly_reliability"); r=r[(r.entity_type=="Investor Owned")&r.saidi_wo_major_event_days_minutes.notna()&r.customers.gt(0)].copy(); r["year"]=year(r)
    r=r[r.year.isin(YEARS)].merge(e,on="utility_id_eia").sort_values(k+["state","utility_id_eia"]); r["standard"]=r.standard.astype(str).map(lambda s:"IEEE" if s=="ieee_standard" else "Other"); r["state"]=r.state.astype(str)
    def weighted(c):
        d=r[r[c].notna()]; g=d.assign(x=d[c]*d.customers).groupby(k)[["x","customers"]].sum(); return g.x/g.customers
    g=r.groupby(k); M=pd.DataFrame(dict(utility=g.utility_name_eia.last(),states=g.state.agg("/".join),standard=g.standard.agg(lambda v:"/".join(sorted(set(v)))),customers=g.customers.sum(),minutes=weighted("saidi_wo_major_event_days_minutes"),interruptions=weighted("saifi_wo_major_event_days_customers")))
    p=rd("core_ferc1__yearly_plant_in_service_sched204",columns=["utility_id_ferc1","report_year","ferc_account_label","additions"]).merge(f,on="utility_id_ferc1"); p["l"]=p.ferc_account_label.astype(str)
    for n,l in dict(additions_usd="distribution_plant",retirement_cost_usd="asset_retirement_costs_for_distribution_plant_distribution_plant").items(): M[n]=p[p.l==l].groupby(["utility_id_pudl","report_year"]).additions.sum(min_count=1).rename_axis(k)
    b=p[(p.l=="energy_storage_equipment_distribution_plant")&(p.utility_id_pudl==PORTLAND)&p.report_year.isin(YEARS)].groupby("report_year").additions.sum(min_count=1).dropna().round().astype(int).to_dict()
    if b!=STORAGE: sys.exit(f"Portland's battery storage no longer matches the original file: {b}. Nothing was written.")
    print("matches the original files: Portland's battery storage,",len(b),"years")
    s=rd("core_eia861__yearly_sales"); s=s[s.service_type.astype(str).isin(["bundled","delivery"])&(s.customer_class.astype(str)!="total")&s.state.notna()].copy(); s["year"]=year(s)
    M["sales_customers"]=s.merge(e,on="utility_id_eia").groupby(k).customers.sum(); M=M.reset_index()
    u=summarize(M,{y:1. for y in YEARS}).index; M=M[M.utility_id_pudl.isin(u)].sort_values(k)
    M=M.assign(customers=M.customers.round(3),minutes=M.minutes.round(6),interruptions=M.interruptions.round(6)); M.insert(0,"utility_year",M.utility_id_pudl.astype(str)+"-"+M.year.astype(str))
    for c in("additions_usd","retirement_cost_usd","sales_customers"): M[c]=M[c].round().astype("Int64")
    P=pd.DataFrame({"year":list(YEARS)})
    for n,i in INDEXES.items():
        d=pd.read_csv(R+i+".csv"); P[n]=P.year.map(pd.to_numeric(d[i],errors="coerce").groupby(d.observation_date.str[:4].astype(int)).mean()).round(8)
    for d,path in((M,YEARLY),(P,PRICES)):
        new=d.to_csv(index=False,lineterminator="\n")
        if os.path.exists(path) and open(path,encoding="utf8").read()!=new: sys.exit(f"{path} no longer matches the original files. It was left alone. Find out why, then delete it and rerun.")
        with open(path,"w",encoding="utf8",newline="") as o: o.write(new)
        print("matches the original files:",path,len(d),"rows")

# 2. The comparison. Every year counts the same. Retirement cost entries are bookkeeping, so they come off
def summarize(M,index,late=L):
    M=M.assign(net=M.additions_usd.astype(float)-M.retirement_cost_usd.astype(float).fillna(0)); M=M[M.minutes.gt(0)&M.net.gt(0)]
    M=M.assign(dollars=M.net/M.customers*M.year.map({y:index[2025]/index[y] for y in index})); c=["customers","dollars","minutes","interruptions"]
    a,b=[M[M.year.isin(w)].groupby("utility_id_pudl")[c].agg("mean").join(M[M.year.isin(w)].groupby("utility_id_pudl").size().rename("n")) for w in(E,late)]
    S=a.add_suffix("_a").join(b.add_suffix("_b"),how="inner"); S=S[(S.n_a>=3)&(S.n_b>=3)]
    for x in c: S[x+"_change"]=S[x+"_b"]/S[x+"_a"]-1
    return S
@functools.lru_cache
def shuffled(n):
    """The trend score for n years in random order, 20,000 times."""
    i,j=np.triu_indices(n,1); X=np.argsort(np.random.default_rng(1).random((20000,n)),axis=1); return np.sign(X[:,j]-X[:,i]).sum(1)
def trend_p(v): i,j=np.triu_indices(len(v),1); return (1+(abs(shuffled(len(v)))>=abs(np.sign(v[j]-v[i]).sum())).sum())/20001
def many(p):
    """Benjamini-Hochberg: raises each p value because many utilities were tested at once."""
    o=np.argsort(p,kind="stable"); q=p[o]*len(p)/np.arange(1,len(p)+1); out=np.empty(len(p)); out[o]=np.minimum.accumulate(q[::-1])[::-1].clip(max=1); return out
def analyze():
    M=pd.read_csv(YEARLY); P=pd.read_csv(PRICES).set_index("year"); S=summarize(M,P.cpi.to_dict()); Z=M[M.minutes.gt(0)]; g=Z.groupby("utility_id_pudl")  # a year reported as 0.0 minutes is left out
    for n in list(INDEXES)[1:]: S["dollars_change_"+n]=summarize(M,P[n].to_dict()).dollars_change
    S["utility"],S["states"]=g.utility.last(),g.states.last()
    ratio=(Z.sales_customers/Z.customers).groupby(Z.utility_id_pudl).median(); n=g.customers.max()/g.customers.min()
    why={"states changed":g.states.nunique()>1,"counting standard changed":g.standard.agg(lambda v:len(set("/".join(v).split("/"))))>1,"customer count moved over 30%":n>1.3,"customer counts disagree or are missing":~ratio.between(.8,1.25)}
    S["why_not"]=["; ".join(k for k,v in why.items() if v[u]) for u in S.index]; S["over_100k"]=S.customers_b>1e5; S["passes_checks"]=(S.why_not=="")&S.over_100k
    S["trend_q"]=many(np.array([trend_p(Z[Z.utility_id_pudl==u].minutes.values) for u in S.index]))
    m=lambda w,f: M[M.year.isin(w)].groupby("utility_id_pudl").minutes.agg(f); S["every_late_year_worse"],S["every_late_year_better"]=m(L,"min")>m(E,"max"),m(L,"max")<m(E,"min")
    S["reviewed"]=S.index.isin(list(NAMED)); return M,P,S
def table(S):
    t=pd.DataFrame(dict(utility=S.utility,states=S.states,utility_id_pudl=S.index,reviewed=S.reviewed,passes_checks=S.passes_checks,why_not=[w or ("" if o else "100,000 customers or fewer") for w,o in zip(S.why_not,S.over_100k)],customers=S.customers_b.round().astype(int),
     dollars_2013_16=S.dollars_a.round(2),dollars_2022_25=S.dollars_b.round(2),dollars_change=S.dollars_change.round(4),dollars_change_gdp=S.dollars_change_gdp.round(4),dollars_change_transformers=S.dollars_change_transformers.round(4),
     minutes_2013_16=S.minutes_a.round(3),minutes_2022_25=S.minutes_b.round(3),change=S.minutes_change.round(4),trend_q=S.trend_q.round(4),every_late_year_worse=S.every_late_year_worse))
    return t.sort_values(["reviewed","passes_checks","change","utility"],ascending=[False,False,False,True])

# 3. Every stated number, checked against the calculation
def checks(M,P,S):
    ok=S[S.passes_checks]; seven=[u for u in NAMED if u!=COMED]
    for u,(n,*w) in NAMED.items():
        r=S.loc[u]; got=[r.dollars_a,r.dollars_b,100*r.dollars_change,r.minutes_a,r.minutes_b,100*r.minutes_change,100*r.dollars_change_gdp,100*r.dollars_change_transformers]
        for g,x,what in zip(got,w,("dollars before","dollars after","dollars change","minutes before","minutes after","minutes change","change with GDP prices","change with transformer prices")): near(g,x,0 if what in("dollars before","dollars after") else 3 if u==274 and what in("minutes before","minutes after") else 1,f"{n} {what}")
        check(r.passes_checks and r.n_a==r.n_b==4,f"{n} passes every check with four years on each side"); check(r.trend_q<.01235,f"{n} trend holds after adjusting for many tests ({r.trend_q:.4f})")
        check(r.every_late_year_better if u==COMED else r.every_late_year_worse,f"{n} no overlap between the two periods")
        check(set(M[M.utility_id_pudl==u].standard)=={"IEEE"},f"{n} uses the IEEE standard every year")
    for got,want,what in((len(S),103,"utilities with enough years"),(S.over_100k.sum(),92,"over 100,000 customers"),(len(ok),74,"pass every check"),((ok.minutes_change>0).sum(),43,"more minutes"),((ok.minutes_change<0).sum(),31,"fewer minutes"),(P.index.max(),2025,"last year")): check(got==want,f"{what}: got {got}, stated {want}")
    near(100*ok.minutes_change.median(),2.8,1,"middle change in minutes"); near(100*ok.dollars_change.median(),62.1,1,"middle change in dollars"); near(100*S.interruptions_change[274],5.6,1,"New Mexico change in number of interruptions")
    for n,lo,hi in(("dollars_change",86.3,241.4),("dollars_change_gdp",89.7,247.7),("dollars_change_construction",59.9,193.5),("dollars_change_transformers",34.5,146.6),("minutes_change",41.0,125.0)): v=100*S.loc[seven,n]; near(v.min(),lo,1,n+" lowest of seven"); near(v.max(),hi,1,n+" highest of seven")
    big=S[S.over_100k].why_not
    for k,n in {"counting standard changed":9,"states changed":4,"customer count moved over 30%":5,"customer counts disagree or are missing":1}.items(): check(big.str.contains(k,regex=False).sum()==n,f"left out because {k}: {n}")
    check((big!="").sum()==18 and (~S.over_100k).sum()==11,"18 left out for changes over time, 11 for size")
    up=ok[ok.dollars_change>.8]; check((len(up),(up.minutes_change>0).sum(),(up.minutes_change<0).sum())==(27,20,7),"27 of the 74 added over 80% more, 20 with more minutes and 7 with fewer")
    check(set(up.index[(up.minutes_change>0)&(up.trend_q<.05)])==set(seven),"the seven are the only ones with dollars up over 80% and a rise in minutes that holds after adjusting for many tests")
    near(100*S.dollars_change[156],17.9,1,"Jersey Central dollars"); near(100*S.minutes_change[156],79.8,1,"Jersey Central minutes")
    # Portland without batteries, and how much had already been added by 2019 to 2021
    cpi=P.cpi.to_dict(); w=summarize(M.assign(additions_usd=M.additions_usd-M.year.map(STORAGE).fillna(0).where(M.utility_id_pudl==PORTLAND,0)),cpi).loc[PORTLAND]
    near(w.dollars_a,240,0,"Portland without batteries, before"); near(w.dollars_b,501,0,"Portland without batteries, after"); near(100*w.dollars_change,108.9,1,"Portland without batteries, change"); near(STORAGE[2024]/1e6,184.2,1,"Portland batteries in 2024, millions")
    mid=100*summarize(M,cpi,range(2019,2022)).dollars_change; six=mid.loc[[u for u in seven if u!=PNM]]
    near(six.min(),39.8,1,"2019 to 2021, lowest of six"); near(six.max(),135.9,1,"2019 to 2021, highest of six"); near(mid[PNM],5.0,1,"2019 to 2021, New Mexico")
    # the same numbers in findings.json
    F=json.load(open(A+"findings.json",encoding="utf8")); check({x["pudl_utility_id"] for x in F["utilities"]}==set(NAMED),"findings.json lists the eight")
    for x in F["utilities"]:
        u=x["pudl_utility_id"]; r=S.loc[u]; m=M[M.utility_id_pudl==u].set_index("year").minutes
        for key,got in dict(dollars_2013_16=r.dollars_a,dollars_2022_25=r.dollars_b,dollars_change_pct=100*r.dollars_change,minutes_2013_16=r.minutes_a,minutes_2022_25=r.minutes_b,minutes_change_pct=100*r.minutes_change,trend_q=r.trend_q,**{f"dollars_change_pct_{n}":100*r["dollars_change_"+n] for n in list(INDEXES)[1:]}).items(): check(abs(x[key]-got)<1e-3,f"findings.json {x['name']} {key}: {x[key]} against {got}")
        check(all(abs(m[int(y)]-v)<1e-3 for y,v in x["annual_minutes"].items()) and len(x["annual_minutes"])==13,f"findings.json {x['name']} annual minutes")
    # the map: 103 state midpoints, never service areas
    G=json.load(open(A+"utility_grid_data.geojson",encoding="utf8")); by={f["properties"]["utility_id_pudl"]:f for f in G["features"]}; check(len(G["features"])==len(by)==len(S) and set(by)==set(S.index),"map has each of the 103 utilities once")
    check("not service" in G["metadata"]["location"],"map says its points are not service areas")
    for u,f in by.items():
        p,r=f["properties"],S.loc[u]; check((p["utility"],p["states"],p["reviewed"],p["passes_checks"],p["customers"])==(r.utility,r.states,bool(r.reviewed),bool(r.passes_checks),round(r.customers_b)),f"map names and flags {r.utility}")
        check(max(abs(p["minutes_2013_16"]-r.minutes_a),abs(p["minutes_2022_25"]-r.minutes_b))<.0501 and abs(p["real_capital_per_customer_change"]-r.dollars_change)<.000501,f"map numbers {r.utility}"); check("not the service area" in p["location_note"],f"map location note {r.utility}")
    gaz=R+"2025_Gaz_state_national.zip"
    if os.path.exists(gaz):
        before=len(bad); z=zipfile.ZipFile(gaz); t=z.read(z.namelist()[0]).decode("utf8"); g=pd.read_csv(io.StringIO(t),sep="|" if "|" in t[:200] else "\t"); g.columns=g.columns.str.strip(); g=g.set_index("USPS")
        for f in by.values(): s=f["properties"]["states"].split("/")[0]; check(f["geometry"]["coordinates"]==[float(g.INTPTLONG[s]),float(g.INTPTLAT[s])],f"map point for {f['properties']['utility']}")
        if len(bad)==before: print("map points match the Census state points")
    else: print("skipped: map points were not compared with the Census state points, because this file is missing:",gaz)
    # the same numbers in the words people read
    page=open(A+"README.md",encoding="utf8").read()
    for u,(n,a,b,c,m1,m2,mc,gd,tr) in NAMED.items(): row=f"| ${a} to ${b} | {c:+.1f}% | {m1} to {m2} | {mc:+.1f}% |"; check(any(n in l and row in l for l in page.splitlines()),f"README row for {n}: {row}")
    for x in("4.0% lower","2.2% lower","30.9% lower","$184.2 million","+108.9%","**108.9%**","$240 to $501","39.8% to 135.9%","5.0% higher"): check(x in page,f"README says {x}")
    for f,want in{"outreach/oregon-ue473-pge.md":("NOT SENT","81.8","115.5","41.3%","$240 to $551","$184.2 million","$240 to $501","108.9%"),"outreach/new-mexico-26-0000205-pnm.md":("NOT SENT","77 to 109","41.0%","$165 to $396")}.items():
        t=open(f,encoding="utf8").read(); check(all(w in t for w in want),f"{f} states the same numbers and says NOT SENT")
def main():
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if "--pudl" in sys.argv: originals()
    M,P,S=analyze(); t=table(S); checks(M,P,S)
    print(t[t.reviewed][["utility","dollars_2013_16","dollars_2022_25","dollars_change","minutes_2013_16","minutes_2022_25","change"]].to_string(index=False))
    if bad: sys.exit(f"{len(bad)} stated number(s) do not match. {TABLE} was left alone.")
    save(t,TABLE)
    print(f"ALL STATED NUMBERS MATCH. {len(S)} utilities, {S.passes_checks.sum()} pass every check. {TABLE} written")
if __name__=="__main__": main()
