"""Check that each quote or typed-in number in the README is really in the raw file it is credited to."""
import re,html,pdfplumber
R="data/raw/food/"
def text(f):
    if f.endswith(".pdf"):
        with pdfplumber.open(R+f) as p: s=" ".join((g.extract_text() or "") for g in p.pages)
    else: s=html.unescape(re.sub(r'<[^>]+>',' ',open(R+f,encoding="utf8",errors="replace").read()))
    return re.sub(r'\s+',' ',s)
C={"nsla_comps_2026-01.pdf":["by January 1 of each year of its intent","February 15 a management and administration plan"],
"ecfr_292.xml":["Not later than August 15 of each year, the Summer EBT agency must submit"],
"ifr_2023-28488.html":["USDA is modifying the timing of plan submissions","January 1 and February 15 are too late","approximately 5 minutes (0.08 hours)","prerequisite for a Summer EBT agency to draw down Federal funds to cover USDA's fifty percent"],
"in_letter_to_usda_2026-12-10.pdf":["December 10, 2026","Whether USDA can accept Indiana"],
"wy_final_report_2026-10.pdf":["38,241 children","on July 2, issued the first round","or 61%, of food benefits have been redeemed","($711k)","(13 days) of breakfast, lunch, and a snack"],
"wy_dfs_bulletin_4167e9f.html":["submitted an updated POM to the USDA on Wednesday, May 6"],
"wy_dfs_bulletin_41bc81f.html":["USDA approved the Plan for Operations and Management (POM), on June 3"],
"tx_senate_journal_2025-06-02.html":["$60,000,000 out of the General Revenue Fund","significant uncertainty regarding federal matching rates"],
"ga_hb974_vetoes_2026-05-12.pdf":["page 60, line 1964","page 80, line 2580","maintain a structurally balanced budget"],
"ok_sb194_fiscal.pdf":["$3,500,000"],"ak_sb13_fiscal_2025.pdf":["902.7"],
"estimated_eligible_2024-12-14_wayback.html":["USDA cautions against summing these figures"],
"oig_27801-0006-22.pdf":["23.2 million"],
"sebt_2025_admin_grant.pdf":["FNS will continue to accept notices of intent to operate in 2025 by the January 1 statutory deadline","may not receive Summer EBT administrative funds until they submit"],
"ia_waiver_request_2026.pdf":["requesting a waiver of the deadline","first year participating in the program"],
"epa_2019_wasted_food.pdf":["473,027","small amount (6.1%)","1,270","372.5"],
"au_foodbank_study.html":["9% were ‘unsatisfactory’"],"refed_2026_report.pdf":["1.7 million tons of food was donated"],
"usc_42_1791.html":["donates in good faith to a needy individual at zero cost"],"usc_26_170.html":["only to food that is apparently wholesome food"],
"farm_bill_2018.html":["support and promote Federal programs to measure and reduce the incidence of food loss"],
"pl_119-21.html":["for fiscal year 2027 and each fiscal year thereafter, 25 percent"]}
bad=0;n=0
for f,qs in C.items():
    t=text(f)
    for q in qs:
        n+=1
        if q not in t: bad+=1; print("NOT FOUND",f,"|",q)
print(n-bad,"of",n,"found")
