# The top five, a deeper look

**These are leads, not findings. None is ready to be an audit.** Do not quote them in a letter. Made December 23, 2026.

For each one, one Claude agent dug in, one answered the same question without seeing the first answer, and one tried to break the result. All were Claude. Only what the third one stood behind is here.

**The main counts were rerun afterward** for dams, school meals, evictions and lead tests, and they match. Oil wells was not rerun. The scripts are in `top-five-scripts/`, but the big data files are not saved here, so running them again means downloading those first. Quotes are in [top-five-sources.json](top-five-sources.json).

## Dams above people (48)

**Verdict: keep as a lead.**

The national list marks 626 high hazard dams in poor or unsatisfactory shape "No" for an emergency plan. The true number is UNKNOWN.

Only North Carolina could be checked dam by dam. Of its 120 "No" marks, 116 still say "No" on the state's list. Of those, 96 hold water and are still high hazard and in bad shape. Another 18 are drained, breached or failed. Two are now rated a lower hazard. Four now show a plan.

Maryland shows "No" can mean something else. All 26 of its "No" dams also carry a plan revision date.

A dam with no plan cannot get FEMA's high hazard dam repair grant. A plan waiting for state approval can count. Other federal money was not settled.

**Where the two answers differed**

- North Carolina: 98 (A) or 96 (B) No marks still good? **Settled:** Both counts are right. 98 hold water and have no plan. Two of those are now intermediate hazard on the state list, which leaves 96 that still fit the question.
- North Carolina: 14 (A) or 13 (B) dams marked Yes nationally but No by the state? **Settled:** 13 match by federal ID. The 14th, a Yadkin Narrows spillway structure, has no row of its own in the state list. More important, all 14 national records come from the US Army or the Federal Energy Regulatory Commission, not the state. So this does not show the national Yes is wrong. The state may simply hold no plan for them. Script: `leads/top-five-scripts/dams/md.py`
- Should the 18 drained, breached or failed dams be set aside? **Settled:** Not all of them. The state's guidance, revised September 2022, says drained dams do need a plan, because they could be refilled. Breached dams do not, unless they will hold water again. It does not mention failed dams in the part we read. So the 9 drained dams may still be real gaps.
- New Mexico: 42 (A) or 46 (B) dams also marked No in 2011? **Settled:** UNKNOWN. Both used rough name matching on a 15-year-old list. It cannot show today's status, so both numbers were removed.
- Is the 531 figure useful (A only)? **Settled:** The filter reruns to 531 of 626. But it still includes drained dams and unconfirmed marks, and it leaves out several grant tests. It does not show that 531 dams are blocked by a missing plan.
- Is the Rhode Island dam Handy Pond Upper (RI04240) wrongly marked No (B only)? **Settled:** The marks do conflict. The national file says No. The state's May 2025 report lists it among dams with approved plans and says it could get the grant. Which is right today is UNKNOWN.
- Is it already being handled? **Settled:** Partly. PE-Calc has published No counts by state from the national list. North Carolina can enforce its plan rule and issued a simpler template in March 2026. We did not find anyone checking the national No marks dam by dam, but our search was small.

**Thrown out**

- "The errors run both ways" in North Carolina, based on 13 or 14 national Yes marks. Those records come from federal agencies, so a No on the state list does not show an error.
- Any suggestion that all 18 drained, breached or failed dams no longer need a plan.
- The New Mexico 2011 match counts (42 and 46).
- 531 as a count of dams that might be blocked by a missing plan.
- Any reading of 626 as dams that truly have no plan. The Maryland records show that No does not always mean no plan was ever written.
- Texas plan totals quoted from a search result. The original would not open.
- South Carolina: 57 of 62 dams still being on the state map. The map has no plan field, so it does not test the question. I did not recheck the count.
- South Carolina's 2024 grant list compared with the national file. It does not test the 62 No marks, and I did not recheck it.

**Weakest point:** Three of the four states could not be checked, and North Carolina's national marks come from the state itself, so a match is not separate proof. "No" also does not mean the same thing everywhere. In Maryland, 68 of the 69 high hazard dams marked No, of any condition, still show a plan revision date. We do not know why. The yearly update rule is only a possible reason.

**Next step, if we go on:** Do not publish a national number. Kani could send two short questions. Ask Maryland what "No" means when a revision date is shown. Ask New Mexico, Texas and South Carolina for a current list of high hazard dams with condition, plan status and whether the dam still holds water. If only North Carolina is worth doing, start with the 96, check a sample against state files, and ask the state what it is already doing about them. 92 of the 96 are listed as privately owned, so do not name owners who are private people.

**Questions to poke at**

- Does "No" mean no plan was ever written, the plan is out of date, or the state just has not received it?
- Is the state already chasing these owners? Its list shows some open notices, but we did not check whether any are about a missing plan.
- Would a plan really open the door to repair money? Private owners need a government or nonprofit applicant, and the 2026 program expected only $11.4 million for the whole country.

**Not checked**

- Plan status by dam in New Mexico, Texas and South Carolina. New Mexico's map server would not connect (502).
- Why Maryland marks dams No while giving a revision date. No Maryland list by dam was found.
- State records for Indiana, Georgia, Ohio, Mississippi and the other states with No marks.
- Any actual plan, inspection file or aerial photo. Drained, breached and failed are the state's labels.
- Whether the 61 North Carolina plans listed as not approved would count as pending for the grant.
- Whether other federal repair money needs a plan. A US Agriculture Department fact sheet did not download, and FEMA's general mitigation grants were not checked.
- Whether any named dam applied for the FEMA grant and was turned down for lacking a plan.
- The 115 dams marked Not Required.
- Dams rated fair. FEMA says some with more than 1,000 people at risk may qualify, and they are outside this count.

**Quotes:** the script found 11 of 12. The rest need a person to look: they are marked in the source file.

## Free school meals in Texas (7)

**Verdict: keep as a lead.**

State files show 138 Texas schools, listed with 75,549 students and 35 operators, at 62.5% or higher that still charge some students for lunch and are not in the free-for-all program. But 34 of them, in three districts, have poverty counts that look too high next to their own meal claims. Without those three districts it is 104 schools and 50,885 students. Alief (22 schools) and Amarillo (19) have the most. About 81% of lunches at the 138 schools were already free last year. We found no operator on the list publicly saying why it stays out, but board records are mostly unread. Each operator could sign up by June 30, 2027. The list is solid enough to keep. The reason is UNKNOWN.

**Where the two answers differed**

- Main count: A's loose count is 141 schools, B's is 142. **Settled:** 138 schools, 75,549 students, 35 operators pass both agents' tests. A kept 3 schools that are missing from the 2026-27 state site file (1 Dickinson, 2 Two Dimensions). B kept 4 that do not fit: 3 already served essentially all lunches free last year (Harper DAEP, Sinton's juvenile detention center, Haynes Head Start), and Palo Alto Middle in Killeen was marked as already in the program in the April 2026 report.
- Is the best number about 98 or about 142? **Settled:** Give a range. 138 is what the state files say. 104 schools and 50,885 students remain if Sheldon, Hurst-Euless-Bedford and Jarrell are set aside. A stricter cut, dropping every school whose listed share is above its own free-eligible share, leaves 94, or 95 with a Humble school whose April claim shows 5,590 students against 591 on the state list. A's 98 is that 95 plus the 3 schools missing from this year's file.
- Are the poverty counts at Sheldon, Hurst-Euless-Bedford and Jarrell wrong? **Settled:** UNKNOWN why. The mismatch is real in the files: average listed share against share approved free in April 2026 claims is 84.9 vs 76.3 at Sheldon, 74.8 vs 68.7 at Hurst-Euless-Bedford, 67.3 vs 56.9 at Jarrell. It appears at all 34 schools. The files do not show the cause, or whether corrected numbers would fall below 62.5. B did not notice this.
- Wichita Falls ISD: 7 schools or 8? **Settled:** 7. The eighth, Haynes Head Start, already served all its lunches free in 2025-26.
- Does Alief's budget explain why it stays out? **Settled:** No. It sets a goal to raise free and reduced participation above 90% and says income status drives added general funding. A text search of the budget and the application page did not find the words 'community eligibility'. Linking the two is a guess.
- Is money the reason? **Settled:** UNKNOWN for every operator on this list. The statewide report names no districts. In its survey zero non-participants cited financial feasibility, but in its interviews it was the most cited barrier.
- Has anyone announced a switch? **Settled:** UNKNOWN. A search result says a Crowley ISD 2025-26 budget slide lists the program for all campuses. The file refused us. Seven Crowley schools at 62.5% or higher are absent from the October 13, 2026 state list and are marked as charging for lunch.

**Thrown out**

- 'Solid count: 98 schools.' It includes 3 schools missing from this year's state site file and rests on a judgment about which state numbers to trust.
- '142 schools.' Four of them do not fit the question.
- All dollar gain estimates ($3.3 million, $4.67 million, and the Alief and Amarillo net figures). They leave out key costs, some use prices from another year, and I did not recheck them.
- 'Roughly 5,400 students still pay.' It is an estimate from shares, not a count, and I did not recheck it.
- 'Money looks like a weak reason here' as a finding about these operators. Nothing we opened shows any listed operator's finances.
- The suggestion that three districts counted reduced-price or application students by mistake. The files show a mismatch, not its cause.
- The Alief funding link as an explanation for staying out.
- The Sheldon board meeting and Crowley budget slide as facts. Both are search-result leads only.

**Weakest point:** The 'why' is unanswered. Several district sites refused us and most board records were not read, so silence here proves little. Also, 34 of the 138 schools have state poverty counts that do not fit their own meal claims, so the headline number could be too high.

**Next step, if we go on:** On a laptop, Kani could open Alief ISD's and Amarillo ISD's board packets and food service budgets and look for any mention of the Community Eligibility Provision. They hold 41 schools and their counts have no mismatch. If nothing is there, draft one short question to each district and one to the state about the three mismatched districts, for Kani to send or not. Count script: `leads/top-five-scripts/school-meals/ref.py`. Checks: `leads/top-five-scripts/school-meals/more.py`. Inputs, downloaded December 23, 2026: elig.xlsx, cep27.xlsx, p227.xlsx, sites27.json, claims.json.

**Questions to poke at**

- If about 81% of these lunches are already free, and the state report says reduced-price copays are covered through 2026-27, how many children would this really help?
- Why do three districts list more identified students than they have students approved for free meals? Should any number go public before the state explains that?
- Is this a missed chance, or have districts made a choice for reasons we have not read yet?

**Not checked**

- Board minutes, board videos and food service fund balances of the operators. Tries at opening board file downloads failed.
- Sheldon ISD, Jarrell ISD and the Crowley ISD budget file. All refused again today (403).
- The 58 high-poverty schools missing from the 2026-27 site file. They may have closed, merged or changed number. Three of them were in A's count.
- Whether each of the 138 schools really charges at the door. We rely on the state's pricing field.
- Enrollment this fall. Student numbers come from the April 1, 2026 report.
- Why the three districts' counts do not match, and what corrected counts would be.
- Any state notice naming June 30, 2027. The date comes from the standing yearly rule.
- The dollar estimates, the 2019 Legislative Budget Board report, the state funding rule and the Navarro ISD article. I did not reopen the originals of these.
- Bills filed for the 2027 legislative session.

**Quotes:** the script found 13 of 15. The rest need a person to look: they are marked in the source file.

## Low-debt eviction notices in Los Angeles (28)

**Verdict: keep as a lead.**

Los Angeles landlords may not evict over unpaid rent unless the debt is more than one month of fair market rent. In the city's own file, 34,000 of 289,094 usable nonpayment notices (11.8%) listed that amount or less. By year: 17.0% in 2023 (from March 27), 15.2% in 2024, 9.0% in 2025, 5.3% in 2026 so far.

The city says it tells landlords about the limit when a notice is too low. We found no count of how often, or what happened next. We found no public link to court cases.

A low number is not proof of an illegal eviction. Landlords type it in, and mistakes happen. The share has dropped a lot, and we do not know why. This is a lead, not an audit.

**Where the two answers differed**

- Overall share: A says 11.8%, B says 12.8%. **Settled:** Both are right for their own file. A used the city file through December 2026 (34,000 of 289,094). B used the Controller's copy, which stops around April 2026. Cutting the city file at April 30, 2026 gives 31,491 of 246,154, or 12.8%. Use A's, because it is newer and comes from the city.
- 2025 share: A says 9.0%, B says 8.7%. **Settled:** Different rules. B kept only notices where nonpayment was the sole cause and used the lower of two possible limits. On the city file, sole-cause notices give 8.8%. Say about 9%.
- 2026 share: A says 5.3%, B says 4.0%. **Settled:** Different end dates. January to April 2026 is 4.3% in the city file. All of 2026 so far is 5.3%. The limit rose on May 21 and October 1, 2026, and monthly shares since April run from 4.9% to 7.8%. So the share is no longer clearly falling.
- What the city does with a low notice: A says the city informs the landlord. B did not find this. **Settled:** A is right. The city's planning report on 2025 says that when the debt is under the limit, the Housing Department 'informs the landlord' that there is a threshold. It gives no count, penalty or result. B is also right that the city mails information to tenants and takes complaints about this exact problem.
- Which limit applied from October 2025 to May 20, 2026. **Settled:** Partly UNKNOWN. I found no city page showing the city's own table for those months. The $2,085 and $2,601 figures for one and two bedrooms are confirmed in a March 2026 news story about the county rule. The other sizes are not confirmed at an original. The two answers' tests moved results by 0.4 points or less.
- Whether someone is already handling it. **Settled:** Partly. The Controller's office counted 6,062 low notices in 2023. In October 2024 the council voted 11-0 for a report on the filing rules. The Housing Department says it informs landlords. Whether that report was ever delivered is UNKNOWN.
- Date of the FOX 11 story, which A could not confirm. **Settled:** September 26, 2023, printed on the page.

**Thrown out**

- The Controller counted 12,200 low notices out of 77,049 for 2023. This appears only in search results. The Controller's page gives a 404.
- The Los Angeles Times counted 4,300 low notices, and said it is unknown how many notices reached court. The Yahoo copy refused me (429), so I could not match it.
- B's line that the problem 'is shrinking fast'. True through early 2026, but the monthly share has been higher since April 2026.
- A's claim that nearly half of low notices were followed by a higher notice at the same address. The file has no unit number, so this can mix up different homes.
- A's statement that city reports disagree, with 200,724 notices for 2024 in one report. I confirmed only the 71,552 and 46,010 figures, not 200,724.
- Any suggestion that landlords using an old limit caused the October 2023 jump. No source says so.
- Any suggestion that the city's messages to landlords caused the October 2025 drop. No source says so.
- Any reading that these are illegal evictions or that tenants lost homes. The data shows notices only.

**Weakest point:** The amount is typed in by the landlord, and nobody here saw the actual notices. A low number could be a typo, a wrong bedroom count or only part of the debt. In a forgiving test, I used the limit for a home one bedroom smaller and the year before's limit where we had one. The share fell from 11.8% to 6.0% overall, and to 2.9% in 2026 (1,975 notices). So simple mistakes could explain about half, but they would not explain all of it. We also cannot show that any low notice led to a court case.

**Next step, if we go on:** Draft a short public records request for Kani to review and send to the Housing Department. Ask for: (1) the number of low notices flagged each year, (2) the standard message sent to landlords, (3) how many notices were withdrawn or corrected, (4) complaints under the 'less than Fair Market Rent' type and their results, (5) any change to the online form around October 2025, and (6) the report the council asked for in October 2024. Do not start a full audit until those answers come back.

**Questions to poke at**

- The city says it already tells these landlords about the limit. If it does, is there still a gap, or is the only gap that it does not publish the results?
- How do we know these low amounts are real debts and not typing mistakes, when we have not seen one actual notice?
- Why did the share drop by half around October 2025? If the online form changed, are the numbers before and after still comparable?

**Not checked**

- Court records. I found no public file linking a notice to a court case.
- The uploaded notices themselves.
- The online filing form, which needs an account. It may now warn about or block low amounts.
- Whether the report the council asked for in October 2024 was delivered. Two searches did not find it.
- The signed ordinance 187763. I read the council file text and the court's description.
- The Controller's 2023 page (404).
- The Yahoo copy of the Los Angeles Times story (429) and the landlord association's rent table (403).
- Two City Attorney pages about lawsuits against landlords (404). I cannot say whether either involved this limit.
- The outcome of a federal lawsuit filed December 19, 2024 that challenges the limit (case 5:24-cv-02679). I read parts of the complaint only.
- The state Senate analysis of SB 1160 that Answer A cited.
- The rule for homes with more than 4 bedrooms (15% added per extra bedroom). Both answers assumed it. It touches 347 of the 34,000 low notices.
- Rows left out: 10,855 with no bedroom count (8,236 of them in 2023), 2,608 with $0 or less, and 14,045 with dates outside the range or unreadable.

**Quotes:** the script found 20 of 21. The rest need a person to look: they are marked in the source file.

## Old oil and gas wells (46)

**Verdict: keep as a lead.**

Federally paid plugged wells are not clearly the ones nearest homes. In 17 states outside California, 5.6% had 100 or more homes within 1 km. Unplugged wells in the same states: 4.2%. That small gap is not firm proof either way.

Five states print points for distance to homes or buildings: Louisiana, Pennsylvania, New Mexico and California, plus Texas for city limits only. Only California could be tested well by well. Its federal plugs lean toward its top two tiers: 44.5%, against 24.9% of unplugged wells. Many still came from lower tiers, and California says tiers are only a first screen.

Best lead: Kansas publishes a priority list, but says staff no longer use it to pick projects.

We found no study that already measured this.

**Where the two answers differed**

- Is Texas closer to homes? A says the gap goes away for wells already on the 2022 list. B says 3.4% rose to 10.0%. **Settled:** Not firm. For Texas wells on the 2022 list, 8.4% of plugged wells had 100 or more homes within 1 km, against 2.6% of those left. The range on that gap is -0.3 to +13.7 points, so it includes zero. A measured the typical well and B measured the busiest places, which is why they differ.
- Do Pennsylvania and Ohio plug closer to homes (B), or does no state show a clear gap (A)? **Settled:** Pennsylvania: 25.0% against 11.6% for wells on the 2022 list, range +1.2 to +27.9 points. But plugged wells not on that list were at 6.8%, and with 18 states tested some will stand out by chance. Ohio's range includes zero. Treat both as unproven.
- Colorado: A says plugged wells are closer to people. B's table shows fewer near 100 or more homes. **Settled:** UNKNOWN. Only 49 plugged wells match the 2022 list, and the range runs from -13.0 to +9.2 points.
- California: B called the link between tiers and plugging weak (8.4% against 6.0%). **Settled:** B used data through January 2026. In the September 2026 file, 143 of 1,008 top-two-tier wells were plugged (14.2%), against 178 of 2,786 lower-tier wells (6.4%). Top-two-tier wells make up 44.5% of plugged wells and 24.9% of unplugged ones. The range on that gap is +3.4 to +46.4 points. So plugging leans toward the top tiers, but the size is uncertain.
- How many plugged wells are in Interior's file: 13,108 (A) or 11,409 (B)? **Settled:** Different dates. The September 2026 map layer has 13,108 rows, 12,658 of them state program. I counted these again. B's file covers reports through January 31, 2026. I did not recount B's file.
- New Mexico's points: A gives them, B says they are not printed in the compact report. **Settled:** A is right that they are public. The legislature's June 2025 report lists up to 10 points for an occupied structure within 300 feet, and says leaking wells go first.
- Can priority be checked well by well outside California? A listed Kansas as not checked. B said it found scores only for California. **Settled:** Partly. Kansas prints a yearly well list by priority class. A rough name match put only 655 of 2,569 federally paid Kansas plugs on the 2022 list. Kansas explains why: staff no longer use that database to choose projects, and did not add unplugged wells to it before plugging them.
- Water **Settled:** UNKNOWN nationally. Only B tested it, in Texas and Kansas, and I did not rerun it.

**Thrown out**

- B: Texas, Pennsylvania and Ohio plugged closer to homes. Stated too firmly. Texas and Ohio ranges include zero.
- B: Louisiana did not plug closer to homes, as a finding. The range includes zero.
- B: California's link to its tiers is weak, 8.4% against 6.0%. Out of date.
- A: Texas and Colorado look closer to people. This did not hold in the group of wells on the 2022 list.
- A: the raw California gap. The unplugged list there mixes in wells that may not be true orphans.
- A: school odds ratios of 0.80 and 0.78. They have no error range, and I did not rebuild them.
- A: the GitHub draft's result (odds ratio 0.99). Nobody opened it.
- B: 366,798 people within 3,200 feet of plugged wells. Nobody opened the paper.
- B: the December 2026 Texas count. No script was saved.
- Any claim that Kansas or another state broke its own rules, or that anyone was harmed. No source shows it.
- My own Kansas plug rates by priority class. Too few wells matched to trust them.

**Weakest point:** Census block center points are not house locations, and the lists do not say which wells leak. A state can rightly plug a remote leaking well first. So a distance test cannot show whether a state followed its rule. In Kansas the published list is one the state says it no longer uses, so failing to match it is not proof of poor choices. The wells may have ratings in another system.

**Next step, if we go on:** Look at Kansas only. Find the public bid documents for the eight first-grant projects and the planned second-grant projects. Check whether they list a priority class for each well. If they do, count the classes. If they do not, Kani could ask the Kansas Corporation Commission for the class of each federally funded well. My scripts: `leads/top-five-scripts/oil-wells/ref.py` (homes and California tiers; inputs are Interior's September 2026 plugged file, the USGS 2022 list, 2020 census blocks and California's February 2023 tiers) and `leads/top-five-scripts/oil-wells/ks2.py` (Kansas name match, using the 2022 state report and the September 2026 plugged file).

**Questions to poke at**

- If a leaking well far from homes goes first, is that a problem or the right call? What result would count as a real failure?
- Kansas openly says it stopped using the published list. Is the story that the public cannot see the ranking, and is that enough for an audit?
- Do Kansas bid documents or its other well database already show each well's priority? If so, there may be no gap.

**Not checked**

- Kansas bid documents, and whether its other database shows priority to the public.
- Whether unmatched Kansas wells are truly missing from the 2022 list. The match used county, lease name and well number, so some misses will be spelling.
- Water distance and school distance. I did not rerun either answer's numbers.
- State-paid plugging, which may cover the wells nearest homes.
- Which wells were leaking.
- Full point sheets for Ohio, Kentucky, New York, Colorado, Michigan and Montana. New York's page describes some plugged wells as within 300 or 1,320 feet of a residence, but I did not find its score sheet.
- The Yale thesis on orphaned wells (403) and the Society of Petroleum Engineers paper (refused to Answer B; I did not try it).
- The full National Academies 2026 report (refused to Answer A). I opened only its news page.
- The GitHub draft that may ask a similar question. Refused to Answer A, and I did not try it.
- GAO's own site. I ran one web search and found no matching report, which does not mean none exists.
- The full text of the long reports. I searched them for key words and read the matching parts.
- B's own scripts. One failed here because a library was missing, so I wrote a separate check instead.

**Quotes:** the script found 12 of 13. The rest need a person to look: they are marked in the source file.

## Lead tests for toddlers (5)

**Verdict: keep as a lead.**

Lowest on record by age 2, for care in 2024: Alaska 18.0%, Montana 19.9%, North Dakota 23.9%, Nevada 27.1%, South Dakota 32.3%. The middle state was 63.3%.

We found no published split between missing records and missing tests for these states. In an older California match, about a quarter of the "no record" children had really been tested. Most still had no test found.

South Dakota already matches lab tests to Medicaid. That makes it the best place to ask.

No state gave proof with a fair comparison. The best signs are lists of untested children sent to doctors (Wisconsin, Indiana). Maine required testing for everyone, but Medicaid children gained much less.

States must report by December 31. We found no deadline to raise testing itself.

**Where the two answers differed**

- What clearly raised testing? A says Wisconsin's lists to doctors. B says Maine and Indiana requiring tests for all children. **Settled:** No clear proof for Medicaid children. Wisconsin's 46% to 55% is a before and after figure, second hand from Washington's auditor, with no comparison group shown. Maine's report ties its statewide rise to its 2019 expansion with the word 'likely'. Its Medicaid children, already covered by a testing rule, rose from 51 or 52% to 61% at age 1 and 35% to 49% at age 2. Other children rose to 94% and 62%. Indiana credits universal testing for its 60% rise, but that counts all children.
- Does Indiana's testing law run out on December 31, 2026? B flagged it as urgent and unchecked. A did not mention it. **Settled:** Probably not. The 2026 bill HB 1358 strikes out the line 'This section expires December 31, 2026' in both lead sections. I saw the line struck through on the page image for section 10. The bill digest says it removes the expiration. The governor's page lists HEA 1358 as signed March 4, 2026. I did not see the final signed text, so confirm it before repeating.
- Wisconsin 2024 rate: 58.1 (A) or 58.3 (B) **Settled:** 58.1 is the combined Medicaid and CHIP rate that CMS used for its average. I did not recheck B's 58.3. It may be the Medicaid-only row.
- Indiana 2025 rate and trend: B gives 57.0, 61.7, 68.5 **Settled:** 68.5 is Medicaid only. The rate CMS used for its average is 68.7. The combined series is 57.0, 61.8, 68.7. The 2023 rate used claims only. Later rates also used chart review, so part of the rise may be better counting.
- Is there any record match in the lowest five states? Both said they found none. **Settled:** Partly wrong. South Dakota's health department matched 2024 lead tests to Medicaid enrollment and claims. Of 3,710 tested children on Medicaid, 2,209 had claims showing use of Medicaid-covered services. The report does not say what share of all Medicaid children were tested, or whether the other 1,501 were missing a lead test claim. So the split is still UNKNOWN.
- Alaska: how much of the low rate is missing records? **Settled:** UNKNOWN. In the 2024 file the state said tests are usually not billed to Medicaid because the state lab does not bill third parties. The 2025 file mentions only late claims. The state did not give a size for either.

**Thrown out**

- B: nobody has measured records against tests in the five lowest states. Too strong, since South Dakota does publish a partial match.
- A: Wisconsin is 'the best evidence of real gains'. Changed to a promising sign. A 2019 Wisconsin paper says only 32% of Medicaid children had both required tests in 2015. That is a different measure, so it does not show a decline, but it does show the problem was not solved.
- A: about 35% of California's gap was really tested. The arithmetic is right, but it stretches a hand check of 100 children. The report does not say which enrollment group they came from.
- B: Indiana's law may expire on December 31, 2026. The 2026 bill text and signing record point the other way.
- B: low rates are 'mostly missing tests' in many states. Only Oregon and Washington have support for this, and even there it is not proof.
- A: the study of 33 states' policies and the older Oregon and Montana health department figures. I did not reopen them, and the main answer does not need them.
- B: federal law requires review of the children's benefit every five years. B had not checked the document date, and I did not reopen it.

**Weakest point:** We cannot tell how much of the gap in the five lowest states is missing records. The number that would answer it is not public as far as we found. The only full split we have is California, about ten years old and counting tests up to 35 months. States also count in different ways, so small rank differences mean little.

**Next step, if we go on:** Start with South Dakota. It is in the lowest five and already matches lab tests to Medicaid. Draft one short question for Kani to send to its health department: of the 3,137 children in the 2025 federal measure (they turned 2 in 2024), how many have a lead test in the state system by their second birthday, and how many of those are missing from Medicaid claims? If they answer, ask Alaska and Montana the same thing. Separately, open the final signed Indiana HEA 1358 before anyone writes about that law.

**Questions to poke at**

- If a state's low number is mostly missing paperwork, is this still a problem worth our time?
- South Dakota says 3,710 Medicaid children were tested but only 2,209 had Medicaid claims. Do we know what that means yet? No. Should we ask before we say anything about it?
- Would sending doctors lists of untested children work in very rural states like Alaska and Montana, when the examples are Wisconsin and Indiana?

**Not checked**

- medicaid.gov and cdc.gov pages refused my download (Access Denied). I matched the CMS reporting FAQ, the CMS-416 instructions and the CDC Indiana page to copies the blind agent saved earlier today. I did not list the CMS page with the two-test rule as a source, because I could not open it myself.
- The final signed text of Indiana HEA 1358. The state site returned a blank web page instead of the bill.
- Indiana's Medicaid gain is unclear. CDC says 49% in January 2024 and 58% by March 2025. The state's own report says 48.91% using a February 2025 enrollment file. The age groups differ slightly. I did not resolve this.
- The original Wisconsin study behind 46% to 55%.
- Whether Alaska, Montana, North Dakota or Nevada match lab tests to Medicaid privately. I ran two narrow searches that covered these states and found no published match.
- The North Dakota 2019 to 2023 report card. I saw it only in search results. The first answer says its percentages do not match its own counts.
- The state-by-state CMS-416 numbers.
- Whether CMS allows any low state to test only higher-risk children, or has penalized any state.
- Whether the 2027 federal measure's new data method will change these rates. The 2027 list shows a different collection method for this measure, and I did not look into it.

**Quotes:** the script found 15 of 19. The rest need a person to look: they are marked in the source file.
