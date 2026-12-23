# Audit 6: The building failed. Did anyone go back?

*Not yet reviewed by a second reader. Treat it as a careful first version.*

## The short version

The government helps pay the rent in about 21,700 privately owned apartment properties. HUD inspects them and scores them from 0 to 100. **Most pass.** At last count, 701 had failed their latest inspection, about 3 in 100.

Going back matters. When a failed property gets a new score, **77% pass.**

But some never show a new score. HUD's rules call for another inspection about a year after a low score. In HUD's newest public file, **113 failed properties were past that point. 80 of them still have an active rent contract, covering 7,703 homes.**

Some of these are surely fine by now, or empty, or being rebuilt. The oldest one closed in 2022 and its families were moved. **The public file does not say which is which.** So a family, a mayor or a reporter cannot tell a solved problem from a forgotten one.

**The fix is small:** three more columns in a spreadsheet HUD already publishes, and those 80 properties at the front of the line.

## What we found

All counts come from HUD's file dated December 1, 2026. The newest score in it is from October 14, 2026, so we measured lateness from that day.

| Failed and past due | Properties | Homes under contract |
|---|---|---|
| Active rent contract | **80** | **7,703** |
| ... of these, scored 30 or lower | 27 | 3,168 |
| ... of these, failing score is more than 3 years old | 29 | 2,584 |
| Contract listed as expired or suspended | 33 | not counted |

- **PROVEN.** Any score under 80 means another inspection in a year, with three months of leeway on either side [1]. We counted a property only after 15 months.
- **PROVEN.** Of 742 failures since October 2023 that are old enough to judge, 62% had a new score within 15 months. Another 28% got one later. 9% had none yet.
- **PROVEN.** When a new score came, 520 passed and 152 failed again.
- **PROVEN.** HUD's 2026 plan put properties already inspected under its new system last in line. The inspector general wrote that ones overdue for a repeat visit "were of lower priority" [2]. That group includes buildings that failed.
- **PROVEN.** The law tells HUD to send tenants a copy of the default notice after a failed score, and to report to Congress twice a year on failing properties, what is being done, and which ones fail repeatedly [3]. In 2024 the inspector general found HUD could not show it had sent 11 of 18 of those reports [4].
- **LIKELY.** The longest waits can fall off that report. The inspector general describes it as covering failing scores from the last 36 months [4]. Read that way, a building that failed four years ago and was never rechecked is no longer on it.

## If it is this obvious, why isn't it fixed?

**HUD changed the whole inspection system in 2023,** and everything had to be inspected again under new rules. That built a large backlog.

**The computers do not talk to each other.** Staff work out each property's next inspection date by hand [2].

**Many of the people left.** Staff tied to this work in the multifamily office fell from 1,151 to 841 in one year [5].

**And HUD has been catching up fast.** It passed its goal of 13,000 inspections for 2026 with months to spare [2]. That is why this is the right moment. The big backlog is shrinking, so the small, hard list can go first.

**It has been studied, but not this way.** Three inspector general reports cover late notices, late inspections and failing scores. We did not find one that lists the failed buildings still waiting.

## The fix

**Owner:** HUD's Office of Multifamily Housing and its Assessment, Recovery and Oversight Center. No new law and no new spending for steps 1 to 3.

1. **Work the list of 80.** For each one, set an inspection date or write down why there is none. It is under 1% of a year's inspections. [Our list](../../data/clean/housing_past_due.csv) is a starting point.
2. **Change the order.** Put this line in the 2027 inspection plan: *failed properties past their date go first, whichever system they were scored under.*
3. **Add three columns to the public score file:** date the next inspection is due, current step (repairs, new owner, contract moved, closed), and date of that step. HUD already has to gather most of this for Congress.
4. **Congress: close the gap.** HUD's 2027 budget request keeps the reporting rule [6]. Add that it covers every property whose latest score is failing, however old, and that the report be posted online.

## Can it really get built?

**Who does the work.** Existing HUD staff and inspectors. For a few properties with insured loans, the lender orders the inspection, so HUD has to ask the lender.

**How it could make things worse, and the check**
- *Families lose their homes.* Ending a contract can push people out. The law says HUD should keep contracts in effect where it can, and it lists other steps first, like new managers or a new owner [3]. **Check:** publish how many homes were kept, not only how many penalties were given.
- *A public list scares off repair money or a buyer.* **Check:** the "current step" column shows progress, which a bare failing score does not.
- *Owners rush cosmetic repairs.* **Check:** the new score comes from an inspector, not from the owner.

**How it stays lean.** Three columns, one list, one person who owns it.

**What could stall it.** Hand-calculated dates and thin staffing. Starting with 80 properties needs neither a new system nor a new team.

## If this is your building

You have a right to see the inspection report. The owner must let residents read and copy it, and post a notice saying so, for 60 days after the score arrives [7]. After that, look up your building in [HUD's public file](https://www.hud.gov/stat/mfh/inspection-scores).

## How this could be wrong

- **The file runs late.** A property may have been inspected since October 14, or have a new score under appeal.
- **HUD can give extra time** for a good reason [1]. The file does not show when it has.
- **"Active contract" does not mean people live there.** Some properties are being rebuilt.
- **We do not know that rechecks cause repairs.** Properties that get a new score may be the ones already being fixed.
- **28 of the 80 failed under the older scoring system,** which was different.
- **This covers private apartments with rent help.** It does not cover public housing.

## What we could not find out

- How many of the 80 are already fixed, empty or scheduled.
- Whether HUD sent this year's two reports to Congress. We did not find them online.
- Whether the 2027 inspection plan changed the order.

## Sources

Links and fingerprints: [sources.csv](sources.csv). Exact words checked: [quotes.txt](quotes.txt).

1. `rule_705.html`, 24 CFR 5.705(c)
2. `oig_2026ch0003.pdf`, pages 5, 6 and 14
3. `law_2026.html`, Consolidated Appropriations Act, 2026, HUD section 218
4. `oig_2024ch0001.pdf`, pages 13 to 17
5. `oig_2026oe0802.pdf`, page 15
6. `cj2027.pdf`, HUD 2027 budget request, page 38-7
7. `rule_711.html`, 24 CFR 5.711(h)

Forest Cove, the oldest property on the list: `forest_cove.html`, HUD, November 2022.

Rebuild: `python scripts/run_all.py housing`
