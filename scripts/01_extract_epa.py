"""Read the state lead-line allotment tables in EPA's PDFs. 02_build_tables.py loads num and table from here.
Run on its own, this only prints a summary of six tables. It writes no file.
Cells in these PDFs hold a whole column of states, so rows are matched by order inside the
cell and then checked against printed totals and the separate 49% subsidy table."""
import pdfplumber, re
R="data/raw/epa/"
def num(s):
    s=s.replace('$','').replace(',','').replace('%','').strip()
    return None if s in('N/A','') else float(s)
def table(f,page):
    with pdfplumber.open(R+f+'.pdf') as p: t=p.pages[page].extract_tables()
    out=[]
    for tb in t:
        for r in tb:
            r=[c for c in r if c]
            if not r or not r[0].startswith('Alabama'): continue
            cols=[c.split('\n') for c in r]
            starts=[i for i,c in enumerate(cols) if not re.match(r'[\$\dN]',c[0]) or c[0]=='Nevada' or c[0]=='Alabama']
            starts.append(len(cols))
            for a,b in zip(starts,starts[1:]):
                names=cols[a]
                for k,n in enumerate(names):
                    if n.startswith('Other Areas') : break
                    vals=[]
                    for c in cols[a+1:b]:
                        assert len(c)>=k+1,(f,page,n,len(c),len(names))
                        vals.append(num(c[k]))
                    out.append((n.strip(),*vals))
    return out
if __name__=='__main__':
    for f,p in [("fy24_lslr",2),("fy25_tables",0),("fy26_tables",0),("fy26_tables",1),("fy23_24_realloc_2025-11",2),("fy23_24_realloc_2025-11",4)]:
        t=table(f,p); s=sum(x[1] or 0 for x in t)
        print(f,p,len(t),"sum",f"{s:,.0f}", [x for x in t if x[0] in('Illinois','Tennessee','Florida','Texas','Pennsylvania','Minnesota')])
