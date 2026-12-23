"""EPA's lead-line allotment formula, reverse engineered from its published tables.

1. share = state's projected lead lines / all projected lead lines (eligible states only)
2. every state gets the 1% legal minimum
3. what is left is split in proportion to how far each state's share sits ABOVE 1%
This is not written down in the memos we read. It is inferred, and it is trusted only
because it reproduces EPA's published dollar tables (see audits/01 checks)."""
def allot(counts, total, other=0.0, floor=0.01):
    T=sum(counts.values()); ex={s:max(c/T-floor,0) for s,c in counts.items()}
    left=1-other-floor*len(counts); E=sum(ex.values())
    return {s:total*(floor+left*ex[s]/E) for s in counts}
