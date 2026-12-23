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

**In progress on Kani's laptop, do not redo:** the 27 lowest-scoring apartment properties have been looked up. 13 came back "unknown" and are getting a second look. Results will be added here.

**Next: failing apartments.** Question: 80 buildings failed inspection, are overdue for another one, and are still listed as active. Did anyone go back?

The weak spot: only a handful of the 80 were looked up one by one. The list is [data/clean/housing_past_due.csv](data/clean/housing_past_due.csv) (the 80 are the rows where `homes_active_contract` is above 0), and the ones already looked up are in [known_outcomes.csv](audits/06-failing-apartments/known_outcomes.csv).

Work in this order, and stop after each step so Kani can question it:

1. **Question only.** What we think is true, and what would prove it wrong. No fix yet.
2. **Look up the first 10**, lowest scores first. For each: open, sold, being repaired, closed, or unknown, with a link and its date. Show Kani before doing the other 70.
3. **History.** Who tried to fix this, what happened, and HUD's newest word on it. Look for published studies too, not only government reports.
4. **Proof.** Kani picks any three claims. Show the exact line in the original. If one fails, recheck them all.
5. **Fix.** Only now write it.
6. **Outside check.** Another company's model tries to break it, and we say so in the open. Then someone who works in the field reads it before any office gets a letter.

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
