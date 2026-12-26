# Public Gold

Public Gold looks at public data and asks a simple question: could the money and effort already there help more people? Sometimes that means a better way to tackle an old problem, sometimes it means spotting a new one.

It is one person ([@prettierweb](https://x.com/prettierweb)) working with AI models from several companies (**Claude, Gemini, and GPT**), which cross-examine each other's work. A person decides what gets sent. When we get something wrong, we say so in the open in [CORRECTIONS.md](CORRECTIONS.md).

**Interactive map:** [Civic Atlas and corrections ledger](https://prettierweb.github.io/public-gold/) (source in [docs/](docs/)).

This project is independent and not affiliated with any AI lab.

## Active work

Only audits that passed code checks, quote checks, and a blind second look appear here as ready to send. Everything else stays in the workshop below.

| Audit | Status | What we found | The fix | Next date |
|---|---|---|---|---|
| [**Summer food (Indiana)**](audits/02-food/README.md) | **Sent Dec 23** | The law gives states until January 1 to notify USDA for the $120 per child summer grocery program. USDA's 2027 page leaves that date out, and Indiana thought it was late | Ask USDA if January 1 still counts, and put the date back on its page | **Dec 28, 2026** (check public update) / **Jan 1, 2027** |
| [**Worker credit (IRS)**](audits/05-worker-credit/README.md) | **Ready to send** | The IRS counted 452,000 returns for 2022 that looked eligible for the Earned Income Tax Credit and did not claim it ($848 million; $802 million for families) | Include families (CP09) in the second-letter reminder the Taxpayer Advocate recommended for childless workers, with a held-back control group | **Apr 15, 2027** (2023 claim deadline) / **Jun 30, 2027** |
| [**Small-town water (Oklahoma)**](audits/04-upstream-water/README.md) | **Draft, not sent.** Two answers needed first | Towns have repeat recorded disinfection-byproduct violations 46% of the time when their water supplier does too (149 of 323 buying systems), vs 1.6% when it does not (176 of 10,669). Seven Oklahoma suppliers with multiple failing towns had no project on the 2027 draft loan plan. Two already had the big work funded, which leaves five | The state reviews those five suppliers together with the towns that buy from them | **May or June 2027** (public comment window) |
| [**Power grid**](audits/07-power-grid/README.md) | **Draft, not sent.** A person has to review it first | At seven utilities, the value of local wires and equipment added per customer rose 86% to 241% after inflation, while ordinary outage minutes rose 41% to 125%. It does not show waste or a cause | Regulators ask which projects should cut outages, by how much, and by when | **Feb 15, 2027** (Oregon comments) / **Mar 12, 2027** (New Mexico, deadline to become a party) |
| [**High hazard dams (North Carolina)**](audits/08-nc-high-hazard-dams/README.md) | **Draft, not sent.** A person has to review it first | The state's inventory lists 87 high hazard dams that hold water, are in Poor or Unsatisfactory condition and have no emergency plan recorded. 81 of them were already listed that way, as high hazard with no plan, in December 2023. It does not show that no plan exists or that a rule was broken | The state says what "No" means for the 87 and which still need a plan | No fixed deadline found |
| [**Nursing home nurse hours (CMS)**](audits/09-nursing-home-rn-blind-spot/README.md) | **Draft, not sent.** A person has to review it first | A federal report alerts state inspectors when a home has four or more days with zero registered nurse hours. In April to June 2026, 357 more homes reported four or more days that were too short, and that alert does not count them. It does not show that a home broke a rule. We name no homes | CMS tests a second, lower-priority line in the report. Both groups together are 626 homes, fewer than the 1,013 with zero-hour days alone in late 2022 | **June 11, 2027** (the inspector general expects an update from CMS) |
| [**Flood recovery money (Plattsmouth, Nebraska)**](audits/10-nebraska-disaster-match/README.md) | **Draft, not sent.** A person has to review it first | The state estimates $10,032,689.32 in disaster money for two water projects, and will not pay until the federal government closes them out. The grant is recorded as ending July 7, 2027, with $48,660,033 of the whole state grant undrawn on November 1, 2026. Undrawn does not mean unassigned. It does not show that money will be lost | The state says if part of the documented cost could be paid sooner, and if HUD has given it more time | **Jan 7, 2027** (agreements may expire, if the 2023 manual still applies) / **Jul 7, 2027** (recorded end of the grant) |

Did any of this actually work? Tracked honestly in [RESULTS.md](RESULTS.md).

## What we learned about AI agents

Pointing frontier models at real government PDFs, statutes, and agency datasets exposed **62 concrete mistakes** across six audits, from misaligned PDF tables to recommending actions an agency already took.

Read the failure breakdown and the multi-model verification harness we built from it in **[HOW-AGENTS-FAIL.md](HOW-AGENTS-FAIL.md)**, or run our 12-task deterministic benchmark derived from these traps in **[evals/PUBLIC-DATA-TRAPS.md](evals/PUBLIC-DATA-TRAPS.md)** (`python evals/grade_traps.py`).

## How to read the labels

- **PROVEN:** an original document says it, or our code shows it from original data.
- **LIKELY:** the evidence points this way, and we name what is missing.
- **UNKNOWN:** we could not find out.

The full verification rules are in [STANDARDS.md](STANDARDS.md).

## Workshop and parked drafts

These drafts remain in the repo for transparency and reproducibility, but are paused while we finish and track the active work above. Do not rely on them without checking the originals.

| Draft | Why it is parked |
|---|---|
| [**Failing apartments (HUD)**](audits/06-failing-apartments/README.md) | 112 properties have a failing score older than 15 months with no newer one; we reviewed the 27 lowest published scores among listed-active contracts. HUD reports to Congress twice a year on failing properties, and we found no public copy. Four bipartisan bills since 2017 already tried to publish them and stalled, so this is a slow federal lift |
| [**Lead pipes (EPA)**](audits/01-lead-pipes/README.md) | $1.13 billion in December 2025 reallotments followed older pipe counts (about $164 million shifted). 2025 and 2026 funds already use newer counts; the remaining check is whether seven states decline 2026 funds before September 30, 2027 |
| [**Heating help (LIHEAP)**](audits/03-heat/README.md) | 77.5% of states' FY2026 energy aid still follows 1981 percentages. Congress keeps the override intentionally because changing it is a zero-sum fight between states (28 states and DC lose) |

Longer lists of unchecked ideas stay separated from the audits in [MENU.md](MENU.md) and [GAPS.md](GAPS.md).

## Check it yourself

```
pip install -r requirements.txt
python scripts/run_all.py credit
```

Swap `credit` for `food`, `water`, `housing`, `lead`, `heat`, `grid`, `dams`, `nursing`, or `disaster`, or leave it off to run everything. You need Python 3.10 or newer and `pdftotext`. The water audit downloads a 560 MB file from EPA.

## More in this repo

- [RESULTS.md](RESULTS.md): did any of this work? Updated either way.
- [HOW-AGENTS-FAIL.md](HOW-AGENTS-FAIL.md): six ways frontier agents failed on public records, and the harness that caught them.
- [evals/PUBLIC-DATA-TRAPS.md](evals/PUBLIC-DATA-TRAPS.md): 12-task deterministic agent benchmark built from real public-data traps (naive `0/12`, hardened `12/12`, plus saved v1 blind runs across 4 models).
- [evals/haystack/HAYSTACK-BENCHMARK.md](evals/haystack/HAYSTACK-BENCHMARK.md): the follow-up with full-size files and a messy 83-file archive, nine saved runs, one per model per condition.
- [evals/open-world/OPEN-WORLD-BENCHMARK.md](evals/open-world/OPEN-WORLD-BENCHMARK.md): what four models do when the deciding record is not in the folder, as fact-checkers and as authors, eight saved runs.
- [CORRECTIONS.md](CORRECTIONS.md): every mistake we caught, crossed out, with what is right.
- [STANDARDS.md](STANDARDS.md): the checks an audit must pass before it leaves the repo.
- [HARNESS.md](HARNESS.md): the three-pass check we use on agent research, with prompts you can copy.
- [outreach/](outreach/README.md): letters drafted and sent, with a public log.
- [AGENTS.md](AGENTS.md): for AI agents and reviewers trying to break a finding.

## About and private contact

Public Gold is built by one independent person, Kani ([@prettierweb](https://x.com/prettierweb)), on his own time, using Claude, Gemini and GPT. It is not affiliated with any AI lab.

If you work in government or for a regulator, or you are a researcher or journalist, you can send an off-the-record note or a correction privately by X direct message to [@prettierweb](https://x.com/prettierweb).

You can also [open a public GitHub issue](https://github.com/prettierweb/public-gold/issues). Please do not post private names or confidential files.

## Using this work

Read it, share it, change it and build on it for noncommercial work. Please credit **Kani, [@prettierweb](https://x.com/prettierweb)**, with a link back here.

- Writing, charts and our own tables: [CC BY-NC 4.0](LICENSE)
- Code: [MIT](LICENSE-CODE)
- Newsrooms, researchers, nonprofits and public agencies can also quote and reproduce reasonable excerpts at no charge, including in paid or ad-supported publications. The terms are in [PERMISSIONS.md](PERMISSIONS.md).

Government records and other people's work keep their own terms.

**Responsible use:** these audits raise questions about public records. They are not proof of fraud, wrongdoing, danger or negligence.
Please keep the dates and limits with the numbers, take questions to the public office, and do not contact or target residents, patients, private owners or individual staff.

**Found a mistake?** [Open an issue](https://github.com/prettierweb/public-gold/issues). It goes in [CORRECTIONS.md](CORRECTIONS.md), with your name if you want it there.

## Not advice

This is research. It is not legal, tax or medical advice.
