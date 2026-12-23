# Audit 1: Lead pipe money is following old pipe counts

**Status: draft. Do not rely on it yet.** Reviewers found mistakes in an earlier version, and no outside expert has checked this one. It names real places, and records can be out of date or wrong. [What draft means](../../STANDARDS.md#draft-or-ready) · [Mistakes so far](../../CORRECTIONS.md)

## The short version

The [Environmental Protection Agency](https://www.usa.gov/agencies/environmental-protection-agency) (EPA) estimates that about 4 million US homes and buildings still get water through a lead or lead-coated pipe. Congress set aside about $15 billion to replace them. When a state does not use its share, EPA hands that share to other states.

In December 2025 EPA handed out $1.13 billion a second time. About $652 million had been turned down by states. The other $480 million came from correcting bad data for Florida and Texas. By then EPA had new pipe counts from every state, but it used the original formula, and the money matches the old counts. Using the new counts, **about $164 million would have gone to different states**.

EPA estimates Michigan has about 294,000 lead pipes. It received $36 million. North Carolina has about 15,000 and received $44 million.

We did not find that EPA broke a rule. EPA says the law tells it to reuse the original formula. **That money is already out. The part that can still be saved is next:** about $192 million offered for 2026 to seven states that turned this money down before.

![States that got more or less than current pipe counts support](gap-by-state.png)

## What we found

**1. The December 2025 money follows the old counts. `PROVEN`**
We rebuilt EPA's formula. It reproduces EPA's published 2023, 2024 and 2025 tables with an average miss of about $100,000 per state. Then we ran the December 2025 money through it:

| Pipe counts used | FY2024 money, average miss per state |
|---|---|
| 2023 survey update | **$3,746** |
| 2021 survey | $2,256,072 |
| 2025 inventory | $4,949,099 |

The FY2023 money matches the 2021 survey the same way (average miss $131,882, against $3.6 million for the 2025 counts). Two states are exceptions. EPA had already corrected Florida and Texas, so we gave Florida a low count and solved for the Texas count that fits best.

**2. EPA says it has to reuse the original formula. `PROVEN` that it says so. `UNKNOWN` whether that means old counts too.**
EPA's [November 2023 memo](https://www.epa.gov/system/files/documents/2023-11/fy22-bil-reallotment-memo-nov-2023.pdf) says: "By statute, the reallotment formula used to determine the amounts is the same as was originally used to allot the funds." A December 2024 memo repeats it. [40 CFR 35.3515(a)(3)](https://www.law.cornell.edu/cfr/text/40/35.3515) says unused money is handed out "based on the formula originally used to allot these funds." The [law above that rule](https://www.law.cornell.edu/uscode/text/42/300j-12) says to use the "appropriate criteria" in a section that points to "the most recent survey." The rule fixes the formula. It does not say which year's counts go into it. Whether EPA could already use newer counts is a question for lawyers.

**3. EPA has already shown one input can be updated. `PROVEN`**
It replaced the Florida and Texas numbers and kept the other states' old ones. Florida's share fell to the 1% minimum.

**4. The $232 million states turned down for FY2023 waited about 14 months. `PROVEN`**
States had until September 30, 2024 to claim it. EPA's [own procedure](https://www.epa.gov/system/files/documents/2025-05/state-revolving-fund-capitalization-grant-reallotment-procedure_0.pdf) aims to hand out leftovers by the end of November. The [memo](https://www.epa.gov/system/files/documents/2025-11/reallotment-memorandum-for-fy23-and-fy24-lslr_november-2025.pdf) is dated December 3, 2025.

**5. About $192 million of 2026 money may be headed for the same wait. `LIKELY`**
Alaska, Arizona, Maine, Montana, Oregon, South Dakota and Washington turned down some or all of this money for both 2023 and 2024. Every state must be offered at least 1%, so together they were offered $192 million for 2026. EPA counts about 22,000 lead pipes in all seven combined. If they say no again, that money can sit until after September 30, 2027. At EPA's 2023 cost range of $5,328 to $9,015 per pipe, it would replace roughly 21,000 to 36,000 of them.

## If it is this obvious, why isn't it fixed?

The money was split before the better counts existed. EPA then had to choose between new data and a formula it reads the law as locking in. States also like knowing their share will not change later. `LIKELY`: this is our reading of the memos. Nobody at EPA has told us so.

## The fix, who owns it, and when

**Start with the first row.** It covers the money that is still in play. The rule change helps less than we first thought: 2025 and 2026 money already uses the newer counts, so it would mainly affect leftovers from 2022 to 2024 and any future program.

| Fix | Who can do it | When it matters |
|---|---|---|
| Ask every state by spring whether it will use its 2026 money, and publish the answers. EPA [tried asking states first](https://www.epa.gov/system/files/documents/2026-05/fy22-lslr-reallotment-memo-and-tables.pdf) in 2025 | EPA Drinking Water Infrastructure Development Division | Before September 30, 2027 |
| Add to 40 CFR 35.3515(a)(3), after "originally used to allot these funds": **"applied to the most recent survey or inventory data available on the date of reallotment"** | EPA Office of Water, if its lawyers agree the law allows it. If not, Congress | Before the next program like this one. A rule change usually takes longer than a year |
| Say no early, in writing, if the money will not be used | State drinking water fund managers in the seven states | Now |

None of these needs new money. 2026 is the last year of this funding, so later years cannot even out a bad split.

## How this could be wrong

- **EPA may say a rule change cannot fix this,** because it reads the law itself as requiring the original formula.
- **The best case for the current rule:** it is predictable. States can plan around a formula that does not change after the fact, and nobody can lobby to switch data once they see who wins.
- **The 2025 counts are not perfect.** EPA assumed that systems with blank reports have no lead pipes. A state that reported poorly could look better than it is. North Carolina fell from about 311,000 to 15,000, and we have not confirmed why.
- **We tested that.** With late 2025 counts the total barely changes. With every state's count randomly off by up to 25%, the year-by-year total stays between $162 million and $199 million in 90% of runs. That does not cover a state whose count is off by much more.
- **We worked out the formula from EPA's tables.** EPA's memos do not spell it out. We trust it because it reproduces three years of published numbers.
- **More money is not always faster pipes.** Some states getting less may not have been ready to spend more.

## What we could not find out

- How much of the reallotted money states actually took by the September 30, 2026 deadline.
- How much 2025 money was turned down.
- Whether EPA is already planning this change.

## Others who worked on this first

[EPA's Inspector General](https://www.epa.gov/office-inspector-general/news-release-epa-oig-questions-reliability-data-used-allot-iija-funding) found the bad Florida and Texas data. The [Environmental Policy Innovation Center](https://www.policyinnovation.org/insights/an-initial-analysis-of-epas-new-state-funding-allotment-for-lead-service-line-replacement) argued early for using inventory data and questioned the 1% minimum. [Unleaded Kids](https://unleadedkids.org/epa-defends-lcri-but-misses-srf-deadlines/2025/11/14/) tracks this funding closely. The [Congressional Research Service](https://www.congress.gov/crs-product/R47717) explained the reallotment rule in 2023. We did not find anyone who had measured what the rule cost in December 2025, but our search was short.

## Check it yourself

`python scripts/run_all.py` downloads the EPA files, rebuilds every number above, and fails loudly if one does not match.
