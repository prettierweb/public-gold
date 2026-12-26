# Audit 7: Seven utilities added more to the local grid while outage minutes rose

**Status: draft. Do not rely on it yet.** No outside expert has checked this, and nothing has been sent. It names real companies, and records can be out of date or wrong. [What draft means](../../STANDARDS.md#draft-or-ready) · [Mistakes so far](../../CORRECTIONS.md)

**Expert check needed:** If you engineer or plan a utility's local network, or work on a state utility commission's staff: what is the fairest way to compare new local equipment with outage minutes, and how many years should the benefit take to show? Send notes privately by X direct message to [@prettierweb](https://x.com/prettierweb), or publicly in a [GitHub issue](https://github.com/prettierweb/public-gold/issues). Please name no individuals and send no confidential files.

## The short version

Private power companies report two things to the federal government every year: what they added to their local wires and equipment, and how many minutes the average customer went without power.

At seven utilities, the yearly value of what was added per customer rose **86% to 241%** after inflation. Average outage minutes rose **41% to 125%**, even after leaving out the days with the most severe interruptions. At each of the seven, every year from 2022 through 2025 was worse than any year from 2013 through 2016. `PROVEN`

One large utility, Commonwealth Edison (ComEd) in Illinois, went the other way. Outage minutes fell 46%. What it added per customer was 4.0% lower after consumer prices, 2.2% lower after economy-wide prices, and 30.9% lower if everything bought is priced like a power transformer. `PROVEN`

**What this does not show.** It does not show that the money was wasted, that spending caused outages, or what happened to anyone's bill. `UNKNOWN` These are eight chosen examples, not a national trend.

It does support a fair question: *which of the projects you are asking customers to pay for should cut outages, by how much, and by when?* State regulators in Oregon and New Mexico are deciding such requests in 2027.

## What changed for a customer

Each pair is a four-year average, 2013 to 2016 and then 2022 to 2025. Dollars are the value of local wires and equipment put into service, per customer per year, in 2025 dollars. Minutes are the yearly time without power per customer, leaving out "major event days," the days with unusually severe interruptions. Ordinary bad weather still counts.

| Utility | Dollars before and after | Change | Minutes before and after | Change |
|---|---:|---:|---:|---:|
| AES Indiana | $166 to $567 | +241.4% | 53.9 to 90.6 | +68.3% |
| Entergy Texas | $269 to $744 | +176.1% | 175.3 to 319.9 | +82.5% |
| Pacific Gas and Electric (PG&E), California | $362 to $877 | +142.4% | 110.6 to 248.8 | +125.0% |
| Public Service Company of New Mexico (PNM) | $165 to $396 | +139.9% | 77.05 to 108.615 | +41.0% |
| Portland General Electric, Oregon | $240 to $551 | +129.8% | 81.8 to 115.5 | +41.3% |
| Entergy Mississippi | $288 to $621 | +115.2% | 196.9 to 341.1 | +73.2% |
| Nevada Power | $152 to $283 | +86.3% | 37.3 to 52.8 | +41.7% |
| ComEd, Illinois | $405 to $389 | -4.0% | 67.8 to 36.6 | -46.0% |

**Portland's figure includes batteries.** Without them its increase is +108.9%, not +129.8%. [Details below](#how-this-could-be-wrong).

Percentages use unrounded averages. Every year for all eight is in [findings.json](findings.json).

**What the minutes mean.** Portland's increase is about 34 minutes per customer. Across 1,000 customers with the average experience, that is roughly 560 more hours without power in a year. Some homes lost far more and some lost none.

## How unusual are these seven?

We compared 103 utilities with enough years of data. 74 of them serve more than 100,000 customers and report in a way that stays comparable over time. `PROVEN`

- Outage minutes rose at 43 of the 74 and fell at 31. The middle change was +2.8%.
- The value added per customer rose about 62% at the middle utility.
- 27 of the 74 raised it by more than 80%. Minutes rose at 20 of those 27 and **fell at seven**. So adding much more does not have to go with more minutes.
- The seven in the table are the only ones of the 74 that added over 80% more and had a rise in minutes that still stands out after adjusting for having tested many utilities at once. We described the group this way after seeing the results. It was not a rule set in advance.
- One more utility, Jersey Central Power & Light, passes the same outage test, with minutes up 79.8%. Its dollars rose only 17.9%, so it is not in the table.

All 103 are in [grid_utilities.csv](../../data/clean/grid_utilities.csv).

## How we counted

**Minutes.** The [US Energy Information Administration's Form 861](https://web.archive.org/web/2026/https://www.eia.gov/electricity/data/eia861/) collects outage reports from utilities. We used the [standard yearly average](https://data.catalyst.coop/pudl/core_eia861__yearly_reliability), called SAIDI: all the minutes customers lost, divided by all customers. It can rise because outages got longer, more frequent, or both.

**Dollars.** Large private utilities file [Form 1, Schedule 204](https://data.catalyst.coop/pudl/core_ferc1__yearly_plant_in_service_sched204) with the Federal Energy Regulatory Commission. It lists the value of equipment put into service. We used the total for local distribution and took out bookkeeping entries for the future cost of retiring equipment. This covers growth, replacement, safety work and storm rebuilding. It leaves out day-to-day operating costs. It is not cash paid that year, and it is not a bill.

Both come from the public copy kept by [Catalyst Cooperative](https://docs.catalyst.coop/pudl/en/latest/). Our first pass also read the agency's own 13 yearly workbooks, and all 2,190 outage entries agreed with that copy.

**Inflation.** We used the [Consumer Price Index](https://web.archive.org/web/2026/https://fred.stlouisfed.org/series/CPIAUCSL). October 2025 is blank in that series, so 2025 is the average of 11 months. No index matches what each utility bought, so we tried others:

| Price index | Range of the seven increases |
|---|---|
| Consumer prices (used above) | 86.3% to 241.4% |
| [Economy-wide prices](https://web.archive.org/web/2026/https://fred.stlouisfed.org/series/GDPDEF) | 89.7% to 247.7% |
| [Goods used in construction](https://web.archive.org/web/2026/https://fred.stlouisfed.org/series/WPUIP2310001) | 59.9% to 193.5% |
| [Power transformers](https://web.archive.org/web/2026/https://fred.stlouisfed.org/series/PCU335311335311), as if everything bought were a transformer | 34.5% to 146.6% |

**Who was left out of the 74.** 11 utilities averaged 100,000 customers or fewer. 18 more had a problem over time: nine changed counting standards, four changed which states they report, five had a customer count that moved more than 30%, and one had no sales customer count to compare with. One utility had two of these problems.

## How this could be wrong

**The best case for the utilities.** An old network needs work, and the work can keep things from getting even worse. A project can take years to pay off. Growth adds equipment without improving anyone's service. We cannot see what would have happened without the spending. `UNKNOWN`

**Time to pay off.** A [Berkeley Lab study of 203 US utilities](https://www.osti.gov/biblio/1766491) found that spending in the same year went with worse reliability, and that spending over the three years before went with better reliability. We read only its summary. So we looked at the years in between:

- Six of our seven had already raised what they added by 2019 to 2021, by 39.8% to 135.9% over 2013 to 2016. Every year from 2022 through 2025 still had more outage minutes than any year from 2013 through 2016. `PROVEN`
- New Mexico's PNM is the exception. It was only 5.0% higher in 2019 to 2021, so most of its increase is recent. `PROVEN` This objection fits PNM best.

That does not show the earlier work failed. Some projects take longer than this to help. `UNKNOWN`

**Portland's batteries.** $184.2 million of what Portland General Electric added in 2024 is labeled energy storage equipment in the public copy of its federal filing. We read that as batteries. Batteries can help the whole power system without cutting outages on local wires. Leaving out all storage, its yearly average goes from $240 to $501 per customer, up **108.9%** instead of 129.8%. That is still more than double. `PROVEN` in that copy. Nobody here has opened Portland's original filing. Until December 26, 2026, this page did not mention the batteries.

**Storms.** Leaving a severe day out of the outage count does not take the cost of rebuilding out of the accounts.

**Better counting.** Utilities that install automatic outage detection can report more minutes because they now see more. We cannot rule this out for any of the seven. `UNKNOWN`

**PG&E and wildfire safety.** More minutes is not always worse. California utilities can [shut off power on purpose to prevent catastrophic wildfires](https://www.cpuc.ca.gov/psps). Separately, PG&E uses fast safety settings that cut power within a tenth of a second when something hits a line. The state regulator says PG&E reports that they significantly reduced wildfire ignitions, and that they also [increased the frequency and duration of unplanned outages](https://www.cpuc.ca.gov/-/media/cpuc-website/divisions/news-and-outreach/documents/fact-sheets/epss-fact-sheet.pdf). We cannot say how much of PG&E's increase comes from either one, or whether every planned shutoff is in this count. `UNKNOWN`

**A percentage can mislead.** Nevada Power started near 37 minutes, and its later average is still under an hour. AES Indiana peaked at about 112 minutes in 2022 and was down to 76 in 2025. Entergy Mississippi ended at 410 in 2025, its highest year here.

**ComEd is not a model to copy from this table.** It started from the highest spending of the eight, so earlier work may still be paying off. `UNKNOWN` Any story about Illinois also has to include this: on July 17, 2020, the [US Department of Justice announced](https://web.archive.org/web/2026/https://www.justice.gov/usao-ndil/pr/commonwealth-edison-agrees-pay-200-million-resolve-federal-criminal-investigation) a deferred prosecution agreement with ComEd, and the court [dismissed the charge in 2023](https://web.archive.org/web/2024/https://www.sec.gov/files/litigation/admin/2023/33-11248.pdf) (paragraph 26). ComEd admitted conduct in a bribery investigation and agreed to pay $200 million. It met the terms. Outage numbers say nothing about that conduct or about whether Illinois policy was good.

**Could it be chance?** A single bad year does not explain it, because the two periods do not overlap at any of the seven. The trends also hold after adjusting for testing 103 utilities. But years in a row can share weather and reporting changes, so this shows a direction and not a cause. `LIKELY`

## Where this can inform a question in 2027

Schedules as of December 24, 2026. `PROVEN` as scheduled. Check for changes before acting. Comments are usually public, so leave out account numbers and private details.

| State and case | Dates | Status here |
|---|---|---|
| **Oregon**, Portland General Electric, [UE 473](https://web.archive.org/web/20261222053540/https://edocs.puc.state.or.us/efdocs/HCG/ue473hcg349410029.pdf) | Comments received by **February 15, 2027** are summarized in staff's rebuttal testimony. Later ones are posted and reviewed. A decision is [expected in June](https://www.oregon.gov/puc/news-events/Documents/PR-202628.pdf) | [Draft comment, not sent](../../outreach/oregon-ue473-pge.md) |
| **New Mexico**, PNM, [26-0000205](https://www.prc.nm.gov/wp-content/uploads/2026/12/Procedural-Order-2.pdf) | **March 12, 2027** is the deadline to ask to become a party. The evidentiary hearing runs **May 10 to 21**. People not tied to a party can comment separately. No fixed cutoff, and early is encouraged | [Draft comment, not sent](../../outreach/new-mexico-26-0000205-pnm.md) |
| **Colorado**, a rulemaking on planning local grids, [26R-0295E](https://www.dora.state.co.us/pls/efi/EFI_Search_UI.Show_Decision?p_dec=33244&p_session_id=) | Online public comment hearing **February 4, 2027**, 11:00 a.m. Registration required. The requested dates for written comments have passed | No draft. No Colorado utility is in our eight. Item 7 of the order prints 25R-0295E, so confirm the number before writing |

**California, PG&E, A.25-05-009: exact dates `UNKNOWN`.** The [July 2025 schedule](https://web.archive.org/web/2026/https://docs.cpuc.ca.gov/PublishedDocs/Efile/G000/M575/K112/575112973.PDF) put the proposed decision in March 2027 and the final one in May. The regulator's [current case page](https://www.cpuc.ca.gov/industries-and-topics/electrical-energy/electric-rates/general-rate-case/pacific-gas-and-electric-grc-proceedings) now says the second quarter for the proposal. The public gets 30 days to comment once it is out. Do not work out a deadline from a forecast.

**Mississippi and Texas: dropped.** We found no 2027 public comment window that we could prove in either state. That does not mean there is none.

## The map

[utility_grid_data.geojson](utility_grid_data.geojson) has one point for each of the 103 utilities. **Each point is only the middle of a state**, the Census interior point of the first state listed for that utility. They are not service areas, offices or outage locations, and utilities in the same state sit on top of each other. Before showing it, filter to `reviewed` and keep the location note.

## How it was checked

1. **First pass,** Claude Opus 5.6: screened all 103 utilities.
2. **Second pass,** Claude Opus 5.6 with its own code: it did not see the first answer, but it was given the eight names. It used the same federal records. So it repeats these comparisons. It is not an independent discovery of the same seven.
3. **Third pass,** OpenAI's GPT-6.3 Astra, told to break it: it agreed on all eight, explained every difference between the first two, and cut wording that went too far.
4. **Quotes:** 68 on 26 pages. On December 24 a script found 65 on the live pages and again in saved copies. A rerun that evening found 61, because the Internet Archive did not answer for two pages. No run found a page that was missing its quote. The other three are on two California documents whose site timed out for us. Only GPT-6.3 Astra has read those. They are marked in [findings.json](findings.json).

**Added December 26:** the battery figures and the 2019 to 2021 figures came after those three passes. Our script works them out from the same federal records. They have not had a blind second look.

**Before anything is sent, a person should:** open Portland's original 2024 federal filing to confirm the battery line, read both draft comments against the linked orders, look at the New Mexico, Portland and Nevada years where retirement entries change the dollar figure, and open the two California documents by hand.

## Run it yourself

```
python scripts/run_all.py grid
```

It works offline from two small tables, [grid_yearly.csv](../../data/clean/grid_yearly.csv) and [grid_prices.csv](../../data/clean/grid_prices.csv), and stops if a number in the table above, the map, the findings file or the draft comments does not match. `python scripts/grid_01_analyze.py --pudl` first rebuilds those two tables from the original files listed in [sources.csv](sources.csv).

This audit grew out of [an earlier lead](../../leads/power-grid.md), which used a looser filter and did not adjust for inflation. Its numbers are not the same as these.
