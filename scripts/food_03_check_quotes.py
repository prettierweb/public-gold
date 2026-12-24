"""Check that each quote or typed-in number in the README is really in the raw file it is credited to.
Numbers have to match whole, and quotes have to be visible on the page. "Not in this file" only counts if the file is the right page."""
import re,html,pdfplumber,audit_tools as T
R="data/raw/food/"
def text(f):
    if f.endswith(".pdf"):
        with pdfplumber.open(R+f) as p: s=" ".join((g.extract_text() or "") for g in p.pages)
    else: s=html.unescape(re.sub(r'<[^>]+>',' ',open(R+f,encoding="utf8",errors="replace").read()))
    return re.sub(r'\s+',' ',s).replace('\u2019',"'")
C={"uscode_42_1761_current.html":["shall notify the Secretary by January 1 of each year of its intent","laws in effect through Public Law 119-162 (December 12, 2026), except for Public Law 119-155"],
"ga_congress_letter_2026-08.pdf":["Notice of Intent (NOI) to participate no later than January 1, 2027"],
"sebt_2025_noi.pdf":["must notify the Secretary by January 1 of each year of its intent to do so","This notice will not bind the State or ITO to administer the Program in 2025 should unforeseen challenges present an absolute barrier to implementation","the NOI must name the Summer EBT coordinating agency and any partner agencies and include the authorized signatory for both"],
"usda_forms_2025_wayback.html":["The 2025 Notice of Intent must be submitted no later than Jan. 1, 2025."],
"usda_forms_2026_wayback.html":["no later than Aug. 15, 2025"],
"fna_templates.html":["Submit an iPOM to your appropriate FNA office no later than August 15 of the preceding summer","A final POM must be submitted by Feb.15, 2027"],
"in_doe_sunbucks_2025-05-23_wayback.html":["is closed and will not be operating in summer 2025","All SUN Bucks cards issued in 2024 have expired"],
"in_doe_sunbucks.html":["has formally notified the U.S. Department of Agriculture of its intent to participate","has begun discussions with USDA"],
"ia_governor_2025-12-22.html":["the state will participate in the federal SUN Bucks program"],
"nsla_comps_2026-01.pdf":["shall notify the Secretary by January 1 of each year of its intent","February 15 a management and administration plan"],
"ecfr_292.xml":["Not later than August 15 of each year, the Summer EBT agency must submit to the FNS Regional Office its intent to administer"],
"ifr_2023-28488.html":["USDA is modifying the timing of plan submissions","January 1 and February 15 are too late","approximately 5 minutes (0.08 hours)","prerequisite for a Summer EBT agency to draw down Federal funds to cover USDA's fifty percent"],
"in_letter_to_usda_2026-12-10.pdf":["December 10, 2026","Whether USDA can accept Indiana's notice of intent after the initial deadline"],
"wy_final_report_2026-10.pdf":["38,241 children","on July 2, issued the first round","or 61%, of food benefits have been redeemed","($711k)","(13 days) of breakfast, lunch, and a snack"],
"wy_dfs_bulletin_4167e9f.html":["submitted an updated POM to the USDA on Wednesday, May 6"],
"wy_dfs_bulletin_41bc81f.html":["USDA approved the Plan for Operations and Management (POM), on June 3"],
"tx_senate_journal_2025-06-02.html":["significant uncertainty regarding federal matching rates"],
"ga_hb974_vetoes_2026-05-12.pdf":["page 60, line 1964","page 80, line 2580","maintain a structurally balanced budget"],
"ok_sb194_fiscal.pdf":["$3,500,000"],"ak_sb13_fiscal_2025.pdf":["902.7"],
"estimated_eligible_2024-12-14_wayback.html":["USDA cautions against summing these figures","upper estimates for some states"],
"oig_27801-0006-22.pdf":["23.2 million"],
"sebt_2025_admin_grant.pdf":["FNS will continue to accept notices of intent to operate in 2025 by the January 1 statutory deadline","may not receive Summer EBT administrative funds until they submit"],
"ia_waiver_request_2026.pdf":["requesting a waiver of the deadline","first year participating in the program"],
"epa_2019_wasted_food.pdf":["473,027","small amount (6.1%)","1,270","372.5"],
"au_foodbank_study.html":["9% were ‘unsatisfactory'"],"refed_2026_report.pdf":["1.7 million tons of food was donated"],
"usc_42_1791.html":["donates in good faith to a needy individual at zero cost"],"usc_26_170.html":["only to food that is apparently wholesome food"],
"farm_bill_2018.html":["support and promote Federal programs to measure and reduce the incidence of food loss"],
"pl_119-21.html":["for fiscal year 2027 and each fiscal year thereafter, 25 percent"]}
# The start and end of the 2026 farm bill, so an error page or half a file cannot pass the check below.
C["farm_bill_2026_enrolled.html"]=["H.R. 11270 Enrolled Bill (ENR)","This Act may be cited as the","President of the Senate"]
# Quotes that are crossed out in the original, and should be: the Texas governor's veto strikes this item.
STRUCK={"tx_senate_journal_2025-06-02.html":["$60,000,000 out of the General Revenue Fund"]}
# Things we say are NOT in a file. These must stay absent.
JAN=r"notice of intent|Jan(uary|\.)\s*1\b"
ABSENT={"usda_forms_2026_wayback.html":JAN,"fna_templates.html":JAN,
"farm_bill_2026_enrolled.html":r"summer EBT|summer electronic benefit|42 U\.S\.C\. 176[12]\b"}
def check(f):
    t=text(f); seen=t if f.endswith(".pdf") else T.visible(open(R+f,encoding="utf8",errors="replace").read())
    S,A=T.spaced(seen),T.spaced(t); has=lambda q,s:T.match(q,s,loose=True,fold=False)
    out=[(has(q,S),"NOT FOUND "+f+" | "+q) for q in C.get(f,[])]
    right=bool(out) and all(ok for ok,_ in out)
    for q in STRUCK.get(f,[]): out.append((has(q,A) and not has(q,S),"SHOULD BE THERE, CROSSED OUT "+f+" | "+q))
    if f in ABSENT:
        m=re.search(ABSENT[f],t,re.I); out.append((right and not m,("SHOULD BE ABSENT "+f+" | "+m.group(0)) if m else "CANNOT TELL, this does not look like the right page: "+f))
    return out
if __name__=="__main__":
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex: r=[x for o in ex.map(check,sorted(set(C)|set(ABSENT))) for x in o]
    for ok,msg in r:
        if not ok: print(msg)
    good=sum(ok for ok,_ in r); print(good,"of",len(r),"checks pass"); raise SystemExit(good!=len(r))
