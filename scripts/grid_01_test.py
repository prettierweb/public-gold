"""First test for the power grid lead. For large private utilities: did minutes without power fall as spending on local wires rose?
Data: PUDL, Catalyst Cooperative's public copy of EIA Form 861 and FERC Form 1. Dollars are not adjusted for inflation.
Audit 7 (scripts/grid_01_analyze.py) replaced this with stricter checks and 2025 dollars. This one is kept so the lead can be rerun."""
import os,subprocess,numpy as np,pandas as pd
D="data/raw/07-grid/"; B="https://s3.us-west-2.amazonaws.com/pudl.catalyst.coop/stable/"; os.makedirs(D,exist_ok=True)
T=["core_eia861__yearly_reliability","core_pudl__assn_eia_pudl_utilities","core_pudl__assn_ferc1_pudl_utilities","core_ferc1__yearly_plant_in_service_sched204"]
def rd(t,**k):
    p=D+t+".parquet"
    if not os.path.exists(p): subprocess.run(["curl","-sSfL","--max-time","170","-o",p,B+t+".parquet"],check=True)
    return pd.read_parquet(p,**k)
r,E,F=rd(T[0]),rd(T[1]),rd(T[2]); r["y"]=pd.to_datetime(r.report_date).dt.year
r=r[r.entity_type.str.contains("nvestor",na=False)&r.customers.gt(0)].merge(E[["utility_id_eia","utility_id_pudl"]],on="utility_id_eia")
C=dict(calm="saidi_wo_major_event_days_minutes",all="saidi_w_major_event_days_minutes",often="saifi_wo_major_event_days_customers"); K=["utility_id_pudl","y"]
p=rd(T[3],columns=["utility_id_ferc1","report_year","ferc_account_label","plant_status","additions"]); p=p[(p.plant_status=="in_service")&(p.ferc_account_label.astype(str)=="distribution_plant")].merge(F[["utility_id_ferc1","utility_id_pudl"]],on="utility_id_ferc1")
S=p.groupby(["utility_id_pudl","report_year"]).additions.sum().rename_axis(K)
def test(q,lab):
    o=[]
    for k,c in C.items(): h=q[q[c].notna()]; g=h.assign(x=h[c]*h.customers).groupby(K)[["x","customers"]].sum(); o.append((g.x/g.customers).rename(k))
    h=q[q[C["calm"]].notna()].drop_duplicates(["utility_id_eia","state","y"]); M=pd.concat(o+[h.groupby(K).customers.sum()],axis=1).join(S,how="inner").reset_index(); M["d"]=M.additions/M.customers
    M=M[M.calm.between(1,2000)&M.d.between(1,5000)]; s=M.groupby("utility_id_pudl"); j=s.customers.apply(lambda v:v.max()/v.min()); Z=M[M.utility_id_pudl.isin(j[(s.y.nunique()>=11)&(j<1.3)].index)]
    a,b=[Z[m].groupby("utility_id_pudl").mean(numeric_only=True) for m in(Z.y<=2016,Z.y>=2022)]; a,b=a.align(b,join="inner",axis=0); ch=b.calm/a.calm
    print(f"{lab}: {len(a)} utilities, {b.customers.sum()/1e6:.0f} million customers | new local wires per customer per year ${a.d.median():.0f} -> ${b.d.median():.0f} | minutes out, big storms left out {a.calm.median():.0f} -> {b.calm.median():.0f} | all outages {a['all'].median():.0f} -> {b['all'].median():.0f} | times out {a.often.median():.2f} -> {b.often.median():.2f} | improved {(ch<1).sum()} | rank match, more spending with more minutes {(b.d/a.d).rank().corr(ch.rank()):.2f}")
    return Z,a,b,ch
Z,a,b,ch=test(r,"All"); test(r[r.standard=="ieee_standard"],"Same counting standard (IEEE)"); test(r[r.outages_recorded_automatically==True],"Outages recorded automatically")
N=r.drop_duplicates("utility_id_pudl").set_index("utility_id_pudl").utility_name_eia
t=pd.DataFrame(dict(utility=N.reindex(a.index),customers=b.customers.round(),dollars_2013_16=a.d.round(),dollars_2022_25=b.d.round(),minutes_2013_16=a.calm.round(1),minutes_2022_25=b.calm.round(1),change=(ch-1).round(3))).sort_values(["change","utility"]); t.to_csv("data/clean/grid_first_test.csv",index=False)
print(t[t.customers>2e5].head(6).to_string(index=False))
h=r[r[C["calm"]].notna()&(r.standard=="ieee_standard")&r.utility_name_eia.str.contains("Potomac Electric Power|Atlantic City El|Delmarva|Commonwealth Ed",na=False)]; print(h.pivot_table(index=["utility_name_eia","state"],columns="y",values=C["calm"],observed=True).round().to_string())
