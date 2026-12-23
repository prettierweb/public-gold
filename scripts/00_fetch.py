"""Download the EPA files behind audit 1 and record where each came from and its fingerprint."""
import urllib.request,hashlib,csv,os,datetime
B="https://www.epa.gov/system/files/documents/"; D="data/raw/epa/"
F=[("fy22_combined_memo.pdf",B+"2022-03/combined_srf-implementation-memo_final_03.2022.pdf","FY2022 allotments"),
("fy22_bil_realloc_2023-11.pdf",B+"2023-11/fy22-bil-reallotment-memo-nov-2023.pdf","FY2022 money reallotted, November 2023"),
("fy22_realloc_2026-05.pdf",B+"2026-05/fy22-lslr-reallotment-memo-and-tables.pdf","FY2022 money reallotted, May 2026"),
("fy23_memo.pdf",B+"2025-05/final_fy23-dwsrf-allotment-memo-and-attachments_april-2023_0.pdf","FY2023 allotments"),
("fy24_lslr.pdf",B+"2025-08/fy-2024-lead-service-line-allotments-for-the-dwsrf-provisions-of-the-bil-funding.pdf","FY2024 allotments"),
("fy25_memo_2025-11.pdf",B+"2025-11/fy25-dwsrf-lslr-allotments-memorandum_november-2025.pdf","FY2025 method"),
("fy25_tables.pdf",B+"2025-11/tables-for-fy25-allotment-memorandum.pdf","FY2025 allotments"),
("fy26_memo.pdf",B+"2026-05/fy26-dwsrf-lslr-allotments-memorandum_may-2026.pdf","FY2026 method"),
("fy26_tables.pdf",B+"2026-05/lslr-allotment-tables-2026.pdf","FY2026 allotments"),
("fy23_24_realloc_2025-11.pdf",B+"2025-11/reallotment-memorandum-for-fy23-and-fy24-lslr_november-2025.pdf","FY2023 and FY2024 money reallotted, December 2025"),
("dwinsa7_update_2025-01.pdf","https://19january2025snapshot.epa.gov/system/files/documents/2025-01/update-to-the-7th-drinking-water-infrastructure-needs-survey-and-assessment-lead-service-line-information-adde_0.pdf","2021 and 2023 lead line counts by state"),
("dwinsa7_factsheet_2025-11.pdf",B+"2025-11/fact-sheet-2025-7th-dwinsa-update.pdf","How the 2025 counts were made"),
("proj_2025.xlsx",B+"2025-09/2025-updated-service-line-projections.xlsx","2025 lead line counts by state"),
("reallot_procedure_2020.pdf",B+"2025-05/state-revolving-fund-capitalization-grant-reallotment-procedure_0.pdf","EPA's reallotment procedure"),
("crs_R47717.pdf","https://www.congress.gov/crs_external_products/R/PDF/R47717/R47717.3.pdf","CRS report: rule and EPA cost range")]
os.makedirs(D,exist_ok=True); old={}
if os.path.exists("data/SOURCES.csv"): old={r["file"]:r for r in csv.DictReader(open("data/SOURCES.csv",encoding="utf8"))}
rows=[]
for n,u,w in F:
    p=D+n
    if not os.path.exists(p):
        q=urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"}); open(p,"wb").write(urllib.request.urlopen(q,timeout=90).read())
    h=hashlib.sha256(open(p,"rb").read()).hexdigest()
    if n in old and old[n]["sha256"]!=h: print("WARNING: source changed since our audit:",n)
    rows.append(dict(file=n,what=w,url=u,sha256=h,retrieved=old.get(n,{}).get("retrieved",datetime.date.today().isoformat())))
w=csv.DictWriter(open("data/SOURCES.csv","w",newline="",encoding="utf8"),rows[0].keys()); w.writeheader(); w.writerows(rows); print(len(rows),"source files ready")
