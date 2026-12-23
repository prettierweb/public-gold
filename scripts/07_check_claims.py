"""Recalculate every number stated in audit 1 and stop if one does not match."""
import pandas as pd,sys; from formula import allot
d=pd.read_csv("data/clean/state_lead_lines.csv",index_col=0); L="lines_2025_inventory"; bad=0
def ck(name,got,want,tol):
    global bad; ok=abs(got-want)<=tol; bad+=not ok; print("ok  " if ok else "FAIL",f"{name}: {got:,.0f} (stated {want:,.0f})")
def miss(c,col,fix=None):
    el=d[d[col]>0].index; s=d.loc[el,c].astype(float).copy()
    if fix: s["Florida"]=45000; s["Texas"]=fix
    return (pd.Series(allot(s.to_dict(),d[col].sum()))-d.loc[el,col]).abs().mean()
R3,R4="reallot_fy23_dec2025","reallot_fy24_dec2025"
ck("December 2025 total",d[R3].sum()+d[R4].sum(),1132031000,1)
ck("FY24 money vs 2023 update",miss("lines_2023_update",R4,228000),3746,1)
ck("FY24 money vs 2021 survey",miss("lines_2021_survey",R4,209000),2256072,1)
ck("FY24 money vs 2025 inventory",miss(L,R4),4949099,1)
ck("FY23 money vs 2021 survey",miss("lines_2021_survey",R3,260000),131882,1)
ck("FY23 money vs 2025 inventory",miss(L,R3),3605730,1)
for y,c in(("fy23","lines_2021_survey"),("fy24","lines_2023_update"),("fy25",L)):
    ck(f"formula check {y}, average miss",(pd.Series(allot(d[c].to_dict(),2865e6,.015))-d["allot_"+y]).abs().mean(),100000,20000)
g=sum((pd.Series(allot(d.loc[d[c]>0,L].to_dict(),d[c].sum()))-d.loc[d[c]>0,c]).reindex(d.index).fillna(0) for c in(R3,R4))
ck("net moved between states",g.clip(lower=0).sum(),164e6,5e5)
ck("Michigan got",d.loc["Michigan",[R3,R4]].sum(),36e6,5e5); ck("North Carolina got",d.loc["North Carolina",[R3,R4]].sum(),44e6,5e5)
ck("Michigan lead lines",d.loc["Michigan",L],294000,500); ck("North Carolina lead lines",d.loc["North Carolina",L],15000,500)
s7=["Alaska","Arizona","Maine","Montana","Oregon","South Dakota","Washington"]
ck("seven states FY26 offer",d.loc[s7,"allot_fy26"].sum(),192e6,5e5); ck("seven states lead lines",d.loc[s7,L].sum(),22000,500)
ck("pipes that would cover, low",d.loc[s7,"allot_fy26"].sum()/9015,21000,500); ck("pipes, high",d.loc[s7,"allot_fy26"].sum()/5328,36000,500)
print("ALL CLAIMS MATCH" if not bad else f"{bad} CLAIMS DO NOT MATCH"); sys.exit(bool(bad))
