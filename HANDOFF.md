# Handoff

## Now (December 22, 2026, late)

**Done**
- Audits 1 to 5 are written, and their code runs.
- Two fresh reviewers tried to break audits 1 to 4. Fixes are in, and logged in CORRECTIONS.md. Audit 5 has not been reviewed yet.
- `MENU.md` lists 50 problems: 5 audited, 1 partly tested, 44 leads. To change it, edit `scripts/menu.py` and run it. On December 22, 30 of the 50 data links opened for our script. The other 20 refused it or gave no clear answer, and are marked Browser.
- Every audit was rebuilt from a clean copy, and every table came out identical.
- Letters for Indiana, the IRS and Oklahoma are drafted. **Nothing has been sent to anyone.**

**Next, in order**
1. Housing audit. HUD's file has the last three inspection scores for 26,739 apartment properties: https://www.hud.gov/sites/default/files/Housing/documents/MF-Inspection-Report.xls. First look, not checked yet: of 21,682 with federal assistance, 701 failed their latest inspection (under 60), and 138 of those look overdue for a new one. HUD's inspector general already covered late inspections in report 2026-CH-0003, so find what that report does not say.
2. Have a reviewer try to break audit 5, and a different company's model try to break all of them.
3. Power grid. The plan is in `audits/03-heat/GRID-NEXT.md`.
4. Letters for lead pipes and heating help.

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
