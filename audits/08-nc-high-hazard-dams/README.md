# Draft: 87 North Carolina high-hazard dam records rated Poor or Unsatisfactory list no emergency plan

**Status: draft. Do not rely on it yet.** No outside expert has checked this, the state has not confirmed it, and nothing has been sent. [What draft means](../../STANDARDS.md#draft-or-ready) · [Mistakes so far](../../CORRECTIONS.md)

**Expert check needed:** If you work in dam safety at North Carolina's Department of Environmental Quality (DEQ): what does `No` mean in the public inventory, and are there plans on file that it does not show? Send notes privately by X direct message to [@prettierweb](https://x.com/prettierweb), or publicly in a [GitHub issue](https://github.com/prettierweb/public-gold/issues). Please name no dams, owners or individuals and send no confidential files.

## The short version

An emergency action plan says who to warn and what to do if a dam has a problem. North Carolina requires one for high hazard dams it regulates.

The state's own inventory lists 87 dams that are holding water, rated high hazard, in Poor or Unsatisfactory condition, and marked `No` for an emergency plan. The federal inventory agrees on the hazard, the condition and the missing plan, and lists all 87 as state regulated. `PROVEN` as a comparison of two files.

**What this does not show.** It does not show that no plan exists anywhere, that a dam is about to fail, or that any owner broke a rule. `UNKNOWN`

It does support a fair question for the state: *what does `No` mean for these 87, and which of them still need a plan?*

**Words you need**

- **High hazard** is about what a failure could do, such as [killing people or doing serious damage](https://www.deq.nc.gov/energy-mineral-and-land-resources/land-quality/dam-safety/subchapter-2k-dam-safety/download) (rule .0105). It does not say how likely a failure is.
- **NID** is the [National Inventory of Dams](https://nid.sec.usace.army.mil/api/nation/csv), kept by the US Army Corps of Engineers. We used the file dated December 17, 2026.
- **DEQ** is the North Carolina Department of Environmental Quality, which runs the state's dam safety program. We used its [dam inventory](https://services2.arcgis.com/kCu40SDxsCGcuUWO/arcgis/rest/services/dam_inv_20201012/FeatureServer/0?f=json), last edited December 22, 2026.

## How 120 records became 87

The federal file has 626 high hazard dams rated Poor or Unsatisfactory where the answer to "EAP Prepared" is `No`. **120** are in North Carolina. Each of the 120 matched one state record on both its federal ID and its state ID. `PROVEN`

| What the two files say | Dams |
|---|---:|
| Holding water, state regulated, High hazard, Poor or Unsatisfactory, no plan listed | **87** |
| Drained, no plan listed | 9 |
| Breached, no plan listed | 6 |
| Failed, no plan listed | 3 |
| Holding water, not state regulated, no plan listed | 9 |
| Holding water, not state regulated, plan approved | 1 |
| Holding water, state regulated, plan listed | 3 |
| Holding water, state regulated, now Intermediate hazard, no plan listed | 2 |
| **Total** | **120** |

Each dam is counted once. "State regulated" comes from the federal file, because the state file has no such column. Of the three regulated dams with a plan listed, one is approved and two are not.

**One record, NC07999, explains a difference between our first two checks.** One check counted plans first and found four dams with a plan. The other counted regulation first and found three. NC07999 is in both groups: the state lists an approved plan, and the federal file says the state does not regulate it. Both checks reached the same 87.

**Leaving a dam out of the 87 does not mean it needs no plan.** [DEQ says](https://www.deq.nc.gov/about/divisions/energy-mineral-and-land-resources/dam-safety-program-overview/planning-dam-emergency) drained dams still need one, and so do Intermediate dams the state regulates. A dam breached under a plan the state approved does not.

**Among the 87,** the state rates 75 Poor and 12 Unsatisfactory. The federal file lists 84 of the 87 as privately owned and three as local government. `PROVEN`

**Three years earlier.** In the state's [December 18, 2023 inventory](https://www.deq.nc.gov/media/42987/download), 81 of the 87 were already High hazard with no plan listed. Two more had no plan listed at a lower hazard level. Four were not in that file. `PROVEN` These are two snapshots. We cannot tell what happened in between. `UNKNOWN`

## A trap for anyone using this data

**A federal `Yes` does not mean the state approved the plan.** The federal field asks if a plan was prepared. The state field also says if it was approved.

We compared all 1,435 North Carolina dams the federal file lists as High hazard and state regulated, whatever their condition: `PROVEN`

| Federal file: plan prepared? | State: approved | State: not approved | State: no plan | No match on both IDs | Total |
|---|---:|---:|---:|---:|---:|
| Yes | 524 | **437** | 1 | 4 | 966 |
| No | 21 | 14 | 433 | 1 | 469 |
| Total | 545 | 451 | 434 | 5 | 1,435 |

All 437 match on both IDs.

- "Not approved" could mean waiting for review, sent back for changes, or something else. The file does not say. It is not a missing plan, and it is not proof of a broken rule.
- None of the 437 is in the 87. Do not add them together.
- Only 60 of the 437 are rated Poor or Unsatisfactory in the federal file, and 420 are High hazard and holding water in the state file.

## What the rules say

**The owner has the duty.** Under [G.S. 143-215.31(a1)](https://ncleg.gov/EnactedLegislation/Statutes/PDF/BySection/Chapter_143/GS_143-215.31.pdf#page=1), owners of High and Intermediate hazard dams covered by the law have 90 days after classification to submit a proposed plan to DEQ and the Department of Public Safety. They must update it every year and submit it again within one year of the last approval. Dams already running when the law took effect had [their own deadlines in 2015](https://www.ncleg.gov/EnactedLegislation/SessionLaws/PDF/2015-2016/SL2015-7.pdf#page=3). `PROVEN`

**The state may act, and does not have to.** [G.S. 143-215.36](https://www.ncleg.gov/EnactedLegislation/Statutes/PDF/BySection/Chapter_143/GS_143-215.36.pdf#page=1) allows a civil penalty of $100 to $500, and up to $500 a day if the violation is willful. The Secretary of DEQ can also ask the Attorney General to go to court. `PROVEN` Nothing in these files shows a violation, a willful act or a penalty owed by anyone.

The legislature's site refused our script, so these three PDFs were read by GPT-6.3 Astra through its own web tool. A person should open them before anything is sent.

## Does a missing plan block repair money?

**For one federal grant, yes.** The Federal Emergency Management Agency (FEMA) runs a grant called Rehabilitation of High Hazard Potential Dams. Its [fiscal year 2026 notice](https://files.simpler.grants.gov/opportunities/430a463e-011c-4199-8157-447cc0bbe052/attachments/65584b82-ddef-4312-a2af-e304abe9ce6a/FY2026_HHPD_NOFO_Final_508_07-31-2026.pdf) (printed page 20) says a dam needs a plan that is either approved by the state, or "in conformance with state law and pending approval." A dam with no plan fails that test. `PROVEN`

**A plan alone does not open the door, above all for a private dam.**

- Money goes through the state to other government bodies or nonprofits (printed page 5). A private person or a for-profit owner cannot receive it directly. [DEQ's guide for owners](https://www.deq.nc.gov/energy-mineral-and-land-resources/land-quality/dam-safety/20261117-dam-owner-grants-participation-guidepdf/download?attachment) (program 4) says the same.
- "Private" in the federal file can include nonprofits, so we cannot say how many of the 84 would need a partner. `UNKNOWN`
- There are other conditions, and usually a 35% share that is not federal. We did not work out which dams qualify or what money was missed.
- The 2026 round [closed August 31, 2026](https://simpler.grants.gov/opportunity/430a463e-011c-4199-8157-447cc0bbe052). We found no notice for 2027.

## How this could be wrong

**The best case for the state.** The duty to file is on the owner. DEQ regulates about 3,000 dams, may be dealing with the most urgent repairs first, and says it [inspected over 400 dams](https://www.deq.nc.gov/demlr-updates/open) in the area hit by Hurricane Helene. In the same October 2025 update it named new flood maps, which owners can use to finish their plans, as a need. It also offers a [shorter plan form](https://www.deq.nc.gov/about/divisions/energy-mineral-and-land-resources/dam-safety-program-overview/planning-dam-emergency) for some smaller dams.

**`No` may mean "not logged."** A plan could be waiting for entry, filed under another ID or held somewhere else. The state can settle this. We cannot. `UNKNOWN`

**The two files are not independent.** States send records to the federal inventory, so agreement between them is weaker than two separate checks. An edit date on the whole file does not tell us when each dam was last looked at.

**The state may already be acting.** 53 of the 87 have a deficiency notice date in the state file, and five have a dam safety order date. The two groups may overlap. The dates do not say if a plan was the issue or what happened next.

**A different starting point gives a different number.** Starting from the state file alone gives 102 dams. We used the narrower 87, where both files agree.

## Who could act

**DEQ's Dam Safety Program** can answer what `No` means and correct the list. Our [draft letter](../../outreach/nc-deq-high-hazard-dams.md) asks only that. It has not been sent. We found no fixed deadline, and we suggest no penalty.

**If you live near a dam,** ask your county emergency management office what the plan is. Do not contact an owner because of this list.

## No locations and no names

[high_hazard_dams.geojson](high_hazard_dams.geojson) has all 626 records from the national screen. **Coordinates are withheld on purpose.** Every location in the file is empty, so it cannot be used to locate private property. State and county are the closest it gets. Only the 120 in North Carolina were checked against a state record. The other 506 say so.

**We publish no owner names. We left out dam names too,** because some dams are named after the person who owns them. The federal ID is enough to find the public record.

## How it was checked

1. **First pass,** Claude Opus 5.6: built the national list and checked North Carolina.
2. **Second pass,** a fresh Claude Opus 5.6 that had not seen the first answer: same 120, same 87.
3. **Third pass,** OpenAI's GPT-6.3 Astra, told to break it: downloaded the files again, got the same 87, explained NC07999, and cut wording that went too far.

All three used the same two government files. They show we counted correctly, not that the files are right.

**Before anything is sent, a person should:** open the three law PDFs, and look at the state record for NC07999. Exact map points were taken out on December 25, 2026.

## Run it yourself

```
python scripts/run_all.py dams
```

It works offline from the national list, the [120 North Carolina records](../../data/clean/nc_dams_reconciled.csv) and the [1,435 plan answers](../../data/clean/nc_dams_plan_answers.csv), and stops if a count in either table above, the national list, the findings file or the draft letter does not match, or if a coordinate gets back in. `python scripts/dams_01_verify.py --raw` first rebuilds those three files from the originals in [sources.csv](sources.csv), and is the only run that checks the 102. Both inventories change often, so a new download will probably stop with "CHANGED." That is on purpose.

Exact words and links: [findings.json](findings.json).
