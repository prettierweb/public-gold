"""Fetch every raw file for audits/03-heat, one plain request each, and write audits/03-heat/sources.csv with SHA-256.
Files already here are not fetched again; pass --all to refetch. A changed file stops the script; add --accept after a person has looked. If a site says no, stop there: we do not work around blocks."""
import os,sys,time,audit_tools as T
UA="Mozilla/5.0 (compatible; research-audit/1.0)"
R="data/raw/heat/"; A="https://acf.gov/sites/default/files/documents/ocs/"; G="https://www.govinfo.gov/content/pkg/"
S=[("usc_8623_govinfo.htm",G+"USCODE-2023-title42/html/USCODE-2023-title42-chap94-subchapII-sec8623.htm","LIHEAP allotment law, 42 USC 8623"),
("pl119-75.htm",G+"PLAW-119publ75/html/PLAW-119publ75.htm","FY2026 spending law; LIHEAP paragraph has the 1981-percentage override"),
("pl119-103.htm",G+"PLAW-119publ103/html/PLAW-119publ103.htm","First FY2027 stopgap, carries FY2026 terms, through Dec 11 2026"),
("pl117-58.htm",G+"PLAW-117publ58/html/PLAW-117publ58.htm","Infrastructure law, extra LIHEAP money FY2022-2026"),
("hr9260rh.htm",G+"BILLS-119hr9260rh/html/BILLS-119hr9260rh.htm","House FY2027 Labor-HHS bill as reported; repeats the override"),
("hrpt119-696.htm",G+"CRPT-119hrpt696/html/CRPT-119hrpt696.htm","House committee report on H.R. 9260: FY2027 request is blank for LIHEAP; says the bill modifies the formula distribution"),
("astho_dec2026.html","https://www.astho.org/advocacy/federal-government-affairs/leg-alerts/2026/federal-funding-update-dec-2026/","SECONDARY: health officials' group on the second FY2027 stopgap, through Mar 19 2027"),
("crs_RL33275_2019.html","https://www.everycrsreport.com/reports/RL33275.html","CRS, The LIHEAP Formula, May 2 2019 (newest version found)"),
("formula1984_fy21_body.pdf",A+"RPT_LIHEAP_1984FormulaAnalysisRptBody_FY2021_042122.pdf","HHS report to Congress: how the 1984 formula is run, FY2016-2020 amounts, FY2021 need shares (Table 14)"),
("formula_fy20_body.pdf",A+"rpt_liheap_congressional_request_for_formula_analysis_fy2020_final.pdf","HHS report to Congress: FY2019 bills, burden, share of bill covered (Table 13)"),
("rtc_fy23_body.pdf",A+"RPT_LIHEAP_RTC01BodyTTAProjects_FY2023.pdf","HHS LIHEAP Report to Congress FY2023: average benefit, eligible homes"),
("acf_fy26_release.html","https://acf.gov/ocs/programs/liheap/funding-releases/first-block-grant-funding-release-2026","ACF FY2026 first release page"),
("acf_fy27_release.html","https://acf.gov/ocs/grants-funding/recipients/liheap/block-grant-funding-release-2027","ACF FY2027 first release page"),
("fy25_final_states.pdf",A+"Table_Allocations_States_2025.05.01.pdf","FY2025 state allotments"),("fy25_final_tribes.pdf",A+"Table_Allocations_Tribes_2025.05.01.pdf","FY2025 tribal allotments"),
("fy26_final_states.pdf",A+"Final-Table_FY26-Final-Release_States_02.2026_APPRISE-Edit---JJ-4-23-2026_0.pdf","FY2026 state allotments, final"),("fy26_final_tribes.pdf",A+"Final-Table_FY26-Final-Release_Tribes_03.2026.pdf","FY2026 tribal allotments, final"),
("fy27_states.pdf",A+"Table_FY27-First-Release_States---Territories.pdf","FY2027 state allotments, first 90 percent"),("fy27_tribes.pdf",A+"Table_FY27-First-Release_Tribes.pdf","FY2027 tribal allotments, first 90 percent"),
("mit_brief_2026-01.pdf","https://mitsloan.mit.edu/sites/default/files/2026-06/MIT%20CPC%20Policy%20Insight_Energy%20Poverty%20and%20LIHEAP.pdf","Earlier work making a related point (MIT, Jan 2026); not used for numbers"),
("acs2024_pums_hus.zip","https://www2.census.gov/programs-surveys/acs/data/pums/2024/1-Year/csv_hus.zip","Census ACS 2024 1-year household microdata"),
("eep_eia112_2024.xlsx","https://docs.google.com/spreadsheets/d/1V70ARdg6Zo6Pkuchllf6iIHEEUDEPpmh/export?format=xlsx","SECOND HAND: Energy Equity Project copy of EIA Form 112 utility file, 2024 (eia.gov returned 403 to our request)")]
OUT="audits/03-heat/sources.csv"; old=T.pinned(OUT); os.makedirs(R,exist_ok=True); out=[]; changed=[]
for f,u,w in S:
    p=R+f
    if not T.have(p): T.download(p,u,600,UA); time.sleep(1)
    elif "--all" in sys.argv:  # fetch next to the good copy, and swap only if it is the same or a person said yes
        n=R+"_new/"+f; T.download(n,u,600,UA); time.sleep(1)
        if p in old and T.sha(n)!=old[p]["sha256"] and "--accept" not in sys.argv: changed.append(n); continue
        os.replace(n,p)
    h=T.sha(p); out.append(dict(file=p,url=u,sha256=h,retrieved=T.when(old,p,h,p),what_it_is=w))
if changed: sys.exit("CHANGED since we read it: "+", ".join(changed)+". The old copies and the source list were left alone. Look at what changed, then rerun with --all --accept.")
T.pin(OUT,out)
print(len(out),"files listed; stray files:",sorted(set(os.listdir(R))-{f for f,_,_ in S}))
