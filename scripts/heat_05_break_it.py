"""Try to break the finding.
1. HHS has not published need shares since FY2021. Work back from the FY2026 and FY2027 checks to the shares HHS must have used,
   where the rules let us, and see whether winners and losers change.  2. Older HHS vintages.  3. Is the 1981 split really closer to
   hardship (energy burden) than need by spending?  4. How much of the gap is the override and how much is the 97 percent floor?"""
import pandas as pd
from heat_formula import *
A,NEW,TTA=4045e6,907.348e6,9.6e6; S=1-TERR
o=pd.read_csv("data/clean/heat_state_split.csv",index_col=0); d=pd.read_csv("data/clean/heat_allotments.csv",index_col=0)
old,p21=d.pct_1981.to_dict(),d.pct_need_fy21.to_dict(); oldpot=(A-TTA-NEW)*S; top=(1.975e9+NEW)*S; act=d.fy26_regular_gross; T=act.sum()
def implied(cur,last,tag):
    held=[s for s in("Minnesota","New York","Wisconsin","Iowa")]; ks=[]
    for s in held: c=old[s]/100*oldpot; ks.append((c-cur[s])/(c-last[s]))
    k=sorted(ks)[1]; print(tag,"cut-back rate on gains read off the frozen states",[round(x,4) for x in ks])
    # base amount at $1.975B: level for states that lose under 1984 rules, slightly less for states that gain
    b=f1984(p21,old,1.975e9); t=f1984(p21,old,1.975e9+NEW)
    p={};kind={}
    for s in old:
        r=cur[s]/last[s]; calc=cur[s] if r<=1 else last[s]+(cur[s]-last[s])/(1-k); inc=calc-old[s]/100*oldpot
        if r<.9706: kind[s]="floor"; continue                     # on the 97 percent floor: share hidden
        if inc<.35e6 and old[s]>1: kind[s]="frozen"; continue     # on the 1984 dollar level: share hidden
        q=(inc+b[s])/top*100
        rate_state=old[s]<1 and p21[s]<old[s] and s!="New Hampshire"
        if rate_state: kind[s]="small-state rate"; continue
        if s in("Texas","Florida","Georgia","Arizona","Nevada"): kind[s]="capped"; continue
        p[s]=q; kind[s]="read"
    rest=[s for s in old if s not in p]; left=100-sum(p.values()); z=sum(p21[s] for s in rest)
    f={s:p.get(s,p21[s]*left/z) for s in old}
    print(f"  read directly for {len(p)} states holding {sum(p.values()):.1f}% ; the rest scaled from FY2021 by {left/z:.3f}")
    c=pd.Series({s:p[s]-p21[s] for s in p}); print("  read minus FY2021, biggest:",c.reindex(c.abs().sort_values(ascending=False).index).head(8).round(2).to_dict())
    return f,kind
full25=d.fy25_regular_gross; a26,k26=implied(act.to_dict(),full25.to_dict(),"FY2026"); a27,k27=implied((d.fy27_first90_gross/.9).to_dict(),act.to_dict(),"FY2027")
def show(n,p):
    p=dict(p); x=pd.Series(p)/100*T-act; y=pd.Series(f1984(p,old,A,TTA))*T/((A-TTA)*S)-act
    print(f"{n}: override removed moves {y.clip(lower=0).sum()/1e6:,.0f}M ({(y>0).sum()} gain); straight need moves {x.clip(lower=0).sum()/1e6:,.0f}M ({(x>0).sum()} gain)")
    print("    straight need:",{s:f"{x[s]/1e6:+.0f}M" for s in("Texas","Florida","Georgia","Arizona","Nevada","California","North Carolina","New York","Minnesota","Wisconsin","Illinois","Pennsylvania","Michigan","Massachusetts","Maine","North Dakota")})
    print("    override off: ",{s:f"{y[s]/1e6:+.0f}M" for s in("Texas","Florida","Georgia","Arizona","Nevada","California","North Carolina","New York","Minnesota","Wisconsin","Illinois","Pennsylvania","Michigan","Massachusetts","Maine","North Dakota")}); return x,y
print("\n1-2. Need shares from different years"); R={}
import re,pdfplumber
pg=[(q.extract_text() or "") for q in pdfplumber.open("data/raw/heat/formula1984_fy21_body.pdf").pages[27:30]]
v={s:[float(z) for z in re.findall(r"([\d.]+)%",m[1])] for t in pg for s in old for m in [re.search(rf"^{re.escape(s)} ((?:[\d.]+% ?){{5}})$",t,re.M)] if m}
for n,p in(("HHS FY2016",{s:v[s][0] for s in v}),("HHS FY2020",{s:v[s][4] for s in v}),("HHS FY2021",p21),("implied FY2026",a26),("implied FY2027",a27),("Census 2024 bills",o.pct_need_census24.to_dict())): R[n]=show(n,p)
al=[s for s in old if all(R[n][i][s]>0 for n in R for i in(0,1))]; lo=[s for s in old if all(R[n][i][s]<0 for n in R for i in(0,1))]
print("gain in every version:",al); print("lose in every version:",lo); print("flip:",[s for s in old if s not in al+lo])
print("\n3. Per low income home, all 51")
w=o.low_income_homes; o["bill_share"]=o.paid_per_low_income_home/o.avg_energy_bill_low_income_2024*100
print("rank corr of dollars per home with energy burden:",round(o.paid_per_low_income_home.rank().corr(o.energy_burden_pct_2024.rank()),2),"with average bill:",round(o.paid_per_low_income_home.rank().corr(o.avg_energy_bill_low_income_2024.rank()),2))
print("burden by group: gain",round((o.energy_burden_pct_2024*w)[al].sum()/w[al].sum(),2),"lose",round((o.energy_burden_pct_2024*w)[lo].sum()/w[lo].sum(),2))
print("dollars per home by group: gain",round(o.paid_fy26[al].sum()/w[al].sum(),2),"lose",round(o.paid_fy26[lo].sum()/w[lo].sum(),2)); print("homes: gain",f"{w[al].sum():,}","lose",f"{w[lo].sum():,}")
print("share of average all-use energy bill covered: lowest",o.bill_share.sort_values().head(5).round(1).to_dict(),"highest",o.bill_share.sort_values().tail(5).round(1).to_dict())
print("\n4. Which rule does the holding? (need shares FY2021)")
hy=pd.Series(hybrid(p21,old,A,NEW)); full=pd.Series(f1984(p21,old,A,TTA)); st=pd.Series(p21)/100*(A-TTA)*S
print(f"  straight need vs 1984 law: {(full-st).clip(lower=0).sum()/1e6:,.0f}M moved by the 1984 hold-harmless rules; 1984 law vs yearly split: {(hy-full).clip(lower=0).sum()/1e6:,.0f}M moved by the override; yearly split vs checks paid: {(act-hy).clip(lower=0).sum()/1e6:,.0f}M (97% floor plus newer data)")
r=act/full25; print("  FY2026 vs FY2025 change: min",round(r.min(),4),"max",round(r.max(),4),"at the 97% floor:",[s for s in old if abs(r[s]-.97)<.0002])
pd.DataFrame({"fy21":p21,"implied_fy26":a26,"how_fy26":k26,"implied_fy27":a27,"how_fy27":k27}).round(4).rename_axis("state").to_csv("data/clean/heat_need_share_vintages.csv")
print("\n5. Phase-in: everyone keeps at least this share of FY2026 dollars, statute otherwise as written")
for h in(.97,.95,.90,.85):
    x,k=ratchet((full*T/full.sum()).to_dict(),{s:act[s] for s in old},h); x=pd.Series(x); print(f"  floor {h:.0%}: moves {(x-act).clip(lower=0).sum()/1e6:,.0f}M in year one; Texas {x['Texas']-act['Texas']:+,.0f}, Minnesota {x['Minnesota']-act['Minnesota']:+,.0f}")
print("\n6. What the moved money equals, at HHS's FY2023 average heating benefit of $606")
for n in("HHS FY2020","HHS FY2021","implied FY2026","implied FY2027"):
    y=R[n][1]; m=y.clip(lower=0).sum(); x,k=ratchet({s:act[s]+y[s] for s in old},{s:act[s] for s in old}); x=pd.Series(x)
    print(f"  {n}: {m/1e6:,.0f}M = {m/606:,.0f} benefits; with the 97% floor kept, year one moves {(x-act).clip(lower=0).sum()/1e6:,.0f}M, deepest cut {(x/act-1).min():.1%}, Texas {(x-act)['Texas']/1e6:+.1f}M, New York {(x-act)['New York']/1e6:+.1f}M, Minnesota {(x-act)['Minnesota']/1e6:+.1f}M")
v=pd.read_csv("data/clean/heat_need_share_vintages.csv",index_col=0)
for n,c in(("HHS FY2020","fy20"),("HHS FY2021","fy21"),("implied FY2026","implied_fy26"),("implied FY2027","implied_fy27"),("Census 2024 bills","census24")): v["change_override_removed_"+c]=R[n][1].round(0)
v["in_every_version"]=["gains" if s in al else "loses" if s in lo else "depends" for s in v.index]; v.to_csv("data/clean/heat_need_share_vintages.csv")
print(v.loc[["Texas","Florida","Georgia","Arizona","New York","Minnesota","Wisconsin","Iowa","Maine"],["change_override_removed_fy21","change_override_removed_implied_fy26"]])
