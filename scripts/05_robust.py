import pandas as pd; from formula import allot
d=pd.read_csv("data/clean/state_lead_lines.csv",index_col=0); L="lines_2025_inventory"
print("A. Same test with late-2025 counts, read back out of the FY2026 allotments")
ex=(d.allot_fy26/2745625000-.01).clip(lower=0).round(6); t=0
for y in("fy23","fy24"):
    c=f"reallot_{y}_dec2025"; e=d[d[c]>0].index; n=len(e); P=d[c].sum()
    m=P*(.01+(1-.01*n)*ex[e]/ex[e].sum()); g=(m-d.loc[e,c]).clip(lower=0).sum(); t+=g; print("  ",y,f"${g:,.0f}")
print("   total",f"${t:,.0f}")
print("B. If 2025 counts are off by +/-25% at random per state (2,000 draws)")
import random; random.seed(1); r=[]
for _ in range(2000):
    s=0; k={q:random.uniform(.75,1.25) for q in d.index}
    for y in("fy23","fy24"):
        c=f"reallot_{y}_dec2025"; e=d[d[c]>0].index
        m=pd.Series(allot({q:d.loc[q,L]*k[q] for q in e},d[c].sum())); s+=(m-d.loc[e,c]).clip(lower=0).sum()
    r.append(s)
r.sort(); print("   5th pct",f"{r[100]:,.0f}","median",f"{r[1000]:,.0f}","95th",f"{r[1900]:,.0f}")
print("C. States that turned the money down for both FY2023 and FY2024")
d23="Alaska,Arizona,Maine,Montana,New Mexico,Oregon,South Dakota,Washington,Wyoming".split(",")
d24="Alaska,Arizona,Arkansas,California,Idaho,Maine,Montana,Nevada,Oregon,South Carolina,South Dakota,Utah,Vermont,Washington".split(",")
both=[s for s in d23 if s in d24]; print("  ",both)
for y in("fy25","fy26"): print("  ",y,f"${d.loc[both,'allot_'+y].sum():,.0f}")
print("   their lead lines (EPA 2025):",f"{d.loc[both,L].sum():,}"); x26=d.loc[both,"allot_fy26"].sum()
print("   homes that FY26 money could cover:",f"{x26/9015:,.0f} to {x26/5328:,.0f} at EPA's 2023 cost range")
print("   check: FY23 declined", f"{d.loc[d23,'allot_fy23'].sum():,.0f}", "memo says 231,532,000; FY24", f"{d.loc[d24,'allot_fy24'].sum():,.0f}","memo says 420,405,000")
