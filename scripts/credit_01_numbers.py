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
ck("families' share of the dollars, percent",kid_d/d*100,95,.5); ck("second letter gain, tenths of a point",(14.9-12.3)*10,26,0.01)
# The example in "The fix": 10,000 letters. Low cost: Advocate 2026, $1.13 and $2.02. High cost: inspector general 2018, $1.8 million of labor over about 175,000 refunds.
each=1.8e6/175000; ck("higher handling cost per claim, dollars",each,10,.5)
for name,rate,claims,paid,lo,hi in(("2023 rate",.026,260,4e5,12e3,14e3),("2010 rate",.16,1600,2.4e6,15e3,28e3)):
    k=10000*rate; ck(f"{name}: claims",k,claims,.5); ck(f"{name}: credit paid",k*1531,paid,6e4); ck(f"{name}: low cost",11300+k*2.02,lo,6e2); ck(f"{name}: high cost",11300+k*each,hi,6e2)
t4=T.text(R+"bhargava_manoli_2015.pdf"); ck("families earning $30,000 or more, percent (table 8)",6631/11432*100,58,.5); ck("$1,531 in weeks of pay at $30,000, x10",1531/(30000/52)*10,26,1); ck("  table 8 row found",bool(re.search(r"0\.16 6,631 (--|\u2014) (--|\u2014) 0\.16 6,631",t4)),1,0)
for q in("0.14 $546 0.01 0.17 $294 0.10 $1,570","0.31 $242 0.21 $1,643"): ck("  table 4 row found: "+q,q in t4,1,0)
# Things we say are NOT there. These must stay absent.
ck("Advocate's 2026 report mentions the 2010 test",len(re.findall("Bhargava|Manoli",T.text(R+"nta_2026.pdf"))),0,0)
irm=T.text(R+"irm21_6_3.html"); i=irm.rfind("(EITC) - CP 09 / CP 27 If taxpayer appears"); sec=irm[i:irm.find("21.6.3.4.2.7.9 (",i)]
ck("IRS manual: CP 09 section found",i>0 and len(sec)>3000,1,0); ck("IRS manual: CP 09 section mentions a second letter",len(re.findall(r"second (notice|letter|CP)|follow-?up (notice|letter)|reminder",sec,re.I)),0,0)
h=open(R+"part_state.html",encoding="utf8").read(); import pandas as pd,io; q=pd.read_html(io.StringIO(h))[0]; s=pd.Series(q.iloc[1:,1].str.rstrip("%").astype(float).values,index=q.iloc[1:,0])
ck("national rate 2023 x10",float(q.iloc[0,1].rstrip("%"))*10,822,0); print("lowest",s.nsmallest(5).to_dict(),"highest",s.nlargest(3).to_dict())
print("ALL CLAIMS MATCH" if not bad else f"{bad} DO NOT MATCH"); sys.exit(bool(bad))
