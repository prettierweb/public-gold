"""Oklahoma suppliers again, but asking what is still happening: does the supplier have its own source, and which towns have
a disinfection byproduct violation (TTHM or HAA5) that began in 2024 or later?"""
import zipfile,csv,io,re,collections,subprocess,pandas as pd
z=zipfile.ZipFile("data/raw/sdwa/SDWA_latest.zip"); csv.field_size_limit(10**9)
def rd(n):  # keep the header and Oklahoma rows only, before the slow parsing step
    f=io.TextIOWrapper(io.BufferedReader(z.open(n),1<<20),encoding="latin1"); head=next(f)
    return csv.DictReader([head]+[l for l in f if '"OK' in l[:24]])
OK=lambda r:r["PWSID"][:2]=="OK"
PW=[r for r in rd("SDWA_PUB_WATER_SYSTEMS.csv") if OK(r) and r["PWS_ACTIVITY_CODE"]=="A"]
src={r["PWSID"]:r["PRIMARY_SOURCE_CODE"] for r in PW}; CWS={r["PWSID"] for r in PW if r["PWS_TYPE_CODE"]=="CWS"}
sell=collections.defaultdict(set)
for r in rd("SDWA_FACILITIES.csv"):
    if OK(r) and r["FACILITY_ACTIVITY_CODE"]=="A" and r["SELLER_PWSID"] and r["PWSID"] in CWS and r["AVAILABILITY_CODE"] in("P",""): sell[r["SELLER_PWSID"]].add(r["PWSID"])
last=collections.defaultdict(int)
for r in rd("SDWA_VIOLATIONS_ENFORCEMENT.csv"):
    if OK(r) and r["IS_HEALTH_BASED_IND"]=="Y" and r["CONTAMINANT_CODE"] in("2950","2456"):
        y=r["COMPL_PER_BEGIN_DATE"][-4:]; last[r["PWSID"]]=max(last[r["PWSID"]],int(y) if y.isdigit() else 0)
rep=pd.read_csv("data/clean/water_repeat.csv"); fail=set(rep[(rep.years>=5)&rep.rule.str.contains("Disinfection Byproducts|Disinfectants",na=False)].pwsid)
u=pd.read_csv("data/clean/water_upstream.csv"); u=u[u.state=="OK"].copy()
P="data/raw/water/ok_iup_2027.pdf"  # converted again on every run, so an old or half-written text copy is never read
plan=subprocess.run(["pdftotext","-layout","-enc","UTF-8",P,"-"],capture_output=True,check=True).stdout.decode("utf8","ignore")
anyp=set(re.findall(r"P40-(\d{7})-",plan)); gen=set(pd.read_csv("data/clean/water_ok_projects.csv").id)
u["own_source"]=~u.supplier.map(src).str.endswith("P"); towns={s:sorted(sell[s]&fail) for s in u.supplier}
u["failing_seen"]=[len(towns[s]) for s in u.supplier]; u["still_failing_since_2024"]=[sum(last[t]>=2024 for t in towns[s]) for s in u.supplier]
u["supplier_last_violation"]=u.supplier.map(last); u["on_general_list"]=u.supplier.isin(gen); u["on_any_list"]=u.supplier.str[2:].isin(anyp)
allt=set().union(*towns.values()); own=u[u.own_source]; ot=set().union(*[set(towns[s]) for s in own.supplier])
print("suppliers",len(u),"own source",len(own),"| failing towns",len(allt),"behind own-source suppliers",len(ot),"| towns with a violation begun 2024 or later",sum(last[t]>=2024 for t in allt))
print("no project: general list",(~u.on_general_list).sum(),"any list",(~u.on_any_list).sum(),"| own source: general",(~own.on_general_list).sum(),"any",(~own.on_any_list).sum())
off=u[u.failing_seen!=u.failing_buyers]
if len(off): raise SystemExit("Failing buyers do not match data/clean/water_upstream.csv. Nothing was written.\n"+off[["name","failing_seen","failing_buyers"]].to_string(index=False))
b=u.sort_values(["still_failing_since_2024","failing_buyers","supplier"],ascending=[False,False,True]); b.to_csv("data/clean/water_ok_priority.csv",index=False)
t=b[(b.still_failing_since_2024>=2)]; print("two or more towns still failing:",len(t),"suppliers, no project on any list:",(~t.on_any_list).sum()); print(t[["name","buyers","failing_buyers","still_failing_since_2024","supplier_last_violation","own_source","on_any_list"]].to_string(index=False))
