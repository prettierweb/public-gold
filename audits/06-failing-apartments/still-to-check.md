# Failing apartments: what is left to check

On December 23, 2026 OpenAI's GPT-6.3 Astra tried to break this audit. The big mistakes it found are fixed and logged in [CORRECTIONS.md](../../CORRECTIONS.md). These smaller points are left.

**These are one AI reviewer's notes, not findings.** Open the original before changing anything. Some may turn out wrong. Do a few at a time, and cross each one off here with what you found.

## Building by building

These lines are written in `scripts/housing_02_lookups.py` and `lookups.json`. Change them there and rerun, not in `lookups.md`.

- [x] ~~**Cloverleaf, Kansas City.**~~ Done December 23. The site does say both, but also "First homes available Fall & Winter 2026" and asks people to join a waitlist. [City permits](https://data.kcmo.org/resource/w8jz-wjgn.json?main_parcel_number=74967) show five of 17 buildings under renovation permits, none marked finished. A blind second look agreed: no sign anyone lives there, and no record that says so either way.
- [x] ~~**South Park Village, Laurel.**~~ Done December 23. It now says the mayor thought so in January 2026. We found no city, court or HUD record.
- [x] ~~**Bry Mard, Pittsburgh.**~~ Done December 23. The December 9, 2025 date now sits next to the claim. City notes since then do not say if it is still vacant.
- [x] ~~**Shirley Bridge, Seattle.**~~ Done December 23. True. HUD's file says PRAC/811. The page now says so.
- [x] ~~**Stuyvesant, Kingston.**~~ Done December 23, another way. The board book still refuses our tool, so we did not read it. The [governor's office](https://governor.ny.gov/news/governor-hochul-announces-start-construction-112-million-kingston-housing-authority) says the same thing: 120 homes, finished in 2025. The page now says the contract covers 48. A blind second look agreed, and found roof work scheduled for November 2026.
- [ ] **All of them.** Look for a HUD notice, a city order or a court record to replace each news story. Our own rule says news is a lead, not the source. **Started December 23:** three searches each for six of the emptied buildings. Only Timberlee had a real one, [city committee minutes](https://cot-wp-uploads.s3.us-east-1.amazonaws.com/wp-content/uploads/citycouncil/PublicHealth/03-19-2025+Public+Health+and+Safety+Committee+Agenda.pdf). Nothing useful for Serenity, South Park Village, Elm Terrace, Victory Square or Villa West. We did not search court dockets or deeds. The other 19 have not been tried.

## Wording on the pages

All six done December 23, against the originals.

- [x] ~~The 77% line.~~ Now gives the count: 531 of 685 follow-up scores, or 78%, after the December 24 correction.
- [x] ~~The 60 days.~~ Read in the rule, 24 CFR 5.711(h). It is how long the papers are kept, not the notice. The page now says so.
- [x] ~~"No new spending."~~ Taken out. We have no estimate, and the page says that.
- [x] ~~The 166 contracts.~~ Now says they are included in the 23,689.
- [x] ~~"1,296 reports from 95 agencies."~~ Numbers dropped. HUD was not on the site's agency list when we looked again.
- [x] ~~The two report dates.~~ The page now explains the clock and gives no fixed date for the second.

## Needs a person

- [x] ~~Open the [Senate's 2027 draft, page 236](https://www.appropriations.senate.gov/wp-content/uploads/media/doc/thudfy2027.pdf#page=236).~~ Done December 23, from a screenshot. It keeps the report, adds scores of 60 to 69, and that part says nothing about making it public. We read pages 236 and 237 only.
- [ ] Someone who works in housing reads the audit before the letter goes to any office.
- [ ] The [letter](../../outreach/hud-failed-inspections.md) says "I looked up." Before it goes out, Kani should have opened the main sources, or it should say who did the looking.

## Could we just ask HUD for a copy?

Checked December 23, 2026, one look. Nothing has been filed. A person decides.

- **No public copy found,** for any year from 2014 on. That does not mean there is none. HUD's [records reading room](https://hud.secureocp.com/app/ReadingRoom.aspx) opened but was not searched. Do that first.
- **Seven reports are known to exist.** The [inspector general, 2024, page 14](https://www.oversight.gov/sites/default/files/documents/reports/2024-02/2024-CH-0001.pdf) lists the ones HUD sent. A request can name them.
- **How:** [in writing, to HUD](https://www.hud.gov/foia). It asks for a name, phone, mailing address and email. HUD says requests are "releasable to the public," and its logs show names. It says it holds back home addresses and phone numbers.
- **Cost:** [free if the fee is $25 or less](https://www.hud.gov/foia/feeswaivers).
- **Time:** the rule says [20 working days](https://www.law.cornell.edu/cfr/text/24/15.103). In 2025 the middle time at HUD headquarters was 185 days for complex requests that got records ([HUD's yearly report, table VII.B](https://www.hud.gov/sites/default/files/hudclips/documents/HUD-FY25-FOIA.docx)).

Recheck the quotes: `python scripts/audit_tools.py links audits/06-failing-apartments/records-request.json`

## Dates

- **January 2027:** does HUD's new file still call South Park Village "active"? Its contract ends for good on December 31, 2026.
- **March 19, 2027:** the temporary housing budget runs out.
