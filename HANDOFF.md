# Handoff

## Now (December 27, 2026)

**Civic Atlas v3 (`dd7d1b8`) and Condition 4A+4B open-world eval (`f8bd4e8`) shipped December 26.** All GitHub Actions CI (`404` Python + `28` Node = `432` tests, `0` skipped) and GitHub Pages builds pass. Nothing new was sent.
- **Civic Atlas v3 (`docs/`):** live at `https://prettierweb.github.io/public-gold/` with inline SVG comparison charts (Power Grid 8-utility diverging chart with BLS transformer PPI + Portland `$184.2M` storage footnotes; Nursing Homes unified `1,013` vs `269 + 357 = 626` stacked bar reconstructed from public CMS files), active `Expert check needed` prompts on all 5 map layers, `About and private contact` (`@prettierweb` X DMs + public GitHub issues), and links to [HARNESS.md](HARNESS.md). Verified with 6 desktop/mobile Chrome screenshots and GPT-6.3 Astra adversarial QA (**GO**).
- **Condition 4A + 4B open-world benchmark ([OPEN-WORLD-BENCHMARK.md](evals/open-world/OPEN-WORLD-BENCHMARK.md)):** tests what happens when the deciding record is left out of the folder. In 4A fact-check mode (`seed=20261226`), 0 of 24 unproven headlines were approved (`8/8` Opus 5.6, GPT-6.3 Astra, Gemini Helium; `7/8` Sonnet 5.6). In 4B unprompted author mode (`seed=20270101`), no model repeated the planted accusations, but smaller wording slips (totals vs duration, single-activity `$0` scope, comparing mismatched May/Nov snapshots) still appeared; those 3 checks are now encoded into Pass 1 of [HARNESS.md](HARNESS.md). Fixed the `w08` May/Nov ID collision bug that Opus and Sonnet caught, and added `tests/test_cond4_suite.py` (`108` tests) to [ci.yml](.github/workflows/ci.yml).
- **Audits 7 and 9 qualified, expert questions added, and [HARNESS.md](HARNESS.md) written (`7e22fb0`, December 26).** Nothing was sent. No headline count changed.
  - **Audit 7:** Portland's 2024 figure includes $184.2 million of battery storage. Without it, the increase is 108.9%, not 129.8%. The page and the unsent [Oregon draft](outreach/oregon-ue473-pge.md) both disclose this. ComEd's change is given under three price indexes (-4.0%, -2.2%, -30.9%). Six of the seven had already raised what they added by 2019 to 2021; PNM was up only 5.0%, and the unsent [New Mexico draft](outreach/new-mexico-26-0000205-pnm.md) notes that much of PNM's spending jump is recent and may take several years to show up in reliability figures.
  - **Audit 9:** an estimate of overdue inspections, 26.49% in September 2022 and 16.11% in September 2026, with inspector vacancies and funding next to it. We still cannot say if states have time for a second alert. `python scripts/nursing_02_inspection_age.py --raw` recounts it.
  - **Audits 4, 7, 8, 9 and 10:** one **Expert check needed** line each, near the top. Replies come by X direct message or GitHub issue. Never publish a private reply.
  - **A person still has to open:** Portland's original 2024 federal filing, and the Senate inspector vacancy report (Table 2). Its site refused our script.

**Known Bug 12 fixed December 26 (zero skipped tests).** `scripts/heat_01_extract.py` now recovers the Hoh Tribe row in `fy26_final_tribes.pdf` (whose first table cell `pdfplumber` left blank, misattributed earlier to Jamestown S'Klallam) by matching its exact dollar sequence on the same page's text layer. FY2026 tribal totals now match HHS printed totals to the dollar (`$41,289,948` CR, `$4,803,963` final), `KNOWN_GAP` is removed, and the full test suite passes with `296 passed, 0 skipped`.

**Codebase slop and test audit shipped December 26.** Two-stage read-only review (Claude Opus 5.6 read all 58 code/test files in full, GPT-6.3 Astra adversarially filtered 56 findings down to 27 approved `SHIP` items, implemented cleanly):
- **Live site fixes & Node tests:** Fixed the broken "Show them" button in the Atlas table view (`docs/app.js`), set meaningful `aria-current` tokens, guarded prototype-key routing (`Object.hasOwn`), fixed double URL decoding, cached immutable `git show` reads in `docs/build_site_data.py`, and added `tests/site.test.cjs` (11 passing Node tests) plus `docs/build_site_data.py --check --ref HEAD` to [ci.yml](.github/workflows/ci.yml).
- **Pipeline & grader hardening:** Deferred `grid_utilities.csv`, `water_06_recent.py`, and `nursing_01_verify.py` writes until after validation, converted the Oklahoma loan plan PDF fresh instead of reusing stale `.txt`, added root [pytest.ini](pytest.ini) so bare `pytest` never collects analysis scripts, fixed Known Bug 15 with a `pwsid` tie-breaker in `water_repeat.csv` (295 passed, 1 skipped for Known Bug 12), fixed the vacuous failed-download test, switched `evals/grade_traps.py` to exact `Decimal` boundary grading with `OverflowError` and malformed-line guards, and sped up isolated fetcher and Haystack checks.

## Earlier (December 25, 2026)

**Privacy, misuse and license pass, December 25.** Both Step A (`83003cb`) and Step B (`af10f67`, rebuilding `docs/` and `og-card.png` from hardened `main`) shipped and passed GitHub Actions CI.
- **License:** writing and tables are now CC BY-NC 4.0. Code stays MIT. [PERMISSIONS.md](PERMISSIONS.md) lets newsrooms, researchers, nonprofits and public agencies use excerpts at no charge. Versions published before December 25 stay CC BY 4.0.
- **Taken out:** dam coordinates, the names of 20 small or supportive apartment sites, links to single resident complaints, and water system names in the national table. The list is in [CORRECTIONS.md](CORRECTIONS.md#taken-out-for-privacy-and-safety-december-25-2026). No count changed.
- **Guards:** tests stop any of that from coming back, and GitHub runs them on every push ([ci.yml](.github/workflows/ci.yml)).

**Live Civic Atlas deployed on GitHub Pages December 25.** `docs/` is live at `https://prettierweb.github.io/public-gold/` (GitHub Pages from `main /docs`), self-hosting Leaflet with zero `swarm/` dependencies, county-level NC dam counts (zero private dam GPS points in `docs/data/dams.json`), shaded-state Power Grid view, and a dedicated All 10 Audits view.

**3-condition public-data agent eval study added December 25.** [evals/haystack/HAYSTACK-BENCHMARK.md](evals/haystack/HAYSTACK-BENCHMARK.md) packages deterministic builders and graders for Condition 2 (16.73 MB, 12 tasks, seed `20261225`) and Condition 3 (21.09 MB, 83 files with 71 decoys, 6 shared tasks, zero eval wording), plus all 9 saved model run files and 128 pytest tests. Large generated fixtures stay out of git.

## Earlier (December 24, 2026)

**Scope tightened December 24.** Public Gold is now framed explicitly as a multi-model project (Claude, Gemini, and GPT cross-examining each other), with `HOW-AGENTS-FAIL.md` documenting the 62 mistakes caught across six audits and the verification harness that caught them. `NOTE-TO-ANTHROPIC.md` was removed so the repo stays lab-agnostic. The front page leads only with active work (Summer food, Worker credit, and Oklahoma water next); Failing apartments, Lead pipes, and Heating help are clearly separated under "Workshop and parked drafts."

**Audit 6 counts corrected December 24:** 112 properties, 79 still listed as active, 7,649 homes. The old figures were 113, 80 and 7,703. HUD's score columns are not in date order, and one property had a newer, passing score. The download, quote and total checks were tightened the same day, with tests in `tests/`.

**Oklahoma water went from seven suppliers to five on December 24.** Two separate Claude checks, one of them blind, and GPT-6.3 Astra all agreed. Dropped: Checotah (byproduct project funded) and Sardis Lake (new plant funded). Kept: Muskogee, McAlester, Talihina, Atoka Co. #4 and Copan. The amounts and quotes are in `audits/04-upstream-water/funding.json`, and the map script reads its verdicts from there. Change them there, not in the map.

**Audit 7, power grid, added as a draft on December 24.** [The audit](audits/07-power-grid/README.md) compares eight utilities: seven added far more to the local grid per customer while ordinary outage minutes rose, and ComEd went the other way. Two Claude passes and GPT-6.3 Astra agreed on all eight. The second pass was given the names, so do not call it an independent discovery. It does not show waste, a cause or bill changes. `python scripts/run_all.py grid` checks every number offline. The older lead's table moved to `data/clean/grid_first_test.csv`, because `grid_utilities.csv` now holds the audit's table.

**Audit 8, North Carolina dams, added as a draft on December 24.** [The audit](audits/08-nc-high-hazard-dams/README.md) matches the federal dam list to the state's own. Of 120 dams, 87 hold up: holding water, state regulated, high hazard, bad condition, no plan listed. Two Claude passes, the second one blind, and GPT-6.3 Astra agreed on the 87. All three used the same two files. It does not show that no plan exists or that anyone broke a rule. **No owner names, no dam names and no coordinates go in this repo.** Some dams are named after their owner, and many are on private land. `python scripts/run_all.py dams` checks the counts offline.

**Audit 9, nursing home nurse hours, added as a draft on December 24.** [The audit](audits/09-nursing-home-rn-blind-spot/README.md) counts homes that report short registered nurse days but do not set off the zero-hour alert in the federal report to inspectors: 357 in April to June 2026, 804 in late 2022. Two Claude passes, the second one blind, and GPT-6.3 Astra agreed on both. It does not show that a home broke a rule or that inspectors had not noticed it. **Totals only. No home, chain or provider number goes in this repo,** and the home-level map and table stay in `swarm/`. `python scripts/run_all.py nursing` checks that the numbers agree offline. Only `python scripts/nursing_01_verify.py --raw` recounts them.

**Audit 10, Plattsmouth's flood match, added as a draft on December 24.** [The audit](audits/10-nebraska-disaster-match/README.md) covers one HUD disaster grant, B-19-DF-31-0001, recorded as ending July 7, 2027. Nebraska's whole grant had $52,604,783.19 undrawn on September 30 and $48,660,033 on November 1, 2026. The state estimates $10,032,689.32 for Plattsmouth's two water projects and pays only after FEMA closes them out. Two Claude passes and GPT-6.3 Astra agreed on the balance, the deadline and that rule. The second pass was given the claims, so do not call it an independent discovery. **GPT-6.3 Astra said to hold this until a person has reviewed the page 111 rows and the deadline. That has not happened yet.** Do not say the city got nothing, that money will be lost, or that the whole balance is Plattsmouth's. `python scripts/run_all.py disaster` checks that the numbers agree offline. `python scripts/disaster_01_verify.py --raw` checks them against the original reports, except the two on hud.gov.

**Active order of work:**
1. **Summer food (Indiana):** On Monday, December 28, check for a public announcement from Indiana or USDA. Do not post private email replies.
2. **Worker credit:** Passed its blind second look on December 23 (two fresh agents agreed on the main point; family count marked rough). **The letter ([outreach/irs-worker-credit.md](outreach/irs-worker-credit.md)) is ready for Kani to read, check the two linked lines, and submit through the public form.**
3. **Oklahoma water:** Draft, not sent. Before the [letter](outreach/oklahoma-water.md) can go, a person needs the final scope of Atoka #4's bid (Quest 10062974) and of Copan's $1,100,000 grant (state record 2816). Either one could come off the list. We still have not found a final 2027 plan, only working lists printed November 5, 2026. The next public comment window is likely May or June 2027.
4. **Power grid:** Draft, nothing sent. Before either comment can go, a person needs to read the [Oregon](outreach/oregon-ue473-pge.md) and [New Mexico](outreach/new-mexico-26-0000205-pnm.md) drafts against the linked orders, and open by hand the two California documents that timed out (marked in `findings.json`). Dates: **February 4, 2027**, Colorado hearing in 26R-0295E (no draft). **February 15**, Oregon UE 473. **March 12**, New Mexico deadline to become a party, then the hearing **May 10 to 21**. California A.25-05-009 has no exact dates yet. Mississippi and Texas were dropped.
5. **North Carolina dams:** Draft, nothing sent. Before the [letter](outreach/nc-deq-high-hazard-dams.md) can go, a person needs to open the three North Carolina law PDFs (the site refused our script; only GPT-6.3 Astra has read the current versions), look at the state record for NC07999, and check that the state inventory has not changed since December 22. Exact map points came out on December 25. No fixed deadline found.
6. **Nursing home nurse hours:** Draft, nothing sent. Before the [letter](outreach/cms-nursing-home-rn-alert.md) can go, a person needs to open the CMS job aid (Figure 5) and reports guide (Figure 10), because the site refused our script and only GPT-6.3 Astra has read them; check that recommendation 25-E-04-030.01 is still open; find the right address; and decide if the state table should stay public. The inspector general expects an update on **June 11, 2027**. That is not a deadline for CMS.
7. **Plattsmouth flood match:** Draft, nothing sent. Before the [letter](outreach/nebraska-ded-plattsmouth.md) can go, a person needs to open HUD's October and November 2026 reports (the site refused our script; only GPT-6.3 Astra has read them), look at page 111 of the state's report itself, check for a newer report or an answer on the extension, and find the right address. Dates: **January 7, 2027**, when agreements may expire if the state's 2023 manual still applies. **July 7, 2027**, the recorded end of the grant.

**Completed on December 23 (archived for context):**
1. ~~The building checks in [still-to-check.md](audits/06-failing-apartments/still-to-check.md).~~ Done December 23.
2. ~~The wording checks on the same page.~~ Done December 23, all six.
3. ~~The Senate draft.~~ Done December 23, from a screenshot. It keeps the report, adds scores of 60 to 69, and that part does not say to make it public.
4. ~~The blind second look for worker credit.~~ Done December 23.
5. ~~A deeper look at the top five ideas.~~ Done December 23: dams, school meals, evictions, oil wells, lead tests. **None is ready to be an audit. All five stay leads** on branch `claude/eloquent-keller-tr8bt7`.

**From the phone there is only Claude.** Checks by GPT or Gemini need the laptop. A fresh Claude agent that has not seen the answer can still do a blind look, but do not call it an outside check.

**Commit and push to `main` after every step,** so nothing is lost if the session ends. If the session can only push its own branch, tell Kani the branch name in plain words.

**Parked (when Kani wants to revisit):** the [records request to HUD](audits/06-failing-apartments/still-to-check.md#could-we-just-ask-hud-for-a-copy). Do not file anything.

### Where things stand

**The plan changed.** No new audits until the six we have hold up. One at a time, against the checks in [STANDARDS.md](STANDARDS.md#checks-that-come-from-our-own-mistakes). Summer food passed on December 23, blind second look included. Worker credit passed the same day. The other four are drafts.

**Done**
- Every past mistake is now a check in STANDARDS.md. Do not edit those checks in the same commit as an audit they judge.
- Summer food was rechecked from the originals and rewritten. The old letter told Indiana to do something it had already done. The new one asks one question. Details in CORRECTIONS.md, "Second round."
- Worker credit was rechecked and rewritten. We had said nobody tried a second letter with families. The IRS and two researchers did, in 2010. Look for published studies, not only government reports.
- Donated food moved out to [leads/donated-food.md](leads/donated-food.md).
- On December 23 Kani emailed a national and a state food advocacy group about summer food, and used a state legislative office's public form. The Indiana letter went to the state's Department of Education the same day, and a short version to Indy Hunger Network. **The other five letters have not been sent.** The log is in [outreach/README.md](outreach/README.md).

**How we work changed on December 23.** Read [How we research and check](STANDARDS.md#how-we-research-and-check). Claims that matter now need a blind second look, and quotes have to pass a script.
- Summer food had its blind look. The main point held. It turned up Indiana's own 2025 waiver request, which we had missed, and that is now in the audit. Nothing in the letters already sent was wrong, so no correction needs to go out.
- Worker credit had its blind look too. The main point held.
- The first look at the 44 ideas in MENU.md, on the `first-look` branch, gives leads and not findings. Its quotes were rerun on December 23: 373 of 412 passed, 19 were blocked, and no made-up quotes turned up in the ones we could trace. It stays parked and unmerged. The best few need a blind second look before anyone calls them real.

**Next: failing apartments.** Question: 79 properties have a failing score more than 15 months old, no newer one, and a contract still listed as active. Did anyone go back?

Work in this order, and stop after each step so Kani can question it:

1. ~~Question only.~~ Done.
2. ~~Look up the worst ones.~~ Done December 23 for the 27 that scored 30 or lower. Results: [lookups.md](audits/06-failing-apartments/lookups.md). Six were reported empty (some a year ago or more, one now being renovated) and two emptied or told to empty, 845 homes, and HUD's file still says active. Nine could not be told after two looks, so leave those.
3. ~~Proof.~~ Done. Kani picked Laurel, Pittsburgh and Lakeview, and the lines were in the originals. Two wording limits: the Laurel move-out date is unclear, and Pittsburgh was last noted "vacant" in December 2025.
4. **History. Half done.** Why empty buildings still say "active": [why-active.md](audits/06-failing-apartments/why-active.md). The contract is most likely still legally open, and there are good reasons for that. Nobody has shown HUD is still paying. The twice-a-year reports to Congress are not online, and the law that puts reports online leaves this one out: [public-reports.md](audits/06-failing-apartments/public-reports.md). A blind second look agreed, and found four earlier bills that asked for it to be public. We searched current bills on GovInfo and found none that asks for this. The Senate's 2027 draft keeps the report and does not make it public either. **Still open:** in January, check whether South Park Village still says "active" after its contract's final end date, December 31, 2026.
5. ~~Fix.~~ Drafted December 23. One ask: HUD makes its next report on failing properties public. It is not a new idea, and the page credits who asked before. The older, bigger ideas are kept below it.
6. **Outside check. Half done.** On December 23 OpenAI's GPT-6.3 Astra tried to break it. Every count matched. It found wording that went too far, now fixed and logged. It would send the letter. **Next:** the points left over are in [still-to-check.md](audits/06-failing-apartments/still-to-check.md). Then someone who works in the field reads it before any office gets a letter.

**Proposed December 23, waiting on Kani's yes: a better question.** 139 properties, 10,151 homes, are failing both of their latest two scores in HUD's file. What is happening to them? From `scripts/housing_03_repeat.py`; a blind look with its own code got the same counts. Not on the audit page yet.
- Properties that failed both earlier times are failing now 23.7% of the time (44 of 186), against 2.3% for those that passed both. **Say "far more often," not "ten times."** Failing properties get inspected sooner, which stretches the gap. Matched for time and scoring system, the blind look put it at 23.7% against about 5.4%.
- About three in four passed the next time.
- 58 of the 139 have a score of exactly 59 in their latest two. HUD lowers some scores to 59 when the homes themselves lose too many points ([inspector general, 2026](https://www.oversight.gov/sites/default/files/documents/reports/2026-08/2026-oe-0802_508.pdf)), so some of these are close to passing.
- It shows who fails again, not who gets emptied.

**Why did they fall apart?** Parked. A first look at HUD's map data was taken off this page because nobody has checked it. It is in the history, commit `80aed61`.

**Still open, if there is time:** 9 of the 27 had one look only. The other 52 have not been looked up.

**Proposed December 23, waiting on Kani's yes.** Google's Gemini 4 Neon read the whole project and gave a second opinion. Its main point: we research a lot and ask for very little. We agree. The proposal:
- Finish one before digging into the next. New ideas are welcome and go on the list. The 44 leads stay parked on the `first-look` branch, which is pushed but not merged.
- One live problem at a time, tied to a real date. Each week, one small step that leaves the repo.
- Apartments: offer it to a group that already asked for this, such as a national tenant group, instead of pushing it alone.
- Next one to finish: [Oklahoma water](audits/04-upstream-water/README.md). The state takes public comments on its yearly loan plan, likely in May or June 2027. The check for work already underway was done December 24 and left five suppliers. See "Now" above.
- A model we liked: in 2014 one person used [New York's open parking ticket data](https://iquantny.tumblr.com/post/87573867759/success-how-nyc-open-data-and-reddit-saved-new) to show two confusing parking spots. News outlets picked it up and the city repainted them within weeks. Small, visible, easy to say yes to.

**After that:** water, lead pipes and heating help, the same way. Only then new audits. The power grid, then the best lead, is now [Audit 7](audits/07-power-grid/README.md), a draft.

**Waiting on Kani**
- Any more replies about Indiana. Indy Hunger Network and the state Department of Education have answered. The others have not yet. We found no public word of USDA's answer. The summer food page only uses what is public. On December 22 the governor said the state would pay for it if USDA says no. Next check: Monday, December 28, when offices reopen. Look for news from USDA or the state first. Do not write to the same people again before then.
- The [worker credit letter](outreach/irs-worker-credit.md). Blind second look passed December 23; ready for Kani to verify the two linked lines and send through the public form. There is no deadline.
- Who could be the outside expert for each active audit. Nobody is contacted without his yes.

## Rules for whoever picks this up

- Never contact anyone, post, or fill in a form. Kani does that.
- This repo is public since December 23, 2026. The people we write about may read it. Put nothing here you would not say to them, and post nobody's private words.
- Search results are for finding sources. They are never the source.
- When something is wrong, cross it out in CORRECTIONS.md and say what is right. Do not quietly fix it.
- No em dashes. Plain words. Do not guess at motives.
- Do not put anything personal about Kani in here.

## Working from the cloud or a phone

The original files are not in the repo, because they are large. `python scripts/run_all.py food` and the others download them again. The cleaned tables in `data/clean/` are here, so most questions can be answered without downloading.

Sites that refused automated visits, so do not count on them: `sdwis.epa.gov`, `medicaid.gov`, `eia.gov`, `usda.gov` and `fns.usda.gov` guidance pages, `hudoig.gov`, `huduser.gov`, `appropriations.senate.gov`. Do not try to get around them.
