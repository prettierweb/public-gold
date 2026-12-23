# HUD must report on failing apartments twice a year. Where are the reports?

*Checked December 23, 2026. Part of a [draft audit](README.md). One look so far. It still needs a blind second look, and no outside expert has checked it.*

**Short answer:** we could not find them anywhere public, and we think we know why. A law puts most reports to Congress online for everyone. Reports that go to the committees that write the budget are left out. This one goes to exactly those committees.

## What the report is

The [US Department of Housing and Urban Development](https://www.usa.gov/agencies/u-s-department-of-housing-and-urban-development) (HUD) helps pay the rent in privately owned buildings, and inspects them. Every year, Congress's spending law tells HUD to report twice a year on the properties that failed. It has to say:

- what HUD is doing about each problem, including ending the rent help
- which properties fail again and again
- how HUD is protecting the tenants

([Public Law 119-75, HUD section 218(e), February 2026](https://www.govinfo.gov/content/pkg/PLAW-119publ75/html/PLAW-119publ75.htm))

That is close to what a tenant, a mayor or a reporter would need. It could answer much of what [we could not find out](README.md#what-we-could-not-find-out).

## Why it is not public

- **There is a public website for these reports.** A 2022 law made one, so people can get reports to Congress "in one place." It is [GovInfo's Congressionally Mandated Reports](https://www.govinfo.gov/app/collection/cmr).
- **The law has an exception.** It does not cover a report that has to go to certain committees. The Appropriations Committees, which write the spending bills, are on that list. ([Access to Congressionally Mandated Reports Act, section 7242](https://www.law.cornell.edu/uscode/text/44/chapter-41))
- **This report goes to those committees.** The 2026 law sends it "to the Senate and House Committees on Appropriations."
- **HUD has nothing there at all.** On December 23, 2026 the site held 1,296 reports from 95 agencies. HUD was not one of them.

So we are not saying HUD broke that law. By our reading, the law does not ask for this report to be public.

**It has gone missing before.** In 2024 HUD's inspector general checked 18 of these reports. HUD "could not support that it submitted 11." The other 7 were late, by 67 to 287 days. ([Report 2024-CH-0001, page 14](https://www.hudoig.gov/sites/default/files/2024-02/2024-CH-0001.pdf))

## Other agencies already do this

The same 2026 law has two sections that tell agencies to put their reports online:

- **Defense, section 8085:** "post on the public website of that agency any report required to be submitted by the Congress." The head of the agency first has to decide that posting it "shall serve the national interest."
- **State Department and foreign aid:** any report the act requires "shall be posted on the public website of such agency not later than 45 days following the receipt of such report by Congress."

Both leave out things like national security. We searched the part that covers HUD and found no such line.

## What a fix could look like

This is an idea, not a recommendation yet.

1. **HUD could post the report now.** We found nothing that stops it, but we have not asked. Names and scores of failing buildings are already public in [HUD's score file](https://www.hud.gov/stat/mfh/inspection-scores).
2. **Congress could add one line,** like the ones it already uses for Defense and State.

**Timing.** The housing budget for 2027 is not finished. HUD is running on a temporary law [until March 19, 2027](https://www.govinfo.gov/content/pkg/BILLS-119hr1520enr/html/BILLS-119hr1520enr.htm). The [House draft from June 2026](https://docs.house.gov/meetings/AP/AP00/20260603/119362/BILLS-119-FC-AP-FY2027-AP00-FY27THUDFullCommitteeMark.pdf) keeps the report and does not say to make it public. A new Congress starts in January, so that draft would have to be brought back.

One quote here, from the 2024 inspector general report, cannot be rechecked by script because the site refuses it. We read it in our saved copy. Recheck the rest: `python scripts/audit_tools.py links audits/06-failing-apartments/public-reports.json`

## Who looked before us

- **HUD's inspector general,** in the 2024 report above. Its advice was about sending the reports on time and getting them right.
- **Streetlight,** a nonprofit newsroom, used HUD's data in 2023 to show [thousands of late inspections](https://streetlightnews.org/hud-inspections-oversight/) and [some buildings not inspected in ten years or more](https://streetlightnews.org/hud-inspections-millennia/).
- We did not find anyone asking for this report to be public. That may only mean we missed it.

## How this could be wrong

- **The reports may be online somewhere we did not look.** We searched the web, tried HUD's site and checked GovInfo.
- **We do not know if HUD sent this year's reports.** Not finding them does not mean they were not sent.
- **We are not lawyers.** The exception sits under a heading about national security. Someone could argue it was never meant for housing.
- **We could not open the Senate's 2027 draft.** The site refused our tools. It may already have a line like this. A person should [open it](https://www.appropriations.senate.gov/download/thudfy2027) and look at the section on failing inspection scores.
- **The report may be thin.** We have never seen one. Making it public would not fix a building by itself.
