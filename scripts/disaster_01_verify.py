"""Audit 10: how much of Nebraska's 2019 flood recovery grant is left before its recorded end date, and has any of it reached Plattsmouth's two water projects?
  python scripts/disaster_01_verify.py         offline. Checks every stated number against data/clean/cdbg_dr_2027_grants.csv, then the page, the findings, the map and the letter
  python scripts/disaster_01_verify.py --raw   first checks that table against the original reports. Needs pdftotext
Offline, the script can only show that the files in this repo agree with each other. The check against the originals is --raw.
hud.gov refuses scripts. --raw reads the November 1 and October 1, 2026 balances from short text copied out by hand, and says so if that text is missing.
The balances cover Nebraska's whole grant, housing included. They cannot show what any one project received.
Addresses and fingerprints are in audits/10-nebraska-disaster-match/sources.csv."""
import csv,json,os,re,subprocess,sys
from datetime import date
from decimal import Decimal as D
A="audits/10-nebraska-disaster-match/"; TABLE="data/clean/cdbg_dr_2027_grants.csv"; LETTER="outreach/nebraska-ded-plattsmouth.md"; R="data/raw/10-nebraska-disaster-match/"
NE="B-19-DF-31-0001"; FIELDS="id kind state grantee award end_date end_date_record_updated undrawn_2026_09_01 undrawn_2026_11_01 value as_of source what_it_is".split()
# Grant: state, award, recorded end date, not drawn on September 1 and on November 1, 2026
GRANTS={NE:("NE",108938000,"2027-07-07",52698113,48660033),"B-18-DP-06-0001":("CA",124155000,"2027-08-20",35411163,30566133),"B-19-UV-15-0002":("HI",40671000,"2027-05-04",12603931,12528301),
 "B-19-DF-40-0001":("OK",36353000,"2027-07-07",12656450,11295678),"B-18-DP-29-0001":("MO",58535000,"2027-08-30",13319104,10899537),"B-19-DF-39-0001":("OH",12305000,"2027-11-30",5115797,5025797),
 "B-19-UV-15-0001":("HI",66890000,"2027-05-04",1343677,1343677),"B-19-DP-29-0001":("MO",9847018,"2027-03-23",295765,290765)}
SEP,NOV=133444000,120609921  # the eight together
N={k:D(v) for k,v in dict(nebraska_award="108938000.00",nebraska_drawn="56333216.81",nebraska_undrawn_sep30="52604783.19",nebraska_undrawn_oct1="52604783",
 plattsmouth_budget="12039167.18",plattsmouth_plan_military="10032639.32",plattsmouth_plan_ded="2006527.86",plattsmouth_estimate="10032689.32",plattsmouth_drawn_q2="127853.38",plattsmouth_correction_q3="-11535.84",
 plattsmouth_drawn="116317.54",plattsmouth_spent_ded="116317.54",plattsmouth_spent_military="0.00",hud_grants="245",hud_grants_no_end_date="73",hud_grants_not_found="6").items()}
COUNTIES={"NE":84,"MO":55,"OK":50,"CA":13,"OH":12,"HI":1}  # on the map
bad=[]
def check(got,want,what):
    if got!=want: bad.append(what); print("MISMATCH",what,"| got",got,"| stated",want)
def rows(p):
    with open(p,encoding="utf8",newline="") as f: return list(csv.DictReader(f))
def read(p):
    with open(p,encoding="utf8") as f: return f.read()
def usd(v): return f"${v:,}"

# 1. Only with --raw: the original reports, against the same stated numbers
def pdf(f,page=None):
    """Text in table mode. Plain copying puts the spending rows on page 111 beside the wrong amounts."""
    r=subprocess.run(["pdftotext","-q","-table","-enc","UTF-8",*(["-f",str(page),"-l",str(page)] if page else []),R+f,"-"],capture_output=True)
    if r.returncode: sys.exit(f"pdftotext could not read {f}")
    return re.sub(r"[ \t]+"," ",r.stdout.decode("utf8","ignore"))
def last(t,label):
    """The last amount on the line that starts with this label, which is the To Date column. More than one answer is a mismatch."""
    x={m[-1] for l in t.splitlines() if l.strip().startswith(label) and (m:=re.findall(r"\(?\$ ?[\d,]+(?:\.\d\d)?\)?",l))}
    return D(re.sub(r"[$, ()]","",x.pop())) if len(x)==1 else sorted(x)
def balances(t):
    """Grant number -> (award, not drawn), from HUD's monthly report."""
    return {g:tuple(int(x.replace(",","")) for x in v) for g,*v in re.findall(r"(B-\d\d-[A-Z]{2}-\d\d-\d{4}) \$ ?([\d,]+) \$ ?([\d,]+)",t)}
def originals():
    from audit_tools import download,have,sha
    need=("ded_report_2026q3.pdf","ded_report_2026q2.pdf","ded_action_plan_2026-03.pdf","hud_report_2026-09-01.pdf","usaspending_","hud_report_2026-1"); by_hand=[]
    for r in rows(A+"sources.csv"):
        f=r["file"]
        if not f.startswith(need): continue
        if not have(R+f):
            if "web-extract" in f: by_hand.append(f); continue
            download(R+f,r["url"],170)
        if sha(R+f)!=r["sha256"]: sys.exit(f"CHANGED since we read it: {f}. Look at it before trusting the old numbers.")
    s=balances(pdf("hud_report_2026-09-01.pdf")); check(len(s),245,"grants in HUD's September 1 report"); check({g:s.get(g) for g in GRANTS},{g:(v[1],v[3]) for g,v in GRANTS.items()},"September 1 balances")
    for g,v in GRANTS.items(): check(json.loads(read(R+f"usaspending_{g}.json"))["period_of_performance"]["end_date"],v[2],f"{g} end date on USAspending")
    q3="ded_report_2026q3.pdf"; t=pdf(q3,111); front=pdf(q3,1)+pdf(q3,2); ded,mil="Nebraska Department of Economic Development1","MILITARY, NEBRASKA DEPARTMENT OF"
    check(("$108,938,000.00" in front,"07/07/2027" in front),(True,True),"award and end date in the state report"); check(last(front,"Total Funds Drawdown"),N["nebraska_drawn"],"drawn from the whole grant")
    for label,k in(("Total Budget","plattsmouth_budget"),("Total Funds Drawdown","plattsmouth_drawn"),("Total Funds Expended","plattsmouth_drawn"),(ded,"plattsmouth_spent_ded"),(mil,"plattsmouth_spent_military")): check(last(t,label),N[k],f"page 111, {label}")
    check(("$10,032,689.32" in t,"($11,535.84)" in t),(True,True),"page 111, estimate and correction"); check(last(pdf("ded_report_2026q2.pdf",117),"Total Funds Drawdown"),N["plattsmouth_drawn_q2"],"drawn one quarter earlier")
    p=pdf("ded_action_plan_2026-03.pdf",136); check(("10,032,639.32" in p,"2,006,527.86" in p,"12,039,167.18" in p),(True,)*3,"plan, page 136")
    if by_hand: print("NOT CHECKED against HUD, because hud.gov refuses scripts. Open these by hand:",", ".join(by_hand))
    else:
        n,o=(balances(re.sub(r"[ \t]+"," ",read(R+f"hud_report_2026-{m}-01.web-extract.txt"))) for m in(11,10)); check({g:n.get(g) for g in GRANTS},{g:(v[1],v[4]) for g,v in GRANTS.items()},"November 1 balances"); check(o.get(NE),(108938000,52604783),"October 1 balance")
        print("October 1 and November 1 were checked against text copied out of HUD's PDFs, not against the PDFs")
    if bad: sys.exit("The original reports do not match what the audit says.")
    print("matches the original reports:",TABLE)

# 2. Every stated number, against the files in this repo
def checks():
    T=rows(TABLE); check(list(T[0]),FIELDS,"columns in the table"); G={r["id"]:r for r in T if r["kind"]=="grant"}; V={r["id"]:r for r in T if r["kind"]!="grant"}
    check(list(G),list(GRANTS),"the eight grants"); check(list(V),list(N),"the other rows")
    for g,w in GRANTS.items():
        if g in G: r=G[g]; check((r["state"],*[r[k] for k in("award","end_date","undrawn_2026_09_01","undrawn_2026_11_01")]),(w[0],*map(str,w[1:])),g)
    for k,w in N.items():
        if k in V: check(V[k]["value"],str(w),k)
    if bad: return
    v={k:D(r["value"]) for k,r in V.items()}; tot=lambda k:sum(int(r[k]) for r in G.values())
    check(len(G),8,"number of grants"); check({r["end_date"][:4] for r in G.values()},{"2027"},"every end date is in 2027"); check((tot("undrawn_2026_09_01"),tot("undrawn_2026_11_01")),(SEP,NOV),"the eight together, September 1 and November 1")
    for k in("undrawn_2026_09_01","undrawn_2026_11_01"): check(max(G.values(),key=lambda r:int(r[k]))["id"],NE,f"Nebraska is the largest, {k}")
    check(v["nebraska_award"]-v["nebraska_drawn"],D("52604783.19"),"award less drawn is what was left on September 30"); check(int(v["nebraska_undrawn_sep30"]),int(v["nebraska_undrawn_oct1"]),"state and HUD agree to the dollar"); check(int(G[NE]["award"]),int(v["nebraska_award"]),"award in both places")
    check(v["plattsmouth_spent_ded"]+v["plattsmouth_spent_military"],v["plattsmouth_drawn"],"the two spending rows add up to the draw"); check(v["plattsmouth_drawn_q2"]+v["plattsmouth_correction_q3"],v["plattsmouth_drawn"],"second quarter less the correction is the third")
    check(v["plattsmouth_plan_military"]+v["plattsmouth_plan_ded"],v["plattsmouth_budget"],"the plan's two lines add up to the budget"); check(v["plattsmouth_estimate"]-v["plattsmouth_plan_military"],D("50.00"),"the estimate is $50 above the plan")
    end=date.fromisoformat(G[NE]["end_date"]); check(end,date(2027,7,7),"Nebraska's end date"); check(end.replace(month=end.month-6),date(2027,1,7),"six months before the end date"); check((end-date(2027,3,21)).days,108,"days from the FEMA work date to the end date")
    # the same numbers in the words people read
    page=read(A+"README.md"); plain=page.replace("*",""); letter=read(LETTER); J=json.loads(read(A+"findings.json"))
    for g,r in G.items(): e=date.fromisoformat(r["end_date"]); check(f"| {g} | {e:%B} {e.day}, 2027 | {usd(int(r['undrawn_2026_09_01']))} | {usd(int(r['undrawn_2026_11_01']))} |" in plain,True,f"README row for {g}")
    check(f"| Total | | {usd(SEP)} | {usd(NOV)} |" in plain,True,"README total row")
    for when,x in(("September 1, 2026",52698113),("September 30, 2026",v["nebraska_undrawn_sep30"]),("October 1, 2026",52604783),("November 1, 2026",48660033)): check(bool(re.search(rf"\| {when} \|[^|]*\| {re.escape(usd(x))} \|",plain)),True,f"README balance for {when}")
    for k in("nebraska_award","hud_grants"): check((usd(int(v[k])) if k=="nebraska_award" else str(v[k])) in page,True,f"README says {k}")
    for k in("nebraska_drawn","plattsmouth_budget","plattsmouth_plan_military","plattsmouth_plan_ded","plattsmouth_estimate","plattsmouth_drawn_q2","plattsmouth_drawn","plattsmouth_spent_military"): check(usd(v[k]) in page,True,f"README says {k}")
    for w in("**Status: draft.","$11,535.84","July 7, 2027","January 7, 2027","March 21, 2027","December 12, 2025","5% State/5% Locals","73 had no end date","six were not found","$200,000","$250,000","116 of the 126"): check(w in page,True,f"README says {w}")
    for w in("DRAFT / NOT SENT","$10,032,689.32",NE,"July 7, 2027","December 12, 2025","5% state and 5% local","AI models helped"): check(w in letter,True,f"letter says {w}")
    check({k:D(str(x)) for k,x in J["numbers"].items()},N,"findings.json numbers"); check(J["totals"],dict(undrawn_2026_09_01=SEP,undrawn_2026_11_01=NOV),"findings.json totals"); check([[str(y) for y in x.values()] for x in J["grants"]],[[r[k] for k in("id","state","end_date","end_date_record_updated","undrawn_2026_09_01","undrawn_2026_11_01")] for r in G.values()],"findings.json grants")
    check((J["sent"],J["status"][:5]),(False,"DRAFT"),"findings.json says it is a draft"); q={(s["url"],s["quote"]) for f in J["findings"] for s in f["sources"]}; c=J["quote_check"]; check((len(q),len({u for u,_ in q})),(c["quotes"],c["pages"]),"quotes and pages"); check(c["found_by_script"]+c["blocked_for_script"]+c["missing"],c["quotes"],"quote check adds up")
    # the map
    F=json.loads(read(A+"grants_2027.geojson"))["features"]; county=[f["properties"] for f in F if "fips" in f["properties"]]; check({s:sum(p["state"]==s for p in county) for s in{p["state"] for p in county}},COUNTIES,"counties on the map"); check((len({p["fips"] for p in county}),len(F)),(sum(COUNTIES.values()),sum(COUNTIES.values())+1),"each county once, and one point")
    check({g for f in F for g in f["properties"]["grants"].split(", ")},set(GRANTS),"grants on the map"); check([p["county"] for p in county if set(p["grant_end_dates"].split(", "))!={GRANTS[g][2] for g in p["grants"].split(", ")}],[],"end dates on the map"); check([k for f in F for k in f["properties"] if k not in("fips","county","state","fema_disasters","grants","grant_end_dates","place")],[],"no dollars on the map")
    for p in(TABLE,LETTER,"scripts/disaster_01_verify.py",*[A+f for f in sorted(os.listdir(A))]): check(re.findall("[\u2012-\u2015]",read(p)),[],f"no long dashes in {p}")
def main():
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if "--raw" in sys.argv: originals()
    checks()
    if bad: sys.exit(f"{len(bad)} stated number(s) do not match")
    print(f"Nebraska, whole grant: {usd(N['nebraska_undrawn_sep30'])} not drawn on September 30, {usd(GRANTS[NE][4])} on November 1, 2026. Recorded end date July 7, 2027")
    print(f"Eight grants with a 2027 end date: {usd(SEP)} on September 1, {usd(NOV)} on November 1, 2026")
    print(f"Plattsmouth activity on September 30: estimate {usd(N['plattsmouth_estimate'])}, spent by the state department {usd(N['plattsmouth_spent_ded'])}, by the Military Department {usd(N['plattsmouth_spent_military'])}")
    print("ALL STATED NUMBERS MATCH.")
if __name__=="__main__": main()
