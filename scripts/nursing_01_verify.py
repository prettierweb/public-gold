"""Audit 9: how many nursing homes report short registered nurse (RN) days that the federal report to state inspectors does not list as an RN alert?
  python scripts/nursing_01_verify.py         offline. Checks every stated number against two small tables in this repo, and that no home is named
  python scripts/nursing_01_verify.py --raw   first recounts both tables from the original files, and stops if anything differs. Needs pandas
The tables are data/clean/nursing_home_rn_summary.csv (national counts) and data/clean/nursing_home_rn_states.csv (state counts, small ones pooled).
Offline, the script can only show that the tables, the page, the findings and the letter agree. The recount is --raw. It reads about 1.9 GB.
Originals: Payroll-Based Journal (PBJ) daily staffing and CMS inspection files. Addresses and fingerprints are in audits/09-nursing-home-rn-blind-spot/sources.csv.
Only totals are published. No home, chain, address or federal provider number (CCN) goes in this repo.
These are hours that homes reported. They cannot show who was in the building, or that anyone broke a rule."""
import csv,io,json,math,os,re,statistics,sys,zipfile
from concurrent.futures import ProcessPoolExecutor
from datetime import date,timedelta
A="audits/09-nursing-home-rn-blind-spot/"; C="data/clean/"; LETTER="outreach/cms-nursing-home-rn-alert.md"
SUMMARY,STATES=C+"nursing_home_rn_summary.csv",C+"nursing_home_rn_states.csv"
RAW=["data/raw/09-nursing-home-rn-blind-spot/","data/raw/_swarm/09-nursing-homes-pbj-blind/"]  # looked for in this order. Missing files are downloaded to the first
SHORT,DAYS,SMALL=7.5,4,11  # hours, days in a quarter, and the smallest state count we print
QUARTERS=["2022Q2","2022Q4","2025Q1","2025Q3","2025Q4","2026Q1","2026Q2"]; STATE_QUARTERS=["2022Q4","2026Q2"]
RELEASES={"oct08":("2026-10-08","2026Q1","2026-09-01"),"oct28":("2026-10-28","2026Q2","2026-10-01"),"dec02":("2026-12-02","2026Q2","2026-11-01")}  # posted, staffing quarter, processed
POOL="All others, pooled"
SUMMARY_FIELDS,STATE_FIELDS=["measure","value","out_of","what_it_is"],["quarter","state","homes_with_residents","zero_group","additional_group"]

# Every stated number: (count, out of), and what it is. The recount has to match these.
Z,D="4 or more days with zero RN hours","4 or more days under 7.5 RN hours, zeros included, but fewer than 4 zero days"
N={f"{k}_{q}":(v,h,f"{q}: homes with {w}, out of homes with residents") for q,h,z,a in
 [("2022Q2",14694,1033,885),("2022Q4",14703,1013,804),("2025Q1",14551,396,418),("2025Q3",14487,351,450),("2025Q4",14362,306,418),("2026Q1",14487,283,362),("2026Q2",14474,269,357)] for k,v,w in(("zero",z,Z),("additional",a,D))}
N|={"test_positive_days_only":(226,14474,"2026Q2: additional group if all 4 short days must have some RN hours"),
 "test_under_8_positive_only":(554,14474,"2026Q2: additional group if the line is 8 hours and zero days do not count"),
 "test_under_8":(690,14474,"2026Q2: additional group if the line is 8 hours instead of 7.5"),
 "test_no_empty_days_zero":(237,14474,"2026Q2: zero group after dropping days with no hours in any nurse or aide job"),
 "test_no_empty_days_additional":(360,14474,"2026Q2: additional group after dropping those days"),
 "test_no_empty_days_kept":(356,357,"2026Q2: homes in the additional group that still have 4 short days after dropping those days"),
 "overlap_licensed":(40,357,"2026Q2: homes in the additional group that also had 4 or more days under 22.5 licensed nurse hours")}
for k,w,seen,homes,cited in(("zero","zero group",338,396,111),("additional","additional group",351,418,44),("some","homes with 1 to 3 short days",1622,1840,93),("none","homes with no short day",10457,11897,152)):
    N|={f"inspected_{k}":(seen,homes,f"2025Q1 {w}: homes with a standard inspection from 2025-04-01 to 2026-10-22"),f"cited_{k}":(cited,seen,f"2025Q1 {w}: of those, cited under F727 at the first one")}
N|={"later_all_additional":(38,320,"2025Q3 additional group: cited at the first inspection from 2025-10-01 to 2026-10-22"),"later_all_none":(107,8241,"2025Q3 homes with no short day: the same window"),
 "later_2026_additional":(32,276,"2025Q3 additional group: cited at the first inspection from 2026-01-01 to 2026-09-30"),"later_2026_none":(96,7043,"2025Q3 homes with no short day: the same window"),
 "christmas_zero":(216,14355,"December 25, 2025: homes with residents that reported zero RN hours"),"christmas_empty":(22,216,"December 25, 2025: of those, no hours in any nurse or aide job"),"christmas_some_staff":(194,216,"December 25, 2025: of those, some other nurse or aide hours"),
 "thursday_zero_median":(42,"","2025Q4: homes with zero RN hours on the middle one of 11 other Thursdays, without Thanksgiving"),
 "thursday_some_staff_mean":(28.5,"","Homes with zero RN hours and some other staff, average of 6 Thursdays: December 4, 11 and 18, 2025 and January 8, 15 and 22, 2026"),
 "thursday_some_staff_median":(28,"","2025Q4: the same, on the middle one of the 11 other Thursdays"),
 "sunday_zero_median":(141,"","2025Q4: homes with zero RN hours on the middle one of 13 Sundays")}
for r,ok,three,four,nozero,other in(("oct08",(1664,2069),(0,21),(0,38),(0,26),(28,62)),("oct28",(1683,2168),(14,20),(0,37),(0,23),(10,51)),("dec02",(1972,2178),(17,20),(0,38),(0,23),(25,51))):
    d,q,_=RELEASES[r]; o="2026Q2" if q=="2026Q1" else "2026Q1"
    N|={f"icon_{r}_{k}":(*v,f"{d} release, {w}: homes with the high performing icon, out of homes that pass the public criteria we could rebuild") for k,v,w in
     (("0_to_3",ok,f"0 to 3 short days in {q}"),("exactly_3",three,f"exactly 3 short days in {q}"),("4_plus",four,f"4 or more short days in {q}"),("4_plus_no_zero",nozero,f"4 or more short days and no zero day in {q}"),("4_plus_other_quarter",other,f"4 or more short days in {o}, the quarter this release did not use"))}
ALLOWED={"AK","AL","AR","AZ","CA","CO","CT","DC","DE","FL","GA","HI","IA","ID","IL","IN","KS","KY","LA","MA","MD","ME","MI","MN","MO","MS","MT","NC","ND","NE","NH","NJ","NM","NV","NY","OH","OK","OR","PA","PR","RI","SC","SD","TN","TX","UT","VA","VT","WA","WI","WV","WY",POOL}
CCN=r"\b\d\d[56AEF]\d{3}\b"  # the shape of every provider number in the CMS nursing home file
bad=[]
def check(got,want,what):
    if got!=want: bad.append(what); print("MISMATCH",what,"| got",got,"| stated",want)
def rows(p):
    with open(p,encoding="utf8",newline="") as f: return list(csv.DictReader(f))
def read(p): return open(p,encoding="utf8").read()
def table(R,fields):
    o=io.StringIO(); w=csv.DictWriter(o,fields,lineterminator="\n"); w.writeheader(); w.writerows(R); return o.getvalue()
def published(): return [SUMMARY,STATES,LETTER,"scripts/nursing_01_verify.py",*[A+f for f in sorted(os.listdir(A))]]

# 1. Only with --raw: original files -> the two tables in this repo
def path(f): return next((r+f for r in RAW if os.path.exists(r+f)),RAW[0]+f)
def original(r):
    """One data file, downloaded if missing, with the fingerprint we saved when we read it."""
    from audit_tools import download,have,sha
    if not have(path(r["file"])): download(RAW[0]+r["file"],r["url"],600)
    return r["file"] if sha(path(r["file"]))!=r["sha256"] else ""
def quarter(q):
    """Per home: days with residents by kind. Per day: homes with zero RN hours. Only days with residents count."""
    import pandas as pd
    rn,lpn,aide=["Hrs_RNDON","Hrs_RNadmin","Hrs_RN"],["Hrs_LPNadmin","Hrs_LPN"],["Hrs_CNA","Hrs_NAtrn","Hrs_MedAide"]
    d=pd.read_csv(path(f"pbj/{q}.csv"),encoding="latin1",usecols=["PROVNUM","PROVNAME","STATE","WorkDate","MDScensus",*rn,*lpn,*aide],dtype={"PROVNUM":str,"WorkDate":str,"STATE":"category","PROVNAME":"category"})
    names=set(d.PROVNAME.cat.categories); d=d[d.MDScensus>0]; hours=d[rn].sum(axis=1).round(2); licensed=(hours+d[lpn].sum(axis=1)).round(2); blank=(licensed==0)&(d[aide].sum(axis=1)==0)
    if d.duplicated(["PROVNUM","WorkDate"]).any(): sys.exit(f"{q}: a home is listed twice on one day")
    d=d.assign(zero=hours==0,blank=blank,short=hours<SHORT,under8=hours<8,licensed=licensed<22.5)
    H=d.groupby("PROVNUM")[["zero","blank","short","under8","licensed"]].sum(); H["state"]=d.groupby("PROVNUM").STATE.first().astype(str)
    return H,d.groupby("WorkDate")[["zero","blank"]].agg("sum").assign(homes=d.groupby("WorkDate").size()),names
def release(r):
    """The CMS files posted on one date, cut down to what is needed: providers, homes with a serious finding, and for the newest one the inspection dates and F727 citations."""
    import pandas as pd
    posted=RELEASES[r][0]; ccn="CMS Certification Number (CCN)"
    def load(kind,cols):
        if r=="dec02": return pd.read_csv(path(f"pdc/NH_{kind}_Nov2026.csv"),dtype=str,usecols=cols)
        with zipfile.ZipFile(path(f"archive/nh_{posted}.zip")) as z:
            f,=[x for x in z.namelist() if kind in x and x.endswith(".csv")]
            with z.open(f) as s: return pd.read_csv(s,dtype=str,usecols=cols)
    P=load("ProviderInfo",[ccn,"Provider Name","Legal Business Name","Chain Name","State","Overall Rating","Staffing Rating","Total Weighted Health Survey Score","Rating Cycle 1 Standard Survey Health Date","Provider Changed Ownership in Last 12 Months","Special Focus Status","High Performing Icon"]).set_index(ccn)
    X=load("HealthCitations",[ccn,"Survey Date","Deficiency Tag Number","Scope Severity Code","Inspection Cycle","Standard Deficiency"])
    serious=set(X[(X["Inspection Cycle"]=="1")&(X["Scope Severity Code"]>="G")][ccn]); x=X[(X["Deficiency Tag Number"]=="0727")&(X["Standard Deficiency"]=="Y")]; f727=set(zip(x[ccn],x["Survey Date"])); S=None
    if r=="dec02": S=load("SurveyDates",[ccn,"Survey Date","Type of Survey"]); S=S[S["Type of Survey"]=="Health Standard"][[ccn,"Survey Date"]].set_axis(["home","date"],axis=1)
    return P,serious,f727,S
def kinds(H):
    import numpy as np
    return np.select([H.zero>=DAYS,H.short>=DAYS,H.short>0],["zero","additional","some"],"none")
def recount(H,days,F):
    """Everything in N, counted again. H: homes by quarter. days: the last two calendar quarters by day. F: the three CMS releases."""
    import pandas as pd
    G={}; n=lambda s:int(s.sum())
    for q in QUARTERS:
        h=H[q]; h["kind"]=kinds(h)
        for k in("zero","additional"): G[f"{k}_{q}"]=(n(h.kind==k),len(h))
    h=H["2026Q2"]; few=h.zero<DAYS; a=h[h.kind=="additional"]; t=len(h); z,s=h.zero-h.blank,h.short-h.blank
    G|=dict(test_positive_days_only=(n(a.short-a.zero>=DAYS),t),test_under_8_positive_only=(n((h.under8-h.zero>=DAYS)&few),t),test_under_8=(n((h.under8>=DAYS)&few),t),test_no_empty_days_zero=(n(z>=DAYS),t),test_no_empty_days_additional=(n((s>=DAYS)&(z<DAYS)),t),test_no_empty_days_kept=(n(a.short-a.blank>=DAYS),len(a)),overlap_licensed=(n(a.licensed>=DAYS),len(a)))
    _,_,f727,S=F["dec02"]
    def after(q,start,end):
        """By group: homes, homes inspected in the window, and homes cited at the first inspection in it."""
        s=S[(S.date>=start)&(S.date<=end)].groupby("home").date.min(); h=H[q]; h=h.assign(date=s.reindex(h.index)); h["cited"]=[(i,d) in f727 for i,d in zip(h.index,h.date)]
        return {k:(len(g),n(g.date.notna()),n(g.cited)) for k,g in h.groupby("kind")}
    check(S.date.max(),"2026-10-22","last inspection date in the CMS file")
    for k,(homes,seen,cited) in after("2025Q1","2025-04-01","2026-10-22").items(): G|={f"inspected_{k}":(seen,homes),f"cited_{k}":(cited,seen)}
    for w,x in(("all",after("2025Q3","2025-10-01","2026-10-22")),("2026",after("2025Q3","2026-01-01","2026-09-30"))):
        for k in("additional","none"): G[f"later_{w}_{k}"]=(x[k][2],x[k][1])
    xmas=date(2025,12,25); D=days.set_index(pd.to_datetime(days.index)); D["staffed"]=D.zero-D.blank; day=lambda d:D.loc[pd.Timestamp(d)]; x=day(xmas)
    q4=D[D.index.year==2025]; thu=q4[(q4.index.day_of_week==3)&~q4.index.isin(pd.to_datetime(["2025-11-27",xmas]))]; sun=q4[q4.index.day_of_week==6]; check((len(thu),len(sun)),(11,13),"Thursdays and Sundays compared")
    G|=dict(christmas_zero=(int(x.zero),int(x.homes)),christmas_empty=(int(x.blank),int(x.zero)),christmas_some_staff=(int(x.staffed),int(x.zero)),thursday_zero_median=(int(thu.zero.median()),""),thursday_some_staff_median=(int(thu.staffed.median()),""),sunday_zero_median=(int(sun.zero.median()),""),
     thursday_some_staff_mean=(statistics.mean(int(day(xmas+timedelta(7*w)).staffed) for w in(-3,-2,-1,2,3,4)),""))
    for r,(posted,q,processed) in RELEASES.items():
        P,serious,_,_=F[r]; score=pd.to_numeric(P["Total Weighted Health Survey Score"]); cut=(date.fromisoformat(processed)-timedelta(548)).isoformat()
        ok=P[(P["Overall Rating"]=="5")&P["Staffing Rating"].isin(["3","4","5"])&(score<=score.groupby(P["State"]).transform("median"))&(P["Rating Cycle 1 Standard Survey Health Date"]>=cut)&~P.index.isin(serious)&(P["Provider Changed Ownership in Last 12 Months"]=="N")&P["Special Focus Status"].isna()]
        ok=ok.join(H[q],how="inner"); icon=ok["High Performing Icon"]=="Y"; other=H["2026Q1" if q=="2026Q2" else "2026Q2"].short.reindex(ok.index)
        for k,m in {"0_to_3":ok.short<DAYS,"exactly_3":ok.short==3,"4_plus":ok.short>=DAYS,"4_plus_no_zero":(ok.short>=DAYS)&(ok.zero==0),"4_plus_other_quarter":other>=DAYS}.items(): G[f"icon_{r}_{k}"]=(n(icon&m),n(m))
    return G
def by_state(H):
    """State counts. A state is only listed if both of its groups have at least SMALL homes. The rest are added together, so a small count cannot be worked out by subtraction."""
    out=[]
    for q in STATE_QUARTERS:
        h=H[q]; t=[(s,len(g),int((g.kind=="zero").sum()),int((g.kind=="additional").sum())) for s,g in h.groupby("state")]
        big=[x for x in t if min(x[2:])>=SMALL]; rest=[x for x in t if min(x[2:])<SMALL]
        pool=[sum(x[i] for x in rest) for i in(1,2,3)]
        if len(rest)<2 or min(pool[1:])<SMALL: sys.exit(f"{q}: the pooled row would give away a small state count. It needs at least two states, and at least {SMALL} homes in both groups. Nothing was written.")
        out+=[dict(zip(STATE_FIELDS,(q,*x))) for x in [*sorted(big),(POOL,*pool)]]
    return out
def originals():
    S=[r for r in rows(A+"sources.csv") if r["file"].startswith(("pbj/","pdc/","archive/"))]
    with ProcessPoolExecutor(4) as pool:
        changed=[f for f in pool.map(original,S) if f]
        if changed: sys.exit(f"CHANGED since we read it: {', '.join(changed)}. Nothing was written.")
        a,b=pool.map(quarter,QUARTERS),pool.map(release,RELEASES); Q,F=dict(zip(QUARTERS,a)),dict(zip(RELEASES,b))
    import pandas as pd
    H={q:v[0] for q,v in Q.items()}; G=recount(H,pd.concat([Q[q][1] for q in("2025Q4","2026Q1")]),F)
    check(set(G),set(N),"the same list of numbers"); [check(G.get(k),v[:2],f"recount of {k}") for k,v in N.items()]
    if bad: sys.exit("The original files do not match what the audit says. Nothing was written.")
    for text,p in((table([dict(zip(SUMMARY_FIELDS,(k,*G[k],N[k][2]))) for k in N],SUMMARY_FIELDS),SUMMARY),(table(by_state(H),STATE_FIELDS),STATES)):
        if os.path.exists(p) and open(p,encoding="utf8",newline="").read()!=text: sys.exit(f"{p} no longer matches the original files. It was left alone. Find out why, then delete it and rerun.")
        with open(p,"w",encoding="utf8",newline="") as o: o.write(text)
        print("matches the original files:",p)
    ids=set().union(*(h.index for h in H.values()),*(f[0].index for f in F.values())); names=set().union(*(v[2] for v in Q.values()),*(set(f[0][c].dropna()) for f in F.values() for c in("Provider Name","Legal Business Name","Chain Name")))
    hits=leaks(ids,names); check(hits,[],"homes, companies or provider numbers found in published files")
    if not hits: print(f"none of {len(ids):,} provider numbers and {len(names):,} home, company and chain names is in the published files")
def leaks(ids,names):
    """Compare what we publish with every provider number and name behind it, whole words only. Says where one was found, never which."""
    words=lambda s:tuple(re.findall(r"\w+",s.lower())); names={words(x) for x in names if words(x)}; ids={x.lower() for x in ids}; hits=set()
    for p in published():
        w=words(read(p)); hits|={f"a provider number in {p}" for x in w if x in ids}
        for n in range(1,max(map(len,names))+1): hits|={f"a {n}-word name in {p}" for g in zip(*(w[k:] for k in range(n))) if g in names}
    return sorted(hits)

# 2. Every stated number, against the files in this repo
def checks():
    T={r["measure"]:r for r in rows(SUMMARY)}; v={k:float(r["value"]) for k,r in T.items()}; of={k:float(r["out_of"]) for k,r in T.items() if r["out_of"]}; pct=lambda k:100*v[k]/of[k]
    check(list(T),list(N),"measures in the summary table")
    for k,(a,b,w) in N.items(): check((T[k]["value"],T[k]["out_of"],T[k]["what_it_is"]) if k in T else None,(str(a),str(b),w),k)
    if bad: return
    both=lambda q:v[f"zero_{q}"]+v[f"additional_{q}"]
    check((both("2022Q2"),both("2022Q4"),both("2026Q2")),(1918,1817,626),"both groups together"); check(both("2026Q2")<v["zero_2022Q4"],True,"both groups today are below the zero group in late 2022")
    check((v["christmas_empty"]+v["christmas_some_staff"],v["christmas_zero"]),(216,216),"Christmas adds up"); check([f"{pct(k):.1f}" for k in("additional_2026Q2","cited_zero","cited_additional","cited_some","cited_none")],["2.5","32.8","12.5","5.7","1.5"],"percentages")
    a,m,b,n=v["cited_additional"],of["cited_additional"],v["cited_none"],of["cited_none"]; rr=a*n/(m*b); e=1.96*math.sqrt(1/a-1/m+1/b-1/n)
    check((f"{rr:.2f}",f"{rr*math.exp(-e):.1f}",f"{rr*math.exp(e):.1f}"),("8.62","6.3","11.9"),"rate ratio and its rough range"); check([of[f"cited_{k}"] for k in("zero","additional","some","none")],[v[f"inspected_{k}"] for k in("zero","additional","some","none")],"inspected homes")
    check(sum(of[f"inspected_{k}"] for k in("zero","additional","some","none")),of["zero_2025Q1"],"the four groups are every home")
    # the state table
    S=rows(STATES)
    for q in STATE_QUARTERS:
        R=[r for r in S if r["quarter"]==q]; tot=lambda k:sum(int(r[k]) for r in R)
        check((tot("homes_with_residents"),tot("zero_group"),tot("additional_group")),(of[f"zero_{q}"],v[f"zero_{q}"],v[f"additional_{q}"]),f"state counts add up to the country, {q}"); check([r["state"] for r in R][-1],POOL,f"last row, {q}")
    check(sorted({r["quarter"] for r in S}),STATE_QUARTERS,"quarters in the state table"); check([r for r in S if min(int(r["zero_group"]),int(r["additional_group"]))<SMALL],[],f"no state count below {SMALL}")
    # the same numbers in the words people read
    page=read(A+"README.md"); letter=read(LETTER); J=json.loads(read(A+"findings.json")); num=lambda x:f"{float(x):,.0f}"
    for q,name in(("2022Q2","April to June 2022"),("2022Q4","October to December 2022"),("2026Q2","April to June 2026")): check(f"| {name} | {num(of[f'zero_{q}'])} | {num(v[f'zero_{q}'])} | {num(v[f'additional_{q}'])} | {num(both(q))} |" in page.replace("*",""),True,f"README row for {q}")
    for k,name in(("zero","Zero group"),("additional","Additional group"),("some","1 to 3 short days"),("none","No short day")): check(f"| {name} | {num(of[f'inspected_{k}'])} | {num(v[f'inspected_{k}'])} | {num(v[f'cited_{k}'])} | {pct(f'cited_{k}'):.1f}% |" in page.replace("*",""),True,f"README row for {name}")
    for r in RELEASES: check(all(f"{num(v[f'icon_{r}_{k}'])} of {num(of[f'icon_{r}_{k}'])}" in page for k in("0_to_3","4_plus")),True,f"README icon row, {r}")
    for r in S:
        if r["quarter"]=="2026Q2": check("| "+" | ".join([r["state"],*[num(r[k]) for k in STATE_FIELDS[2:]]])+" |" in page,True,f"README row for {r['state']}")
    for w in("**357**","**626**","**1,013**","804","8.62","6.3 to 11.9","226","690","216","194","28.5","median of 42","141","1,020","801","25-E-04-030.01","June 11, 2027","February 2, 2026","September 30, 2034"): check(w in page,True,f"README says {w}")
    for w in("DRAFT / NOT SENT","269","357","626","1,013","44 of 351","12.5%","152 of 10,457","1.5%","7.5","AI models helped"): check(w in letter,True,f"letter says {w}")
    check(J["counts"],{k:[x[0],x[1] or None] for k,x in N.items()},"findings.json counts"); check((J["sent"],J["status"][:5]),(False,"DRAFT"),"findings.json says it is a draft")
    # nothing that points to one home
    check(sorted(os.listdir(A)),["README.md","findings.json","sources.csv"],"files in the audit folder"); check([list(rows(p)[0]) for p in(SUMMARY,STATES)],[SUMMARY_FIELDS,STATE_FIELDS],"columns in the two tables"); check({r["state"] for r in S}-ALLOWED,set(),"values in the state column")
    for p in published():
        t=read(p); check(re.findall("[\u2012-\u2015]",t),[],f"no long dashes in {p}"); check(len(re.findall(CCN,t)),0,f"no provider numbers in {p}")
def main():
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if "--raw" in sys.argv: originals()
    checks()
    if bad: sys.exit(f"{len(bad)} stated number(s) do not match")
    for q in("2022Q4","2026Q2"): print(f"{q}: {N[f'zero_{q}'][0]:>5,} homes with 4+ zero RN days | {N[f'additional_{q}'][0]:>3} more with 4+ days under 7.5 hours")
    print("ALL STATED NUMBERS MATCH. 357 additional homes and 626 together in 2026Q2, 804 additional and 1,013 zero in 2022Q4, cited 44/351 against 152/10,457, icons 0/38 and 0/37, Christmas 216 against 42. No home is named.")
if __name__=="__main__": main()
