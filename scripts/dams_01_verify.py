"""Audit 8: which North Carolina high hazard dams in bad shape have no emergency plan listed by the state?
  python scripts/dams_01_verify.py         offline. Recounts everything from three files in this repo and checks every stated number
  python scripts/dams_01_verify.py --raw   first rebuilds those three files from the original downloads, and stops if anything differs
The three files are data/clean/nc_dams_reconciled.csv (the 120 dams), data/clean/nc_dams_plan_answers.csv (all 1,435 regulated high hazard dams)
and audits/08-nc-high-hazard-dams/high_hazard_dams.geojson (the 626 on the national screen, with no coordinates). --raw also needs xlrd.
Originals: the National Inventory of Dams (NID) and the state's own dam inventory. Addresses and fingerprints are in audits/08-nc-high-hazard-dams/sources.csv.
No owner name is published. Some dams are named after their owner, so dam names are left out too. The NID ID finds the public record.
No location is published. Many of these dams are on private land, so every geometry in the map file is empty on purpose. The county is the closest it gets.
This compares two government files. It cannot show that a plan does not exist, or that anyone broke a rule."""
import csv,io,json,os,re,sys
from collections import Counter
from datetime import datetime,timezone
A="audits/08-nc-high-hazard-dams/"; R="data/raw/08-nc-high-hazard-dams/"; C="data/clean/"
NC,PLANS,MAP,LETTER=C+"nc_dams_reconciled.csv",C+"nc_dams_plan_answers.csv",A+"high_hazard_dams.geojson","outreach/nc-deq-high-hazard-dams.md"
BAD={"Poor","Unsatisfactory"}; YES,WAIT="Yes, Approved","Yes, Not Approved"; UNCHECKED="not checked against a state record"
# The eight groups, in the order of the table in the README, with the stated count
GROUPS={"Holding water, state regulated, High hazard, Poor or Unsatisfactory, no plan listed":87,"Drained, no plan listed":9,"Breached, no plan listed":6,"Failed, no plan listed":3,
 "Holding water, not state regulated, no plan listed":9,"Holding water, not state regulated, plan approved":1,"Holding water, state regulated, plan listed":3,"Holding water, state regulated, now Intermediate hazard, no plan listed":2}
SCREEN,DRAINED,BREACHED,FAILED,OUTSIDE,OUTSIDE_PLAN,PLAN,INTERMEDIATE=GROUPS
NC_FIELDS="nid_id state_id county owner_type nid_condition nid_state_regulated nid_state_jurisdictional state_status state_hazard state_condition state_eap state_eap_date state_deficiency_notice_date state_order_date state_hazard_2023 state_eap_2023 group".split()
PLAN_FIELDS="nid_id state_id_in_nid state_id_in_state_file nid_condition nid_eap state_eap state_hazard state_status".split()
MAP_FIELDS="nid_id state county owner_type hazard condition condition_date eap_federal last_inspection_date height_ft storage_acre_ft state_regulated state_jurisdictional record_updated state_check eap_state status_state".split()
LOCATION={"coordinates","lat","lon","lng","latitude","longitude","x","y","address","bbox"}
NO_NAME={("private",),("unknown",)}  # what the federal file writes when it has no owner name
bad=[]
def check(got,want,what):
    if got!=want: bad.append(what); print("MISMATCH",what,"| got",got,"| stated",want)
def rows(p):
    with open(p,encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f))
def group(r):
    """One group per dam. A plan listed by the state is kept apart from whether the dam is state regulated."""
    if r["state_status"]!="IMPOUNDING": return {"DRAINED":DRAINED,"BREACHED":BREACHED,"FAILED":FAILED}[r["state_status"]] if r["state_eap"]=="No" else "unexpected"
    if r["nid_state_regulated"]!="Yes": return OUTSIDE if r["state_eap"]=="No" else OUTSIDE_PLAN if r["state_eap"]==YES else "unexpected"
    if r["state_eap"]!="No": return PLAN if r["state_eap"] in(YES,WAIT) else "unexpected"
    if r["state_hazard"]=="Intermediate": return INTERMEDIATE
    return SCREEN if r["state_hazard"]=="High" and r["state_condition"] in BAD and not r["state_eap_date"] else "unexpected"

# 1. Only with --raw: original files -> the three files in this repo
def once(items,key):
    d={x[key]:x for x in items}
    if len(d)!=len(items) or not all(d): sys.exit(f"{key} is blank or repeated")
    return d
def iso(s): return datetime.strptime(s,"%m/%d/%Y").date().isoformat() if s else ""
def day(ms): return datetime.fromtimestamp(ms/1000,timezone.utc).date().isoformat() if ms else ""
def table(R_,fields):
    o=io.StringIO(); w=csv.DictWriter(o,fields,lineterminator="\n"); w.writeheader(); w.writerows(R_); return o.getvalue()
def originals():
    import xlrd
    from audit_tools import download,have,sha
    for r in rows(A+"sources.csv"):
        if not r["file"].endswith((".csv",".json",".xls")): continue
        if not have(R+r["file"]): download(R+r["file"],r["url"],170)
        if sha(R+r["file"])!=r["sha256"]: sys.exit(f"CHANGED since we read it: {r['file']}. Nothing was written.")
    load=lambda f:json.load(open(R+f,encoding="utf-8-sig"))
    dated,high=national(); check(dated,"Data Last Updated:,2026-12-17","date in the federal file"); screen=once([r for r in high if on_screen(r)],"NID ID")
    check(day(load("deq_layer.json")["editingInfo"]["dataLastEditDate"]),"2026-12-22","last edit of the state file")
    state=[v["attributes"] for n in(0,2000,4000,6000) for v in load(f"deq_rows_{n}.json")["features"]]
    check((len(once(state,"ObjectId")),load("deq_count.json")["count"]),(7560,7560),"state file is complete")
    deq=once(state,"STATE_ID"); n=Counter(a["NID_ID"] for a in state); by_nid={a["NID_ID"]:a for a in state if n[a["NID_ID"]]==1}
    s=xlrd.open_workbook(R+"deq_inventory_2023_12_18.xls").sheet_by_name("Inventory_20231218"); h=s.row_values(0); at={k:h.index(k) for k in("STATE_ID","NID_ID","EAP","DAM_HAZARD_POTENTIAL_DESCRIPTI")}
    old=once([{k:str(s.cell_value(i,c)).strip() for k,c in at.items()} for i in range(1,s.nrows)],"STATE_ID"); old_nid={v["NID_ID"] for v in old.values()}
    out=[]
    for i,x in sorted(screen.items()):
        if x["State"]!="North Carolina": continue
        a=deq[x["State or Federal Agency ID"]]; check(a["NID_ID"],i,f"both IDs match for {i}"); p=old.get(a["STATE_ID"],{})
        check(p["NID_ID"]==i if p else i not in old_nid,True,f"2023 match for {i}")
        r=dict(nid_id=i,state_id=a["STATE_ID"],county=x["County"],owner_type=x["Primary Owner Type"],nid_condition=x["Condition Assessment"],nid_state_regulated=x["State Regulated Dam"],nid_state_jurisdictional=x["State Jurisdictional Dam"],
         state_status=a["DAM_STATUS"],state_hazard=a["DAM_HAZARD_POTENTIAL_DESCRIPTI"],state_condition=a["CONDITION_ASSESSMENT"],state_eap=a["EAP"],state_eap_date=day(a["EAP_DATE"]),
         state_deficiency_notice_date=iso((a["NOD_DATE"] or "").strip()),state_order_date=iso((a["DSO_DATE"] or "").strip()),state_hazard_2023=p.get("DAM_HAZARD_POTENTIAL_DESCRIPTI",""),state_eap_2023=p.get("EAP",""))
        out.append(dict(r,group=group(r)))
    by={r["nid_id"]:r for r in out}; plans=[]
    for i,x in sorted(once([r for r in high if r["State"]=="North Carolina" and r["State Regulated Dam"]=="Yes"],"NID ID").items()):
        check(x["State Jurisdictional Dam"],"Yes",f"both federal regulation fields agree for {i}"); a=by_nid.get(i,{})
        plans.append(dict(nid_id=i,state_id_in_nid=x["State or Federal Agency ID"],state_id_in_state_file=a.get("STATE_ID",""),nid_condition=x["Condition Assessment"],nid_eap=x["EAP Prepared"],state_eap=a.get("EAP",""),state_hazard=a.get("DAM_HAZARD_POTENTIAL_DESCRIPTI",""),state_status=a.get("DAM_STATUS","")))
    num=lambda v:float(v.replace(",","") or 0) or None; feats=[]  # the federal file writes 0 for a height or storage it does not know
    for i,x in sorted(screen.items()):
        g=by.get(i)
        v=[i,x["State"],x["County"] or None,x["Primary Owner Type"] or None,"High",x["Condition Assessment"],iso(x["Condition Assessment Date"]) or None,"No",iso(x["Last Inspection Date"]) or None,num(x["NID Height (Ft)"]),num(x["NID Storage (Acre-Ft)"]),
         x["State Regulated Dam"] or None,x["State Jurisdictional Dam"] or None,iso(x["Data Last Updated"]) or None,g["group"] if g else UNCHECKED,g and g["state_eap"],g and g["state_status"]]
        feats.append(json.dumps(dict(type="Feature",geometry=None,properties=dict(zip(MAP_FIELDS,v))),ensure_ascii=False))
    top=dict(type="FeatureCollection",name="high_hazard_dams",description="High hazard dams rated Poor or Unsatisfactory that the National Inventory of Dams, dated December 17, 2026, marks EAP Prepared = No. Only the 120 North Carolina records were checked against a state record. See state_check.",
     metadata=dict(limits="A record here means a federal file says No. It does not show that no plan exists, that a dam is about to fail or that a rule was broken. Keep state_check visible wherever this is shown.",
      location="Coordinates are withheld on purpose, so this file cannot be used to locate private property. Every geometry is null. State and county are the only places given.",names="Owner names are not included. Dam names are left out because some repeat the owner's name.",source="National Inventory of Dams and the North Carolina DEQ dam inventory, from scripts/dams_01_verify.py --raw"))
    geo=json.dumps(top,ensure_ascii=False,indent=1)[:-2]+',\n "features": [\n'+",\n".join(feats)+"\n]\n}\n"
    first=[a for a in state if a["DAM_STATUS"]=="IMPOUNDING" and a["DAM_HAZARD_POTENTIAL_DESCRIPTI"]=="High" and a["CONDITION_ASSESSMENT"] in BAD and a["EAP"]=="No"]; check(len(first),102,"dams when starting from the state file alone")
    if bad: sys.exit("The original files do not match what the audit says. Nothing was written.")
    for text,p in((table(out,NC_FIELDS),NC),(table(plans,PLAN_FIELDS),PLANS),(geo,MAP)):
        if os.path.exists(p) and open(p,encoding="utf8",newline="").read()!=text: sys.exit(f"{p} no longer matches the original files. It was left alone. Find out why, then delete it and rerun.")
        with open(p,"w",encoding="utf8",newline="") as o: o.write(text)
        print("matches the original files:",p)
    hits,n=named(screen); check(hits,[],"private owner or dam names found in published files")
    if not hits: print(f"none of {n} private owner and dam names is in the published files")
def national():
    """The date line of the federal file, and its high hazard dams."""
    with open(R+"nid_nation.csv",encoding="utf-8-sig",newline="") as f: return next(f).strip(),[r for r in csv.DictReader(f) if r["Hazard Potential Classification"]=="High"]
def on_screen(r): return r["Condition Assessment"] in BAD and r["EAP Prepared"]=="No"
def named(screen):
    """Compare what we publish with every private owner and dam name behind it, whole words only. Says where a name was found, never the name."""
    words=lambda s:tuple(re.findall(r"\w+",s.lower())); names={}; hits=set()
    for i,x in screen.items():
        if x["Primary Owner Type"] in("Private","Not Listed",""):
            for k in("Owner Names","Dam Name"): names.update({words(o):f"{k} of {i}" for o in re.split("[;|]",x[k]) if words(o) and words(o) not in NO_NAME})
    for p in published(): w=words(open(p,encoding="utf8").read()); hits|={f"{names[g]} in {p}" for n in range(1,max(map(len,names))+1) for g in zip(*(w[k:] for k in range(n))) if g in names}
    return sorted(hits),len(names)
def located(v,at=""):
    """Every key, at any depth, that could hold a location. Has to be empty."""
    if isinstance(v,list): return [h for i,x in enumerate(v) for h in located(x,f"{at}[{i}]")]
    if not isinstance(v,dict): return []
    return [h for k,x in v.items() for h in ([f"{at}.{k}"] if k.lower() in LOCATION else [])+located(x,f"{at}.{k}")]
def published(): return [NC,PLANS,LETTER,*[A+f for f in sorted(os.listdir(A))]]

# 2. Every stated number, recounted from the files in this repo
def checks():
    D=rows(NC); P=rows(PLANS); G=json.load(open(MAP,encoding="utf8")); F=G["features"]
    check(len({r["nid_id"] for r in D}),120,"North Carolina dams, each once"); check(len(D),120,"North Carolina rows"); check(len({r["state_id"] for r in D}),120,"state IDs, each once")
    check([r["nid_id"] for r in D if r["group"]!=group(r)],[],"group label fits the fields"); g=Counter(map(group,D)); check(dict(g),GROUPS,"the eight groups")
    check([r["nid_id"] for r in D if r["nid_state_regulated"]!=r["nid_state_jurisdictional"]],[],"the two federal regulation fields agree"); check(Counter(r["nid_state_regulated"] for r in D),{"Yes":104,"No":16},"state regulated")
    check(Counter(r["state_eap"] for r in D),{"No":116,YES:2,WAIT:2},"state plan field, all 120"); check(Counter(r["state_eap"] for r in D if r["group"]==PLAN),{YES:1,WAIT:2},"regulated dams with a plan listed")
    check([(r["nid_id"],r["state_id"],r["state_eap_date"]) for r in D if r["group"]==OUTSIDE_PLAN],[("NC07999","CATAW-090","2026-11-01")],"the one record that splits the two ways of counting")
    S=[r for r in D if r["group"]==SCREEN]; count=lambda k:dict(Counter(r[k] for r in S)); check(len(S),87,"dams that meet the screen")
    check(count("owner_type"),{"Private":84,"Local Government":3},"owner types"); check(count("state_condition"),{"Poor":75,"Unsatisfactory":12},"state condition"); check(all(r["nid_condition"] in BAD for r in S),True,"federal condition")
    check(dict(Counter((r["state_eap_2023"],r["state_hazard_2023"]) for r in S)),{("N","High"):81,("N","Low"):1,("N","Intermediate"):1,("",""):4},"the same dams in the 2023 state file")
    check((sum(bool(r["state_deficiency_notice_date"]) for r in S),sum(bool(r["state_order_date"]) for r in S)),(53,5),"deficiency notice dates and order dates")
    # the federal Yes against the state's answer
    exact=lambda r:r["state_eap"] if r["state_id_in_nid"]==r["state_id_in_state_file"] else "no match"
    check((len(P),len({r["nid_id"] for r in P})),(1435,1435),"regulated high hazard dams"); check(dict(Counter((r["nid_eap"],exact(r)) for r in P)),{("Yes",YES):524,("Yes",WAIT):437,("Yes","No"):1,("Yes","no match"):4,("No",YES):21,("No",WAIT):14,("No","No"):433,("No","no match"):1},"federal answer against state answer")
    T=[r for r in P if r["nid_eap"]=="Yes" and exact(r)==WAIT]; check((len(T),sum(r["nid_eap"]=="Yes" and r["state_eap"]==WAIT for r in P)),(437,437),"federal Yes, state Not Approved, matched on both IDs and on the federal ID alone")
    check((sum(r["nid_condition"]=="Poor" for r in T),sum(r["nid_condition"]=="Unsatisfactory" for r in T),sum(r["state_hazard"]=="High" and r["state_status"]=="IMPOUNDING" for r in T)),(52,8,420),"condition and status of the 437"); check({r["nid_id"] for r in T}&{r["nid_id"] for r in D},set(),"the 437 and the 120 share no dam")
    by={r["nid_id"]:r for r in D}; check({r["nid_id"] for r in P if r["nid_condition"] in BAD and r["nid_eap"]=="No"},{i for i,r in by.items() if r["nid_state_regulated"]=="Yes"},"the two tables hold the same regulated dams")
    # the map file, which has no locations in it
    check((G["type"],len(F),len({f["properties"]["nid_id"] for f in F})),("FeatureCollection",626,626),"dams in the map file, each once"); check(sum(f["geometry"] is None for f in F),626,"dams with no location")
    check(located(G),[],"coordinates anywhere in the map file")
    check({tuple(f["properties"]) for f in F},{tuple(MAP_FIELDS)},"map fields"); check(all(f["properties"]["hazard"]=="High" and f["properties"]["condition"] in BAD and f["properties"]["eap_federal"]=="No" for f in F),True,"every map record meets the national screen")
    mine={f["properties"]["nid_id"]:f["properties"] for f in F if f["properties"]["state"]=="North Carolina"}; check(set(mine),set(by),"map and table list the same 120")
    for i in set(mine)&set(by):
        m,r=mine[i],by[i]; check([m[k] for k in("state_check","eap_state","status_state","county","owner_type","condition","state_regulated","state_jurisdictional")],[r[k] for k in("group","state_eap","state_status","county","owner_type","nid_condition","nid_state_regulated","nid_state_jurisdictional")],f"map record {i}")
    check({(f["properties"]["state_check"],f["properties"]["eap_state"],f["properties"]["status_state"]) for f in F if f["properties"]["state"]!="North Carolina"},{(UNCHECKED,None,None)},"the other 506 say they were not checked")
    # the same numbers in the words people read
    page=open(A+"README.md",encoding="utf8").read()
    for k,n in GROUPS.items(): check(bool(re.search(rf"^\| {re.escape(k)} \| \**{n}\** \|$",page,re.M)),True,f"README row: {k}")
    for w in("626","**120**","**87**","1,435","966","**437**","524","NC07999","75 Poor","12 Unsatisfactory","53 of the 87","84 of the 87"): check(w in page,True,f"README says {w}")
    J=json.load(open(A+"findings.json",encoding="utf8"))["counts"]; check(J,dict(national=626,north_carolina=120,groups=GROUPS,meets_screen=87,also_high_with_no_plan_in_2023=81,owner_types={"Private":84,"Local Government":3},regulated_high_hazard=1435,federal_yes=966,federal_yes_state_approved=524,federal_yes_state_not_approved=437,starting_from_state_file_alone=102),"findings.json counts")
    letter=open(LETTER,encoding="utf8").read(); L=[re.findall(r"\b[A-Z]{3,5}-\d{3}\b",x) for x in re.findall(r"```([^`]+)```",letter)]
    check("DRAFT / NOT SENT" in letter,True,"letter says DRAFT / NOT SENT"); check(L,[sorted(r["state_id"] for r in S if (r["state_hazard_2023"]=="High")==w) for w in(True,False)],"state IDs in the letter")
    for p in published():
        t=open(p,encoding="utf8").read(); check(re.findall("[\u2012-\u2015]",t),[],f"no long dashes in {p}")
        if p.endswith(".csv") and p.startswith(C): check([c for c in t.split("\n",1)[0].split(",") if re.search("name|phone|addr|email|zip|contact",c)],[],f"no name or contact column in {p}")
    return g
def main():
    os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    if "--raw" in sys.argv: originals()
    g=checks()
    for k in GROUPS: print(f"{g[k]:>4}  {k}")
    if bad: sys.exit(f"{len(bad)} stated number(s) do not match")
    print("ALL STATED NUMBERS MATCH. 626 on the national screen, 120 in North Carolina, 87 meet the screen in both files, 81 of them also in 2023, 437 federal Yes answers the state lists as not approved")
if __name__=="__main__": main()
