# HUD must report on failing apartments twice a year. Where are the reports?

*Checked December 23, 2026. Part of a [draft audit](README.md). Looked up twice, by agents that did not see each other's answers. No outside expert has checked it.*

**Short answer:** we could not find them anywhere public, and we think we know why. A law puts most reports to Congress online for everyone. Reports that go to the committees that write the budget are left out. This one goes to exactly those committees.

## What the report is

The [US Department of Housing and Urban Development](https://www.usa.gov/agencies/u-s-department-of-housing-and-urban-development) (HUD) helps pay the rent in privately owned buildings, and inspects them. Every year, Congress's spending law tells HUD to report twice a year on the properties that failed. It has to say:

- what HUD is doing about each problem, including ending the rent help
- which properties fail again and again
- how HUD is protecting the tenants

([Public Law 119-75, HUD section 218(e), February 2026](https://www.govinfo.gov/content/pkg/PLAW-119publ75/html/PLAW-119publ75.htm))

**When it is due.** The first report is due within 30 days of the law being signed. The second is due "within 180 days of the transmittal of the first report." So the second date depends on when HUD sent the first, and we do not know that.

That is close to what a tenant, a mayor or a reporter would need. It could answer much of what [we could not find out](README.md#what-we-could-not-find-out).

## Why it is not public

- **There is a public website for these reports.** A 2022 law made one, so people can get reports to Congress "in one place." It is [GovInfo's Congressionally Mandated Reports](https://www.govinfo.gov/app/collection/cmr).
- **The law has an exception.** It does not cover a report that has to go to certain committees. The Appropriations Committees, which write the spending bills, are on that list. ([Access to Congressionally Mandated Reports Act, section 7242](https://www.law.cornell.edu/uscode/text/44/chapter-41)) The White House told agencies the same thing: those reports "are not required to be submitted." ([Guidance to agencies, June 2023](https://www.whitehouse.gov/wp-content/uploads/2023/06/M-23-17-Access-to-Congressionally-Mandated-Reports-Act-Implementation-Guidance.pdf))
- **This report goes to those committees.** The 2026 law sends it "to the Senate and House Committees on Appropriations."
- **We saw nothing from HUD there.** HUD was not on the [site's list of agencies](https://www.govinfo.gov/app/collection/cmr) when we looked on December 23, 2026. The same page says reports that go to the Appropriations Committees are left out.

So we are not saying HUD broke that law. By our reading, the law does not ask for this report to be public.

**HUD could not document submission of 11 of 18 reports reviewed.** That is from HUD's inspector general in 2024, who wrote that HUD "could not support that it submitted 11." The other 7 were late, by 67 to 287 days. ([Report 2024-CH-0001, page 14](https://www.oversight.gov/sites/default/files/documents/reports/2024-02/2024-CH-0001.pdf))

## Other agencies already do this

The same 2026 law has two sections that tell agencies to put their reports online:

- **Defense, section 8085:** "post on the public website of that agency any report required to be submitted by the Congress." The head of the agency first has to decide that posting it "shall serve the national interest."
- **State Department and foreign aid:** any report the act requires "shall be posted on the public website of such agency not later than 45 days following the receipt of such report by Congress."

Both leave out things like national security. We found no general line like that in the part that covers HUD. But that same part tells HUD to make a different yearly report to these same committees, on building more housing, "publicly available." So Congress already does this for HUD when it wants to.

## What a fix could look like

This is an idea, not a recommendation yet.

1. **HUD could post its latest finished report now,** with the list of properties that goes with it. We found nothing that stops it, but we have not asked. Names and scores of failing buildings are already public in [HUD's score file](https://www.hud.gov/stat/mfh/inspection-scores).
2. **Congress could add one line,** like the ones it already uses. The bills below have wording for it.

3. **A committee could ask for it in the open.** A housing law from July 2026 makes HUD's secretary testify every year on "the physical condition of all public housing and other housing assisted by the Department." That is a public moment to ask where the report is. ([Public Law 119-101, section 701](https://www.govinfo.gov/content/pkg/PLAW-119publ101/html/PLAW-119publ101.htm))

**Timing.** The housing budget for 2027 is not finished. HUD is running on a temporary law [until March 19, 2027](https://www.govinfo.gov/content/pkg/BILLS-119hr1520enr/html/BILLS-119hr1520enr.htm). The [House bill from June 2026](https://www.govinfo.gov/content/pkg/BILLS-119hr9170rh/html/BILLS-119hr9170rh.htm) keeps the report and does not say to make it public. The [Senate's draft, dated November 16, 2026, pages 236 and 237](https://www.appropriations.senate.gov/wp-content/uploads/media/doc/thudfy2027.pdf#page=236), keeps the report too. It adds properties with "substandard inspection scores of 60 to and including 69." That part does not say to make it public. The Senate's site refuses our tools, so a person opened it and we read the screenshot on December 23, 2026. A new Congress starts in January, so these would have to be brought back.

Recheck every quote: `python scripts/audit_tools.py links audits/06-failing-apartments/public-reports.json`

## Who asked before us

**This is not a new idea.** Lawmakers from both parties have tried to make this kind of report public. We found four bills. We found no version of any of them that got past being introduced.

| Year | Bill | Who introduced it | What it asked for |
|---|---|---|---|
| 2017 | [S. 160](https://www.govinfo.gov/content/pkg/BILLS-115s160is/html/BILLS-115s160is.htm) | Senator Rubio, a Florida Republican | nearly this same report, public, four times a year |
| 2019 | [H.R. 3745](https://www.govinfo.gov/content/pkg/BILLS-116hr3745ih/html/BILLS-116hr3745ih.htm) | Representative Lawson, a Florida Democrat | the same, with details for each building |
| 2022 | [H.R. 8476](https://www.govinfo.gov/content/pkg/BILLS-117hr8476ih/html/BILLS-117hr8476ih.htm) | Representative Ocasio-Cortez, a New York Democrat | a similar public report each year, and a database anyone can search |
| 2023 | [S. 554](https://www.govinfo.gov/content/pkg/BILLS-118s554is/html/BILLS-118s554is.htm) | Senators Rubio and Scott, Florida Republicans | the same as 2017, plus the owner and score for each building |

- **Tenants asked too.** The president of the National Alliance of HUD Tenants urged Congress to pass the 2019 House bill. ([Testimony, November 20, 2019](https://democrats-financialservices.house.gov/uploadedfiles/hhrg-116-ba04-wstate-collinsg-20191120.pdf))
- **Reporters asked for the reports.** In 2018 NBC News asked HUD for them. HUD said it could not provide any from before November 2017 "because it had never compiled them." ([NBC News, November 14, 2018](https://www.nbcnews.com/politics/white-house/under-ben-carson-more-families-live-hud-housing-fails-health-n935421))
- **HUD's inspector general** pushed for the reports to be on time and correct, in the 2024 report above.
- **Streetlight,** a nonprofit newsroom, used HUD's data in 2023 to show [thousands of late inspections](https://streetlightnews.org/hud-inspections-oversight/) and [some buildings not inspected in ten years or more](https://streetlightnews.org/hud-inspections-millennia/).

**What we do not know:** why those bills stopped. They also asked for bigger changes, so the public report may not be the part that stalled.

## The best case against it

- **A lot is public already.** Anyone can download the scores. Tenants and the local government are supposed to get a copy of each default notice. The new part would be what HUD is doing about it, and which buildings fail again and again.
- **The reports have had mistakes.** The inspector general checked 50 properties and found 5 were not reported correctly. A public list with errors or old news could hurt a new owner or shame the people who live there. It would need a date, and a way to correct it.
- **Some of it may need to stay private,** like an open case against an owner.

## How this could be wrong

- **The reports may be online somewhere we did not look.** We searched the web, tried HUD's site and checked GovInfo.
- **Anyone can ask HUD for a copy** under the public records law, the Freedom of Information Act. A copy may already sit in HUD's records library, which we did not search. We have not asked.
- **A bill in the current Congress may already propose this.** We searched the bills on GovInfo and found none, but a search can miss one.
- **We do not know if HUD sent this year's reports.** Not finding them does not mean they were not sent.
- **We are not lawyers.** The exception sits under a heading about national security. Someone could argue it was never meant for housing. The words themselves do not say that.
- **We have read only two pages of the Senate's 2027 draft.** A line about making reports public could sit somewhere else in it, or in the report that goes with it.
- **We do not know HUD's reason.** The exception explains why this report does not have to go online. It does not tell us why HUD has not posted it.
- **The report may be thin.** We have never seen one. The law can be read as covering only the last 36 months, so it could leave out the oldest cases. Making it public would not fix a building by itself.
