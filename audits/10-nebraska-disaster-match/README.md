# Audit 10: Plattsmouth's flood money waits for a federal closeout, and the grant ends July 7, 2027

**Status: draft. Do not rely on it yet.** No outside expert has checked this, the state has not confirmed it, and nothing has been sent. [What draft means](../../STANDARDS.md#draft-or-ready) · [Mistakes so far](../../CORRECTIONS.md)

**Expert check needed:** If you work at Nebraska's Department of Economic Development (DED) or the federal housing department (HUD): can part of the documented match be paid before federal closeout, and has the state's December 12, 2025 request for more time been decided? Send notes privately by X direct message to [@prettierweb](https://x.com/prettierweb), or publicly in a [GitHub issue](https://github.com/prettierweb/public-gold/issues). Please name no individuals and send no confidential files.

## The short version

Flooding in 2019 [knocked out the water and sewage plants][gov] in Plattsmouth, Nebraska, for months. The new sewage plant was [running by April 2026][apr], and the city [finished switching to a new drinking water supply][water] by December 18, 2026.

The state estimates **$10,032,689.32** in disaster money for the two projects. Its own rule says it cannot pay until the federal government has closed them out, which means checking the final costs. The state's [report for July to September 2026][q3] (page 111) shows no payment through the agency that passes this money to the city. `PROVEN`

The whole Nebraska grant is recorded as ending **July 7, 2027**. The state asked for more time on December 12, 2025. We could not find an answer. `UNKNOWN`

**What this does not show.** It does not show that the deadline will be missed, that money has been lost, that the city is owed a set amount today, or that the wait raised anyone's water bill. `UNKNOWN`

It does support two fair questions for the state: *could part of the documented cost be paid before closeout, with some held back? And has the deadline moved?*

**Words you need**

- **FEMA** is the Federal Emergency Management Agency. It pays most of the cost of rebuilding public facilities after a disaster. The rest is the **match**, which the state and city have to cover.
- **HUD** is the U.S. Department of Housing and Urban Development. Its disaster recovery grants (CDBG-DR) can pay the match.
- **DED** is the Nebraska Department of Economic Development, which runs the HUD grant.
- **NEMA** is the Nebraska Emergency Management Agency, part of the state's Military Department. DED pays NEMA, and NEMA pays the city.
- **Undrawn** means not yet taken out of the federal account. It does not mean unassigned.

## How much is left in Nebraska's grant

HUD [awarded Nebraska $108,938,000][alloc] for the 2019 disaster, grant B-19-DF-31-0001. These balances cover the **whole grant, housing included**, not only Plattsmouth. `PROVEN`

| Date | Source | Undrawn |
|---|---|---:|
| September 1, 2026 | [HUD report, page 7][sep] | $52,698,113 |
| September 30, 2026 | [State report, pages 1 and 2][q3]: the award less $56,333,216.81 drawn | $52,604,783.19 |
| October 1, 2026 | [HUD report, page 7][oct] | $52,604,783 |
| November 1, 2026 | [HUD report, page 7][nov] | **$48,660,033** |

November was the newest report on [HUD's list][index] when we checked on December 24. It does not say which projects the October money went to.

hud.gov refused our script, so the October and November reports were read by GPT-6.3 Astra through its own web tool. A person should open them before anything is sent.

## The eight grants recorded as ending in 2027

We took the 245 disaster recovery grants in HUD's September 1 report and looked up each end date on [USAspending][usa], the federal spending database. Eight end in 2027. Nebraska's has the most left, on both dates. `PROVEN`

| Grant | Recorded end date | Undrawn, September 1, 2026 | Undrawn, November 1, 2026 |
|---|---|---:|---:|
| **B-19-DF-31-0001** | July 7, 2027 | $52,698,113 | $48,660,033 |
| B-18-DP-06-0001 | August 20, 2027 | $35,411,163 | $30,566,133 |
| B-19-UV-15-0002 | May 4, 2027 | $12,603,931 | $12,528,301 |
| B-19-DF-40-0001 | July 7, 2027 | $12,656,450 | $11,295,678 |
| B-18-DP-29-0001 | August 30, 2027 | $13,319,104 | $10,899,537 |
| B-19-DF-39-0001 | November 30, 2027 | $5,115,797 | $5,025,797 |
| B-19-UV-15-0001 | May 4, 2027 | $1,343,677 | $1,343,677 |
| B-19-DP-29-0001 | March 23, 2027 | $295,765 | $290,765 |
| **Total** | | **$133,444,000** | **$120,609,921** |

In order, they belong to Nebraska, California, Hawaii County, Oklahoma, Missouri, Ohio, Hawaii County and Missouri.

**This is not a national total.** Of the 245 grants, 73 had no end date on USAspending and six were not found, so more could end in 2027. Some dates may also be old: the two Hawaii County records were last changed in 2024. A grant that got more time would drop off this list.

The [table](../../data/clean/cdbg_dr_2027_grants.csv) and a [map](grants_2027.geojson) are here. The map shows counties named in the federal disasters behind the eight grants. It has no dollars on it, because being in a disaster area does not mean a county gets money from the grant.

## The two Plattsmouth projects

| What the records say | Amount |
|---|---:|
| Budget for the activity that holds both projects ([state report, page 111][q3]) | $12,039,167.18 |
| Of that, proposed for the Military Department in the [March 2026 plan, page 136][ap] | $10,032,639.32 |
| Of that, proposed for DED in the same plan | $2,006,527.86 |
| The state's newer estimate of the funding request ([page 111][q3]) | $10,032,689.32 |
| Drawn by September 30, 2026 ([page 111][q3]) | $116,317.54 |
| Spent by DED | $116,317.54 |
| Spent by the Military Department, the route for paying the city | $0.00 |

All `PROVEN`. The estimate is $50 higher than the plan, and we do not know why. The state says the real figure will be set at closeout.

**The $0.00 covers this one activity, up to September 30.** It is not the city's own ledger, and it does not count FEMA money, state loans or anything paid since.

**DED's spending looks like the cost of running the projects.** `LIKELY` Its [first quarter report, page 118][q1], says it had delivery costs here. Its [second quarter report, page 117][q2], says $11,535.84 was drawn for those costs by mistake. The total then fell by exactly that, from $127,853.38 to $116,317.54. Missing: a list of the invoices behind the rest.

**A trap for anyone checking page 111.** Copying the text can put the amounts beside the wrong names, so the money seems to have gone to the Military Department. Look at the page itself.

## Why the state waits

[DED's report][q3] says: "These projects can not be paid until they are officially closed with FEMA per our current policy." Its [October 2024 guide][guide] (PDF pages 24 and 50) says the same, and binds DED "until amended." `PROVEN`

The guide gives a reason: the match is small, "10% (5% State/5% Locals)", and NEMA already has a way to pass it on.

**How much would go to the city is not settled.** `UNKNOWN` The 2024 guide lets the program pay up to 10% of an eligible FEMA project, and splits that 10% into 5% state and 5% local. An [April 2022 answer from DED][qa] (page 3) says "up to 5%" of the applicant's cost share. We have not seen the agreement that decides it. Nobody should promise the city the full 10%, or cut the estimate in half.

## Could part be paid sooner?

**HUD and FEMA describe a way to do it, with conditions.** Their [joint 2020 guidance][cpd] (PDF pages 25 and 27) gives an example with a $250,000 match. The local government "could initially use $200,000 in CDBG-DR funds towards the match" and pay the other $50,000 itself. Once the work is done and the real costs are known, it may ask for more. `PROVEN`

The same guidance warns against paying more than the final match. It lists three ways to avoid that (PDF page 42): hold part back until costs are final, wait until the scope is unlikely to change, or pay with other money first and ask for it back once costs are known. **So waiting, as Nebraska does, is also allowed.**

**The general federal rules we read seem to allow a documented payment before closeout.** `LIKELY` They let these grants [pay a match][match], and they bar paying for [costs FEMA will cover][dob]. Missing: the signed grant terms and the agreement between DED and NEMA, which could require the wait. The example is not a set percentage, and it is not permission for a payment in Nebraska.

## How this could be wrong

**The best case for the state.** One clear test for every project is easier to run and audit. Costs here were still moving: in late 2025 a request for [another $34.5 million][q4] (page 118) for the water project was waiting at FEMA. We do not know what happened to it. If the state pays early and FEMA then cuts the costs, it may have to get money back from a small city. Fourteen of the 30 open FEMA match projects were [already moving through closeout][q3] (page 4), and the state helped with [bridge money][gov] in the meantime.

**The deadline may have moved.** [HUD can extend a grant administratively][ext], and says it [answers each request in writing][bulletin]. We found no answer, which is not proof there is none. DED [described its request][q4] as being for "certain housing activities," so an extension might not cover this money.

**There may be an earlier date.** The state's [2023 manual][manual] (section 4.4.16) says agreements must expire at least six months before the grant does. If nothing changed, that is **January 7, 2027**. We have not seen NEMA's agreement. Separately, NEMA's own FEMA work period now [runs to March 21, 2027][q3] (page 4). That is not a HUD extension.

**The work may not be finished.** The city expects [road work into spring 2027][water]. In April it called tearing down the old sewage plant [a separate FEMA project][apr]. In [June][jun] and [September][rates] it listed that work under the same project number, 88688. We do not know which is right, or if it holds up closeout. `UNKNOWN`

**The cost of waiting is not known.** In August the council [approved claims][aug] of about $16 million to pay back sewage plant loans. In September it raised water rates, and [staff named several reasons][rates], including paying back the city's share of the water project, treatment, bulk water and reserves. Nothing we read ties a rate increase to the wait.

## Who could act

**DED** can say if part of the cost could be paid before closeout, what would have to change, and whether HUD has answered. Our [draft letter](../../outreach/nebraska-ded-plattsmouth.md) asks only that. It has not been sent.

**HUD** decides on more time.

If DED did pay early, it would need proof of each paid bill, a check against FEMA and other aid, a holdback large enough for changes, and a named party to repay any excess. If that risk cannot be measured, waiting is the safer choice.

## How it was checked

1. **First pass,** Claude Opus 5.6: compared disaster grants across the country and picked out Nebraska.
2. **Second pass,** a fresh Claude Opus 5.6 that was given the main claims to test, but not the first one's work: same balance, deadline and closeout rule. It turned down an idea to pay 80% to 95% up front. Because it was given the claims, it is a check and not a separate discovery.
3. **Third pass,** OpenAI's GPT-6.3 Astra, told to break it: added the October and November reports, reread page 111 and narrowed the wording. It asked for a person's review before this goes further.

Our script found 116 of the 126 quotes on their pages. The other ten are on three hud.gov pages that refused it, and only GPT-6.3 Astra has read those.

**Before anything is sent, a person should:** open the October and November HUD reports, look at page 111, ask what the deadline is now, and check for a newer HUD or state report.

## Run it yourself

```
python scripts/run_all.py disaster
```

It works offline from the [table](../../data/clean/cdbg_dr_2027_grants.csv), and stops if a number here, in the findings, on the map or in the draft letter does not match. That shows our files agree with each other. `python scripts/disaster_01_verify.py --raw` checks the table against the original reports in [sources.csv](sources.csv). It cannot open the two hud.gov reports, and neither run recounts the 73 and the six.

Exact words and links: [findings.json](findings.json).

[apr]: https://plattsmouth.org/PDF/CouncilMinutes/council-minutes20260406.pdf
[water]: https://www.plattsmouth.org/PDF/2026.12.18_press_release_-_water_switchover_complete.pdf
[q3]: https://opportunity.nebraska.gov/wp-content/uploads/2026/11/2026-Q3-Awaiting-HUD-Approval.pdf
[usa]: https://api.usaspending.gov/api/v2/awards/ASST_NON_B-19-DF-31-0001_086/
[alloc]: https://www.govinfo.gov/content/pkg/FR-2020-01-27/html/2020-01204.htm
[sep]: https://web.archive.org/web/20261116003451id_/https://www.hud.gov/sites/dfiles/CPD/documents/CDBG-DR/CDBG-DR-Grant-Expenditure-Report-9-1-2026.pdf
[oct]: https://www.hud.gov/sites/default/files/CPD/documents/CDBG-DR/CDBG-DR-Grant-Expenditure-Report-10-1-2026.pdf
[nov]: https://www.hud.gov/sites/default/files/CPD/documents/CDBG-DR/CDBG-DR-Grant-Expenditure-Report-11-1-2026.pdf
[index]: https://www.hud.gov/hud-partners/community-cdbg-dr-reports
[ap]: https://opportunity.nebraska.gov/wp-content/uploads/2026/03/actionPlanDownload.do_20260324-HUDapproved.pdf
[q1]: https://opportunity.nebraska.gov/wp-content/uploads/2026/04/qprDownload_awaitHUDapproval20260415.pdf
[q2]: https://opportunity.nebraska.gov/wp-content/uploads/2026/07/qprDownload-awaitHUDapproval20260728.pdf
[q4]: https://opportunity.nebraska.gov/wp-content/uploads/2026/01/qprDownload_awaitHUDapproval20260129.pdf
[guide]: https://opportunity.nebraska.gov/wp-content/uploads/2024/10/Infrastructure-Match-Program-Guide-2.2-FINAL-10-28-2024.pdf
[qa]: https://opportunity.nebraska.gov/wp-content/uploads/2022/05/Nebraska-DED_INFRA-NOI-Webinar-Q-A-Notes_04282022.pdf
[cpd]: https://web.archive.org/web/20260515110534id_/https://www.hud.gov/sites/dfiles/OCHCO/documents/2020-10cpdn.pdf
[match]: https://www.govinfo.gov/content/pkg/FR-2018-02-09/html/2018-02693.htm
[dob]: https://www.govinfo.gov/content/pkg/FR-2019-06-20/html/2019-13147.htm
[ext]: https://www.govinfo.gov/content/pkg/FR-2023-07-13/html/2023-14826.htm
[bulletin]: https://web.archive.org/web/20260515155528id_/https://www.hud.gov/sites/dfiles/CPD/documents/Policy-Bulletin-Periods-of-Performance-2023-09-14-Final.pdf
[manual]: https://opportunity.nebraska.gov/wp-content/uploads/2023/11/Nebraska-CDBG-DR-Manual-November-2023-v1.1-202311116.pdf
[gov]: https://governor.nebraska.gov/gov-pillen-recognizes-plattsmouth-improvements-drinking-water-wastewater-infrastructure-residents
[jun]: https://plattsmouth.org/PDF/CouncilMinutes/council-minutes20260615.pdf
[rates]: https://plattsmouth.org/PDF/CouncilMinutes/council-minutes20260921.pdf
[aug]: https://plattsmouth.org/PDF/CouncilMinutes/council-minutes20260817.pdf
