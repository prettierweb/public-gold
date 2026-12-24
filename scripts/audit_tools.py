"""Shared by every audit: safe downloads, fixed fingerprints and the quote checker.
  python scripts/audit_tools.py fetch  audits/05-worker-credit    download what is missing, write sources.csv with fingerprints
  python scripts/audit_tools.py quotes audits/05-worker-credit    check that every quoted phrase is in the original file
  python scripts/audit_tools.py links  findings.json              reopen every link in a research file and look for its quote
Each audit folder holds sources.txt (file | address | what it is) and quotes.txt (file | exact words).
A findings file is any JSON where a source looks like {"url": "...", "quote": "exact words"}.
If a file no longer matches its saved fingerprint, fetch stops and keeps the old one. After a person has looked, add --accept."""
import csv,datetime,hashlib,html,json,os,re,subprocess,sys,urllib.request
from html.parser import HTMLParser
from concurrent.futures import ThreadPoolExecutor
UA="Mozilla/5.0 (compatible; research)"
def lines(p,n): return [[x.strip() for x in l.split("|",n)] for l in open(p,encoding="utf8") if l.strip() and l[0]!="#"]
def raw(a): return "data/raw/"+a.rstrip("/").split("/")[-1]+"/"

# Downloads. Nothing is saved under its real name until all of it has arrived and looks right.
def have(p): return os.path.exists(p) and os.path.getsize(p)>0
def keep(p,status):
    """p.part has been written. Rename it to p, or delete it and say why not."""
    t=p+".part"; b=open(t,"rb").read(1024) if os.path.exists(t) else b""; ext=os.path.splitext(p)[1].lower()
    why=f"status {status}" if str(status)!="200" else "empty file" if not b else "not a PDF" if ext==".pdf" and b"%PDF" not in b else "not a zip or Excel file" if ext in(".xlsx",".zip") and b[:2]!=b"PK" else "not an Excel file" if ext==".xls" and b[:4]!=b"\xd0\xcf\x11\xe0" else ""
    if not why: os.replace(t,p)
    elif os.path.exists(t): os.remove(t)
    return why
def curl(p,u,seconds=170):
    r=subprocess.run(["curl","-sSL","--compressed","-A",UA,"--max-time",str(seconds),"-o",p+".part","-w","%{http_code}",u],capture_output=True,text=True)
    return keep(p,r.stdout if r.returncode==0 else f"{r.stdout}, curl error {r.returncode}")
def download(p,u,seconds=90,agent="Mozilla/5.0"):
    """Plain Python download. Stops the script if anything goes wrong, and leaves any older copy alone."""
    os.makedirs(os.path.dirname(p) or ".",exist_ok=True)
    try:
        with urllib.request.urlopen(urllib.request.Request(u,headers={"User-Agent":agent}),timeout=seconds) as r, open(p+".part","wb") as f:
            status=r.status
            while b:=r.read(1<<20): f.write(b)
            size=r.headers.get("Content-Length")
        if size and int(size)!=os.path.getsize(p+".part"): status="cut short"
    except Exception as e: status=f"{type(e).__name__}: {e}"
    if why:=keep(p,status): sys.exit(f"FAILED {why} | {os.path.basename(p)} {u}")
def get(R,f,u):
    if have(R+f): return None
    why=curl(R+f,u); return f"FAILED {why} {f} {u}" if why else f"got {f}"

# Fingerprints
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        while b:=f.read(1<<22): h.update(b)
    return h.hexdigest()
def filed(p): return datetime.date.fromtimestamp(os.path.getmtime(p)).isoformat()
def pinned(out): return {r["file"]:r for r in csv.DictReader(open(out,encoding="utf8"))} if os.path.exists(out) else {}
def pin(out,rows):
    """Write the source list, unless a file no longer matches the fingerprint we saved when we read it."""
    old=pinned(out); bad=[r["file"] for r in rows if r["file"] in old and old[r["file"]]["sha256"]!=r["sha256"]]
    for f in bad: print("CHANGED since we read it:",f)
    if bad and "--accept" not in sys.argv: sys.exit(f"{len(bad)} source(s) changed. {out} was left alone. Look at what changed, then rerun this step with --accept.")
    with open(out+".part","w",newline="",encoding="utf8") as o: w=csv.DictWriter(o,list(rows[0]),lineterminator="\n"); w.writeheader(); w.writerows(rows)
    os.replace(out+".part",out)
def when(old,key,h,p): return old[key]["retrieved"] if key in old and old[key]["sha256"]==h else filed(p)
def fetch(a):
    R=raw(a); os.makedirs(R,exist_ok=True); S=lines(a+"/sources.txt",2); out=a+"/sources.csv"; old=pinned(out)
    if not S: sys.exit(f"no sources listed in {a}/sources.txt")
    with ThreadPoolExecutor(4) as x: [print(m) for m in x.map(lambda s:get(R,s[0],s[1]),S) if m]
    gone=[f for f,_,_ in S if not have(R+f)]
    if gone: sys.exit("missing "+", ".join(gone))
    rows=[]
    for f,u,w in S: h=sha(R+f); rows.append(dict(file=f,url=u,sha256=h,retrieved=when(old,f,h,R+f),what_it_is=w))
    pin(out,rows); print(len(rows),"files listed in",out)

# Reading a source the way a person would see it. Python's own HTML reader, so nothing extra to install.
GONE={"script","style","template","noscript","del","s","strike"}
VOID={"area","base","br","col","embed","hr","img","input","link","meta","param","source","track","wbr"}
BLOCK=set("address article aside blockquote body caption center dd details dialog dir div dl dt fieldset figcaption figure footer form h1 h2 h3 h4 h5 h6 head header hr html li main menu nav ol p pre section summary table tbody td template tfoot th thead tr ul".split())
CLOSES={"li":({"li"},{"ul","ol","menu"}),"dt":({"dt","dd"},{"dl"}),"dd":({"dt","dd"},{"dl"}),"option":({"option"},{"select"}),"td":({"td","th"},{"tr","table"}),"th":({"td","th"},{"tr","table"}),
 "tr":({"tr"},{"table"}),"tbody":({"thead","tbody","tfoot"},{"table"}),"tfoot":({"thead","tbody","tfoot"},{"table"}),"thead":({"thead","tbody","tfoot"},{"table"})}  # a new one of these ends the last one, even with no end tag
WALL={"table","td","th","caption","template"}  # an end tag inside a table cell cannot close something outside it
def hidden(tag,at):
    return tag in GONE or "hidden" in at or bool(re.search(r"display\s*:\s*none|visibility\s*:\s*hidden|text-decoration[^;]*:[^;]*line-through",(at.get("style") or "").lower()))
class Reader(HTMLParser):
    def __init__(self,xml): super().__init__(); self.xml=xml; self.open=[]; self.off=0; self.out=[]
    def cut(self,i):
        """Close everything from i on. Crossed-out text carries on into the next paragraph until its own end tag, as in a browser."""
        gone=self.open[i:]; del self.open[i:]
        keep=[e for e in gone[1:] if e[0] in("s","strike")] if gone[0][0] not in WALL else []
        self.open+=keep; self.off=sum(h for _,h in self.open)
    def last(self,tags,stop):
        for i in range(len(self.open)-1,-1,-1):
            if self.open[i][0] in tags: return i
            if self.open[i][0] in stop: return None
    def gap(self,tag): self.out.append(" " if tag in BLOCK or tag in("br","sup","sub","option","script","style") else "\0")
    def handle_starttag(self,tag,attrs):
        self.gap(tag)
        if tag in VOID and not self.xml: return
        if not self.xml:
            i=self.last(*CLOSES[tag]) if tag in CLOSES else self.last({"p"},WALL) if tag in BLOCK else None
            if i is not None: self.cut(i)
        h=hidden(tag,dict(attrs)); self.open.append((tag,h)); self.off+=h
    def handle_startendtag(self,tag,attrs):
        if self.xml: self.gap(tag)
        else: self.handle_starttag(tag,attrs)
    def handle_endtag(self,tag):
        self.gap(tag)
        if tag in("s","strike"):
            i=self.last({tag},WALL)
            if i is not None: self.off-=self.open.pop(i)[1]
            return
        i=self.last({tag},WALL-{tag} if tag not in("table","tr","tbody","thead","tfoot","html","body") else {"table"}-{tag})
        if i is not None: self.cut(i)
    def handle_data(self,d):
        if not self.off: self.out.append(d)
def visible(s):
    """The words on a web page, without comments, code, hidden parts or crossed-out text. Hiding done in a separate style sheet is not seen here."""
    r=Reader(s.lstrip("\ufeff \r\n\t")[:5].lower()=="<?xml"); r.feed(s.replace("\0","")); r.close(); t="".join(r.out)
    t=re.sub(r"(?<=\d)\0+(?=[.,]?\d|%)|(?<=\d[.,])\0+(?=\d)|(?<=[$£€-])\0+(?=\d)","",t)  # 452<b>,000</b> is one number, so do not let a tag cut it in two
    return t.replace("\0"," ")
def pdf(p,flag,t):
    if not have(t) or os.path.getmtime(t)<os.path.getmtime(p):  # finish under another name first, so a stopped run cannot leave half a document
        subprocess.run(["pdftotext","-q","-enc","UTF-8",*flag,p,t+".part"],check=True); os.replace(t+".part",t)
    return open(t,encoding="utf8",errors="ignore").read()
def text(p):
    if p.endswith(".pdf"):  # page order and column order, so quotes in two-column pages are found too
        with ThreadPoolExecutor(2) as x: s="\n".join(x.map(lambda a:pdf(p,*a),[(["-layout"],p[:-4]+".u8.txt"),([],p[:-4]+".cols.u8.txt")]))
    else: s=visible(open(p,encoding="utf8",errors="ignore").read())
    return norm(s)
SAME=str.maketrans({"’":"'","‘":"'","“":'"',"”":'"',"\u00ad":None,"\u200b":None,"\u2013":"-","\u2014":"-","−":"-","‐":"-","‑":"-","ﬀ":"ff","ﬁ":"fi","ﬂ":"fl","ﬃ":"ffi","ﬄ":"ffl"})
def norm(s):
    s=re.sub(r"\s+"," ",s.translate(SAME)).strip()
    return re.sub(r"(\$ ?\d[\d,]*\.\d\d)\.(?=\d{1,3}\b(?![.,]\d))",r"\1. ",s)  # "$2.02.34" is $2.02, a full stop and footnote 34. No dollar amount has two points

# Matching. A number is one piece: its sign, $, commas, decimals and % all have to agree, and it cannot be part of a longer number.
TOK=re.compile(r"""(?P<num>(?:(?<![^\s(\[{"'=:;,/|~<>≤≥])-)?(?:[$£€]\s?-?)?(?:(?<![\w.,])\.)?\d+(?:[.,]\d+)*(?:\s?%|(?:bn|mm|st|nd|rd|th|[kmbs])\b)?)
 |(?P<join>(?<=[\d%])\s?[-/]\s?(?=[$£€]?\d))|(?P<word>[^\W\d_]+)|(?P<sign>[≤≥<>=±+×÷$£€%])""",re.X|re.I)
def tokens(s): return [(m.lastgroup,m[0].replace(" ","")) for m in TOK.finditer(norm(s).replace("'",""))]
def spaced(s): return " "+" ".join(t for _,t in tokens(s))+" "
GLUE="(?:and|for|from|of|that|the|this|to|which|with)?"  # PDF text sometimes runs the next small word onto the last one
def match(q,t,loose=False,fold=True):
    """Is quote q in t, where t came from spaced()? loose also allows a word to be split or joined, as PDFs do."""
    k=tokens(q)
    if not any(g in("num","word") for g,_ in k): return False
    p=[(" ?" if loose else "").join(map(re.escape,v)) if g=="word" else re.escape(v) for g,v in k]
    r=p[0]
    for i in range(1,len(p)): r+=(" ?" if loose and k[i-1][0]==k[i][0]=="word" else " ")+p[i]
    return bool(re.search("(?<= )"+r+(GLUE if k[-1][0]=="word" else "")+"(?= )",t,re.I if fold else 0))
def squash(s): return norm(s).replace(" ","").replace("-","")
def quotes(a):
    R=raw(a); bad=0; Q=[(l+[""])[:2] for l in lines(a+"/quotes.txt",1)]; F=sorted({f for f,_ in Q})
    if not Q: sys.exit(f"no quotes in {a}/quotes.txt, so nothing was checked")
    with ThreadPoolExecutor(3) as x: T={f:(squash(t),spaced(t)) for f,t in zip(F,x.map(lambda f:text(R+f),F))}
    for f,q in Q:
        ok=squash(q) in T[f][0] and match(q,T[f][1],loose=True,fold=False)
        bad+=not ok; print("ok  " if ok else "MISSING" if tokens(q) else "BLANK QUOTE",f,"|",q[:90])
    if bad: sys.exit(f"{bad} quotes not found")
    print("ALL QUOTES FOUND")
def found(x):
    """Every source with a link. One without a quote comes back with an empty quote, so it is counted as a problem and not skipped."""
    if isinstance(x,list): return [y for v in x for y in found(v)]
    if isinstance(x,dict): return ([(x["url"],str(x.get("quote") or ""))] if x.get("url") else [])+[y for v in x.values() for y in found(v)]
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
def links(f):
    E=list(dict.fromkeys(found(json.load(open(f,encoding="utf8"))))); n={"ok":0,"MISSING":0,"BLOCKED":0,"NO QUOTE":0}
    if not E: sys.exit("no sources with a url")
    us=list(dict.fromkeys(u for u,_ in E))
    with ThreadPoolExecutor(4) as x: P={u:(c,spaced(t),spaced(k)) for u,(c,t,k) in zip(us,x.map(page,us))}
    for u,q in E:
        c,t,code=P[u]
        s="NO QUOTE" if not tokens(q) else "BLOCKED" if not t.strip() else "ok" if match(q,t) else "MISSING"
        n[s]+=1
        if s!="ok": print(s,c,u,"|",q[:120],"| only in the page's code or hidden text, so a reader cannot see it" if s=="MISSING" and match(q,code) else "")
    print(n["ok"],"of",len(E),"quotes found.",n["MISSING"],"missing.",n["NO QUOTE"],"with no quote.",n["BLOCKED"],"on pages this script could not open: read those by hand or drop them.")
    if n["ok"]!=len(E): sys.exit(1)
if __name__=="__main__":
    args=[x for x in sys.argv[1:] if x!="--accept"]
    if len(args)!=2 or args[0] not in("fetch","quotes","links"): sys.exit(__doc__)
    {"fetch":fetch,"quotes":quotes,"links":links}[args[0]](args[1].rstrip("/"))
