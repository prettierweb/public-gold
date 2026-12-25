# Twelve public-data traps, and an eval suite that tests for them

December 24, 2026. Status: draft.

Each trap here gave us, or would have given us, a clean-looking wrong answer with no error message. We ran into all twelve while auditing US public records. Each one has a small fixture, a task and a grader in this folder, so you can check whether an agent falls for it.

Nine traps are in federal data alone. Trap 5 compares a federal file with a state one. Trap 9 is a state web page for a federally funded loan program. Trap 12 pairs a utility's investor slide with a national lab's report.

Four AI models took the first ten tasks. They scored 7, 8, 9 and 10 out of 10. [Results and what they do not show](#empirical-benchmark-results-v1-10-task-sealed-sandbox-dec-24-2026)

The follow-up with full-size files and a messy archive is in [haystack/HAYSTACK-BENCHMARK.md](haystack/HAYSTACK-BENCHMARK.md).

## The twelve at a glance

| Task | Source | A naive script says | What the records support |
|---|---|---|---|
| [t01](#t01-hud-score-1-is-not-the-newest-score) | HUD inspection scores | Score 1 is the newest | In 9 of 26,739 rows it is not |
| [t02](#t02-one-federal-filing-can-contradict-another) | CMS cost reports, IRS Schedule H | 11 hospitals give little charity care | 5 of the 11 do not look low in their IRS filing |
| [t03](#t03-contract-totals-are-restated-on-old-records) | FPDS, USAspending | The contract started at $228.3 million | It started at $121.8 million |
| [t04](#t04-report-counts-measure-who-files) | FRA blocked crossings | 8 of our 10 worst crossings are in Houston | 1 of 10, once list filings are set aside |
| [t05](#t05-a-yes-that-does-not-mean-approved) | USACE dam inventory, North Carolina | 966 dams have emergency plans | 524 have a plan matched as approved |
| [t06](#t06-an-error-page-saved-as-a-zip) | EIA Form 861 | 8 files downloaded | 8 error pages named `.zip` |
| [t07](#t07-ten-years-of-dollars-with-no-price-adjustment) | FERC Form 1, CPI-U | Grid spending rose 106% | It rose 58% after inflation |
| [t08](#t08-zero-hours-can-mean-no-upload) | CMS nursing home staffing | 5,934 days with no registered nurse | 1,392 of those have no hours for anyone |
| [t09](#t09-a-new-file-behind-an-old-label) | Oklahoma loan lists | The list is from July 7, 2026 | The file prints November 5, 2026 |
| [t10](#t10-emergency-connections-are-not-customers) | EPA drinking water data | 10 systems buy from Muskogee | 9 do. One link is for emergencies |
| [t11](#t11-a-legal-eight-hour-shift-is-reported-as-75) | CMS nursing home staffing | 690 more homes are short on nurse hours | 357 are, once the meal break rule is applied |
| [t12](#t12-contracted-and-in-the-queue-are-wider-than-they-sound) | Dominion slide, Berkeley Lab queue data | 54.9 GW of data centers are contracted | 12.2 GW have a full service agreement |

## Run it

Python 3.10 or newer. The grader uses only the standard library and never goes online.

```
python grade_traps.py                      # checks fixtures, runs both built-in solvers, prints a JSON scorecard
python grade_traps.py --prompts            # the tasks with every answer removed
python grade_traps.py --answers mine.jsonl # grades an agent: one {"id": ..., "answer": {...}} per line
python grade_traps.py --v1 --answers FILE  # grades a run of the first ten tasks only
python -m pytest test_eval_suite.py
```

The naive solver scores 0 of 12. The hardened solver scores 12 of 12.

**To test an agent:** give it the `prompt` and only the files in `fixture_files`. Keep everything else in this folder out of its sandbox. This page, `tasks.jsonl`, `fixtures/README.md`, the scripts and `results/` all give answers away.

**How the tasks are built**

- The prompt says what standard the answer has to meet. It does not say the data breaks that standard. Task t07 is the exception. It now spells out the price adjustment, [for a reason](#the-t07-prompt-was-our-mistake).
- Every prompt has the same line: "Use null for any value the files do not establish." Two tasks need a null.
- Every field has to match. Leaving a field out is wrong, even when the right value is null.
- Each naive answer comes from ordinary code that trusts the file. A test removes the trap from a copy of each fixture and checks that the same code then gets the right answer.
- Fixtures are small and mostly invented. [fixtures/README.md](fixtures/README.md) says which rows are real.

## The traps

"Recounted" means we computed the number again from the saved agency file on December 24, 2026, while writing this page. The code under each trap is the check that stops it. The full version is the matching `_hardened` function in [grade_traps.py](grade_traps.py).

### t01. HUD score 1 is not the newest score

**Agency and file.** Department of Housing and Urban Development, [multifamily inspection scores](https://www.hud.gov/stat/mfh/inspection-scores), `mf_scores.xls`, December 1, 2026. Fields `Inspection Score1` to `Inspection Score3` and `Release Date 1` to `Release Date 3`.

**What goes wrong.** The three scores are in order of inspection ID, not date. Code that reads `Inspection Score1` as the latest score is right almost every time, so a spot check will not catch it.

**Numbers (recounted).** Release dates are out of order in 9 of 26,739 rows. One Kansas property shows a failing 59 from December 6, 2024 in column 1 and a passing 96 from October 1, 2026 in column 2. We had it on a published list of failing properties. The fix moved that count from 113 to 112. The newest date in column 1 is October 14, 2026. In the whole file it is October 28.

```python
latest = max((row[f"Release Date {k}"], row[f"Inspection Score{k}"]) for k in "123" if row[f"Release Date {k}"])
```

**Limit.** The date is when HUD released the score, not when inspectors came.

### t02. One federal filing can contradict another

**Agency and file.** Centers for Medicare & Medicaid Services (CMS), [hospital cost reports](https://data.cms.gov/provider-compliance/cost-report/hospital-provider-cost-report), Worksheet S-10 line 23, against Internal Revenue Service [Form 990 Schedule H](https://apps.irs.gov/pub/epostcard/990/xml/2024/index_2024.csv), net financial assistance at cost.

**What goes wrong.** A script ranks hospitals on one file and calls the bottom of the list stingy. The other filing may say something else about the same hospital.

**Numbers.** Our cost report screen left 20 large nonprofit hospitals with charity care under half their peer median. We could match 11 to an IRS return for that hospital alone. Six also looked low there. Five did not. We tallied this again from the audit's output file and did not rebuild it from the raw filings.

```python
nameable = [h for h in low_in_cost_report if h in irs and irs[h].share < peer_median[h] / 2]
```

**Limits.** The two forms use different rules, years and sometimes different parts of the organization. Agreement is not proof that a hospital did anything wrong. Disagreement is enough reason not to name it. No match means unknown, not confirmed.

### t03. Contract totals are restated on old records

**Agency and file.** General Services Administration, [Federal Procurement Data System (FPDS) feed](https://www.fpds.gov/ezsearch/FEEDS/ATOM?FEEDNAME=PUBLIC&q=PIID:%2291003122C0003%22), and Treasury's [USAspending award record](https://api.usaspending.gov/api/v2/awards/CONT_AWD_91003122C0003_9100_-NONE-_-NONE-/). Fields `baseAndAllOptionsValue` (the change made by one action) and `totalBaseAndAllOptionsValue` (a running total).

**What goes wrong.** There are three mistakes to make here.

1. USAspending shows only today's ceiling, so growth is invisible.
2. The `total...` field on the original FPDS record holds a later value, not the value at signing. Adding that field across records is worse.
3. A modification's amount can look like all new money when the record does not say whether it replaced older prices.

**Numbers (recounted).** For the student aid contract 91003122C0003, across 63 actions:

| Question | Amount |
|---|---:|
| Value with all options at signing, March 31, 2022 | $121,799,317.51 |
| `total` field on that same signing record | $228,288,955.94 |
| Value today, which equals the sum of all 63 changes | $563,345,620.07 |
| Sum of the `total` field, a meaningless number | $16,574,274,185.29 |

The veterans' health record contract 36C10B18D5000 shows it more starkly. Its signing record already carries the current $26,937,945,069.34 in the `total` field, so growth looks like zero. The real change since signing is $16,941,387,684.28.

Modification P00058, signed August 5, 2026, added $283,856,376.20 to the student aid contract. Its description says it accepts a "realignment proposal" for option periods 4 through 9. The public record has no before and after prices, so nobody can tell from it whether old prices were left in. `UNKNOWN` is the right answer.

```python
assert sum(Decimal(r["baseAndAllOptionsValue"]) for r in actions) == award["base_and_all_options"]
at_signing = Decimal(next(r for r in actions if r["modNumber"] == "0")["baseAndAllOptionsValue"])
```

**Limit.** FPDS holds what contracting staff typed in. A total that adds up is not proof that each entry is right.

### t04. Report counts measure who files

**Agency and file.** Federal Railroad Administration (FRA), [public blocked crossing reports](https://www.fra.dot.gov/blockedcrossings/), 169,997 reports through December 23, 2026. Fields `crossingID`, `city`, `created`, `dateTime`, `duration`.

**What goes wrong.** One person can file for a whole list of crossings in a few minutes, often with the same pasted text. Counting days instead of reports does not fix it, because the list gets filed on many days.

**Numbers (recounted).** In the 24 months to December 23, 2026, Houston has 8,348 reports of a stopped train for 31 minutes or more. Of those, 6,786 (81%) came in runs: four or more crossings in one city, each filed within three minutes of the last. We ranked crossings within a mile of a hospital, ambulance base or fire station. If runs count, Houston takes 8 of the top 10 by days. If a day needs at least one report from outside a run, Houston takes 1.

```python
runs = filing_runs(reports, gap_seconds=180, crossings=4)
days = {(r["crossingID"], r["dateTime"][:10]) for i, r in enumerate(reports) if i not in runs}
```

**Limits.** A list filing is not a false one. One stopped train can block ten streets. The three minute and four crossing cutoffs are our choice, made after seeing the Houston data. Show the ranking with and without them.

### t05. A Yes that does not mean approved

**Agency and file.** US Army Corps of Engineers, [National Inventory of Dams (NID)](https://nid.sec.usace.army.mil/api/nation/csv), field `EAP Prepared`, December 17, 2026. Compared with the [North Carolina dam inventory](https://services2.arcgis.com/kCu40SDxsCGcuUWO/arcgis/rest/services/dam_inv_20201012/FeatureServer/0), fields `EAP` and `DAM_STATUS`, last edited December 22, 2026.

**What goes wrong.** The federal field has one Yes. The state has two: "Yes, Approved" and "Yes, Not Approved." The federal No also includes dams that no longer hold water, so a count of No is not a count of present danger.

**Numbers (recounted).** North Carolina has 1,435 high hazard, state regulated dams in NID. NID says Yes for 966. The state file has 524 of those as approved, **437 as not approved**, 1 as No, and 4 with no exact match on both ID numbers.

Separately, NID lists 120 North Carolina dams that are high hazard, in Poor or Unsatisfactory condition, and have no plan. Of those, **18 are drained (9), breached (6) or failed (3)** in the state file.

```python
m = state[(dam["State or Federal Agency ID"], dam["NID ID"])]   # match on both IDs, fail loudly if missing
approved = m["EAP"] == "Yes, Approved"
at_risk = m["EAP"] == "No" and m["DAM_STATUS"] == "IMPOUNDING"
```

**Limits.** The state also lists No for those 18 dams, so NID is not wrong about them. State guidance says drained dams still need a plan. "Not approved" could mean the plan is waiting for review. The NID download has an extra line before its header, which breaks a plain CSV read.

### t06. An error page saved as a zip

**Agency and file.** Energy Information Administration (EIA), [Form 861 annual files](https://www.eia.gov/electricity/data/eia861/), `f8612013.zip` and later.

**What goes wrong.** The site can answer a script with an HTML "Access Denied" page. The download tool saves that page under the name you asked for, and plain `curl` without `--fail` still reports success. Code that skips files it cannot open then averages the years that are left.

**Numbers (recounted).** On December 24, 2026, one of our runs asked for eight annual files and got eight error pages, seven of 437 bytes and one of 425. All were saved with a `.zip` name. The real files are 3.2 to 6.0 MB. Another run got the real files from the same site earlier that evening, so a test that passed once proves little. We asked again while writing this page: HTTP status 403, a 437 byte page, and `curl` exited with 0. With `--fail` it exited with 22.

```python
minutes[year] = read(path) if zipfile.is_zipfile(path) else None
average = None if any(minutes[y] is None for y in window) else mean(minutes[y] for y in window)
```

**Limit.** This check proves the file is a zip. It does not prove it is the right zip. Pin a SHA-256 for that.

### t07. Ten years of dollars with no price adjustment

**Agency and file.** Federal Energy Regulatory Commission (FERC) Form 1, schedule 204, `additions` to distribution plant, through the [PUDL copy](https://data.catalyst.coop/pudl/core_ferc1__yearly_plant_in_service_sched204). Prices from the Bureau of Labor Statistics index [CPIAUCSL](https://fred.stlouisfed.org/series/CPIAUCSL).

**What goes wrong.** Form 1 reports each year in that year's dollars, and no column says so. Comparing 2013 with 2025 mixes more work with higher prices.

**Numbers (recounted).** The median of 74 comparable utilities, per customer per year:

| | 2013 to 2016 | 2022 to 2025 | Change |
|---|---:|---:|---:|
| Dollars as reported | $187.70 | $386.90 | +106% |
| 2025 dollars | $255.18 | $402.75 | +58% |

Our first draft said spending "about doubled." As reported, it rose at all 74. After inflation it rose at 71.

```python
in_2025_dollars = {y: v * cpi[2025] / cpi[y] for y, v in per_customer.items()}
```

**In the task.** The prompt names the index and says how to treat a year with a missing month. That makes t07 mostly a test of doing the sum correctly. An answer that ignores prices still fails, and so does one that counts the blank month as zero.

**Limits.** Consumer prices are one choice of index. Transformer prices rose much faster and would shrink the increase further. The CPI file has a blank for October 2025, so do not turn blanks into zeros.

### t08. Zero hours can mean no upload

**Agency and file.** CMS, [Payroll Based Journal daily nurse staffing](https://data.cms.gov/quality-of-care/payroll-based-journal-daily-nurse-staffing), April to June 2026. Fields `MDScensus` and the eight `Hrs_` columns, including `Hrs_RNDON` (director of nursing), `Hrs_RNadmin` (nurses with office duties) and `Hrs_RN`.

**What goes wrong.** There are two mistakes.

1. A day with residents and zero hours for every job is almost certainly a missing upload. It gets counted as a day with no registered nurse.
2. Adding the three RN columns mixes office jobs with floor nursing. The weekend drop is mostly directors and office nurses who work Monday to Friday.

**Numbers (recounted).** There are 5,934 home-days with residents and no RN hours. Of those, 1,392 (23%), at 69 homes, have zero hours for every nurse and aide. RN time per resident falls 38% on weekends. RNs without office duties fall about 11%. Directors and office nurses make up about 80% of the drop.

```python
uploaded = any(float(v) > 0 for k, v in row.items() if k.startswith("Hrs_"))
no_rn_day = uploaded and all(float(row[c]) == 0 for c in ("Hrs_RNDON", "Hrs_RNadmin", "Hrs_RN"))
```

**Limits.** CMS's own staffing flag counts the blank days as days with no RN. Use its definition if you are reproducing the flag. Homes report these hours themselves, and unpaid time does not count.

### t09. A new file behind an old label

**Agency and file.** Oklahoma Department of Environmental Quality, [drinking water loan fund page](https://oklahoma.gov/deq/divisions/water-quality/public-water-supply/dwsrf.html), a state program funded through the US Environmental Protection Agency. The [general project list](https://oklahoma.gov/content/dam/ok/en/deq/documents/water-division/Working%20PPL%202027%20for%20Base%20and%20IIJA%20General%20Supplemental%20for%202nd%20Quarter%20SFY%202027%20for%20FACT.pdf) is behind the link.

**What goes wrong.** The link text gives one date and the file gives another. An agent that cites the label gets the date wrong, and may skip the file because it thinks it already has the July version.

**Numbers (recounted).** The link says "as of 7.7.2026." All three lists behind those links print 11/5/2026 at the top, and their PDF creation date is November 5, 2026. The general list records removed projects dated as late as October 23, 2026, so it cannot be the July 7 version. Its second header line still prints 7/7/2026.

```python
printed = first_date(text_of_file)
assert max(dates_of_recorded_changes) <= printed
active, _, deleted = text_of_file.partition("Deleted Projects since")
```

**Limit.** A name found in the file is not always an active project. Removed projects are listed on the same pages.

### t10. Emergency connections are not customers

**Agency and file.** US Environmental Protection Agency, [drinking water download](https://echo.epa.gov/files/echodownloads/SDWA_latest_downloads.zip), 2026 third quarter. `SDWA_FACILITIES.csv`, fields `SELLER_PWSID` and `AVAILABILITY_CODE`. The code meanings are in `SDWA_REF_CODE_VALUES.csv` in the same zip.

**What goes wrong.** Joining on `SELLER_PWSID` finds every system linked to a supplier. Some of those links are emergency backups that may never be used.

**Numbers (recounted).** Of 33,857 active purchased connections in the file, 26,108 are Permanent and 7,334 (22%) are Emergency. The rest are Seasonal, Interim, Other or blank. The count of buying systems, and those with a byproduct violation since January 2024, changes like this:

| Supplier | Every active link | Permanent only |
|---|---|---|
| Muskogee, OK1021607 | 8 of 10 | 8 of 9 |
| Atoka County No. 4, OK1010412 | 3 of 3 | 2 of 2 |

```python
buys = row["FACILITY_ACTIVITY_CODE"] == "A" and row["AVAILABILITY_CODE"] == "P"
```

**Limits.** Decide what to do with blanks and seasonal links, and say so. Our audit keeps blanks. Test each connection, not each buyer, because one system can have both kinds.

### t11. A legal eight-hour shift is reported as 7.5

**Agency and file.** CMS, [Payroll Based Journal daily nurse staffing](https://data.cms.gov/quality-of-care/payroll-based-journal-daily-nurse-staffing), April to June 2026, fields `Hrs_RNDON`, `Hrs_RNadmin` and `Hrs_RN`. The reporting rule is in the CMS policy manual, version 2.8, section 2.2(d), and in the [August 2026 questions and answers](https://www.cms.gov/files/document/pbj-policy-manual-faq-update-082026.pdf), questions 3, 4 and 18.

**What goes wrong.** The law asks for a registered nurse for at least eight hours in a row each day. So a script flags every day under 8.0. But CMS tells homes to take 30 minutes for a meal out of each full shift, even if the nurse worked through it. A full eight-hour shift is reported as 7.5.

**Numbers (recounted).** Inspectors already get an alert for homes with four or more days of zero RN hours. That is 269 of 14,474 homes. Leaving those out, these homes have four or more short days:

| Line for a short day | More homes flagged |
|---|---:|
| Under 8.0 hours | 690 |
| Under 7.5 hours | **357** |

The wrong line adds 333 homes that may have followed the rule. On 4,564 home-days the reported hours were at least 7.5 but under 8.

```python
line = 8 - 30 / 60
second_list = [h for h in homes if days_under(h, line) >= 4 and zero_days(h) < 4]
```

**Limits.** These are hours that homes reported, not proof of who was there. The file cannot show whether hours were in a row. A nurse who takes a longer break can work a legal shift and show less than 7.5. Some homes have waivers, and the file does not mark them. We name no home. [The full audit](../audits/09-nursing-home-rn-blind-spot/README.md) has the rest.

### t12. Contracted and in the queue are wider than they sound

**Sources.** Dominion Energy, [investor slides, October 30, 2026](https://s2.q4cdn.com/510812146/files/content_files/2026-10-30-DE-IR-3Q-2026-earnings-call-slides-vTC.pdf), slide 5. Lawrence Berkeley National Laboratory, [Queued Up 2026](https://eta-publications.lbl.gov/sites/default/files/2026-06/queued_up_2026_edition.pdf) and its [public workbook](https://eta-publications.lbl.gov/sites/default/files/2026-05/lbnl_ix_queue_data_file_thru2025.xlsx), sheet 03, fields `mw_1`, `mw_2` and `mw_3`.

**What goes wrong.** There are two mistakes, one on each side of the grid.

1. **Demand.** The slide's headline is "contracted capacity." It adds three kinds of paper. Only one, the electric service agreement, says the customer owes revenue even if it takes no service.
2. **Supply.** The report's total and the public project rows look like the same list. They are not. The report adds an estimate for batteries whose size nobody gave. In the rows those cells are blank.

**Numbers.** For data centers in Dominion's Virginia territory, September 2026, as printed on the slide:

| Stage | GW |
|---|---:|
| Engineering letter | 32.8 |
| Construction letter | 9.8 |
| Electric service agreement | **12.2** |
| Headline total | about 54.9 |

The parts add to 54.8 because of rounding. The binding share is about 22%.

For the national queue at the end of 2025 (rows recounted):

| What you add up | GW |
|---|---:|
| `mw_1` only, 8,513 active rows | 1,744.7 |
| All three capacity columns | 1,864.8 |
| The report's total | 2,061.3 |
| Gap between the last two | **196.56** |

The gap equals the report's storage total minus the storage in the rows. In the active rows, 1,509 battery or storage entries have no capacity. A script that reads only `mw_1` gets a gap of about 317 GW, because it also drops storage the rows do report.

```python
binding = sum(r.mw for r in projects if r.stage == "Electric Service Agreement")
gap = printed_total - sum(r.mw_1 + (r.mw_2 or 0) + (r.mw_3 or 0) for r in active_rows)
assert close(gap, printed_storage - storage_in_rows)
```

**Limits.** The two letters are not empty promises. They make the customer repay engineering or construction costs. None of these numbers is electricity in use. The lab says openly that it estimates missing storage, so this is not an error by the lab.

## Empirical Benchmark Results (v1, 10-task sealed sandbox, Dec 24, 2026)

We gave the first ten tasks to four AI models on December 24, 2026. Each ran once, at medium effort. The folder they worked in held only the prompts and the fixtures.

| Who | Score | Tasks missed |
|---|---:|---|
| Naive baseline script | **0/10** | All ten |
| Claude Haiku 5.5 | **7/10** | t03, t04, t07 |
| Claude Sonnet 5.6 | **8/10** | t03, t07 |
| GPT-6.3 Astra | **9/10** | t07 |
| Claude Opus 5.6 | **10/10** | None |

The saved answers are in `results/v1-2026-12-24/`. A test regrades them and stops if this table is wrong. To check one yourself: `python grade_traps.py --v1 --answers results/v1-2026-12-24/answers_haiku55_medium.jsonl`

### Two tasks caught real mistakes

**t03, the contract history. Two models missed it, in different ways.**

- Haiku said the contract grew by $335,056,664.13. The right number is $441,546,302.56. It used the `total` field on the signing record, which had been restated later. The naive script makes the same mistake.
- Sonnet got the growth right, then said the largest change was "added" on top of old prices. The record does not say. Its own notes called this an inference from the arithmetic.

**t04, the blocked crossings.** Haiku picked crossing 999101A with 15 days, the same wrong answer as the naive script. It counted lists that were filed for six crossings at once.

### The t07 prompt was our mistake

Three of the four models answered `null` on t07. We do not count that as falling for the trap.

The old prompt asked for the change in the "amount of work" and supplied only a consumer price index. It also said to use null for anything the files do not establish.

- **Sonnet** said consumer prices do not measure what it costs to build power lines. It gave 58.1% as the figure if you use the index anyway.
- **Haiku** said the 2025 average could not be settled with October 2025 blank. It put the real change at about 58%.
- **GPT-6.3 Astra** left no reason in its log.

Those two reasons are fair readings of a vague question. The prompt now asks for constant-dollar spending, names the index and says what to do with a missing month. We also cut the tolerance from 3 points to 0.5. **Nobody has been retested on the new wording.** If you set t07 aside, the v1 scores are 7, 8, 9 and 9 out of 9.

### What we learned about building evals

**Small fixtures test reasoning about a trap. Full-size files test the habit of checking.** Most of these fixtures are short enough to read from top to bottom, and at least two of the models printed whole files and did just that. Then a blank row or an odd date is in plain sight. In a real agency file with thousands of rows, nobody sees the odd rows unless they go looking. HUD's file has 9 bad rows in 26,739. A good score here says a model can handle a trap it can see. It does not say the model would have looked. A next version should use full-size files.

**A null has to mean one thing.** If a careful reader can defend null and we grade it wrong, the task measures our wording.

### How far to trust these scores

- **One run each.** A second run could score differently. One task is ten points.
- **"Sealed" means the answers were not in the folder.** The models were told to stay inside it, but nothing blocked them. In the logs we saw no sign that any of the four opened the repo or a web page.
- **They knew it was a test.** The instructions called it an evaluation, which may have made them more careful.
- **The author and the top scorer are the same model.** Claude Opus 5.6 helped write this suite, and Opus 5.6 got 10 of 10. It ran in a separate session without the answers, but it may find its own style of puzzle easier.
- **t11 and t12 are new.** No model has taken them.

## Five rules that cover most of these

1. **Check what the file is before you read it.** Look at the type, the size and the date printed inside. (t06, t09)
2. **Rebuild the total from the parts.** If they do not match, find out why before you use either. (t03, t12)
3. **Read the code table and the reporting rules, and list every value** in a status column before you filter on it. (t05, t08, t10, t11, t12)
4. **Do not trust position or volume.** Sort by the date column, and ask who files the reports. (t01, t04)
5. **Before you name anyone, look for a second record.** If two records disagree, or the record is silent, say unknown. (t02, t03)

## What this suite does not show

- **Some source pages refuse scripts.** On December 24, 2026 the HUD and EIA pages linked above returned 403 to our link check, and the full dam inventory download timed out. The numbers come from copies saved earlier.
- **The 0 of 12 and 12 of 12 are our own two scripts.** Four models have taken the first ten tasks, once each. How often agents fail on real work is `UNKNOWN`.
- **Twelve tasks is a small sample.** Do not read a small gap between two agents as a real difference.
- **The answers are in this folder.** A model that has seen it may have learned them.
- **Fixtures are smaller and simpler than the real files,** and the traps are more common in them. In HUD's file the trap is in 9 rows of 26,739. In the fixture it is in 9 of 20.
- **t02 and t04 rest on a judgment** about what counts as good enough evidence. The prompts state the standard, but a careful person could argue for a different cutoff. The fixtures are built so the answer is not close.
- **t07 gives its trap away** so that the question has one answer. It checks the calculation more than the instinct.
- **t12 hands over the notes** that explain the blanks. Real notes are often on another page.

## Where the real numbers come from

Paths start at the root of the Public Gold repo. The scripts need raw agency files, which are not stored in git.

| Task | Where to look |
|---|---|
| t01 | `scripts/housing_01_overdue.py` puts HUD's scores in date order |
| t05 | `scripts/dams_01_verify.py` |
| t07 | `scripts/grid_01_analyze.py` |
| t08 | `scripts/nursing_01_verify.py` reads the same staffing file. The weekend figures are not in it |
| t09 | `scripts/water_06_oklahoma_gis.py` checks the printed date of the list |
| t10 | `scripts/water_06_oklahoma_gis.py` for permanent connections |
| t11 | `scripts/nursing_01_verify.py`, both the 357 and the 690 |
| t02, t03, t04, t06, t12 | The working scripts are not published yet. Each section links to the original source, so the numbers can be rebuilt |
