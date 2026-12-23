# Handoff

## Now (December 23, 2026)

**Working from the Claude phone app until Kani says "I'm back."** The laptop is off. Everything needed is in this repo, and `main` is the only branch to work on.

**Do this next, in order. Stop after each one, show Kani what you found in a few plain lines, and wait.**
1. ~~The building checks in [still-to-check.md](audits/06-failing-apartments/still-to-check.md).~~ The five named ones are done December 23, and waiting for Kani to question them. Cloverleaf is being renovated, and we found no sign anyone lives there yet. Official records to replace the news stories: found for one of six tried. Kani decides if we keep looking.
2. ~~The wording checks on the same page.~~ Done December 23, all six.
3. ~~The Senate draft.~~ Done December 23, from a screenshot. It keeps the report, adds scores of 60 to 69, and that part does not say to make it public.
4. The blind second look for worker credit. Running December 23. Quotes and numbers were rerun and match.
5. Kani asked for a deeper look at the best ideas while traveling. Running December 23 on the top five from the `first-look` branch: dams, school meals, evictions, oil wells, lead tests. Each gets one agent digging, one answering blind, and one trying to break it. **These are leads, not new audits.** The 139 apartments and the timelines are parked until the open audits are finished.

**From the phone there is only Claude.** Checks by GPT or Gemini wait for the laptop. A fresh Claude agent that has not seen the answer can still do a blind look, but do not call it an outside check.

**Commit and push to `main` after every step,** so nothing is lost if the session ends. If the session can only push its own branch, tell Kani the branch name in plain words.

**Front page text, waiting on Kani to say "add it."** Until then, leave the front page alone. The older audits keep saying Claude did them.

```
Public Gold looks at public data and asks a simple question: could the money and effort already there help more people? Sometimes that means a better way to tackle an old problem, sometimes it means spotting a new one. It's one person working with AI models from several companies, which check each other's work. A person decides what gets sent. When we get something wrong, we say so in the open.
```

### Where things stand

**The plan changed.** No new audits until the six we have hold up. One at a time, against the checks in [STANDARDS.md](STANDARDS.md#checks-that-come-from-our-own-mistakes). Summer food passed on December 23, blind second look included. Worker credit passed the first checks and still needs that second look. The other four are drafts.

**Done**
- Every past mistake is now a check in STANDARDS.md. Do not edit those checks in the same commit as an audit they judge.
- Summer food was rechecked from the originals and rewritten. The old letter told Indiana to do something it had already done. The new one asks one question. Details in CORRECTIONS.md, "Second round."
- Worker credit was rechecked and rewritten. We had said nobody tried a second letter with families. The IRS and two researchers did, in 2010. Look for published studies, not only government reports.
- Donated food moved out to [leads/donated-food.md](leads/donated-food.md).
- On December 23 Kani emailed the Food Research & Action Center and Feeding Indiana's Hungry about summer food, and used State Senator Shelli Yoder's public form. The Indiana letter went to the state's Department of Education the same day, and a short version to Indy Hunger Network. **The other five letters have not been sent.** The log is in [outreach/README.md](outreach/README.md).

**How we work changed on December 23.** Read [How we research and check](STANDARDS.md#how-we-research-and-check). Claims that matter now need a blind second look, and quotes have to pass a script.
- Summer food had its blind look. The main point held. It turned up Indiana's own 2025 waiver request, which we had missed, and that is now in the audit. Nothing in the letters already sent was wrong, so no correction needs to go out.
- Worker credit has not had one. It needs one before its letter goes out.
- The first look at the 44 ideas in MENU.md, on the `first-look` branch, gives leads and not findings. Its quotes were rerun on December 23: 373 of 412 passed, 19 were blocked, and no made-up quotes turned up in the ones we could trace. It stays parked and unmerged. The best few need a blind second look before anyone calls them real.

**Next: failing apartments.** Question: 80 properties have a failing score more than 15 months old, no newer one, and a contract still listed as active. Did anyone go back?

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

**Lead, not checked: why did they fall apart?** [HUD's public map data](https://services.arcgis.com/VTyQ9soqVukalItT/arcgis/rest/services/MULTIFAMILY_PROPERTIES_ASSISTED/FeatureServer/0), updated October 6, 2026, has occupancy, spending, a financial score and the management company for each property. One look, December 23:
- Middle (median) occupancy: 95% where the latest score passes, 78% for the 139, 67% for the 44 that failed all three.
- No financial score on file: 51% of the passing ones, 78% of the 139, 91% of the 44.
- **This does not show cause.** Homes can empty because a building is bad, or be cleared for repairs. Some of it is stale: South Park Village still reads 80% full. A 0% may mean missing.
- Do not name a management company from this. One may have been brought in to fix places that were already failing.

**Still open, if there is time:** 9 of the 27 had one look only. The other 53 have not been looked up.

**Proposed December 23, waiting on Kani's yes.** Google's Gemini 4 Neon read the whole project and gave a second opinion. Its main point: we research a lot and ask for very little. We agree. The proposal:
- Finish one before digging into the next. New ideas are welcome and go on the list. The 44 leads stay parked on the `first-look` branch, which is pushed but not merged.
- One live problem at a time, tied to a real date. Each week, one small step that leaves the repo.
- Apartments: offer it to a group that already asked for this, such as a national tenant group, instead of pushing it alone.
- Next one to finish: [Oklahoma water](audits/04-upstream-water/README.md). The state takes public comments on its yearly loan plan, likely in May or June 2027. First find the final 2027 plan, and check whether any of the seven suppliers already has work underway.
- A model we liked: in 2014 one person used [New York's open parking ticket data](https://iquantny.tumblr.com/post/87573867759/success-how-nyc-open-data-and-reddit-saved-new) to show two confusing parking spots. News outlets picked it up and the city repainted them within weeks. Small, visible, easy to say yes to.

**After that:** water, lead pipes and heating help, the same way. Only then new audits. The best lead is [the power grid](leads/power-grid.md).

**Waiting on Kani**
- Any more replies about Indiana. Indy Hunger Network answered on December 23. The others have not yet. USDA's answer is still unknown. On December 22 the governor said the state would pay for it if USDA says no. Next check: Monday, December 28, when offices reopen. Look for news from USDA or the state first. Do not write to the same people again before then.
- The [worker credit letter](outreach/irs-worker-credit.md). It needs a blind second look first. There is no deadline.
- Edits to NOTE-TO-ANTHROPIC.md, which is in his voice.
- Who could be the outside expert for each audit. Nobody is contacted without his yes.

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
