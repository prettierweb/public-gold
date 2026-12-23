# Failing apartments: what is left to check

On December 23, 2026 OpenAI's GPT-6.3 Astra tried to break this audit. The big mistakes it found are fixed and logged in [CORRECTIONS.md](../../CORRECTIONS.md). These smaller points are left.

**These are one AI reviewer's notes, not findings.** Open the original before changing anything. Some may turn out wrong. Do a few at a time, and cross each one off here with what you found.

## Building by building

These lines are written in `scripts/housing_02_lookups.py` and `lookups.json`. Change them there and rerun, not in `lookups.md`.

- [ ] **Cloverleaf, Kansas City.** The [new owners' site](https://www.enclavesouth.com/) is said to read "Now Pre-Leasing" and "Renovated, Move-In Ready." If so, our "Empty" may be out of date. Neither line proves anyone lives there.
- [ ] **South Park Village, Laurel.** Our proof is the mayor saying "I think it's completely empty now." Say "the mayor thought it was empty in January 2026," not a flat "Empty."
- [ ] **Bry Mard, Pittsburgh.** Same care. "Still condemned & vacant" is dated December 2025. Keep the date next to the claim.
- [ ] **Shirley Bridge, Seattle.** HUD's file is said to list it under PRAC/811, a different housing program from Section 8. If so, do not call all 27 "Section 8."
- [ ] **Stuyvesant, Kingston.** Swap the news source for [New York's housing agency board book, page 161](https://hcr.ny.gov/system/files/documents/2026/05/may-13-2026-board-book-1_0.pdf#page=161). That page refused our tool on December 23, so Kani may need to open it. Make clear that 48 homes are under the contract and 120 were renovated.
- [ ] **All of them.** Look for a HUD notice, a city order or a court record to replace each news story. Our own rule says news is a lead, not the source.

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
