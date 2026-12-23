# Audit 5: The IRS can see who missed this credit. It mails them a letter.

## The short version

The Earned Income Tax Credit pays people who work for low wages. The IRS studied 2022 tax returns and found **452,000** that looked eligible but did not claim it. They missed about **$848 million**, roughly $1,900 each.

The IRS sends people like this a letter with a worksheet to sign and return. It says about 20% respond.

In 2018 the Treasury's inspector general said the tax form was missing a question the IRS needed to pay people without a letter: did you live in the US for more than half the year? **That question is on the form now**, starting with 2025 returns. So is a box that says "If you do not want to claim the EIC, check here."

**Two dates matter.** Most 2023 refunds can no longer be claimed after **April 15, 2027**. And starting with 2026 returns, anyone who skips a new form, Schedule 3-A, loses the refund part of the credit, even if they qualify.

## What we found

- **PROVEN.** 452,000 returns, $848 million, tax year 2022. This is the IRS's own count, limited to people who filed on time [1].

| Who missed it | Returns | Dollars | Average |
|---|---|---|---|
| No children | 168,000 | $46 million | $274 |
| With children | about 284,000 | $802 million | about $2,800 |

- **PROVEN.** People who fill out returns by hand miss it most. Only 57% of eligible paper filers claimed it, against 98% of people using software or a preparer [1].
- **PROVEN.** The question the inspector general asked for in 2018 was not on the 2024 form. It is on the 2025 form [2, 5, 6]. The IRS says the answer "will help the IRS determine your eligibility for certain tax benefits, including the earned income credit" [7].
- **PROVEN.** For people without children, the letter asks four things. Here is where each answer already is:

| The letter asks | Already on the 2025 return? |
|---|---|
| Did you live in the US more than half the year? | Yes, page 1 |
| Can someone claim you as a dependent? | Yes, line 12a |
| Is your Social Security number valid for work? | Not on the return. The IRS already checks numbers |
| Are you a disabled adult someone else can claim for this credit? | No. The IRS can check whether anyone did |

- **PROVEN.** The IRS has paid people without a form before. In December 2024 it sent about $2.4 billion to 1 million people who had missed a different credit. No action was needed [4].
- **PROVEN.** This is only part of the gap. Counting people who never filed, about 18% of eligible workers missed the credit in 2023 [8]. We focus on filers because the IRS already has their returns.

## If it is this obvious, why isn't it fixed?

**It was tried, and it went wrong.** Until 1993 the IRS paid this credit automatically to families who forgot it. A survey then found 45% of them were not eligible, mostly because the children were too old. The IRS switched to letters [2].

**Mistakes in this credit are already high.** The IRS estimated that 33.5% of the credit's dollars in fiscal 2023 were paid in error [3]. An office under pressure to cut wrong payments has good reason to be careful about sending more.

**What changed.** The 2025 form now asks whether each child lived with you, and whether that was in the US. The missing piece from 2018 is there. We found no public plan to use it this way.

## The fix

**Owner:** the IRS, Taxpayer Services division. No new law is needed for steps 1 and 2 (LIKELY: the IRS relied on its existing powers in December 2024).

1. **By February 2027: one last letter for 2023.** Send it to everyone flagged for 2023 who never answered. Put the April 15, 2027 deadline in the first line. The IRS counts a completed worksheet as a claim [9].
2. **Spring 2027: a small test of paying automatically.** Take 10,000 people without children from 2025 returns who said they lived in the US, cannot be claimed by someone else, did not check the "do not want" box, and were not claimed on another return. Send the money with a letter. Check 500 of them closely.
3. **Then decide with the result.** If errors are lower than for people who claim the credit themselves, use it for everyone in that group. Test families next, where most of the money is.
4. **For 2026 returns: put Schedule 3-A in the envelope.** Otherwise people who answer the letter could still be turned down for a missing form.

**Cost.** The inspector general estimated the whole letter program at about $2 million a year in 2018 [2]. The credits themselves are money the law already promises.

## Can it really get built?

**How it could make things worse, and the check**
- *Paying people who do not qualify.* They might have to pay it back. That is why the test is small, starts where the average is $274, and stops if errors run high.
- *People checking boxes wrong.* Tax software may leave the US home box blank for people who do not claim the credit. **Check:** count blanks first. If most are blank, fix the software question before testing.
- *Pushing people into an audit.* Automatic payments should not count as a claim the person made.

**How it stays lean.** One table a year: letters sent, answers, dollars paid, error rate. The inspector general asked for a goal like this in 2018 [2].

**What could stall it.** Staff time in filing season, and worry about error rates. The test answers the second one with evidence.

## How this could be wrong

- **"Looked eligible" is not "eligible."** The IRS matched records. It did not interview anyone.
- **The response rate is disputed.** The IRS told the inspector general about 20%. The 2018 report measured 48% for 2013 to 2015. Both leave most or half of the money unclaimed.
- **Silence may be an answer.** The letter tells people who do not qualify not to reply.
- **Paying people without children fixes only 5% of the dollars.** The larger share is families, where mistakes are likelier.
- **The study covers 2022.** We found no newer one.
- **Schedule 3-A** was still a draft when we read it. The rule behind it is set for publication on December 23, 2026.

## What we could not find out

- Whether the IRS already plans to use the new boxes this way.
- How many people were sent letters for 2023, 2024 or 2025.
- How often the US home box is left blank by mistake.

## Sources

Links and fingerprints: [sources.csv](sources.csv). Exact words checked: [quotes.txt](quotes.txt).

1. `gap_ty22.pdf`, tables 2, 3, 6, 7
2. `tigta_2018.pdf`
3. `tigta_2024.pdf`
4. `rrc_2024.html`
5. `f1040_2024.pdf`
6. `f1040_ty2025.pdf`
7. `i1040.pdf`, page 6
8. `part_state.html`
9. `irm21_6_3.html`, section 21.6.3.4.2.7.8

Deadline: 26 USC 6511. For returns filed on or before April 15, 2024, three years ends April 15, 2027. People who filed late may have longer.

Rebuild: `python scripts/run_all.py credit`
