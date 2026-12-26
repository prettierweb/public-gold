"""Audit 9: how many nursing homes had gone a long time without a standard inspection?
  python scripts/nursing_02_inspection_age.py         offline. Checks that the audit page states the numbers below
  python scripts/nursing_02_inspection_age.py --raw   first recounts them from CMS's yearly provider files, and stops if anything differs
CMS tells states to inspect each home again no later than 15.9 months after its last standard inspection, or about 484 days.
For each date we take the homes first approved at least that long before, and count those whose newest standard inspection was more than 484 days old.
This is our estimate, not a rate CMS publishes, and not proof that a state broke a rule. Homes that closed are missing, and inspections entered late can change it.
Originals: the provider file CMS made each November. Addresses and fingerprints are in audits/09-nursing-home-rn-blind-spot/sources.csv.
CMS's site refused our script for the four older ones on December 26, 2026. If they are missing, open the zip in a normal browser and save the one NH_ProviderInfo file inside it under the name in sources.csv.
Only totals are published. No home, address or federal provider number goes in this repo."""
import csv,datetime as dt,os,sys
from nursing_01_verify import A,bad,check,path,read,rows
LIMIT=round(15.9*365.25/12)
# Every stated number. The date we measured -> homes past the limit, homes old enough to count
N={"2022-09-30":(3994,15076),"2023-09-30":(3522,14873),"2024-09-30":(2750,14761),"2025-09-30":(2502,14677),"2026-09-30":(2359,14646),"2025-06-30":(1836,14667),"2026-06-30":(2063,14633)}
NEW,LISTED=357,269  # April to June 2026, from data/clean/nursing_home_rn_summary.csv

def file(y): return ("pdc" if y=="2026" else "inspection_age")+f"/NH_ProviderInfo_Nov{y}.csv"
def recount():
    from audit_tools import sha
    S={r["file"]:r for r in rows(A+"sources.csv")}
    for y in sorted({d[:4] for d in N}):
        p=path(file(y))
        if not os.path.exists(p): sys.exit(f"missing: {p}\nIt comes from {S[file(y)]['url']}")
        if sha(p)!=S[file(y)]["sha256"]: sys.exit(f"CHANGED since we read it: {file(y)}")
        with open(p,encoding="utf-8-sig",errors="replace",newline="") as f: H=list(csv.DictReader(f))
        check({r["Processing Date"] for r in H},{f"{y}-11-01"},f"processing date, {y}")
        for d in sorted(k for k in N if k[:4]==y):
            limit=str(dt.date.fromisoformat(d)-dt.timedelta(LIMIT)); last=[]
            for r in H:
                if r["Date First Approved to Provide Medicare and Medicaid Services"]>limit: continue
                a,b=r["Rating Cycle 1 Standard Survey Health Date"],r["Rating Cycle 2 Standard Health Survey Date"]; x=a if a<=d else b  # an inspection after the date does not count yet
                if x and x<=d: last.append(x)
            check((sum(x<limit for x in last),len(last)),N[d],f"recount for {d}")
    if not bad: print("matches the original files:",len(N),"dates")
def checks():
    page=read(A+"README.md"); T={r["measure"]:r["value"] for r in rows("data/clean/nursing_home_rn_summary.csv")}; share=lambda d:f"{100*N[d][0]/N[d][1]:.2f}%"
    check(LIMIT,484,"15.9 months in days"); check((T["additional_2026Q2"],T["zero_2026Q2"]),(str(NEW),str(LISTED)),"the two groups today")
    for d,(old,all_) in N.items(): day=dt.date.fromisoformat(d); check(f"| {day:%B} {day.day}, {day.year} | {all_:,} | {old:,} | {share(d)} |" in page,True,f"README row for {d}")
    for w in(f"fell from {share('2022-09-30')} in September 2022 to {share('2026-09-30')} in September 2026",f"rose from {share('2025-06-30')} to {share('2026-06-30')} between June 2025 and June 2026",f"{100*NEW/LISTED:.1f}% longer"): check(w in page,True,f"README says: {w}")
def main():
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if "--raw" in sys.argv: recount()
    checks()
    if bad: sys.exit(f"{len(bad)} stated number(s) do not match")
    print("ALL STATED NUMBERS MATCH. Past 484 days: "+", ".join(f"{d} {100*a/b:.2f}%" for d,(a,b) in N.items()))
if __name__=="__main__": main()
