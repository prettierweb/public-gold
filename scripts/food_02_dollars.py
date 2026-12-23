"""Join USDA's map with USDA's eligible-child estimates, then test the dollar figure against real spending.
Reads only files in data/raw/food. Writes data/clean/food_summer_ebt_by_state.csv"""
import re,html,pandas as pd,pdfplumber
from datetime import date
from food_01_participation import read
R="data/raw/food/"
# 1. USDA estimate of eligible children (thousands) and dollars, by state
t=html.unescape(re.sub(r'<[^>]+>','|',open(R+"estimated_eligible_2024-12-14_wayback.html",encoding="utf8").read()))
t=re.sub(r'[\s|]*\|[\s|]*','|',t); rows={}
for m in re.finditer(r'\|([A-Z][A-Za-z .]+)\|(?:[\d,]+|not applicable)\|[\d,]+\|([\d,]+)\|\$([\d,]+)',t):
    rows[m.group(1).strip()]=(int(m.group(2).replace(",",""))*1000,int(m.group(3).replace(",","")))
e=pd.DataFrame(rows,index=["eligible_children_usda","benefit_dollars_usda"]).T; print("rows read from USDA table:",len(e))
fix=lambda s:"District of Columbia" if s=="dc" else s.replace("-"," ").title()
maps={y:{fix(k):v for k,v in read(R+f)[0].items()} for y,f in
      {"2024":"usda_map_2024-08-01_wayback.html","2025":"usda_map_2025-09-01_wayback.html","2026":"fna_participating.html"}.items()}
for y in maps: e["status_"+y]=pd.Series(maps[y])
st=e[e.status_2026.notna()].copy(); assert len(st)==51
# 2. National test: real FY2025 spending against the same USDA table for places that took part
with pdfplumber.open(R+"keydata_2026-08.pdf") as p: k=p.pages[26].extract_text()
assert "Table 16c" in k
fy25=k[k.index("FY 2025"):k.index("FY 2026\n")]
tot=[int(x.replace(",","")) for x in re.search(r'^Total (\d[\d,]*) ([\d,]+) ([\d,]+) ([\d,]+) ([\d,]+)$',fy25,re.M).groups()]
net,admin=tot[1],tot[2]
terr=e[e.status_2026.isna()].benefit_dollars_usda.sum()
in25=st[st.status_2025=="Participating"].benefit_dollars_usda.sum()+terr
lo=net/(in25+st.loc["Oklahoma","benefit_dollars_usda"]); hi=net/in25
print(f"FY2025 federal grocery dollars {net:,}; federal half of admin {admin:,}")
print(f"  USDA table total for places in the program in 2025: {in25:,}; real spending was {hi:.1%} of it ({lo:.1%} if all of Oklahoma is added)")
print(f"  federal grocery dollars per $1 of state admin (state half = federal half): {net/admin:.1f}")
print(f"  state admin per child at OIG's 23.2 million children: ${admin/23.2e6:.2f}; federal groceries per child ${net/23.2e6:.0f}")
# 3. Who was out, each year
for y in ("2024","2025","2026"):
    o=st[st["status_"+y]=="Not participating"]; c,d=o.eligible_children_usda.sum(),o.benefit_dollars_usda.sum()
    print(f"{y}: {len(o)} states out | {c:,} children | ceiling ${d:,} | scaled ${d*lo:,.0f} | {', '.join(o.index)}")
a=st[(st[["status_2024","status_2025","status_2026"]]=="Not participating").all(axis=1)]
print("out all three summers:",len(a),", ".join(a.index),f"{a.eligible_children_usda.sum():,}")
st["scaled_dollars_2026"]=(st.benefit_dollars_usda*lo).round(0).where(st.status_2026=="Not participating")
# 4. State cost figures read in official papers (state share only)
cost={"Texas":(60_000_000,"tx_senate_journal_2025-06-02.html"),"Georgia":(2_000_000,"ga_hb974_vetoes_2026-05-12.pdf lines 1964 and 2580"),
 "Oklahoma":(3_500_000,"ok_sb194_fiscal.pdf"),"Alaska":(902_700,"ak_sb13_fiscal_2025.pdf (yearly, after start-up)"),"Wyoming":(711_000,"wy_final_report_2026-10.pdf")}
st["state_admin_cost"]=pd.Series({k:v[0] for k,v in cost.items()}); st["state_admin_cost_source"]=pd.Series({k:v[1] for k,v in cost.items()})
for s,(c,_) in cost.items():
    n=38241 if s=="Wyoming" else st.loc[s,"eligible_children_usda"]; print(f"  {s}: ${c:,} = ${c/n:.2f} per child")
# 5. Wyoming clock and the 2027 calendar
print("Wyoming: order to first benefits",(date(2026,7,2)-date(2026,4,15)).days,"days; plan sent to approved",(date(2026,6,3)-date(2026,5,6)).days,
 "days; plan sent",(date(2026,5,6)-date(2026,2,15)).days,"days after Feb 15; served vs USDA table",38241/st.loc["Wyoming","eligible_children_usda"]-1)
print("USDA rule date is",(date(2027,1,1)-date(2026,8,15)).days,"days before the date in the law; Indiana wrote",(date(2027,1,1)-date(2026,12,10)).days,"days before the law's date")
s26=st[st.status_2026=="Not participating"]; i=s26.loc["Indiana"]
print("Indiana:",f"{i.eligible_children_usda:,} children, ceiling ${i.benefit_dollars_usda:,}, scaled ${i.scaled_dollars_2026:,.0f}")
st.index.name="state"; st.to_csv("data/clean/food_summer_ebt_by_state.csv")
# 6. Donated food: EPA's one national figure
g,n=7814310,7341283; print(f"EPA 2019 donated {g:,} tons, could not be used {g-n:,} tons, {(g-n)/g:.2%}; factor 372.5 x 1,270 food banks = {372.5*1270:,.0f}")
x=3700112+1633888; print(f"  supermarket + wholesale donations before rejects {x:,} tons")
