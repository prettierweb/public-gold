import pandas as pd; from formula import allot
d=pd.read_csv("data/clean/state_lead_lines.csv",index_col=0); L="lines_2025_inventory"
tot=0;out=pd.DataFrame(index=d.index)
for y in ("fy23","fy24"):
    c=f"reallot_{y}_dec2025"; el=d[d[c]>0].index
    m=pd.Series(allot(d.loc[el,L].to_dict(),d[c].sum())); g=(m-d.loc[el,c]); out[y]=g
    print(y,f"moved between states: ${g.clip(lower=0).sum():,.0f} of ${d[c].sum():,.0f}"); tot+=g.clip(lower=0).sum()
out["total"]=out.fillna(0).sum(axis=1); print("TOTAL",f"{tot:,.0f}","net by state",f"{out.total.clip(lower=0).sum():,.0f}"); print(out.sort_values("total").round(-3).to_string())
out.to_csv("data/clean/reallotment_gap_by_state.csv")
c="reallot_fy22_may2026"; el=d[d[c]>0].index
print("May 2026 FY22 reallotment, n",len(el))
for cts in ("lines_2021_survey","lines_2023_update",L):
    m=pd.Series(allot(d.loc[el,cts].to_dict(),d[c].sum())); e=(m-d.loc[el,c]).abs(); print("  ",cts,f"avg miss {e.mean():,.0f} worst {e.idxmax()} {e.max():,.0f}")
c="reallot_fy22_nov2023"; el=d[d[c]>0].index
for cts in ("lines_2021_survey","allot_fy22"):
    m=pd.Series(allot(d.loc[el,cts].to_dict(),d[c].sum())); e=(m-d.loc[el,c]).abs(); print("  Nov2023",cts,f"avg miss {e.mean():,.0f} worst {e.idxmax()} {e.max():,.0f}")
print("---- floor"); f=d[d.allot_fy26<=27456000]; print(len(f),"floor states get",f"{f.allot_fy26.sum():,.0f}",f"{f.allot_fy26.sum()/d.allot_fy26.sum():.1%}","with lines",f"{f[L].sum():,}",f"{f[L].sum()/d[L].sum():.1%}")
d["per_line_fy26"]=d.allot_fy26/d[L]; print(d.per_line_fy26.sort_values().round(0).to_string())
