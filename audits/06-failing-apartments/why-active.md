# The building is empty. Why does HUD's file still say "Active"?

*Checked December 23, 2026. Part of a [draft audit](README.md). No outside expert has checked it.*

**Short answer:** "Active" most likely means the contract is still legally open. It does not mean anyone lives there, or that the government is still paying. A delay like this can be normal, and even good for tenants. We could not find out why it has lasted about two years at some buildings.

**Who is who.** The [US Department of Housing and Urban Development](https://www.usa.gov/agencies/u-s-department-of-housing-and-urban-development) (HUD) signs a contract with a building's owner. Tenants pay part of the rent and HUD pays the owner the rest. HUD publishes [a list of these contracts](https://www.hud.gov/hud-partners/multifamily-assist-section8-database). [Eight buildings on it](lookups.md) were reported empty, emptied or told to empty, and are still marked "Active."

## The good reasons a contract stays open

- **HUD's steps put tenants first.** When HUD will not renew a contract over failed inspections, its guidebook says to "Terminate the contract after vouchers have been issued to eligible residents." A voucher is rent help a family can take to another home. ([HUD Section 8 Renewal Guidebook, March 2023, chapter 13](https://www.hud.gov/sites/default/files/Housing/documents/Section-8-Renewal-Guidebook.pdf))
- **The law leans toward keeping contracts.** Congress told HUD to make sure these contracts "remain in effect," while letting it stop payments and help tenants move when a building is dangerous. ([Public Law 119-75, HUD section 218(d), February 2026](https://www.govinfo.gov/content/pkg/PLAW-119publ75/html/PLAW-119publ75.htm))
- **The help can move to another building.** The same section lets HUD "transfer the existing section 8 contract to another project." HUD may be holding some contracts open for that. We found no such move for any of the eight.
- **Some buildings are being repaired.** Pittsburgh's redevelopment agency backed repairs at Bry Mard in 2024 partly to keep its HUD contract. ([Urban Redevelopment Authority, June 13, 2024, page 25](https://www.ura.org/media/W1siZiIsIjIwMjQvMDYvMTEvMm1ybGdmOWJicl9KVU5FXzIwMjRfVVJBX1JFR1VMQVJfQk9BUkRfTUVFVElOR19BR0VOREEucGRmIl1d/JUNE%202024%20URA%20REGULAR%20BOARD%20MEETING%20AGENDA.pdf))
- **The list was not made for this.** HUD built it to track contracts that are about to run out, and says it "does not purport to be complete."

## What those reasons do not explain

- **Two contracts were reported as ended long ago.** Elm Terrace in Oklahoma, effective December 1, 2024 ([Oklahoma Watch, December 13, 2024](https://oklahomawatch.org/2024/12/13/hud-ends-section-8-at-duncan-apartments-residents-told-to-leave/)). Serenity Towers in Memphis, by March 2025 ([WREG on Yahoo, March 14, 2025](https://www.yahoo.com/news/serenity-towers-seniors-move-receive-204339718.html)). Reporters may have written "ended" when only the payments stopped. We have not seen HUD's own notices.
- **One building has new owners with other plans.** Local TV reported that Cloverleaf in Kansas City "will not be HUD-designated housing." ([KSHB TV, June 24, 2026](https://www.kshb.com/news/local-news/missouri/kansas-city/new-local-owners-plan-to-transform-former-cloverleaf-apartments-in-south-kansas-city))
- **The dates keep running.** For seven of the eight, the file shows a current term that ends in 2027. We do not know if a person renewed them or a computer rolls them forward.
- **There is a "Suspended" label, and none of the eight has it.** Six contracts in the whole file do.

## What we counted

HUD's file dated December 1, 2026 has 24,326 contracts: 23,689 Active, 605 Expired, 22 Pending, 6 Suspended, 3 Terminated and 1 Executed. Included in those 23,689 Active ones are 166 that are past the final end date the file itself gives. We do not know why.

| Building | Contract | Homes | Current term ends | Final end date |
|---|---|---|---|---|
| Serenity Towers, Memphis TN | TN40L000009 | 216 | Sep 29, 2027 | Sep 30, 2042 |
| Cloverleaf, Kansas City MO | MO16M000066 | 201 | Jun 30, 2027 | Jun 30, 2033 |
| Timberlee, Topeka KS | KS16E000001 | 101 | Jul 31, 2027 | Jul 31, 2029 |
| South Park Village, Laurel MS | MS26E000003 | 100 | **Dec 31, 2026** | **Dec 31, 2026** |
| Elm Terrace, Duncan OK | OK56E000029 | 88 | Oct 31, 2027 | Oct 31, 2037 |
| Victory Square, Canton OH | OH12M000054 | 81 | Sep 30, 2027 | Sep 30, 2031 |
| Bry Mard, Pittsburgh PA | PA28L000211 | 36 | Sep 30, 2027 | Sep 30, 2039 |
| Villa West, Macon GA | GA06M000122 | 22 | Sep 30, 2027 | Sep 30, 2042 |

## How sure we are

- **LIKELY:** "Active" means legally open. HUD's own data dictionary only says it is "the current status of the subsidy contract," copied from its payment system ([April 2022, page 305](https://www.hud.gov/sites/dfiles/Housing/documents/iREMS%20Screen%20Mapping%20and%20DED%202022.pdf)). It does not define the word. We worked out the meaning from HUD's steps.
- **UNKNOWN:** whether any money is still going out, whether the rent help was moved to other buildings, and what the label should say once payments stop.
- **We do not say HUD made a mistake.** Eight buildings, picked because they scored lowest, tell us nothing about the other 23,681 contracts.
- We found no study, news story or HUD statement on this exact question. The inspector general's and the Government Accountability Office's sites refused our tools, so we may have missed one there.

Every quote here can be rechecked: `python scripts/audit_tools.py links audits/06-failing-apartments/why-active.json`. One comes up missing because the PDF runs two words together. We read that page by eye.

## The question that would settle it

> For these eight contracts: is each one still open, is HUD still paying on it, and has the rent help been moved to another building?

Someone at HUD could likely answer that from its own records. Congress already requires HUD to report twice a year on failing properties and what it is doing about them. We have not found this year's reports online.

**Next check: January 2027.** South Park Village's contract reaches its final end date on December 31, 2026, so the next file should show whether the label changes.
