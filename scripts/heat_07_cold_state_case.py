"""The best case for today's split: do the states that get more per home also face the heavier heating and cooling burden?
Uses HHS's own FY2019 heating-and-cooling-only figures (FY2020 formula report, Table 13)."""
import re,pdfplumber,pandas as pd
from heat_01_extract import ST
p=pdfplumber.open("data/raw/heat/formula_fy20_body.pdf"); r={}
for pg in p.pages[54:58]:
    t=pg.extract_text() or ""
    for n in ST:
        m=re.search(rf"^{re.escape(n)} \$([\d,]+) \$([\d,]+) ([\d.]+)% \$(\d+) ([\d.]+)%",t,re.M)
        if m and n not in r: r[n]=[float(x.replace(",","")) for x in m.groups()]
print("rows",len(r),[n for n in ST if n not in r])
d=pd.DataFrame(r,index=["grant_fy19","heat_cool_bill","heat_cool_burden_pct","grant_per_home","share_of_bill_pct"]).T; d.index.name="state"
print("check: grant total",f"{d.grant_fy19.sum():,.0f}"); d["share_check"]=d.grant_per_home/d.heat_cool_bill*100; print("share recomputed, biggest gap",round((d.share_check-d.share_of_bill_pct).abs().max(),2))
rk=lambda a,b:round(a.rank().corr(b.rank()),2)
print("rank corr of dollars per home with heating+cooling burden",rk(d.grant_per_home,d.heat_cool_burden_pct),"and with the bill",rk(d.grant_per_home,d.heat_cool_bill))
print("share of bill covered, lowest",d.share_of_bill_pct.sort_values().head(6).to_dict(),"highest",d.share_of_bill_pct.sort_values().tail(6).to_dict())
print("burden highest",d.heat_cool_burden_pct.sort_values().tail(6).to_dict(),"lowest",d.heat_cool_burden_pct.sort_values().head(6).to_dict())
x=pd.read_csv("data/clean/heat_shutoffs.csv",index_col=0); print("shutoffs 2024 vs share of heating+cooling bill covered FY2019",rk(x.shutoffs_per_100.loc[d.index],d.share_of_bill_pct),"vs heating+cooling burden",rk(x.shutoffs_per_100.loc[d.index],d.heat_cool_burden_pct))
g="Alabama Arizona Arkansas Florida Georgia Mississippi Nevada Oklahoma Tennessee Texas Virginia".split()+["New Mexico","North Carolina","South Carolina"]
print("average share covered, 14 always-gain states",round((d.grant_fy19[g].sum()/(d.grant_fy19/d.share_of_bill_pct*100)[g].sum())*100,1),"rest",round(d.grant_fy19.drop(g).sum()/(d.grant_fy19/d.share_of_bill_pct*100).drop(g).sum()*100,1))
d.drop(columns="share_check").to_csv("data/clean/heat_hhs_fy2019_bills.csv")
