"""The dollar figure in the yearly override works like a dial. What happens if Congress raises it instead of deleting the sentence?
Year one is measured against FY2026 as paid, with the 97 percent floor. 'Settled' is the same total with no floor, compared with today's figure."""
import pandas as pd
from heat_formula import *
A=4045e6; NOW=907.348e6; TTA=9.6e6
d=pd.read_csv("data/clean/heat_allotments.csv",index_col=0)
old,need=d.pct_1981.to_dict(),d.pct_need_fy21.to_dict(); act=d.fy26_regular_gross.to_dict(); T=sum(act.values())
def scaled(x): k=T/sum(x.values()); return {s:v*k for s,v in x.items()}
base=scaled(hybrid(need,old,A,NOW,TTA)); rows=[]
for add in (0,100,250,500,None):
    c=scaled(f1984(need,old,A,TTA) if add is None else hybrid(need,old,A,NOW+add*1e6,TTA))
    settled={s:c[s]-base[s] for s in c}; y1,k=ratchet(c,act); first={s:y1[s]-act[s] for s in c}
    assert abs(sum(y1.values())-T)<1 and min(y1[s]/act[s] for s in act)>.9699
    w=min(settled,key=settled.get)
    rows.append(dict(raise_by_millions="delete" if add is None else add, settled_moved=sum(max(v,0) for v in settled.values())/1e6,
        settled_losers=sum(v<-1e3 for v in settled.values()), biggest_settled_loss=f"{w} {settled[w]/1e6:.1f}", TX=settled["Texas"]/1e6, FL=settled["Florida"]/1e6, MN=settled["Minnesota"]/1e6, NY=settled["New York"]/1e6,
        year1_moved=sum(max(v,0) for v in first.values())/1e6, year1_worst=min(first.values())/1e6))
o=pd.DataFrame(rows).round(1); o.to_csv("data/clean/heat_dial.csv",index=False); print(o.to_string(index=False))
print("rebuilt FY2026 vs as paid, before floor, mean abs miss $M",round(sum(abs(base[s]-act[s]) for s in act)/51/1e6,2))
