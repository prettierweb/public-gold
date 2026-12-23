"""Low income households and what they pay for home energy, by state, from Census ACS 2024 1-year household microdata.
Low income = federal LIHEAP ceiling: income at or under the greater of 150% of the 2024 poverty guideline or 60% of state median
income. State median is worked out here from 4-person family incomes in the same file and scaled by household size (45 CFR 96.85).
Energy = electricity + gas + other fuel, ALL uses. It is not heating and cooling only, so it is a cross-check on HHS, not a copy."""
import zipfile,pandas as pd,numpy as np
Z="data/raw/heat/acs2024_pums_hus.zip"
C=["STATE","TYPEHUGQ","NP","WGTP","ADJHSG","ADJINC","HINCP","FINCP","NPF","ELEP","ELEFP","GASP","GASFP","FULP","FULFP","HFL"]
z=zipfile.ZipFile(Z); fs=[n for n in z.namelist() if n.lower().endswith(".csv")]; print(fs)
h=pd.concat([pd.read_csv(z.open(f),usecols=lambda c:c in C or c=="ST") for f in fs]); h=h.rename(columns={"ST":"STATE"})
h=h[(h.TYPEHUGQ==1)&(h.NP>0)&h.HINCP.notna()]; print("occupied homes",f"{h.WGTP.sum():,}")
h["inc"]=h.HINCP*h.ADJINC/1e6; hs=h.ADJHSG/1e6
def med(g):
    g=g.sort_values("f"); c=g.WGTP.cumsum(); return g.f[c>=c.iloc[-1]/2].iloc[0]
q=h[(h.NPF==4)&h.FINCP.notna()].copy(); q["f"]=q.FINCP*q.ADJINC/1e6; smi=q.groupby("STATE")[["f","WGTP"]].apply(med); print("4-person median income range",smi.min(),smi.max())
adj=np.where(h.NP<=6,.52+.16*(h.NP-1),1.32+.03*(h.NP-6))
base,step=h.STATE.map({2:18810,15:17310}).fillna(15060),h.STATE.map({2:6730,15:6190}).fillna(5380)   # 2024 HHS poverty guidelines
h["low"]=h.inc<=np.maximum(1.5*(base+step*(h.NP-1)),.6*h.STATE.map(smi)*adj)
for v,f,m in(("ELEP","ELEFP",12),("GASP","GASFP",12),("FULP","FULFP",1)):
    print(v,"flag values",h[f].value_counts().to_dict() if f in h else "none"); x=h[v].where(h[v]>3,0) if f not in h else h[v].where(h[f]==h[f].max(),0)
    h[v+"y"]=x.fillna(0)*m*hs
h["en"]=h.ELEPy+h.GASPy+h.FULPy
l=h[h.low]; W=l.WGTP; g=lambda s:(s*W).groupby(l.STATE).sum()
o=pd.DataFrame({"low_income_homes_2024":W.groupby(l.STATE).sum(),"low_income_energy_dollars_2024":g(l.en),"low_income_income":g(l.inc.clip(lower=0)),
 "all_homes_2024":h.groupby("STATE").WGTP.sum(),"low_income_renters_no_heat_bill":0})
o["energy_share_2024"]=o.low_income_energy_dollars_2024/o.low_income_energy_dollars_2024.sum()*100
o["homes_share_2024"]=o.low_income_homes_2024/o.low_income_homes_2024.sum()*100
o["avg_energy_bill_low_income"]=o.low_income_energy_dollars_2024/o.low_income_homes_2024
o["energy_burden_pct"]=o.low_income_energy_dollars_2024/o.low_income_income*100
F=dict(zip([1,2,4,5,6,8,9,10,11,12,13,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35,36,37,38,39,40,41,42,44,45,46,47,48,49,50,51,53,54,55,56],__import__("heat_01_extract").ST))
o.index=[F[i] for i in o.index]; o.index.name="state"; o=o.drop(columns=["low_income_renters_no_heat_bill"]).round(4); assert len(o)==51
print("low income homes",f"{o.low_income_homes_2024.sum():,}","(HHS says 35.96 million, 2023 CPS)","energy bill total",f"{o.low_income_energy_dollars_2024.sum():,.0f}")
o.to_csv("data/clean/heat_census_need.csv")
