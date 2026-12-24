"""Fetch raw files for the food audit and list them in audits/02-food/sources.csv.
Usage: python scripts/food_00_fetch.py            (fetch anything missing, then rebuild sources.csv)
Stops if a source cannot be fetched, or no longer matches its saved fingerprint (add --accept after a person has looked).
List lives in scripts/food_sources.txt: name | url | what it is"""
import os,sys,audit_tools as T
R="data/raw/food/"; OUT="audits/02-food/sources.csv"; os.makedirs(R,exist_ok=True)
old=T.pinned(OUT); S=T.lines("scripts/food_sources.txt",2); bad=[]
if not S: sys.exit("no sources listed in scripts/food_sources.txt")
for f,u,_ in S:
    m=T.get(R,f,u)
    if m: print(m)
    if not T.have(R+f): bad.append(f)
if bad: sys.exit(f"{len(bad)} source(s) could not be fetched: {', '.join(bad)}. {OUT} was left alone.")
rows=[]
for f,u,w in S: h=T.sha(R+f); rows.append(dict(file=R+f,url=u,sha256=h,retrieved=T.when(old,R+f,h,R+f),what_it_is=w))
T.pin(OUT,rows); print(len(rows),"files listed")
