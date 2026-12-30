**Archived December 30, 2026. Do not work from this page.** It was the plan for the power grid audit, written before any of the work. [Audit 7](../audits/07-power-grid/README.md) replaced it, and that page has what we found, its limits and its sources.

# Next: is the power grid getting better for the money? (plan only, no findings)

**The question.** For each large US utility, 2013 to the newest year: as spending on wires went up, did customers lose power for fewer minutes, with and without major storms? Then: how long do new power plants wait to connect, and where?

**Datasets**
1. Outage minutes per customer (SAIDI) and interruptions (SAIFI), with and without major event days: EIA Form 861 reliability file. EIA's site refused our automated request, so use the public PUDL copy (`core_eia861__yearly_reliability`) and cite it as a copy.
2. Transmission and distribution spending, new plant and upkeep: FERC Form 1, also in PUDL. It covers major investor-owned utilities only.
3. Customers and sales: EIA-861.
4. Interconnection queue: Berkeley Lab, "Queued Up: 2026 Edition", data through 2025, copy on eScholarship.
5. Storm exposure: NOAA Storm Events, to compare like with like.

**Method.** Match utilities by EIA and FERC ID. Put spending in constant dollars per customer. Compare each utility with itself over time, with outages one to five years later. Report medians and the full spread.

**Data centers.** The Berkeley Lab queue lists power plants, not big new customers, so it cannot show data center demand. Look for utility large-load filings and rate cases. Ask one question of every large customer, Anthropic's data centers included: who pays for the new wires, that customer or everyone? Name companies only from filings. Disclose that an Anthropic model did this work.

**What would make it fail**
- Outage counting methods differ (IEEE or not) or change midway.
- Spending rises because storms hit, so money looks useless when it is repair.
- Mergers break the ID match for too many utilities.
- Public power and co-ops, missing from Form 1, behave differently.
- No large-load filings are public in enough states.

**Stop rule.** If fewer than 60 utilities have ten clean years in both files, publish the data gap instead.

**Named office.** Decide only after the finding: a state utility commission for local wires, FERC for transmission and queues.
