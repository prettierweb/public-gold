"""Audit 6, a first test. When a rent-assisted property fails inspection twice in a row, how often does it fail a third time?
Reads HUD's score and contract files (fetch them first: python scripts/run_all.py housing). Counts properties with a contract listed as active.
It shows who fails again. It does not show who will be emptied, and it does not say why."""
import pandas as pd
R="data/raw/06-failing-apartments/"
def main():
    x=pd.read_excel(R+"mf_scores.xls")
    x.columns=["id","fin","asst","i1","s1","d1","i2","s2","d2","i3","s3","d3","name","state","city","st"]
    for k in "123": x["n"+k]=pd.to_numeric(x["s"+k].astype(str).str.extract(r"^\s*(\d+)")[0])
    c=pd.read_excel(R+"contracts.xlsx",usecols=["property_id","tracs_status_name","assisted_units_count"])
    x["homes"]=x.id.map(c[c.tracs_status_name.astype(str).str.strip()=="Active"].groupby("property_id").assisted_units_count.sum()).fillna(0).astype(int)
    B=x[(x.asst.astype(str).str.strip()=="Y")&(x.homes>0)]; P=B[B[["n1","n2","n3"]].notna().all(axis=1)]
    print("active, with three scores on file:",len(P)); mid,old,last=P.n2<60,P.n3<60,P.n1<60
    for t,m in(("passed both earlier times",~mid&~old),("failed the older one only",~mid&old),("failed the newer one only",mid&~old),("failed both earlier times",mid&old)):
        print(f"  {t}: {m.sum()}, latest is failing {(m&last).sum()} ({last[m].mean():.1%})")
    N=B[(B.n1<60)&(B.n2<60)]; T=N[N.n3<60]
    print("failing its latest two scores now:",len(N),"properties",N.homes.sum(),"homes | failing all three:",len(T),"properties",T.homes.sum(),"homes")
if __name__=="__main__": main()
