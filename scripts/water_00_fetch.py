"""Fetch EPA's full drinking water file and Oklahoma's plan, then list them in audits/04-upstream-water/sources.csv."""
import csv,datetime,hashlib,os,subprocess
F=[("data/raw/sdwa/SDWA_latest.zip","https://echo.epa.gov/files/echodownloads/SDWA_latest_downloads.zip","EPA drinking water systems, violations and supplier links. EPA replaces this file every quarter, so numbers will drift"),
("data/raw/water/ok_iup_2027.pdf","https://oklahoma.gov/content/dam/ok/en/deq/documents/water-division/DRAFT-IUP-SFY-2027.pdf","Oklahoma draft drinking water loan plan, state fiscal year 2027")]
rows=[]
for p,u,w in F:
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p),exist_ok=True)
        subprocess.run(["curl","-fsSL","-A","Mozilla/5.0 (compatible; research)","-o",p+".part",u],check=True); os.replace(p+".part",p)
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(1<<22),b""): h.update(b)
    rows.append((p,u,h.hexdigest(),datetime.date.fromtimestamp(os.path.getmtime(p)).isoformat(),w))
with open("audits/04-upstream-water/sources.csv","w",newline="",encoding="utf8") as f:
    w=csv.writer(f); w.writerow(["file","url","sha256","retrieved","what_it_is"]); w.writerows(rows)
print(len(rows),"files listed")
