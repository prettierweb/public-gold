"""Fetch EPA's full drinking water file and Oklahoma's plan, then list them in audits/04-upstream-water/sources.csv.
Stops if a file no longer matches its saved fingerprint. EPA's file will, every quarter: look at what moved, then add --accept."""
import os,sys,audit_tools as T
F=[("data/raw/sdwa/SDWA_latest.zip","https://echo.epa.gov/files/echodownloads/SDWA_latest_downloads.zip","EPA drinking water systems, violations and supplier links. EPA replaces this file every quarter, so numbers will drift"),
("data/raw/water/ok_iup_2027.pdf","https://oklahoma.gov/content/dam/ok/en/deq/documents/water-division/DRAFT-IUP-SFY-2027.pdf","Oklahoma draft drinking water loan plan, state fiscal year 2027")]
OUT="audits/04-upstream-water/sources.csv"; old=T.pinned(OUT); rows=[]
for p,u,w in F:
    if not T.have(p):
        os.makedirs(os.path.dirname(p),exist_ok=True)
        if why:=T.curl(p,u,3600): sys.exit(f"FAILED {why} | {p} {u}")
    h=T.sha(p); rows.append(dict(file=p,url=u,sha256=h,retrieved=T.when(old,p,h,p),what_it_is=w))
T.pin(OUT,rows); print(len(rows),"files listed")
