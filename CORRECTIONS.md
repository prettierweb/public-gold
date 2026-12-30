# Corrections

What we got wrong, and how we found out. Entries are struck through, not deleted.
If you find a mistake, open an issue. It goes here with credit to you.

## How these were caught

Claude did this research, and Claude made these mistakes. On December 22, 2026, fresh Claude reviewers were given the files and told to break them. The main numbers survived. The claims below did not. We checked each criticism in the original documents before changing anything.

More checks followed on December 23 and 24, some by a Claude agent that had not seen our answer and some by OpenAI's GPT-6.3 Astra. The newest entries are in Audit 4: two of the seven Oklahoma water suppliers we wanted the state to help first already had the big work funded.

### How we check

- ~~Every calculated number comes from a script that fails loudly on mismatch.~~
  **Corrected 2026-12-24, found when an agent tested our own scripts.** Several scripts printed a mismatch and carried on. A failed download could be saved as an empty file. The quote checker could pass a cut-off number, a lost minus sign, a blank quote or crossed-out text. We found no published quote that was false because of it. These now stop the run, and [tests](tests/test_pipeline_invariants.py) guard them. Not every number on every page is compared by a script yet.

### Audit 1, lead pipe money

- ~~When states do not use their share, EPA hands it to others. It handed out $1.13 billion this way.~~
  **Corrected 2026-12-22, found by a reviewer.** States turned down about $652 million. The other $480 million came from fixing bad data for Florida and Texas.
- ~~The rule is the problem, and it is about one sentence long.~~
  **Corrected 2026-12-22, found by a reviewer.** The rule fixes the formula but does not say which year's pipe counts to use. EPA has also written that the law itself requires the original formula. So changing the rule may not be enough.
- ~~The main fix is to change the rule before the next round.~~
  **Corrected 2026-12-22, found by a reviewer.** 2025 and 2026 money already uses the newer counts. The rule change would mostly affect older leftovers. The fix that matters now is asking states early whether they will use their 2026 money.
- ~~Nobody broke a rule.~~
  **Corrected 2026-12-22, found by a reviewer.** We can only say we did not find that anyone did.

- ~~EPA made a mistake by using old pipe counts in December 2025.~~
  **Corrected 2026-12-22, before release.** A federal rule, 40 CFR 35.3515(a)(3), says to use the original formula. We found it while looking for reasons we were wrong. The finding is now about the rule.
- ~~Old counts moved $172 million between states.~~
  **Corrected 2026-12-22, before release.** That added the two years separately, so a state that gained in one year and lost in the other was counted twice. Net of that, it is $164 million.
- ~~EPA's formula lifts small states to 1% and splits the rest by pipe count.~~
  **Corrected 2026-12-22, before release.** That version missed Illinois by about $31 million in 2025. Every state gets 1% first, and the rest is split by how far each state is above 1%. That version matches to within about $100,000 per state on average.
- **A trap for anyone reusing these files:** copying text out of EPA's 2026 allotment PDF puts dollar amounts beside the wrong states. Illinois's $295.6 million lands next to Iowa. We read the tables by position and checked them against a second EPA table.

### Audit 2, Indiana summer food

- ~~USDA's deadline comes 139 days before the law's.~~
  **Corrected 2026-12-22, found by a reviewer.** The rule does say August 15. But we missed a USDA memo from August 2024 saying it would accept notices "by the January 1 statutory deadline" for 2025. The new version asks USDA to say the same for 2027.
- **Left out at first:** states can ask USDA to waive the August date. Iowa did. Now included.
- ~~About 1 in 5 eligible workers missed the worker credit in 2023~~ (in GAPS.md).
  **Corrected 2026-12-22.** That was an older figure. For 2023 it is about 18%, closer to 1 in 6.

**Second round, December 23, 2026.** We rechecked everything in this audit before sending the letter, and rewrote it.

- ~~Indiana should send a formal notice of intent this week.~~
  **Corrected 2026-12-23, found while rechecking.** Indiana's own page, dated December 16, says it has "formally notified" USDA. We had that page saved and did not read it closely enough. The letter would have told them to do something they say they already did.
- ~~The clearest sentence about January 1 sits on page 5 of a memo about technology grants.~~
  **Corrected 2026-12-23, found while rechecking.** USDA said it more plainly, twice, on its 2025 notice form and its 2025 forms page. We had not found them. We also had not noticed that its pages for 2026 and 2027 leave January 1 out.
- ~~USDA can answer Indiana by repeating what it already said.~~
  **Corrected 2026-12-23, found while rechecking.** That assumed USDA still accepts the January date. We do not know. The audit now asks.
- ~~About $1.0 billion did not arrive, for up to 9.7 million children.~~
  **Cut 2026-12-23.** It came from adding up state estimates that USDA says not to add. We knew that and used it anyway, with a label. It does not pass our own checks.
- ~~If January 1 counts, Indiana wrote in time.~~
  **Corrected 2026-12-23, found by a second reviewer.** USDA's 2025 form asked for two agencies and a signature for both. The public copy of Indiana's letter does not show them.
- ~~Indiana should ask USDA first.~~
  **Corrected 2026-12-23, found by a second reviewer.** With days left, asking first could use up the time. The letter now says to send a complete notice without waiting.
- ~~A notice "will not bind the State."~~
  **Corrected 2026-12-23, found by a second reviewer.** We cut the quote short. It does not bind a state if "unforeseen challenges" make running the program impossible.
- **Left out, found December 23, 2026 by a blind second look:** Indiana had already been here once. For 2025 it dropped out, changed its mind, and [asked USDA for a waiver](https://www.in.gov/doe/files/SEBT-Indiana-POM-waiver-request-March-2025.pdf) of the plan deadline. We cited Iowa's waiver request and missed Indiana's own. Now included.
- ~~Ten other states were out in 2026.~~
  **Corrected 2026-12-23, found by the same check.** Eleven. We left off Oklahoma, where the state did not run the program but five tribes did.
- **Moved:** the donated food section is now [a lead](leads/donated-food.md). It was a different question, and not finished.

### Audit 3, heating help

- ~~Delete this one sentence from the bill.~~
  **Corrected 2026-12-22, found by a reviewer.** The next sentence refers back to it, so deleting only those words would leave the law pointing at the wrong thing. Both edits are now listed.
- ~~Raising the dollar figure is a gentler version.~~
  **Corrected 2026-12-22, found by a reviewer.** It moves less money in the end, but the first year's cut for New York is the same.
- ~~Thirty states would lose something.~~
  **Corrected 2026-12-22, found by a reviewer.** Twenty-eight states and DC.

### Audit 4, Oklahoma water

- ~~43 supplier plants sit upstream of the failing towns.~~
  **Corrected 2026-12-22, found by a reviewer.** 43 suppliers. Nine of them buy their own water from someone else.
- ~~29 of the 43 have no project on the state's 2027 list.~~
  **Corrected 2026-12-22, found by a reviewer.** That is true of the main list. Three are on a separate lead pipe list, so 26 have none anywhere in the plan.
- ~~95 towns keep failing.~~
  **Corrected 2026-12-22, found by a reviewer.** All 95 failed in five or more years since 2016, but only 70 have had a new violation since the start of 2024. The target list now uses those.
- ~~Fix one plant, help nine towns.~~
  **Corrected 2026-12-22, found by a reviewer.** That promised a result we cannot prove. Some towns still fail even though their supplier's own tests improved.

- ~~Failing towns cluster behind a few shared suppliers across the country.~~
  **Corrected 2026-12-22, before release.** Our first test could not tell this apart from chance. A better question, whether towns fail when their own supplier fails, gave a clear answer. Both tests are in the audit.
- ~~Muskogee has a loan of up to $37 million for its drinking water plant.~~
  **Corrected 2026-12-22, before release.** A search summary mixed two towns together. The original document says Muskogee's loan is for its wastewater plant. This is why search summaries are never a source here.
- ~~The fix is to add points for downstream towns to Oklahoma's scoring formula.~~
  **Corrected 2026-12-22, before release.** Projects scoring as low as 10 points are on the funding list, so points are not what holds these towns back. Having a project ready is. The fix is now about going to the plants and getting them ready.

**Second round, December 24, 2026.** We asked whether any of the seven suppliers on our list already had work underway. Two did.

- ~~The fix is to go to those seven first, with help.~~
  **Corrected 2026-12-24, found by two separate Claude checks, one of them blind, and confirmed by GPT-6.3 Astra.** We took Checotah off the first outreach list. We checked one year's loan lists and missed earlier funding. The [Oklahoma Department of Environmental Quality report for fiscal 2025, pages 7 and 38 of the PDF](https://oklahoma.gov/content/dam/ok/en/deq/documents/water-division/Final%20SFY%202025%20Annual%20Report%20to%20EPA.pdf) identifies a byproduct project and a fully forgiven $881,650 loan for treated water storage, mixing and aeration. The [Oklahoma Water Resources Board also describes state, tribal and Indian Health Service support](https://oklahoma.gov/owrb/news-and-events/media/2024/checotah-public-works-authority-receives-1600000-grant-for-water-system-improvements.html). We could not verify completion or results.
- ~~Could these go first for the byproduct help already in your set-aside plans?~~
  **Corrected 2026-12-24, found by two separate Claude checks, one of them blind, and confirmed by GPT-6.3 Astra.** Our question included Sardis Lake Water Authority. On [August 4, 2026, the Choctaw Nation announced funding for a new treatment plant](https://www.choctawnation.com/news/news-releases/usda-state-and-tribal-leaders-announce-more-than-30-million-investment-in-rural-water-infrastructure/). We removed Sardis Lake from the first request, leaving five suppliers to review with their buyers. The announcement does not establish that the plant has opened or that it controls byproducts. The [draft loan plan](https://oklahoma.gov/content/dam/ok/en/deq/documents/water-division/DRAFT-IUP-SFY-2027.pdf) alone could not tell us what help was already underway.

### Audit 5, worker credit

- ~~The IRS has paid people without a form before, so it could test paying this credit automatically.~~
  **Corrected 2026-12-22, found by a reviewer.** We missed how that went. The Treasury's inspector general found that one in four of those payments, $447.8 million, went to people who did not qualify. We no longer recommend paying automatically.
- ~~We found no public plan to use the new question this way.~~
  **Corrected 2026-12-22, found by a reviewer.** The National Taxpayer Advocate has asked for this since 2018, and the IRS answered. We had not looked in the right place.
- ~~The fix is one last letter for 2023, then automatic payments.~~
  **Corrected 2026-12-22, found by a reviewer.** The IRS already ran an experiment on second letters, and it worked for people without children. The fix is now to run the same test with families, who missed about 95% of the money.
- ~~They missed about $848 million.~~
  **Corrected 2026-12-22, found by a reviewer.** That is what was unclaimed when they filed. Some may have been paid later.
- ~~People who filed late may have longer to claim.~~
  **Corrected 2026-12-22, found by a reviewer.** Only people who had an extension may. For someone who filed late without one, waiting could cost them the refund.
- **Left out at first:** the new Schedule 3-A asks for a sworn statement about citizenship or immigration status. People need to know that before they sign.

**Second round, December 23, 2026**

- ~~We found no test like that for families.~~
  **Corrected 2026-12-23, found on recheck.** There was one. In November 2010 the IRS and two researchers mailed a second letter to 11,432 California filers with children, and 16% claimed. It was published in 2015 in a well known journal. We had only looked at government reports.
- ~~The fix is to run the same test with families.~~
  **Corrected 2026-12-23.** The fix is now to mail families a second letter and hold back a random group, which the 2010 test did not do.
- ~~40,000 letters would bring about 1,000 more claims, at about $2,800 each.~~
  **Corrected 2026-12-23.** That mixed a rate from people without children with an average from all families. The example now uses what families in the 2010 test were paid, $1,531, and shows a low and a high case.
- ~~The 2010 test may have dropped out of view.~~
  **Corrected 2026-12-23, found by a reviewer before release.** That was a guess, and unfair to the IRS. It used the test to redesign its first letter.
- ~~The 2026 form now asks if you lived in the US.~~
  **Corrected 2026-12-23, found by a reviewer before release.** The 2025 form already asked.
- ~~A second letter already worked for families.~~
  **Corrected 2026-12-23, found by a reviewer before release.** Everyone in the 2010 test got a letter, so it cannot show that. It was tried, and 16% claimed.
- ~~Handling costs about $10 a claim.~~
  **Corrected 2026-12-23, found by a reviewer before release.** Newer IRS figures are much lower. The page now shows both.
- ~~$1,531 is more than a month's pay for these families.~~
  **Corrected 2026-12-23, found by a reviewer before release.** That used the pay of everyone in the test. Most of the families earned more.
- ~~To claim 2023, send an amended return.~~
  **Corrected 2026-12-23, found by a reviewer before release.** That is only for people who already filed. Someone who never filed for 2023 has to send a first return.
- **Left out at first:** the IRS letter to families had a mistake in it for 2014 and 2015 returns, so the 28% response may be low. New IRS notices take about two years. We did not find the IRS's answer to the Advocate's June request.
- **Left out at first:** the count of families, about 284,000, is rough. The IRS's own family rows are rounded and add up to 244,000. Found by a blind second look on 2026-12-23. The dollars do not change.

### Audit 6, failing apartments

- ~~113 properties have no newer score after 15 months. 80 are listed as active, covering 7,703 homes.~~
  **Corrected 2026-12-24, found when an agent tested our own scripts.** It is 112, with 79 listed as active, covering 7,649 homes. HUD's file has three score columns, and we took the first as the newest. HUD orders them by inspection number, not by date. Terrace Hills Apartments in Atchison, Kansas had a failing 59 from December 2024 in the first column and a passing 96 from October 1, 2026 in the second. It should never have been on our list. Two smaller counts also moved: 700 failed their latest inspection, not 701, and 59 were due by the end of 2025, where we said about 60. The 27 lowest scores and the eight emptied buildings do not change.
- ~~The newest score in HUD's file is from October 14, 2026.~~
  **Corrected 2026-12-24, same check.** It is October 28, also in the second column. Counting from that day, 30 failing scores are more than 3 years old, not 29. Of 685 follow-up scores, 531 passed, or 78%. We had said 520 of 672, or 77%.
- ~~113 failed properties were past due for another inspection.~~
  **Corrected 2026-12-23, found by an outside reviewer, OpenAI's GPT-6.3 Astra.** HUD's file gives the day a score was released, not the day inspectors came, and HUD can extend the date. We can say there is no newer score after 15 months. We cannot say an inspection is late.
- ~~Eight of the 27 are empty, or were emptied when last reported.~~
  **Corrected 2026-12-23, same reviewer.** Six were reported empty. Two more were emptied or told to empty, and we do not know if everyone left.
- ~~At 30 or below, the owner is referred for enforcement.~~
  **Corrected 2026-12-23, same reviewer.** The rule sends the property to HUD's enforcement office for review.
- ~~Lakeview shows no sign of repairs.~~
  **Corrected 2026-12-23, same reviewer.** The news story said no major renovation in decades. Whether there were repairs is unknown.

- ~~Cloverleaf, South Park Village and Bry Mard are "empty."~~
  **Corrected 2026-12-23, raised by GPT-6.3 Astra and checked in the originals.** We wrote it as if it were true today. Cloverleaf was reported empty in March 2025 and is being renovated. South Park Village was the mayor's belief in January 2026. Bry Mard was called vacant by a city inspector in December 2025. Each date now sits next to the claim.
- ~~The first three bigger steps need "no new spending."~~
  **Corrected 2026-12-23, raised by the same reviewer.** We never worked out a cost. The page now says so.
- ~~The report to Congress "only has to cover the last 36 months."~~
  **Corrected 2026-12-23, found while checking the wording.** The 2026 law can be read either way. Our main page said so, and this one did not.
- ~~All 27 are "Section 8."~~
  **Corrected 2026-12-23, same reviewer.** HUD's file puts one small site under Section 811, a program for people with disabilities.

- ~~We did not find anyone asking for HUD's failing-property reports to be public.~~
  **Corrected 2026-12-23, found by a blind second look within the hour.** At least four bills asked for it, in 2017, 2019, 2022 and 2023, from both parties. [Who asked before us](audits/06-failing-apartments/public-reports.md#who-asked-before-us)

- ~~HUD's contract file is out of date, because it calls empty buildings "active."~~
  **Corrected 2026-12-23, found while looking for reasons we were wrong.** "Active" most likely means the contract is still legally open, which can be proper after a building empties. The file does run behind in places, but these buildings do not prove it. [What we found](audits/06-failing-apartments/why-active.md)

- ~~80 of them still have an active rent contract.~~
  **Corrected 2026-12-22, found by a reviewer.** HUD's file says "active," but news reports show HUD had already ended the contract or stopped paying at five or more. The old file is now part of the finding. *(December 23: a sixth, Timberlee in Topeka, was added.)*
- ~~HUD's plan put failed buildings last in line.~~
  **Corrected 2026-12-22, found by a reviewer.** That was unfair to HUD. Its plan put anything due by the end of 2025 first, which should cover about 60 of the 80.
- ~~The longest waits can fall off the report to Congress.~~
  **Corrected 2026-12-22, found by a reviewer.** That limit was clear in the 2017 to 2022 laws. The 2026 wording can be read either way.
- ~~The oldest one closed in 2022~~ (written as if it were one of the 80).
  **Corrected 2026-12-22, found by a reviewer.** It is one of the 33 listed as expired or suspended.
- ~~These are privately owned, and public housing is not included.~~
  **Corrected 2026-12-22, found by a reviewer.** Most are private. A few are former public housing.
- ~~HUD stopped payments at Cloverleaf and the building emptied, reported March 2025~~ (one link, in known_outcomes.csv).
  **Corrected 2026-12-23, found by a second Claude session.** The facts were right, but the link only covered the first half and is from February 16, 2025. The second half came from another story on March 4. Both are now listed.

## Taken out for privacy and safety, December 25, 2026

These were not wrong numbers. Two AI reviews, by Claude and by GPT-6.3 Astra, asked how someone could misuse this repo, and we took these out. Every count stayed the same. They are not part of the count of mistakes.

**Audit 8, dams.** The map file held exact points for 625 dams, many on private land. Every location is now empty. State and county stay.

**Audit 6, apartments.** We no longer name 20 of the 112 properties, because they have 12 homes or fewer or are in a HUD program for older people or people with disabilities. One name was also taken out of an entry above. We took out links to single complaints from residents, links that held a street address, and details about fires and sales at empty buildings. The headlines are plainer.

**Audit 4, water.** The national table no longer has a name column, because some small systems are named after a street, a school or a person. Points on the Oklahoma map are rounded to about 1 km.

**Letters not sent.** Three drafts already said a person had reviewed them. That had not happened yet, so the line is now a reminder to add it only once it is true.
