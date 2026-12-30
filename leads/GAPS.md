# The gap map: what to audit next

The full list is in [MENU.md](MENU.md). This page has longer notes on a few.

Every idea is scored on four questions. An idea needs a yes on all four before it becomes an audit.

1. **Real:** does it hurt people in the US now?
2. **Provable:** is there public data good enough to test it?
3. **Fixable:** can a named office change it?
4. **Same money:** can it get better without a new budget?

These are **leads, not findings**. Numbers here were read in the original source unless marked *not checked*.

| Idea | Real | Provable | Fixable | Same money | Where to start |
|---|---|---|---|---|---|
| **Unclaimed tax credits for workers.** The IRS estimates [about 18% of eligible workers](https://www.irs.gov/tax-professionals/eitc-central/eitc-participation-rate-by-state) did not get the Earned Income Tax Credit in 2023. **Now [Audit 5](../audits/05-worker-credit/README.md)**, ready to send | Yes | Yes, by state | Yes, IRS and states | Yes | IRS participation table |
| **Health coverage lost to paperwork.** Some states drop far more people over missing forms than others | Yes | Yes, monthly by state | Yes, state Medicaid offices | Mostly | CMS monthly snapshots (*not checked*, the site blocked our download) |
| **Rural wells going dry.** Groundwater is dropping under farms and small towns in parts of the country | Yes | Yes, well by well | Partly, states and local water districts | Partly | USGS groundwater levels (*not checked*) |
| **Farm help against farm failures.** Does federal farm money reach the farms at risk of closing? | Yes | Yes, by county | Yes, USDA and Congress | Yes | USDA payments and farm bankruptcy filings (*not checked*) |
| **Abandoned oil and gas wells.** They leak near homes, and Congress already funded plugging | Yes | Yes, by well | Yes, Interior and states | Yes | Interior's orphaned well data. The federal file of plugged wells we opened has no cost column, so price per well must come from state records |
| **Power grid: spending against outages.** Are we paying more for the same reliability? **Now [Audit 7](../audits/07-power-grid/README.md)**, a draft | Yes | Partly. The records show both rose at seven utilities. They do not show waste or a cause | Yes, state utility commissions | Yes | The audit. The older [first test](power-grid.md) asked a different question |
| **Homes without working plumbing** | Yes | Yes, Census | Yes, USDA and states | Partly | Census housing survey |
| **Computing power for public work.** Who has access to it, and what does it do to local bills? | Yes | Partly | Unclear | Unclear | Goes with the grid audit |
| **Keeping older cars running.** In most of the US, a broken car can cost someone their job | Yes | Weak: we found no good public repair price data | Partly, Congress and states | Yes | Repair access bills in Congress (*not checked*) |
| **Arctic ice, shipping and oil** | Yes | Yes | No single owner | No | Too big for one audit |

## Two honest trade-offs

**Older cars.** Repairing a car costs less than replacing it and creates local repair jobs. Older cars can also pollute more. An audit has to count both sides.

**Data centers.** They bring jobs and tax money, and they can push up power costs. Anthropic has [promised to cover](https://www.anthropic.com/news/covering-electricity-price-increases) some of those costs for its own. Any audit here should check that promise as strictly as anyone else's.
