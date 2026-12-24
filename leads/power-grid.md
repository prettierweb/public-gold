# Lead, first test done: some utilities cut outages in half. What did they do?

**This is not an audit.** The numbers below are checked. The reason behind them is not.

*December 24, 2026: a stricter version, in 2025 dollars, is now [Audit 7](../audits/07-power-grid/README.md) (draft). It asks a different question, so its numbers differ from these.*

## What the numbers show

We compared 101 large private utilities, serving about 98 million customers, in 2013 to 2016 and in 2022 to 2025.

| Typical utility | 2013 to 2016 | 2022 to 2025 |
|---|---|---|
| New local wires and equipment, per customer per year | $186 | $385 |
| Minutes without power per customer per year, big storms left out | 106 | 107 |
| Minutes without power, everything counted | 180 | 302 |
| Times the power went out, big storms left out | 1.04 | 0.95 |

- **PROVEN.** Spending about doubled. Minutes without power, leaving out big storms, did not move. 44 of the 101 got better.
- **PROVEN.** Utilities whose spending grew faster did not improve more.
- **PROVEN.** It holds for utilities that use the same counting standard, and for those that record outages automatically.

Dollars are not adjusted for inflation, so the real increase is smaller.

## The interesting part

Among utilities with more than 200,000 customers, the four biggest improvements were:

| Utility | Minutes, 2013 to 2016 | Minutes, 2022 to 2025 | Change |
|---|---|---|---|
| Pepco (DC, Maryland) | 112 | 43 | down 62% |
| Atlantic City Electric (New Jersey) | 113 | 52 | down 54% |
| Delmarva Power (Delaware, Maryland) | 123 | 65 | down 47% |
| ComEd (Illinois) | 68 | 37 | down 46% |

**All four have the same parent company, Exelon.** It bought the first three in 2016. To approve that sale, Maryland required Pepco and Delmarva to beat the state's own outage limits. Maryland's utility commission can fine companies that miss its standards, and it has: BGE, another Exelon company, paid $210,000 in 2019 for missed inspections.

So a possible answer is: *set a number, check it every year, and make missing it cost something.* **UNKNOWN** whether that is the cause.

## What has to be ruled out first

1. **A change in counting.** In Washington DC, minutes fell from 115 to 58 in one year, 2016 to 2017. That is fast. In favor of a real change: outages also became less frequent, and both kept falling for years afterward.
2. **The company, not the rules.** Exelon may simply run things differently. **Test:** its Pennsylvania utility, PECO, improved much less. Compare the rules in each state.
3. **Rules that did not work.** Other states also have targets and fines. List them all, including the ones where outages got worse.
4. **Cost.** Pepco was already spending more than twice the typical amount.
5. **How the rules were won.** On July 17, 2020, ComEd signed a [deferred prosecution agreement](https://web.archive.org/web/2026/https://www.justice.gov/usao-ndil/pr/commonwealth-edison-agrees-pay-200-million-resolve-federal-criminal-investigation) in a bribery case over Illinois laws, admitted conduct and agreed to pay $200 million. The charge was [dismissed in 2023](https://web.archive.org/web/2024/https://www.sec.gov/files/litigation/admin/2023/33-11248.pdf). Any story about Illinois must include that.
6. **Fire safety.** Some utilities now cut power on purpose to prevent wildfires. PG&E's minutes more than doubled. That may be the right choice, so more minutes is not always worse.

## Who has already worked on this

Berkeley Lab has studied utility spending and outages for years, including a 2026 study of local wire costs. Its papers refused our script, so **read them in a browser before going further.** Indiana's commission also published a report in 2025 on paying utilities for results.

## Who could act

State utility commissions. They approve the spending and can set the targets.

## Data

- EIA Form 861 and FERC Form 1, through [PUDL](https://docs.catalyst.coop/pudl/en/latest/), a public copy kept by Catalyst Cooperative.
- [Maryland Order 89260](https://www.psc.state.md.us/wp-content/uploads/Order-No.-89260-Case-No.-9353-Order-on-Electric-Reliability-Performance-Reports.pdf), pages 1 to 4 and 22 to 23.
- All 101 utilities: [grid_first_test.csv](../data/clean/grid_first_test.csv)

Run it: `python scripts/grid_01_test.py`
