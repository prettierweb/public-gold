"""Build data/clean/state_lead_lines.csv: counts and allotments, one row per state."""
import importlib.util,re,subprocess,pandas as pd,pdfplumber
s=importlib.util.spec_from_file_location("x","scripts/01_extract_epa.py");x=importlib.util.module_from_spec(s);s.loader.exec_module(x)
R=x.R
c25=pd.read_excel(R+"proj_2025.xlsx",header=0); c25=c25.set_index(c25.columns[0]).iloc[:,2]; c25=c25[c25.index.notna()]
names=[n for n in c25.index if n not in('American Samoa','Guam','Northern Marianas','Virgin Islands')]; assert len(names)==52
d=pd.DataFrame(index=names); 
txt=subprocess.run(["pdftotext","-f","8","-l","10","-raw",R+"dwinsa7_update_2025-01.pdf","-"],capture_output=True,text=True,encoding="utf8").stdout
for n in names:
    m=re.search(rf"^{re.escape(n)}\d? ([\d,]+) [\d.]+% ([\d,]+) [\d.]+%$",txt,re.M); assert m,n
    d.loc[n,"lines_2021_survey"],d.loc[n,"lines_2023_update"]=[int(g.replace(',','')) for g in m.groups()]
d["lines_2025_inventory"]=c25[names].astype(int)
assert d.lines_2021_survey.sum()==9188545 or print("2021 sum",d.lines_2021_survey.sum())
assert abs(d.lines_2023_update.sum()-9031875)<60
def put(col,rows): 
    m={r[0]:r[1] for r in rows}
    for n in names: d.loc[n,col]=m[n]
rows=[]
with pdfplumber.open(R+"fy22_combined_memo.pdf") as p:
    for pg in (29,30):
        for l in (p.pages[pg].extract_text() or '').split('\n'):
            m=re.match(r"^([A-Z][A-Za-z .]+?)\**\s+((?:\$ ?[\d,]+\s*){5})$",l.strip())
            if m: rows.append((m[1].strip(),x.num(re.findall(r"\$ ?[\d,]+",m[2])[1])))
print("FY22 rows",len(rows),sum(v for _,v in rows),[n for n in names if n not in dict(rows)])
put("allot_fy22",rows)
with pdfplumber.open(R+"fy23_memo.pdf") as p: t=p.pages[11].extract_tables()[0]
c=[q.split('\n') for q in [r for r in t if (r[0] or '').startswith('Alabama')][0]]
put("allot_fy23",[(c[a][k].strip(),x.num(v)) for a in(0,3) for k,v in enumerate(c[a+1])])
put("allot_fy24",x.table("fy24_lslr",2)); put("allot_fy25",x.table("fy25_tables",0)); put("allot_fy26",x.table("fy26_tables",0))
b=dict((r[0],r[1]) for r in x.table("fy26_tables",1))  # EPA leaves DC out of this second table
bad=[n for n in names if n!="District of Columbia" and (n not in b or abs(b[n]-.49*d.loc[n,"allot_fy26"])>1)]; assert not bad,("FY26 money does not match EPA's second table for",bad)
put("reallot_fy23_dec2025",x.table("fy23_24_realloc_2025-11",2)); put("reallot_fy24_dec2025",x.table("fy23_24_realloc_2025-11",4))
put("reallot_fy22_nov2023",x.table("fy22_bil_realloc_2023-11",2)); put("reallot_fy22_may2026",x.table("fy22_realloc_2026-05",2))
d.index.name="state"; d.to_csv("data/clean/state_lead_lines.csv"); print(d.sum().map("{:,.0f}".format).to_string())
