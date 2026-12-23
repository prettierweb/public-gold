"""Which pipe counts did EPA use for the December 2025 reallotment?"""
import pandas as pd; from formula import allot
d=pd.read_csv("data/clean/state_lead_lines.csv",index_col=0)
print("Step 1: does our formula reproduce EPA's published tables?")
for yr,c in [("fy23","lines_2021_survey"),("fy24","lines_2023_update"),("fy25","lines_2025_inventory")]:
    m=pd.Series(allot(d[c].to_dict(),2865e6,.015)); e=(m-d["allot_"+yr]).abs()
    print(f"  {yr} using {c:22s} avg miss ${e.mean():>10,.0f}   worst {e.idxmax()} ${e.max():,.0f}")
def solve_tx(col,cts):
    """Florida is at the 1% floor, so its count only needs to be small. Texas is one unknown."""
    el=d[d[col]>0].index; best=None
    for tx in range(20000,700001,1000):
        c=d.loc[el,cts].copy(); c['Florida']=45000
        if 'Texas' in c: c['Texas']=tx
        m=pd.Series(allot(c.to_dict(),d[col].sum())); e=(m-d.loc[el,col]).abs()
        if best is None or e.mean()<best[0]: best=(e.mean(),e.max(),e.idxmax(),tx,m)
    return best
print("Step 2: which counts reproduce the December 2025 reallotment?")
for col in ("reallot_fy23_dec2025","reallot_fy24_dec2025"):
    el=d[d[col]>0].index
    for cts in ("lines_2021_survey","lines_2023_update"):
        a=solve_tx(col,cts); print(f"  {col} {cts:22s} (FL,TX corrected; TX={a[3]:,}) avg miss ${a[0]:>10,.0f}  worst {a[2]} ${a[1]:,.0f}")
    m=pd.Series(allot(d.loc[el,"lines_2025_inventory"].to_dict(),d[col].sum())); e=(m-d.loc[el,col]).abs()
    print(f"  {col} lines_2025_inventory   avg miss ${e.mean():>10,.0f}  worst {e.idxmax()} ${e.max():,.0f}")
