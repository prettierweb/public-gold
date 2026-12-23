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

- [ ] `README.md`, the 77% line. Say "of the follow-up scores in our sample." It is 520 out of 672.
- [ ] `README.md`, "What you can do." The 60 days is how long papers must be kept for residents to read, not how long a notice stays up. Check it against [the rule, 24 CFR 5.711](https://www.ecfr.gov/current/title-24/section-5.711).
- [ ] `README.md`, "no new spending." We have no estimate. Say the extra cost is unknown and probably small, or find a number.
- [ ] `why-active.md`. The 166 contracts past their end date are part of the 23,689 active ones. Make sure no line reads as if they are a separate group.
- [ ] `public-reports.md`, "1,296 reports from 95 agencies." Save a dated copy of that count, or drop the numbers and keep "HUD was not one of them."
- [ ] `public-reports.md`. The two reports a year have their own clock: the first is due within 30 days of the law, the second within 180 days of the first. Do not state a fixed date for the second.

## Needs a person

- [ ] Open the [Senate's 2027 draft, page 236](https://www.appropriations.senate.gov/wp-content/uploads/media/doc/thudfy2027.pdf#page=236). Does it keep the report, add scores of 60 to 69, and say nothing about making it public? A screenshot is enough. The site refuses our tools.
- [ ] Someone who works in housing reads the audit before the letter goes to any office.
- [ ] The [letter](../../outreach/hud-failed-inspections.md) says "I looked up." Before it goes out, Kani should have opened the main sources, or it should say who did the looking.

## Dates

- **January 2027:** does HUD's new file still call South Park Village "active"? Its contract ends for good on December 31, 2026.
- **March 19, 2027:** the temporary housing budget runs out.
