"""FY2026 split as paid, versus (A) the 1984 law with the yearly override removed, (B) a straight split by need.
Need shares: FY2021, the newest full list HHS has published that we could find. Money is the FY2026 regular grant, tribes included."""
import pandas as pd
from heat_formula import *
A=4045e6; NEW=907.348e6; TTA=9.6e6      # Pub. L. 119-75
d=pd.read_csv("data/clean/heat_allotments.csv",index_col=0); c=pd.read_csv("data/clean/heat_census_need.csv",index_col=0)
old,p21=d.pct_1981.to_dict(),d.pct_need_fy21.to_dict(); pool=(A-TTA)*(1-TERR); oldpot=(A-TTA-NEW)*(1-TERR)
act=d.fy26_regular_gross; print(f"pool for states {pool:,.0f}  ACF tables add to {act.sum():,.0f}"); print(f"goes out on 1981 percentages {oldpot:,.0f} = {oldpot/pool:.1%}")
d["low_income_homes"]=c.low_income_homes_2024
d["paid_fy26"]=act; d["paid_share"]=act/act.sum()*100; d["paid_per_low_income_home"]=act/d.low_income_homes
d["if_override_removed"]=pd.Series(f1984(p21,old,A,TTA))*act.sum()/pool; d["if_straight_need_hhs21"]=d.pct_need_fy21/100*act.sum()
d["if_straight_need_census24"]=c.energy_share_2024/100*act.sum()
for k in("override_removed","straight_need_hhs21","straight_need_census24"):
    x=d["chg_"+k]=d["if_"+k]-act; print(f"{k}: moves {x.clip(lower=0).sum():,.0f} ({x.clip(lower=0).sum()/act.sum():.1%}); gain {(x>0).sum()}, lose {(x<0).sum()}")
    for a in(False,True): print("   ",[(s,f"{v/1e6:+.1f}M",f"{v/act[s]:+.0%}") for s,v in x.sort_values(ascending=a).head(10).items()])
o=d[["pct_1981","pct_need_fy21","paid_share","low_income_homes","paid_fy26","paid_per_low_income_home","if_override_removed","chg_override_removed","if_straight_need_hhs21","chg_straight_need_hhs21","if_straight_need_census24","chg_straight_need_census24"]].copy()
o.insert(3,"pct_need_census24",c.energy_share_2024); o["avg_energy_bill_low_income_2024"]=c.avg_energy_bill_low_income; o["energy_burden_pct_2024"]=c.energy_burden_pct
o.round(4).to_csv("data/clean/heat_state_split.csv")
print("same sign, HHS FY2021 vs Census 2024:",int(((o.chg_straight_need_hhs21>0)==(o.chg_straight_need_census24>0)).sum()),"of 51; mismatches",[s for s in o.index if (o.chg_straight_need_hhs21[s]>0)!=(o.chg_straight_need_census24[s]>0)])
print("lose under all three:",[s for s in o.index if max(o.chg_override_removed[s],o.chg_straight_need_hhs21[s],o.chg_straight_need_census24[s])<0]); print("gain under all three:",[s for s in o.index if min(o.chg_override_removed[s],o.chg_straight_need_hhs21[s],o.chg_straight_need_census24[s])>0])
print("dollars per low income home:",o.paid_per_low_income_home.sort_values().round(0).to_dict())
print("spread: US",round(act.sum()/o.low_income_homes.sum(),2))
print("corr paid share vs 1981 pct",round(o.paid_share.corr(o.pct_1981),3),"vs need21",round(o.paid_share.corr(o.pct_need_fy21),3))
w=o.index; print(o[["pct_1981","pct_need_fy21","pct_need_census24","paid_share","chg_override_removed","chg_straight_need_hhs21","chg_straight_need_census24"]].round(2).to_string())
