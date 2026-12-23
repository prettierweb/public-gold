"""Shared by audits 5 and up.
  python scripts/audit_tools.py fetch  audits/05-worker-credit    download what is missing, write sources.csv with fingerprints
  python scripts/audit_tools.py quotes audits/05-worker-credit    check that every quoted phrase is in the original file
  python scripts/audit_tools.py links  findings.json              reopen every link in a research file and look for its quote
Each audit folder holds sources.txt (file | address | what it is) and quotes.txt (file | exact words).
A findings file is any JSON where a source looks like {"url": "...", "quote": "exact words"}."""
import csv,datetime,hashlib,html,json,os,re,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
UA="Mozilla/5.0 (compatible; research)"
def lines(p,n): return [[x.strip() for x in l.split("|",n)] for l in open(p,encoding="utf8") if l.strip() and l[0]!="#"]
def raw(a): return "data/raw/"+a.rstrip("/").split("/")[-1]+"/"
def get(R,f,u):
    p=R+f
    if os.path.exists(p): return None
    r=subprocess.run(["curl","-sSL","--compressed","-A",UA,"--max-time","170","-o",p+".part","-w","%{http_code}",u],capture_output=True,text=True)
    if r.stdout!="200":
        if os.path.exists(p+".part"): os.remove(p+".part")
        return f"FAILED {r.stdout} {f} {u}"
    os.replace(p+".part",p); return f"got {f}"
def fetch(a):
    R=raw(a); os.makedirs(R,exist_ok=True); S=lines(a+"/sources.txt",2); out=a+"/sources.csv"
    old={r["file"]:r for r in csv.DictReader(open(out,encoding="utf8"))} if os.path.exists(out) else {}
    with ThreadPoolExecutor(4) as x: [print(m) for m in x.map(lambda s:get(R,s[0],s[1]),S) if m]
    rows=[]
    for f,u,w in S:
        if not os.path.exists(R+f): sys.exit(f"missing {f}")
        h=hashlib.sha256(open(R+f,"rb").read()).hexdigest()
        if f in old and old[f]["sha256"]!=h: print("CHANGED since we read it:",f)
        rows.append(dict(file=f,url=u,sha256=h,retrieved=old[f]["retrieved"] if f in old and old[f]["sha256"]==h else datetime.date.fromtimestamp(os.path.getmtime(R+f)).isoformat(),what_it_is=w))
    with open(out,"w",newline="",encoding="utf8") as o: w=csv.DictWriter(o,list(rows[0])); w.writeheader(); w.writerows(rows)
    print(len(rows),"files listed in",out)
def text(p):
    if p.endswith(".pdf"):
        s=""  # page order and column order, so quotes in two-column pages are found too
        for flag,t in (["-layout"],p[:-4]+".txt"),([],p[:-4]+".cols.txt"):
            if not os.path.exists(t) or os.path.getmtime(t)<os.path.getmtime(p): subprocess.run(["pdftotext",*flag,p,t],check=True)
            s+=open(t,encoding="utf8",errors="ignore").read()+"\n"
    else: s=html.unescape(re.sub(r"<[^>]+>"," ",re.sub(r"(?s)<(script|style).*?</\1>"," ",open(p,encoding="utf8",errors="ignore").read())))
    return norm(s)
def norm(s): return re.sub(r"\s+"," ",s.replace("’","'").replace("‘","'").replace("“",'"').replace("”",'"').replace("\u00ad","").replace("–","-").replace("—","-")).strip()
def quotes(a):
    R=raw(a); T={}; bad=0
    for f,q in lines(a+"/quotes.txt",1):
        if f not in T: T[f]=text(R+f)
        ok=norm(q) in T[f] or norm(q).replace(" ","") in T[f].replace(" ","").replace("-","") or norm(q).replace(" ","").replace("-","") in T[f].replace(" ","").replace("-","")
        bad+=not ok; print("ok  " if ok else "MISSING",f,"|",q[:90])
    if bad: sys.exit(f"{bad} quotes not found")
    print("ALL QUOTES FOUND")
def found(x):
    if isinstance(x,list): return [y for v in x for y in found(v)]
    if isinstance(x,dict): return ([(x["url"],x["quote"])] if x.get("url") and x.get("quote") else [])+[y for v in x.values() for y in found(v)]
    return []
def sheet(p):
    import openpyxl
    return norm(" ".join(str(c) for ws in openpyxl.load_workbook(p,read_only=True) for r in ws.iter_rows(values_only=True) for c in r if c is not None))
def page(u):
    """Returns (status, readable text, page code). Always downloads again, so a changed page shows up."""
    R="data/raw/_links/"; os.makedirs(R,exist_ok=True); p=R+hashlib.md5(u.encode()).hexdigest()
    if os.path.exists(p): os.remove(p)
    c=subprocess.run(["curl","-sSL","--compressed","-A",UA,"--max-time","90","-o",p,"-w","%{http_code}",u],capture_output=True,text=True).stdout
    if c!="200" or not os.path.exists(p): return c,"",""
    h=open(p,"rb").read(4); ext=".pdf" if h==b"%PDF" else ".xlsx" if h==b"PK\x03\x04" else ".html"
    os.replace(p,p+ext); p+=ext
    try: t=sheet(p) if ext==".xlsx" else text(p)
    except Exception as e: return f"unreadable: {type(e).__name__}","",""
    return c,t,norm(html.unescape(open(p,encoding="utf8",errors="ignore").read())) if ext==".html" else ""
def words(s): return " "+" ".join(re.findall(r"[a-z0-9]+",norm(s).lower().replace("'","")))+" "  # ignore spacing and punctuation, keep every word and number
def links(f):
    E=list(dict.fromkeys(found(json.load(open(f,encoding="utf8"))))); n={"ok":0,"MISSING":0,"BLOCKED":0}
    if not E: sys.exit("no sources with both a url and a quote")
    us=list(dict.fromkeys(u for u,_ in E))
    with ThreadPoolExecutor(4) as x: P={u:(c,words(t),words(k)) for u,(c,t,k) in zip(us,x.map(page,us))}
    for u,q in E:
        c,t,code=P[u]; k=words(q)
        s="BLOCKED" if not t.strip() else "ok" if k.strip() and (k in t or k in code) else "MISSING"
        n[s]+=1
        if s!="ok": print(s,c,u,"|",q[:120])
    print(n["ok"],"of",len(E),"quotes found.",n["MISSING"],"missing.",n["BLOCKED"],"on pages this script could not open: read those by hand or drop them.")
    if n["ok"]!=len(E): sys.exit(1)
if __name__=="__main__": {"fetch":fetch,"quotes":quotes,"links":links}[sys.argv[1]](sys.argv[2].rstrip("/"))
