"""Do power shutoffs line up with thin LIHEAP money? Shutoffs: EIA Form 112, year 2024. EIA's own site refused our automated request,
so this uses the Energy Equity Project workbook of EIA's utility file. State total = utilities + EIA's 'State Adjustment' rows."""
import pandas as pd,numpy as np
from heat_01_extract import ST
AB="AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split()
F="data/raw/heat/eep_eia112_2024.xlsx"; m=pd.concat([pd.read_excel(F,sheet_name=s) for s in("Utility Monthly","State Adjustments")]); e=m[m.energy_type=="electric"]
g=e.groupby("state"); cust=e.groupby(["state","month"]).customer_count.sum().groupby("state").mean()
x=pd.DataFrame({"shutoffs_2024":g.shutoffs.sum(),"final_notices_2024":g.final_notices.sum(),"customers":cust}).loc[AB]; x.index=ST; x.index.name="state"
print("US shutoffs",f"{x.shutoffs_2024.sum():,.0f}",{s:round(x.shutoffs_2024[s]) for s in("Texas","Florida","Oklahoma","Tennessee","California")},"customers",f"{x.customers.sum():,.0f}")
x["shutoffs_per_100"]=x.shutoffs_2024/x.customers*100
o=pd.read_csv("data/clean/heat_state_split.csv",index_col=0); c=pd.read_csv("data/clean/heat_census_need.csv",index_col=0); a=pd.read_csv("data/clean/heat_allotments.csv",index_col=0)
x["liheap_per_low_income_home_fy26"]=o.paid_per_low_income_home; x["low_income_homes"]=o.low_income_homes; x["burden"]=o.energy_burden_pct_2024
x["bill"]=o.avg_energy_bill_low_income_2024; x["low_income_rate"]=c.low_income_homes_2024/c.all_homes_2024*100; x["fy25"]=a.fy25_regular_gross/o.low_income_homes
rk=lambda p,q:p.rank().corr(q.rank())
A,B=x.liheap_per_low_income_home_fy26,x.shutoffs_per_100
print("states",len(x),"| rank corr",round(rk(A,B),2),"| plain corr",round(A.corr(B),2),"| FY2025 money",round(rk(x.fy25,B),2))
rng=np.random.default_rng(1); b=[rk(A.iloc[i],B.iloc[i]) for i in (rng.integers(0,51,51) for _ in range(5000))]; print("   95% range by resampling states",np.percentile(b,[2.5,97.5]).round(2))
pm=[abs(rk(A,pd.Series(rng.permutation(B.values),index=A.index))) for _ in range(5000)]; print("   chance shuffles this strong:",np.mean(np.array(pm)>=abs(rk(A,B))))
print("other suspects, rank corr with shutoffs: average low income energy bill",round(rk(x.bill,B),2),"| burden",round(rk(x.burden,B),2),"| share of homes low income",round(rk(x.low_income_rate,B),2))
S0=set("Alabama Arkansas Delaware Florida Georgia Kentucky Louisiana Maryland Mississippi Oklahoma Tennessee Texas Virginia".split())|{"District of Columbia","North Carolina","South Carolina","West Virginia"}
for n,i in(("Census South only",[s for s in x.index if s in S0]),("outside the South",[s for s in x.index if s not in S0])): print("  ",n,len(i),round(rk(A[i],B[i]),2))
def part(p,q,z):
    p,q=p.rank(),q.rank(); Z=np.column_stack([np.ones(len(p))]+[t.rank() for t in z]); r=lambda v:v-Z@np.linalg.lstsq(Z,v,rcond=None)[0]; return np.corrcoef(r(p.values),r(q.values))[0,1]
so=pd.Series([s in S0 for s in x.index],index=x.index).astype(float)
print("   after holding share low income constant",round(part(A,B,[x.low_income_rate]),2),"| after holding South constant",round(part(A,B,[so]),2),"| both",round(part(A,B,[so,x.low_income_rate]),2))
print(x.sort_values("shutoffs_per_100",ascending=False)[["shutoffs_per_100","liheap_per_low_income_home_fy26"]].round(1).head(8).to_string()); print(x.sort_values("shutoffs_per_100")[["shutoffs_per_100","liheap_per_low_income_home_fy26"]].round(1).head(8).to_string())
print("low money, low shutoffs:",x[(A<A.median())&(B<B.median())].index.tolist())
x.drop(columns="fy25").round(3).to_csv("data/clean/heat_shutoffs.csv")
