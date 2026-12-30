"""Audit 6. Which rent-assisted buildings failed their last published inspection and have no newer score after 15 months?
Reads HUD's own files. "As of" is the newest score in the file, not the date on the page, because new scores are published late.
Stops if the audit page, claims.json or the draft letter no longer say what this script counts.
The table does not name a property with 12 homes or fewer, or one in a HUD program for older people or people with disabilities. Those rows still count."""
import sys,numpy as np,pandas as pd,warnings; from concurrent.futures import ProcessPoolExecutor
R="data/raw/06-failing-apartments/"
def load(a): f,k=a; warnings.filterwarnings("ignore"); return pd.read_excel(R+f,**k)
strip=lambda v:v.strip() if isinstance(v,str) else v
def newest_first(x):
    """HUD orders its three score columns by inspection ID, not by date. Put each property's scores in release order, newest first."""
    x=x.copy(); x.columns=["id","fin","asst","i1","s1","d1","i2","s2","d2","i3","s3","d3","name","state","city","st"]
    for k in "123": x["n"+k]=pd.to_numeric(x["s"+k].astype(str).str.extract(r"^\s*(\d+)")[0]); x["d"+k]=pd.to_datetime(x["d"+k],errors="coerce")
    days=x[["d1","d2","d3"]].apply(lambda c:(c-pd.Timestamp("1970-01-01")).dt.days).fillna(-1e9).to_numpy(); o=np.argsort(-days,axis=1,kind="stable")
    for c in "isdn": v=x[[c+k for k in "123"]].to_numpy(dtype=object); v=np.take_along_axis(v,o,axis=1); [x.__setitem__(c+k,v[:,j]) for j,k in enumerate("123")]
    for k in "123": x["n"+k]=pd.to_numeric(x["n"+k]); x["d"+k]=pd.to_datetime(x["d"+k])
    assert not ((x.d2>x.d1)|(x.d3>x.d2)|(x.d1.isna()&x.d2.notna())).any(),"scores are not newest first"
    return x
SMALL,HELD=12,"Withheld (small/supportive site)"
def withheld(c,p):
    """IDs of properties we do not name: 12 homes or fewer, by either of HUD's files, or any sign of Section 202 (older people) or Section 811 (people with disabilities)."""
    homes=c.groupby("property_id").assisted_units_count.sum(); plan=c.program_type_name.astype(str).str.contains(r"\b(?:202|811)\b|PRAC"); kind=p.property_category_name.astype(str).str.contains("202/811")
    return set(homes[homes<=SMALL].index)|set(c[plan].property_id)|set(p[(p.property_total_unit_count<=SMALL)|kind|(p.is_202_811_ind.astype(str).str.strip()=="Y")].property_id)
def stale(says):
    """Which of our own pages do not contain a sentence they should, given today's counts?"""
    return [f"{f}: {q}" for f,Q in says.items() for t in [open(f,encoding="utf8").read()] for q in Q if q not in t]
def main():
    with ProcessPoolExecutor(3) as e: x,c,p=e.map(load,[("mf_scores.xls",{}),("contracts.xlsx",{"usecols":["property_id","tracs_status_name","assisted_units_count","program_type_name"]}),("properties.xlsx",{"usecols":["property_id","is_insured_ind","ownership_effective_date","property_total_unit_count","property_category_name","is_202_811_ind"]})])
    x=newest_first(x)
    for k in("name","city","st"): x[k]=x[k].map(strip)
    c["st"]=c.tracs_status_name.map(strip); act=c[c.st=="Active"].groupby("property_id").assisted_units_count.sum()
    own=pd.to_datetime(p.drop_duplicates("property_id").set_index("property_id").ownership_effective_date,errors="coerce"); p["is_insured_ind"]=p.is_insured_ind.map(strip); ins=p.drop_duplicates("property_id").set_index("property_id").is_insured_ind
    x["homes"]=x.id.map(act).fillna(0).astype(int); x["insured"]=x.id.map(ins)
    asof=x.d1.max(); A=x[x.asst=="Y"]; F=A[A.n1<60]; due=F.d1+pd.DateOffset(months=15); L=F[due<asof]; V=L[L.homes>0]
    print("properties",len(x),"| with rent help",len(A),"| newest score",asof.date()); print("failed latest inspection",len(F),f"({len(F)/len(A):.1%})","| twice in a row",((F.n2<60)).sum())
    print("NO NEWER SCORE (none 15 months after failing):",len(L),"| with an active contract",len(V),"homes",V.homes.sum())
    print("  of the active: scored 30 or less",(V.n1<=30).sum(),"homes",V[V.n1<=30].homes.sum(),"| failed at least twice in a row",(V.n2<60).sum(),"| private lender orders the inspection",(V.insured=="Y").sum())
    k=set(pd.read_csv("audits/06-failing-apartments/known_outcomes.csv").id); y=lambda m:f"{int(m.sum())} ({V[m].homes.sum()} homes)"; print("  contract ended or payments stopped per news",y(V.id.isin(k)),"| new owner since failing",y(V.id.map(own)>V.d1),"| scored zero",y(V.n1==0),"| due by end of 2025",y(V.d1+pd.DateOffset(years=1)<="2025-12-31"))
    old=V[V.d1<asof-pd.DateOffset(months=36)]; print("  failing score is more than 36 months old",len(old),"homes",old.homes.sum(),"| failed under the old system, before Oct 2023",(V.d1<"2023-10-01").sum())
    # does a recheck happen, and does it help?  failures released Oct 2023 on, old enough that 15 months have passed in the file
    T=pd.concat([pd.DataFrame(dict(id=A.id,n=A[f"n{k}"],d=A[f"d{k}"],nd=A[f"d{k-1}"] if k>1 else pd.NaT,nn=A[f"n{k-1}"] if k>1 else float("nan"))) for k in(1,2,3)])
    T=T[(T.n<60)&(T.d>="2023-10-01")&(T.d+pd.DateOffset(months=15)<=asof)]; ok=pd.to_datetime(T.nd)<=T.d+pd.DateOffset(months=15); got=T[T.nd.notna()]
    print("failed under the new system and old enough to judge",len(T),"| new score within 15 months",ok.sum(),f"({ok.mean():.0%})","| later",(T.nd.notna()&~ok).sum(),"| none yet",T.nd.isna().sum())
    print("  when a new score came: passed",(got.nn>=60).sum(),f"({(got.nn>=60).mean():.0%})","failed again",(got.nn<60).sum())
    Y=A[A.d1>asof-pd.DateOffset(months=12)]; print("scores published in the last 12 months of the file",len(Y),"| of those, last score was 90 or better",(Y.n2>=90).sum())
    L=L.assign(new_owner_since=(L.id.map(own)>L.d1).map({True:"Y",False:"N"}),failed_on=L.d1.dt.date,months_since=((asof-L.d1).dt.days/30.44).round().astype(int)).sort_values(["d1","id"])
    hide=L.id.isin(withheld(c,p)); print("  not named in the table, because they are small or supportive:",hide.sum(),"| of the active",(hide&(L.homes>0)).sum()); L["id"]=L.id.astype(object); L.loc[hide,["id","name","city"]]=["",HELD,"Withheld"]
    L[["id","name","city","st","homes","n1","n2","n3","failed_on","months_since","insured","new_owner_since"]].rename(columns=dict(st="state",homes="homes_active_contract",n1="score",n2="score_before",n3="score_before_that",insured="insured_loan")).to_csv("data/clean/housing_past_due.csv",index=False)
    # Our pages have to say what we just counted
    a,v,h,g,ps=len(L),len(V),f"{V.homes.sum():,}",len(got),(got.nn>=60).sum(); pct=lambda m:f"{m.mean():.0%}"; W="audits/06-failing-apartments/README.md"
    bad=stale({W:[f"{len(F)} had failed their latest inspection",f"Of the {g} follow-up scores in our sample, {ps} passed. That is **{pct(got.nn>=60)}.**",f"**{a} properties had a failing score",f"still lists {v} of the {a} as active, covering {h} homes",f"newest score in them is from {asof:%B} {asof.day}, {asof.year}",
        f"| **{v}** | **{h}** |",f"more than 3 years old | {len(old)} | {old.homes.sum():,} |",f"expired or suspended | {a-v} |",f"Of {len(T)} failing scores since October 2023, at {T.id.nunique()} properties, that are old enough to judge, {pct(ok)} had",f"{ps} passed and {g-ps} failed again",f"{(V.d1+pd.DateOffset(years=1)<='2025-12-31').sum()} of the {v} were due by the end of 2025",f"{hide.sum()} of the {a} are not named"],
        "claims.json":[f"{a} failed properties had no newer score after 15 months, and {v} of them ({h} homes)",f"Of the {g} follow-up scores in our sample, {ps} passed, or {pct(got.nn>=60)}"],
        "outreach/hud-failed-inspections.md":[f"shows {a} properties with a failing score"],"audits/index.json":[f"{a} federally assisted properties had a failing score more than 15 months old and no newer one"]})
    if bad: sys.exit("The table was rebuilt, but these pages do not say what it says:\n  "+"\n  ".join(bad))
if __name__=="__main__": main()
