"""Read USDA's own participation map (live page and Internet Archive copies) into one table.
The map paints each state one of four colors and the page prints the color key."""
import re,glob,html,pandas as pd
R="data/raw/food/"
STATES="""alabama alaska arizona arkansas california colorado connecticut delaware dc florida georgia hawaii idaho illinois
indiana iowa kansas kentucky louisiana maine maryland massachusetts michigan minnesota mississippi missouri montana nebraska
nevada new-hampshire new-jersey new-mexico new-york north-carolina north-dakota ohio oklahoma oregon pennsylvania rhode-island
south-carolina south-dakota tennessee texas utah vermont virginia washington west-virginia wisconsin wyoming""".split()
def key(s):
    k={}
    for c,l in re.findall(r'<span class="radius-pill[^>]*background-color:\s*(#[0-9a-fA-F]{6})[^>]*>[^<]*</span>\s*([A-Za-z ]+)',s): 
        if l.strip(): k.setdefault(c.lower(),l.strip())
    return k
def read(f):
    s=html.unescape(open(f,encoding="utf8",errors="replace").read()); k=key(s); out={}
    for st in STATES:
        m=re.search(r'\.'+{'dc':'district_of_columbia'}.get(st,st.replace('-','[-_]'))+r'\s*\{\s*fill:\s*(#[0-9a-fA-F]{6})',s)
        out[st]=k.get(m.group(1).lower(),m.group(1)) if m else "no map in this copy"
    y=re.search(r'(20\d\d) Participating',s)
    return out,k,(y.group(1) if y else "")
if __name__=="__main__":
    d={}
    for f in sorted(glob.glob(R+"usda_map_*.html"))+[R+"fna_participating.html"]:
        n=re.sub(r'.*usda_map_|_wayback.html','',f.replace("\\","/")); n="live 2026-12-22" if "fna_part" in n else n
        d[n],k,y=read(f); v=pd.Series(d[n]).value_counts().to_dict(); print(n,"| page year:",y,"|",v)
    t=pd.DataFrame(d); t.index.name="state"
    t.to_csv("data/clean/food_usda_map_by_date.csv")
    print(t[(t!="Participating").any(axis=1)].replace({"Not participating":"NO","Participating":"yes","Tribes within the state are participating":"tribes","Plans to Participate":"plans","Plans to participate":"plans"}).T.to_string())
