"""Map the seven Oklahoma suppliers on the December 22 list, every community system that buys from them, and who buys from whom.
Writes audits/04-upstream-water/ok_water_network.geojson, and data/clean/water_ok_working_lists.csv for all 43 suppliers.
Points start as a spot inside each system's service area and are then rounded to two decimals, about 1 km, so none can point at a house. They are not treatment plants. Lines are not pipe routes.
Verdicts and money come from audits/04-upstream-water/funding.json, so the map and the audit cannot drift apart."""
import collections,csv,json,math,re,subprocess,zipfile
A="audits/04-upstream-water/"; W="data/raw/water/"; LISTS=("general","emerging","lead")
rows=lambda p:list(csv.DictReader(open(p,encoding="utf8")))
FJ=json.load(open(A+"funding.json",encoding="utf8")); FUND={s["pwsid"]:s for s in FJ["suppliers"]}
up={r["supplier"]:r for r in rows("data/clean/water_upstream.csv") if r["state"]=="OK"}; rep={r["pwsid"]:r for r in rows("data/clean/water_repeat.csv")}
bad=lambda p:p in rep and int(rep[p]["years"])>=5 and bool(re.search("Disinfection Byproducts|Disinfectants",rep[p]["rule"]))
CODES={"SFO":"state administrative or compliance order with penalty","SFL":"state administrative or compliance order without penalty"}

# 1. EPA's file, Oklahoma rows only
def sdwa(z,n):
    """Reads 16 MB blocks and keeps lines that start "YYYYQn","OK, which is much faster than parsing every line."""
    f=z.open(n); head=f.readline().decode("latin1"); out=[]; rest=b""
    while True:
        b=f.read(1<<24); buf=rest+b; cut=len(buf) if not b else buf.rfind(b"\n")+1; i=buf.find(b'","OK',0,cut)
        while i>=0:
            s=buf.rfind(b"\n",0,i)+1; e=buf.find(b"\n",i); e=cut if e<0 else e
            if i-s==7: out.append(buf[s:e].decode("latin1"))
            i=buf.find(b'","OK',e,cut)
        rest=buf[cut:]
        if not b: return csv.DictReader([head]+out)
z=zipfile.ZipFile("data/raw/sdwa/SDWA_latest.zip")
S={r["PWSID"]:r for r in sdwa(z,"SDWA_PUB_WATER_SYSTEMS.csv") if r["PWS_ACTIVITY_CODE"]=="A"}
# regular supply only: an active connection marked permanent, or with no mark. Emergency connections (code E) are left out
ALL=sorted({(r["SELLER_PWSID"].strip(),r["PWSID"]) for r in sdwa(z,"SDWA_FACILITIES.csv") if r["SELLER_PWSID"].strip() in up and r["FACILITY_ACTIVITY_CODE"]=="A" and r["AVAILABILITY_CODE"] in("P","") and r["PWSID"] in S and S[r["PWSID"]]["PWS_TYPE_CODE"]=="CWS"})
E=[(a,b) for a,b in ALL if a in FUND]; ON=sorted(set(FUND)|{b for _,b in E}); V=collections.defaultdict(dict); O=collections.defaultdict(set)
for r in sdwa(z,"SDWA_VIOLATIONS_ENFORCEMENT.csv"):  # one violation repeats once per enforcement action, so count each ID once
    if r["CONTAMINANT_CODE"] not in("2950","2456"): continue
    if r["IS_HEALTH_BASED_IND"]=="Y": V[r["PWSID"]][r["VIOLATION_ID"]]=r["COMPL_PER_BEGIN_DATE"][-4:]+"-"+r["COMPL_PER_BEGIN_DATE"][:2]
    if r["PWSID"] in FUND and r["ENF_ACTION_CATEGORY"]=="Formal": m,d,y=r["ENFORCEMENT_DATE"].split("/"); O[r["PWSID"]].add((f"{y}-{m}-{d}",r["ENFORCEMENT_ACTION_TYPE_CODE"]))
since=lambda p:sum(v>="2024" for v in V[p].values())

# 2. Loan lists. The working lists end with a section of removed projects, which must not count as listed
def ids_on(f):
    t=subprocess.run(["pdftotext","-layout",f,"-"],capture_output=True,check=True).stdout.decode("utf8","ignore"); a,_,b=t.partition("Deleted "); g=lambda s:{"OK"+m for m in re.findall(r"P40-(\d{7})-",s)}
    if "ok_ppl" in f: assert "11/5/2026" in t,f+" has a new print date"
    return g(a),g(b)-g(a)
L={k:ids_on(f"{W}ok_ppl_2026-11-05_{k}.pdf") for k in LISTS}; draft=set().union(*ids_on(W+"ok_iup_2027.pdf"))
live=lambda p:[k for k in LISTS if p in L[k][0]]; gone=lambda p:any(p in L[k][1] for k in LISTS)
T=[dict(supplier=s,name=up[s]["name"],buyers_still_failing_since_2024=sum(a==s and bad(b) and since(b)>0 for a,b in ALL),on_april_draft=s in draft,active_lists_2026_11_05="|".join(live(s)),removed_from_lists=gone(s)) for s in sorted(up)]
T.sort(key=lambda r:(-r["buyers_still_failing_since_2024"],r["supplier"]))

# 3. One point per system
def inside(x,y,poly):
    c=False
    for ring in poly:
        for (a,b),(d,e) in zip(ring,ring[1:]):
            if (b>y)!=(e>y) and x<(d-a)*(y-b)/(e-b)+a: c=not c
    return c
def area(r): return sum(a*e-d*b for (a,b),(d,e) in zip(r,r[1:]))/2
def spot(g):
    """Center of the largest piece if it falls inside the shape, otherwise the middle of the widest stretch across it."""
    ps=[g["coordinates"]] if g["type"]=="Polygon" else g["coordinates"]; p=max(ps,key=lambda q:abs(area(q[0]))); r=p[0]; k=area(r)
    x=sum((a+d)*(a*e-d*b) for (a,b),(d,e) in zip(r,r[1:]))/(6*k); y=sum((b+e)*(a*e-d*b) for (a,b),(d,e) in zip(r,r[1:]))/(6*k)
    if inside(x,y,p): return x,y,"center of largest service area piece"
    ys=[b for _,b in r]; best=(0,x,y)
    for j in range(1,40):
        v=min(ys)+(max(ys)-min(ys))*j/40+1e-7; c=sorted((d-a)*(v-b)/(e-b)+a for ring in p for (a,b),(d,e) in zip(ring,ring[1:]) if (b>v)!=(e>v))
        for m,n in zip(c[::2],c[1::2]): best=max(best,(n-m,(m+n)/2,v))
    assert inside(best[1],best[2],p); return best[1],best[2],"inside point of largest service area piece"
def km(a,b,c,d): return 111.2*math.hypot(b-d,(a-c)*math.cos(math.radians((b+d)/2)))
G={f["properties"]["PWSID"]:f for f in json.load(open(W+"ok_service_areas.geojson",encoding="utf8"))["features"] if f["geometry"]}; pl={}
for l in open(W+"ok_census_places.txt",encoding="utf8").read().splitlines()[1:]:
    c=[x.strip() for x in l.split("\t")]; pl[re.sub(r" (city|town|CDP)$","",c[3]).upper()]=(float(c[-1]),float(c[-2]))
N={}; F=[]
for p in ON:
    s=S[p]; x=y=None; g={}; how="no public location found: EPA boundaries, EPA facility registry and OWRB have none"
    if p in G: x,y,how=spot(G[p]["geometry"]); g=G[p]["properties"]; N[p]=(round(x,2),round(y,2))
    t=re.sub(r" (PWA.*|MUNICIPAL AUTHORITY|PUBLIC WORKS.*)$","",s["PWS_NAME"].upper())
    q=dict(kind="supplier" if p in FUND else "buyer",pwsid=p,name=FUND[p]["name"] if p in FUND else s["PWS_NAME"],people_served=int(s["POPULATION_SERVED_COUNT"] or 0),byproduct_violations_since_2016=sum(v>="2016" for v in V[p].values()),byproduct_violations_since_2024=since(p),
        last_byproduct_violation_began=max(V[p].values(),default=None),health_violation_years_2016_2026=int(rep[p]["years"]) if p in rep else 0,repeat_byproduct_failure=bad(p),on_draft_plan_list=p in draft,on_working_lists_2026_11_05=live(p),deleted_from_working_lists=gone(p),
        point_method=how,service_area_source=g.get("Original_Data_Provider"),service_area_type=g.get("Symbology_Field"),km_from_census_place_center=round(km(x,y,*pl[t]),1) if t in pl and x is not None else None)
    if p in FUND:
        m=FUND[p]; o=sorted(a for a in O[p] if a[0]>="2023")
        q.update(verdict=m["verdict"],verdict_is_conditional=m["conditional"],verdict_reason=m["reason"],check_before_sending=m["check_before_sending"],verdict_checked=FJ["read"],
            buyers=sum(a==p for a,_ in E),buyers_repeat_failure=sum(a==p and bad(b) for a,b in E),buyers_with_violation_since_2024=sum(a==p and since(b)>0 for a,b in E),
            found_since_2023_usd=m["found_since_2023_usd"],funding=[dict(year=i["year"],what=i["what"],byproduct_purpose=i["byproduct_purpose"],usd=i["usd"],source=i["sources"][0]["url"]) for i in m["funding"]],
            formal_state_actions_since_2023=[dict(date=a,code=c,meaning=CODES[c]) for a,c in o])
    F.append(dict(type="Feature",id=p,geometry=dict(type="Point",coordinates=N[p]) if p in N else None,properties=q))
pr={f["id"]:f["properties"] for f in F}
for a,b in E: F.append(dict(type="Feature",id=f"{a}>{b}",geometry=dict(type="LineString",coordinates=[N[a],N[b]]) if a in N and b in N else None,properties=dict(kind="edge",supplier=a,supplier_name=pr[a]["name"],supplier_verdict=pr[a]["verdict"],buyer=b,buyer_name=pr[b]["name"],
    buyer_violations_since_2024=since(b),buyer_repeat_failure=bad(b),supplier_on_working_lists=live(a),buyer_on_working_lists=live(b),line_meaning="buys water from; not a pipe route")))
none=[p for p in ON if p not in N]

# 4. Checks. Nothing is written unless all of them pass
assert not none or none==["OK3007415"],none  # Washington Co. RWD #7: no agency publishes a location
for s,m in FUND.items():
    assert pr[s]["buyers"]==int(up[s]["buyers"]) and pr[s]["buyers_repeat_failure"]==int(up[s]["failing_buyers"]),s
    assert m["verdict"] in("KEEP","DROP") and not live(s) and s not in draft,s
    assert abs(sum(v for i in m["funding"] for v in i["usd"].values())-m["found_since_2023_usd"])<.01,"money does not add up: "+s
assert all(33.6<y<37.1 and -103.1<x<-94.4 for x,y in N.values()) and len({f["id"] for f in F})==len(F)
assert all(round(v,2)==v for p in N.values() for v in p) and len(set(N.values()))==len(N),"points are rounded, and no two land on the same spot"
with open("data/clean/water_ok_working_lists.csv","w",newline="",encoding="utf8") as f: w=csv.DictWriter(f,list(T[0]),lineterminator="\n"); w.writeheader(); w.writerows(T)
note="Points are rounded to two decimals, about 1 km, on purpose. They stand for a service area, a few fall just outside it, and none is a treatment plant. Lines show who buys from whom and are not pipe routes. Violations: EPA download, 2026 third quarter, TTHM and HAA5 only, each violation counted once. Emergency connections are left out. Loan lists: Oklahoma DEQ working lists printed 11/5/2026, removed projects left out. Verdict: KEEP stays on the first request, DROP came off because a byproduct project or new plant is already funded. Money is what we found approved since 2023, not audited spending. "+"".join(f"{pr[p]['name']} ({p}) has no public location, so it and its line have an empty geometry. Count them, but do not draw them." for p in none)
json.dump(dict(type="FeatureCollection",name="ok_water_network",note=note,features=F),open(A+"ok_water_network.geojson","w",encoding="utf8",newline="\n"),indent=1)

# 5. What the page says
print("points",len(N),"of",len(ON),"| lines drawn",sum(f["properties"]["kind"]=="edge" and f["geometry"] is not None for f in F),"of",len(E),"| empty location:",none)
for s,q in pr.items():
    if s in FUND: print(f'{q["verdict"]} {q["name"][:28]:28} buyers since 2024 {q["buyers_with_violation_since_2024"]}/{q["buyers"]} own {q["byproduct_violations_since_2024"]} last {q["last_byproduct_violation_began"]} found ${q["found_since_2023_usd"]:,} orders',dict(collections.Counter(o["code"] for o in q["formal_state_actions_since_2023"])))
K={b for a,b in E if FUND[a]["verdict"]=="KEEP"}; print("five kept: different buyers",len(K),"with a violation since 2024",sum(since(b)>0 for b in K))
print("43 suppliers, November: general",sum("general" in r["active_lists_2026_11_05"] for r in T),"any",sum(r["active_lists_2026_11_05"]!="" for r in T),"none",sum(r["active_lists_2026_11_05"]=="" for r in T))
two=[r for r in T if r["buyers_still_failing_since_2024"]>=2]; print("two or more towns still failing:",len(two),"| no active project:",[r["name"] for r in two if not r["active_lists_2026_11_05"]])
