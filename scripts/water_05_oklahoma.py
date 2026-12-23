"""Which of Oklahoma's 43 upstream plants have any project on the state's 2027 loan list?"""
import pdfplumber,re,os,urllib.request,pandas as pd
P="data/raw/water/ok_iup_2027.pdf"; U="https://oklahoma.gov/content/dam/ok/en/deq/documents/water-division/DRAFT-IUP-SFY-2027.pdf"
if not os.path.exists(P):
    os.makedirs("data/raw/water",exist_ok=True); open(P,"wb").write(urllib.request.urlopen(urllib.request.Request(U,headers={"User-Agent":"Mozilla/5.0"}),timeout=90).read())
R=[]
with pdfplumber.open(P) as p:
    for i in range(36,46):
        ws=p.pages[i].extract_words()
        for w in ws:
            m=re.match(r"P40-(\d{7})-",w["text"])
            if not m: continue
            row=" ".join(y["text"] for y in ws if abs(y["top"]-w["top"])<7)
            q=re.search(r"(?:Base|IIJA)\s+(\d{1,4})\s+(.*?)\s+\$ ?([\d ,]+\.\d\d)",row); ds=re.findall(r"\d{1,2}/1/20\d\d",row)
            if q: R.append(dict(id="OK"+m[1],points=int(q[1]),system=q[2],amount=float(q[3].replace(",","").replace(" ","")),construction=ds[-1] if ds else "",page=i+1))
L=pd.DataFrame(R); L["fundable"]=[k<=L.index[L.system.str.contains("Mannford")][0] for k in L.index]
L.to_csv("data/clean/water_ok_projects.csv",index=False)
f=L[L.fundable]; print("projects read",len(L),"on funding list",len(f),"(plan says 76)",f"${f.amount.sum():,.0f}","lowest score funded",f.points.min(),"at or under 60 points:",(f.points<=60).sum())
w=L[~L.fundable]; print("waiting list with 500+ points:",len(w[w.points>=500])); print(w[w.points>=500][["system","points","amount","construction"]].to_string())
u=pd.read_csv("data/clean/water_upstream.csv"); u=u[u.state=="OK"].copy(); u["on_list"]=u.supplier.isin(L.id)
print("upstream plants",len(u),"with any project listed",u.on_list.sum(),"with none",(~u.on_list).sum())
t=u[u.failing_buyers>=2]; print("plants with 2+ failing towns:",len(t),"none listed:",(~t.on_list).sum()); print(t[["name","failing_buyers","buyers","on_list"]].to_string())
