# Handoff

## Now (December 23, 2026)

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
- The first look at the 44 ideas in MENU.md, on the `first-look` branch once it is pushed, gives leads and not findings. Run the quote check on it. The best few need a blind second look before anyone calls them real.

**Next: failing apartments.** Question: 80 properties have a failing score more than 15 months old, no newer one, and a contract still listed as active. Did anyone go back?

Work in this order, and stop after each step so Kani can question it:

1. ~~Question only.~~ Done.
2. ~~Look up the worst ones.~~ Done December 23 for the 27 that scored 30 or lower. Results: [lookups.md](audits/06-failing-apartments/lookups.md). Six were reported empty and two emptied or told to empty, 845 homes, and HUD's file still says active. Nine could not be told after two looks, so leave those.
3. ~~Proof.~~ Done. Kani picked Laurel, Pittsburgh and Lakeview, and the lines were in the originals. Two wording limits: the Laurel move-out date is unclear, and Pittsburgh was last noted "vacant" in December 2025.
4. **History. Half done.** Why empty buildings still say "active": [why-active.md](audits/06-failing-apartments/why-active.md). The contract is most likely still legally open, and there are good reasons for that. Nobody has shown HUD is still paying. The twice-a-year reports to Congress are not online, and the law that puts reports online leaves this one out: [public-reports.md](audits/06-failing-apartments/public-reports.md). A blind second look agreed, and found four earlier bills that asked for it to be public. We searched current bills on GovInfo and found none that asks for this. **Still open:** the Senate's 2027 draft, which refused our tools. Kani can open it. In January, check whether South Park Village still says "active" after its contract's final end date, December 31, 2026.
5. ~~Fix.~~ Drafted December 23. One ask: HUD makes its next report on failing properties public. It is not a new idea, and the page credits who asked before. The older, bigger ideas are kept below it.
6. **Outside check. Half done.** On December 23 OpenAI's GPT-6.3 Astra tried to break it. Every count matched. It found wording that went too far, now fixed and logged. It would send the letter. **Next:** replace news stories with original records where we can, and have a person confirm page 236 of the Senate draft. Then someone who works in the field reads it before any office gets a letter.

**Still open, if there is time:** 11 of the 27 had one look only. The other 53 have not been looked up.

**Proposed December 23, waiting on Kani's yes.** Google's Gemini 4 Neon read the whole project and gave a second opinion. Its main point: we research a lot and ask for very little. We agree. The proposal:
- Pause new research. The 44 leads stay parked on the `first-look` branch, which is pushed but not merged.
- One live problem at a time, tied to a real date. Each week, one small step that leaves the repo.
- Apartments: offer it to a group that already asked for this, such as a national tenant group, instead of pushing it alone.
- Next one to finish: [Oklahoma water](audits/04-upstream-water/README.md). The state takes public comments on its yearly loan plan, likely in May or June 2027. First find the final 2027 plan, and check whether any of the seven suppliers already has work underway.
- A model we liked: in 2014 one person used [New York's open parking ticket data](https://iquantny.tumblr.com/post/87573867759/success-how-nyc-open-data-and-reddit-saved-new) to show two confusing parking spots. News outlets picked it up and the city repainted them within weeks. Small, visible, easy to say yes to.

**After that:** water, lead pipes and heating help, the same way. Only then new audits. The best lead is [the power grid](leads/power-grid.md).

**Waiting on Kani**
- Any replies about Indiana. On December 22 the governor said the state would pay for it if USDA says no. Next check: Monday, December 28, when offices reopen. Look for news from USDA or the state first. Do not write to the same people again before then.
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
