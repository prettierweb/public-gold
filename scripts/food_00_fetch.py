"""Fetch raw files for the food audit and list them in audits/02-food/sources.csv.
Usage: python scripts/food_00_fetch.py            (fetch anything missing, then rebuild sources.csv)
List lives in scripts/food_sources.txt: name | url | what it is"""
import csv, hashlib, os, sys, subprocess, datetime
R="data/raw/food/"; os.makedirs(R,exist_ok=True)
UA="Mozilla/5.0 (compatible; research)"
old={}
if os.path.exists("audits/02-food/sources.csv"):
    old={r["file"].split("/")[-1]:r for r in csv.DictReader(open("audits/02-food/sources.csv",encoding="utf8"))}
rows=[]
for line in open("scripts/food_sources.txt",encoding="utf8"):
    if not line.strip() or line.startswith("#"): continue
    name,url,what=[x.strip() for x in line.split("|",2)]
    p=R+name; new=False
    if not os.path.exists(p):
        r=subprocess.run(["curl","-sSL","--compressed","-A",UA,"--max-time","120","-o",p+".part","-w","%{http_code}",url],capture_output=True,text=True)
        if r.stdout!="200":
            print("FAILED",r.stdout,name,url,r.stderr.strip()[:100])
            if os.path.exists(p+".part"): os.remove(p+".part")
            continue
        os.replace(p+".part",p); new=True; print("got",name,os.path.getsize(p))
    b=open(p,"rb").read(); h=hashlib.sha256(b).hexdigest()
    day=datetime.date.fromtimestamp(os.path.getmtime(p)).isoformat()
    if name in old and old[name]["sha256"]==h: day=old[name]["retrieved"]  # same file, same date, whatever time zone this runs in
    elif name in old: print("CHANGED since last listing:",name)
    rows.append(dict(file=R+name,url=url,sha256=h,retrieved=day,what_it_is=what))
with open("audits/02-food/sources.csv","w",newline="",encoding="utf8") as f:
    w=csv.DictWriter(f,["file","url","sha256","retrieved","what_it_is"]); w.writeheader(); w.writerows(rows)
print(len(rows),"files listed")
