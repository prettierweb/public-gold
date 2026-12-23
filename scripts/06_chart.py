"""Chart for audit 1: who got more or less in December 2025 than current pipe counts would give."""
import pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams["font.family"]=["Segoe UI","DejaVu Sans"]
d=pd.read_csv("data/clean/reallotment_gap_by_state.csv",index_col=0).total/1e6
d=(-d)[d.abs()>=4].sort_values()   # positive = got more than current counts support
INK,MUT,LESS,MORE="#191919","#666666","#257de0","#f47230"
f,a=plt.subplots(figsize=(9,8.6),dpi=160); f.patch.set_facecolor("white")
a.barh(range(len(d)),d.values,height=.68,color=[MORE if v>0 else LESS for v in d.values],zorder=3)
a.axvline(0,color=INK,lw=1,zorder=4)
for i,(s,v) in enumerate(d.items()):
    a.text(v+(.7 if v>0 else -.7),i,f"${abs(v):.0f}M",va="center",ha="left" if v>0 else "right",fontsize=10,color=INK)
    a.text(-.7 if v>0 else .7,i,s,va="center",ha="right" if v>0 else "left",fontsize=10.5,color=INK)
a.set_xlim(-43,40); a.set_ylim(-.8,len(d)+.9); a.axis("off")
a.text(-1,len(d)+.2,"Got less",ha="right",fontsize=11.5,color=INK,weight="bold"); a.text(1,len(d)+.2,"Got more",ha="left",fontsize=11.5,color=INK,weight="bold")
f.subplots_adjust(left=.03,right=.97,top=.875,bottom=.085)
f.text(.03,.955,"Old pipe counts moved about $164 million of lead pipe money",fontsize=17,weight="bold",color=INK)
f.text(.03,.918,"December 2025 reallotment compared with the same formula using EPA's 2025 pipe counts",fontsize=11.5,color=MUT)
f.text(.03,.03,"States with a gap of $4 million or more, FY2023 and FY2024 funds combined. EPA says the law requires the original formula.\nSource: EPA allotment memos and 2025 service line projections. Calculation: scripts/04_effects.py",fontsize=9,color=MUT)
f.savefig("audits/01-lead-pipes/gap-by-state.png",facecolor="white")
