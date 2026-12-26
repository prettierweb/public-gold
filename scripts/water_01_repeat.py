"""Which community water systems keep starting new health violations, where, and over what.
The table has no names. Most of these systems are small, and some are named after a street, a school or a person. The EPA ID finds the public record."""
import zipfile,csv,io,collections,pandas as pd
z=zipfile.ZipFile("data/raw/sdwa/SDWA_latest.zip"); csv.field_size_limit(10**9)
rd=lambda n: csv.DictReader(io.TextIOWrapper(z.open(n),encoding="latin1"))
ref={(r["VALUE_TYPE"],r["VALUE_CODE"]):r["VALUE_DESCRIPTION"] for r in rd("SDWA_REF_CODE_VALUES.csv")}
S={r["PWSID"]:r for r in rd("SDWA_PUB_WATER_SYSTEMS.csv") if r["PWS_ACTIVITY_CODE"]=="A" and r["PWS_TYPE_CODE"]=="CWS"}
Y=collections.defaultdict(set); C=collections.defaultdict(lambda:collections.defaultdict(set)); O=set()
for r in rd("SDWA_VIOLATIONS_ENFORCEMENT.csv"):
    p=r["PWSID"]
    if p not in S or r["IS_HEALTH_BASED_IND"]!="Y": continue
    y=r["COMPL_PER_BEGIN_DATE"][-4:]
    if y.isdigit() and 2016<=int(y)<=2026:
        Y[p].add(int(y)); C[p][r["RULE_CODE"]].add(int(y))
    if r["VIOLATION_STATUS"] in("Unaddressed","Addressed"): O.add(p)
rows=[]
for p,v in Y.items():
    s=S[p]; top=max(C[p],key=lambda k:len(C[p][k]))
    rows.append(dict(pwsid=p,agency=s["PRIMACY_AGENCY_CODE"],owner=s["OWNER_TYPE_CODE"],people=int(s["POPULATION_SERVED_COUNT"] or 0),years=len(v),last=max(v),since2022=len([q for q in v if q>=2022]),rule=ref.get(("RULE_CODE",top),top),open=p in O))
d=pd.DataFrame(rows).sort_values(["years","people","pwsid"],ascending=[False,False,True]); d.to_csv("data/clean/water_repeat.csv",index=False)
r=d[d.years>=5]; print(len(r),f"{r.people.sum():,}"); print(r.groupby("rule").agg(n=("people","size"),people=("people","sum")).sort_values("n",ascending=False).head(10))
print(r.groupby("agency").agg(n=("people","size"),people=("people","sum")).sort_values("n",ascending=False).head(15)); print(r.owner.value_counts()); print("still new violations 2025+",(r["last"]>=2025).sum(), "open",r.open.sum())
print(r.head(12).to_string())
