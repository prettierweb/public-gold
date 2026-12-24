"""Does our copy of the 1984 formula reproduce HHS's own published state amounts for FY2016 to FY2020?"""
import re,sys,pdfplumber,pandas as pd
from heat_formula import f1984
from heat_01_extract import ST,R
d=pd.read_csv("data/clean/heat_allotments.csv",index_col=0); old=d.pct_1981.to_dict()
p=pdfplumber.open(R+"formula1984_fy21_body.pdf"); T=[pg.extract_text() or "" for pg in p.pages]
need={}
for t in T[27:30]:
    for n in ST:
        m=re.search(rf"^{re.escape(n)} ((?:[\d.]+% ?){{5}})$",t,re.M)
        if m: need[n]=[float(x) for x in re.findall(r"([\d.]+)%",m[1])]
assert len(need)==51,[n for n in ST if n not in need]
pub={y:{} for y in range(2016,2021)}; cur=None
for t in T[6:17]:
    for l in t.split("\n"):
        m=re.search(r"\bFY 20(16|17|18|19|20)\b",l) 
        if m and len(l)<100 and (l.startswith("FY 20") or l.startswith("Table")): cur=2000+int(m[1])
        m=re.match(r"^([A-Z][A-Za-z ]+?) (?:Ceiling|Hold Harmless|1984-Formula Per).* (-?)\$([\d,]+)$",l)
        if m and m[1] in ST and cur: pub[cur][m[1]]=float(m[3].replace(",",""))*(-1 if m[2] else 1)
LIMIT={2016:70e3}  # average miss per state we have looked at and accept, in dollars. Every other year has to be under 16,000
X={2016:491e6,2017:491e6,2018:678.5e6,2019:716e6,2020:1428e6}; out=[]
for i,y in enumerate(X):
    nd={s:need[s][i] for s in ST}; a=f1984(nd,old,1.975e9+X[y]); b=f1984(nd,old,1.975e9)
    e={s:(a[s]-b[s])-pub[y][s] for s in pub[y]}; w=max(e,key=lambda s:abs(e[s]))
    print(y,"states read",len(pub[y]),"published sum",f"{sum(pub[y].values()):,.0f}","mean abs error",f"{sum(map(abs,e.values()))/len(e):,.0f}","worst",w,f"{e[w]:,.0f}")
    miss=sum(map(abs,e.values()))/len(e)
    if len(e)!=51 or miss>LIMIT.get(y,16e3): sys.exit(f"{y}: our copy of the formula no longer matches HHS ({len(e)} states read, average miss {miss:,.0f})")
    out+=[(y,s,pub[y][s],round(a[s]-b[s])) for s in pub[y]]
pd.DataFrame(out,columns=["fy","state","hhs_1984_amount","our_1984_amount"]).to_csv("data/clean/heat_formula_check.csv",index=False)
