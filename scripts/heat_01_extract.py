"""Pull LIHEAP tables out of the HHS PDFs into data/clean/heat_allotments.csv (one row per state).
State amounts in the ACF tables are AFTER tribal set-asides, so tribal rows are added back by state
to get the gross state allotment the formula actually produced. Totals are checked against printed totals."""
import pdfplumber,re,sys,pandas as pd
R="data/raw/heat/"
ST="Alabama,Alaska,Arizona,Arkansas,California,Colorado,Connecticut,Delaware,District of Columbia,Florida,Georgia,Hawaii,Idaho,Illinois,Indiana,Iowa,Kansas,Kentucky,Louisiana,Maine,Maryland,Massachusetts,Michigan,Minnesota,Mississippi,Missouri,Montana,Nebraska,Nevada,New Hampshire,New Jersey,New Mexico,New York,North Carolina,North Dakota,Ohio,Oklahoma,Oregon,Pennsylvania,Rhode Island,South Carolina,South Dakota,Tennessee,Texas,Utah,Vermont,Virginia,Washington,West Virginia,Wisconsin,Wyoming".split(",")
assert len(ST)==51
def num(s):
    s=re.sub(r"[\$, ]","",s or ""); return float(s) if s and s!="-" else 0.0
def rows(f):
    out=[]
    with pdfplumber.open(R+f) as p:
        for pg in p.pages:
            for t in pg.extract_tables(): out+=t
    return out
def states(f,cols):
    r={x[0].replace("\n"," ").strip():[num(x[c]) for c in cols] for x in rows(f) if x[0] and len(x)>max(cols)and re.match(r"[A-Z]",x[0]) and "$" in "".join(y or "" for y in x[1:])and "Continuing" not in "".join(y or "" for y in x)}
    return r
def tribes(f, cols):
    g = {s: [0.0] * len(cols) for s in ST}
    tot = [0.0] * len(cols)
    with pdfplumber.open(R + f) as p:
        for pg in p.pages:
            lines = (pg.extract_text() or "").splitlines()
            for t in pg.extract_tables():
                for x in t:
                    if len(x) > 6:
                        x = [x[0]] + [c for c in x[1:] if c and c.startswith("$")]  # merged header page has blank spacer cells
                    if len(x) <= max(cols):
                        continue
                    label = x[0]
                    if not label:
                        # Recover a row whose first cell pdfplumber left empty (e.g. Hoh Tribe in FY2026)
                        # by matching its exact dollar sequence on the same page's text layer.
                        row_nums = [c.strip() for c in x[1:] if c and c.strip().startswith("$")]
                        hits = [ln.strip() for ln in lines if row_nums and re.findall(r"\$[\d,]+|\$-", ln) == row_nums]
                        if len(hits) == 1:
                            label = hits[0]
                    if not label:
                        continue
                    n = label.replace("\n", " ")
                    m = [s for s in ST if re.match(re.escape(s) + r"\s*(--|-|\u2013|\u2014| -)", n)]
                    if not m:
                        continue
                    for i, c in enumerate(cols):
                        g[m[0]][i] += num(x[c])
                        tot[i] += num(x[c])
    return g, tot
def total(y,n,what,got,printed,gap=0):
    if abs(printed-got-gap)>1: sys.exit(f"FY{y} {n}: {what} add up to {got:,.0f}, but HHS printed {printed:,.0f}")
if __name__=="__main__":
    d=pd.DataFrame(index=pd.Index(ST,name="state"))
    # FY2026: CR release, IIJA, final release. FY2027: 90% release. FY2025: CR, IIJA, returned IIJA, full-year.
    for y,sf,sc,tf,tc,names in [
      ("26","fy26_final_states.pdf",[1,2,3],"fy26_final_tribes.pdf",[1,2,4],["cr","iija","final"]),
      ("27","fy27_states.pdf",[1],"fy27_tribes.pdf",[1],["first90"]),
      ("25","fy25_final_states.pdf",[1,2,4],"fy25_final_tribes.pdf",[1,2,4],["cr","iija","final"])]:
        s=states(sf,sc); t,tt=tribes(tf,tc)
        miss=[x for x in ST if x not in s]; assert not miss,(y,miss)
        for i,n in enumerate(names):
            a=sum(s[x][i] for x in ST); print(f"FY{y} {n}: states sum {a:,.0f} | printed {s['Total to States'][i]:,.0f} | tribes sum {tt[i]:,.0f} | printed {s.get('Total to All Tribes',[0]*9)[i]:,.0f}")
            total(y,n,"states",a,s["Total to States"][i]); total(y,n,"tribes",tt[i],s["Total to All Tribes"][i])
            d[f"fy{y}_{n}_state"]=[s[x][i] for x in ST]; d[f"fy{y}_{n}_tribal"]=[t[x][i] for x in ST]
    for y,n in(("26",("cr","final")),("25",("cr","final"))): d[f"fy{y}_regular_gross"]=sum(d[f"fy{y}_{k}_{w}"] for k in n for w in("state","tribal"))
    d["fy26_iija_gross"]=d.fy26_iija_state+d.fy26_iija_tribal
    d["fy27_first90_gross"]=d.fy27_first90_state+d.fy27_first90_tribal
    # 1981 percentages and FY2021 low income home energy expenditure shares, HHS report, Table 14 (text columns, read by position)
    p81,p21={}, {}
    with pdfplumber.open(R+"formula1984_fy21_body.pdf") as p:
        for pg in p.pages[41:45]:
            for n in ST:
                m=re.search(rf"^{re.escape(n)} ([\d.]+)% ([\d.]+)% (Yes|No) ",pg.extract_text() or "",re.M)
                if m and n not in p21: p21[n],p81[n]=float(m[1]),float(m[2])
    print("table14 rows",len(p21),[x for x in ST if x not in p21],"sums",round(sum(p81.values()),3),round(sum(p21.values()),3))
    assert len(p21)==51 and abs(sum(p81.values())-100)<.01 and abs(sum(p21.values())-100)<.01,"Table 14 shares were not read correctly"
    d["pct_1981"]=pd.Series(p81); d["pct_need_fy21"]=pd.Series(p21)
    d.to_csv("data/clean/heat_allotments.csv"); print(d.sum().round(2).to_string())
