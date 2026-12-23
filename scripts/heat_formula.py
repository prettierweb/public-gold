"""The 1984 LIHEAP formula, 42 USC 8623(a)(2), as HHS describes running it (FY2021 report, Section II).
need, old: percent by state. avail: dollars left for the 50 states + DC after set-asides.
Level  = 1981 percent x states' share of a $1.975B FY1984 appropriation.
Rate   = for states under 1 percent at $2.25B: never below their share at $2.14B (only when total >= $2.25B).
Ceiling= states with the biggest proportional gains are cut back until everything adds up."""
BASE84=1972.35e6 # CRS RL33275 Table 1: hold harmless level / 1981 percent, e.g. New York 250.974 / 12.7248%
TERR=.005
def split(need,old,avail,rate=None):
    lvl={s:old[s]/100*BASE84 for s in old}
    floor={s:max(lvl[s],(rate[s]*avail if rate and s in rate else 0)) for s in old}
    want={s:max(need[s]/100*avail,floor[s]) for s in old}
    if sum(want.values())<=avail+1: return want
    # protected states keep their floor; states that gain are held to c x their level (HHS cuts them below the level itself when money is short)
    def tot(c): return {s:floor[s] if want[s]==floor[s] else min(want[s],c*lvl[s]) for s in old}
    lo,hi=0.,20.
    for _ in range(200):
        c=(lo+hi)/2
        if sum(tot(c).values())>avail: hi=c
        else: lo=c
    return tot(lo)
def f1984(need,old,appn,tta=0.):
    """appn: total appropriation in dollars. Returns dollars by state."""
    av=lambda a:(a-tta)*(1-TERR)
    if appn<2.25e9: return split(need,old,av(appn))
    a214=split(need,old,(2.14e9-tta)*(1-TERR)); a225=split(need,old,(2.25e9-tta)*(1-TERR))
    s214={s:a214[s]/sum(a214.values()) for s in old}; s225={s:a225[s]/sum(a225.values()) for s in old}
    rate={s:max(s214[s],s225[s]) for s in old if s225[s]<.01}
    return split(need,old,av(appn),rate)
def hybrid(need,old,appn,new_part,tta=9.6e6):
    """What the yearly spending law does: all but new_part goes out on 1981 percentages; new_part is the
    slice of the 1984 formula that sits on top of $1.975B (HHS deduction method)."""
    oldpot=(appn-tta-new_part)*(1-TERR); top=f1984(need,old,1.975e9+new_part); base=f1984(need,old,1.975e9)
    return {s:old[s]/100*oldpot+top[s]-base[s] for s in old}
def ratchet(calc,last,lo=.97):
    """97 percent floor against last year; what other states would get above 100 percent of last year is cut back to pay for it."""
    T=sum(calc.values()); fl={s:lo*last[s] for s in calc}
    out={s:max(calc[s],fl[s]) for s in calc}; need=sum(out.values())-T
    ex={s:max(out[s]-last[s],0) for s in calc}; E=sum(ex.values()); k=need/E if E else 0
    return {s:out[s]-ex[s]*k for s in calc},k
