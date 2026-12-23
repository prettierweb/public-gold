"""Recalculate the numbers in audit 5 from the IRS study's own tables."""
import sys; sys.path.insert(0,"scripts"); import re,audit_tools as T
R="data/raw/05-worker-credit/"; t=T.text(R+"gap_ty22.pdf"); bad=0
def ck(n,got,want,tol):
    global bad; ok=abs(got-want)<=tol; bad+=not ok; print("ok  " if ok else "FAIL",f"{n}: {got:,.0f} (stated {want:,.0f})")
m=re.search(r"Nonclaimants (\d+),000 \$(\d+),000,000",t); n,d=int(m[1])*1e3,int(m[2])*1e6
ck("returns that looked eligible and did not claim",n,452000,0); ck("dollars",d,848e6,0); ck("average",d/n,1900,30)
p=re.search(r"Self-Prepared on Paper 115,000 66,000 49,000 57%",t); ck("paper filer row found",bool(p),1,0)
nokid_n,nokid_d=140000+24000+4000,38e6+7e6+1e6        # Table 6
kid_d=121e6+306e6+375e6                               # Table 7; counts there are rounded to 100,000, so use the total less Table 6
for a in ("140,000","$38,000,000","24,000","$7,000,000","$1,000,000","121,000,000","306,000,000","375,000,000"): ck(f"  table value {a} present",a in t,1,0)
ck("no children: returns",nokid_n,168000,0); ck("no children: dollars",nokid_d,46e6,0); ck("no children: average",nokid_d/nokid_n,274,1)
ck("children: dollars",kid_d,802e6,0); ck("children: average",kid_d/(n-nokid_n),2800,30); ck("parts add to total",nokid_d+kid_d,d,1e6)
ck("families' share of the dollars, percent",kid_d/d*100,95,.5); ck("second letter gain, tenths of a point",(14.9-12.3)*10,26,0.01); ck("example: added claims from 40,000 letters",40000*.026,1000,50); ck("example: dollars",40000*.026*2800,2.9e6,5e4)
h=open(R+"part_state.html",encoding="utf8").read(); import pandas as pd,io; q=pd.read_html(io.StringIO(h))[0]; s=pd.Series(q.iloc[1:,1].str.rstrip("%").astype(float).values,index=q.iloc[1:,0])
ck("national rate 2023 x10",float(q.iloc[0,1].rstrip("%"))*10,822,0); print("lowest",s.nsmallest(5).to_dict(),"highest",s.nlargest(3).to_dict())
print("ALL CLAIMS MATCH" if not bad else f"{bad} DO NOT MATCH"); sys.exit(bool(bad))
