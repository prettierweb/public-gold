# Handoff

## Now (December 30, 2026)

**10 audits: 1 sent, 1 ready to send, 5 drafts, 3 parked.** No outside expert has confirmed any of them. Status, dates and asks live in [audits/index.json](audits/index.json). Results live in [RESULTS.md](RESULTS.md). The rules are in [AGENTS.md](AGENTS.md).

**Just changed: repo and live site cleanup, steps 1 and 2.**
- One register, `audits/index.json`. A test fails if an audit page, RESULTS.md, the front page or `audits/README.md` disagrees with it.
- The website builder reads the register. It no longer reads the front page or this file.
- Fixed: Audit 2 still said "ready to send," Audit 4 opened with seven suppliers instead of five, and HOW-AGENTS-FAIL.md credited scripts and Gemini with catches they did not make.
- Unchecked ideas moved to [leads/](leads/README.md). VERIFY.md is now part of AGENTS.md.
- Live Civic Atlas rebuilt into 5 non-overlapping tabs (`Overview`, `Audits`, `Maps`, `Corrections`, `How we check`), with `#evals` jumping straight to the AI tests section, an expandable 10-audit table on `Audits`, an orientation banner on `Maps`, and accurate multi-model wording everywhere.

**Next, in order:**
1. Optional: run GPT-6.3 Astra adversarial QA on the rebuilt live site once Codex CLI is signed back in (`codex login`), and refresh `docs/atlas-preview.png` if desired so the README preview shows the new `Maps` and `How we check` tab labels.
2. Check the January 1 statutory deadline for Indiana summer food and review the ready-to-send Worker Credit letter when ready.

## Waiting on a person

Nothing here can be done by an agent. Each letter lists its own checks at the top.

| Audit | Before it can move |
|---|---|
| Indiana summer food | **January 1** is the date in the law. Look for public word from Indiana or USDA. None found December 30. Do not write to the same people again before there is news, and do not post private replies |
| [Worker credit](outreach/irs-worker-credit.md) | Kani reads it, checks the two linked lines and sends it through the public form. No deadline |
| [Oklahoma water](outreach/oklahoma-water.md) | Get the final scope of Atoka Co. #4's bid (Quest 10062974) and of Copan's $1,100,000 grant (state record 2816). Either one could come off the list |
| Power grid, [Oregon](outreach/oregon-ue473-pge.md) and [New Mexico](outreach/new-mexico-26-0000205-pnm.md) | Read both drafts against the linked orders. Open Portland's original 2024 federal filing, and the two California documents that timed out (marked in `findings.json`) |
| [North Carolina dams](outreach/nc-deq-high-hazard-dams.md) | Open the three state law PDFs, look at the state record for NC07999, and check that the inventory has not changed since December 22 |
| [Nursing home nurse hours](outreach/cms-nursing-home-rn-alert.md) | Open the CMS job aid (Figure 5), the reports guide (Figure 10) and the Senate vacancy report (Table 2). Check that recommendation 25-E-04-030.01 is still open. Find the right address. Decide if the state table stays public |
| [Plattsmouth flood money](outreach/nebraska-ded-plattsmouth.md) | Open HUD's October and November 2026 reports and page 111 of the state's report. Check for a newer report or an answer on the extension. Find the right address |

Also open: who could be the outside expert for each active audit. Nobody is contacted without Kani's yes.

## Decided

- No new audits until the ones we have hold up. One live problem at a time, tied to a real date.
- Do not edit the checks in STANDARDS.md in the same commit as an audit they judge.
- Oklahoma verdicts and amounts are set in `audits/04-upstream-water/funding.json`. Change them there, not in the map.
- Parked: the records request to HUD ([notes](audits/06-failing-apartments/still-to-check.md#could-we-just-ask-hud-for-a-copy)). Do not file anything.
- In January, check if South Park Village still says "active" after its contract's final end date, December 31, 2026.

## Proposed, waiting on Kani's yes

- Apartments: a better question. 139 properties, 10,151 homes, are failing both of their latest two scores. What is happening to them? The counts come from `scripts/housing_03_repeat.py`. Not on the audit page yet.
- Offer the apartments ask to a group that already wants it, instead of pushing it alone.

## Practical

- **From a phone there is only Claude.** GPT and Gemini checks need the laptop. A fresh Claude agent can do a blind look, but do not call it an outside check.
- **Commit and push after every step,** once it is checked, so nothing is lost if a session ends.
- **The original files are not in the repo.** The scripts download them. The cleaned tables in `data/clean/` are here.
- **Sites that refuse scripts:** `sdwis.epa.gov`, `medicaid.gov`, `eia.gov`, `usda.gov` and `fns.usda.gov` guidance pages, `hudoig.gov`, `huduser.gov`, `appropriations.senate.gov`, `hud.gov` for some reports. Do not try to get around them.
- **The older log,** with how each audit was checked, is in git: `git show 31484ef:HANDOFF.md`
