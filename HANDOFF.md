# Handoff

## Now (December 22, 2026, late)

**Done**
- Audits 1 to 6 are written, and their code runs.
- Fresh reviewers tried to break all six. Fixes are in, and logged in CORRECTIONS.md. Audits 5 and 6 changed the most, and their new versions have not had a second review.
- `MENU.md` lists 50 problems: 6 audited, 1 tested, 43 leads. To change it, edit `scripts/menu.py` and run it. On December 22, 30 of the 50 data links opened for our script. The other 20 refused it or gave no clear answer, and are marked Browser.
- Every audit was rebuilt from a clean copy, and every table came out identical.
- A letter is drafted for each of the six audits. **Nothing has been sent to anyone.**

**Next, in order**
1. Have a different company's model try to break all six audits, and say so in the open.
2. Power grid. The first test is done and it is promising: [leads/power-grid.md](leads/power-grid.md). It lists what to rule out before calling it a finding.
3. Pick the next lead from `MENU.md`. Good ones to start with, because their data opened for our script: bridges, dams, WIC, free school meals.

**Waiting on Kani**
- Whether to send the Indiana letter. It is useful only before January 1.
- Edits to NOTE-TO-ANTHROPIC.md. It is a draft in his voice.
- When to make this repo public.

## Rules for whoever picks this up

- Never contact anyone, post, or fill in a form. Kani does that.
- Keep the repo private until Kani says otherwise.
- Search results are for finding sources. They are never the source.
- When something is wrong, cross it out in CORRECTIONS.md and say what is right. Do not quietly fix it.
- No em dashes. Plain words. Do not guess at motives.
- Do not put anything personal about Kani in here.

## Working from the cloud or a phone

The original files are not in the repo, because they are large. `python scripts/run_all.py food` and the others download them again. The cleaned tables in `data/clean/` are here, so most questions can be answered without downloading.

Sites that refused automated visits, so do not count on them: `sdwis.epa.gov`, `medicaid.gov`, `eia.gov`, `usda.gov` and `fns.usda.gov` guidance pages, `hudoig.gov`, `huduser.gov`, `appropriations.senate.gov`. Do not try to get around them.
