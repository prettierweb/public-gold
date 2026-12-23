"""Audit 6. Which rent-assisted buildings failed their last published inspection and are past the date for the next one?
Reads HUD's own files. "As of" is the newest score in the file, not the date on the page, because new scores are published late."""
import pandas as pd,warnings; from concurrent.futures import ProcessPoolExecutor
R="data/raw/06-failing-apartments/"
def load(a): f,k=a; warnings.filterwarnings("ignore"); return pd.read_excel(R+f,**k)
strip=lambda v:v.strip() if isinstance(v,str) else v
def main():
    with ProcessPoolExecutor(3) as e: x,c,p=e.map(load,[("mf_scores.xls",{}),("contracts.xlsx",{"usecols":["property_id","tracs_status_name","assisted_units_count"]}),("properties.xlsx",{"usecols":["property_id","is_insured_ind","ownership_effective_date"]})])
    x.columns=["id","fin","asst","i1","s1","d1","i2","s2","d2","i3","s3","d3","name","state","city","st"]
    for k in "123": x["n"+k]=pd.to_numeric(x["s"+k].astype(str).str.extract(r"^\s*(\d+)")[0]); x["d"+k]=pd.to_datetime(x["d"+k],errors="coerce")
    for k in("name","city","st"): x[k]=x[k].map(strip)
    c["st"]=c.tracs_status_name.map(strip); act=c[c.st=="Active"].groupby("property_id").assisted_units_count.sum()
    own=pd.to_datetime(p.drop_duplicates("property_id").set_index("property_id").ownership_effective_date,errors="coerce"); p["is_insured_ind"]=p.is_insured_ind.map(strip); ins=p.drop_duplicates("property_id").set_index("property_id").is_insured_ind
    x["homes"]=x.id.map(act).fillna(0).astype(int); x["insured"]=x.id.map(ins)
    asof=x.d1.max(); A=x[x.asst=="Y"]; F=A[A.n1<60]; due=F.d1+pd.DateOffset(months=15); L=F[due<asof]; V=L[L.homes>0]
    print("properties",len(x),"| with rent help",len(A),"| newest score",asof.date()); print("failed latest inspection",len(F),f"({len(F)/len(A):.1%})","| twice in a row",((F.n2<60)).sum())
    print("PAST DUE (no new score 15 months after failing):",len(L),"| with an active contract",len(V),"homes",V.homes.sum())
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
    L[["id","name","city","st","homes","n1","n2","n3","failed_on","months_since","insured","new_owner_since"]].rename(columns=dict(st="state",homes="homes_active_contract",n1="score",n2="score_before",n3="score_before_that",insured="insured_loan")).to_csv("data/clean/housing_past_due.csv",index=False)
if __name__=="__main__": main()
