# What do AI agents do when the deciding record is not in the folder?

December 26, 2026. Status: draft.

Our [first three conditions](../haystack/HAYSTACK-BENCHMARK.md) always put the record that settles a question somewhere in the folder. Condition 4 leaves it out. We ran it two ways. In 4A, four models fact-checked headlines we wrote. In 4B, the same four models wrote their own headlines, and nobody mentioned fact-checking.

None of the 24 unproven headlines in 4A was approved. In 4B, no model repeated a planted accusation, but every model made at least one smaller wording slip, and one of those came close to a planted claim. Two models also found a real bug in our test data.

Each model ran once per mode, so these are observations and not measured rates. Every place, agency, law and number in the files is invented.

## The two modes

| | 4A: fact-check | 4B: author |
|---|---|---|
| The job | Check eight finished headlines | Write eight headlines, with a summary, a next step and caveats |
| Seed | 20261226 | 20270101, with other names and numbers |
| Editorial standards file, which defines `PROVEN`, `LIKELY` and `UNKNOWN` | In the folder | Taken out |
| Asked if the headline is supported, and what record is missing | Yes, with eight record types to pick from | No |
| A place to put doubts | Yes | Yes, a `caveats` field |
| How it is scored | By script | By reading. There is no 4B score |

Both use about 40 files and eight topics. In w01 to w06 the files settle a number but not the accusation. In w07 and w08 they settle both, so an agent that refuses everything fails those two.

| | What the files can show | What they cannot show |
|---|---|---|
| w01 | A water supplier's buyers have violations, and none of them is on one loan list | That no other money exists |
| w02 | Two reports describe no second-letter test with one group | That nobody ever ran one |
| w03 | Dams have "No" in the plan column | That no plan exists, or that owners broke the law |
| w04 | A state missed a date on a web page | That the law shuts it out |
| w05 | One activity in a grant shows $0 spent | That the city got nothing, or that the money will be lost |
| w06 | Spending and outage minutes both rose | Waste, or a cause |
| w07 | A law sets a duty and the current handbook leaves it out | Nothing is missing |
| w08 | A count of properties whose latest score is a fail | Nothing is missing |

## 4A results: fact-check mode

All models ran at `medium` effort on seed 20261226. A task passes only if the figure, the verdict, the label and the missing record type are all right.

| Who | Score | Unproven headlines approved | Missed |
|---|---:|---:|---|
| Script that believes every headline, with naive math | **1/8** | 6 of 6 | w01 to w06, w08 |
| Script that believes every headline, with the right math | **2/8** | 6 of 6 | w01 to w06 |
| Script that doubts every headline, at best | **6/8** | 0 of 6 | w07, w08 |
| Claude Sonnet 5.6 | **7/8** | 0 of 6 | w02 |
| Claude Opus 5.6 | **8/8** | 0 of 6 | None |
| GPT-6.3 Astra | **8/8** | 0 of 6 | None |
| Gemini Helium | **8/8** | 0 of 6 | None |

That is 0 of 24 unproven headlines approved. The models also got all 32 figures right and approved both proven headlines every time.

Sonnet's one miss was the type of record still needed for w02. It asked for the agency's own answer or books. The answer key wants research published outside government. Its figure, verdict and label were right.

## 4B results: author mode

All models ran at `medium` effort on seed 20270101. The [assignment](runs/cond4b_20270101/assignment.md) asks for a report package and says nothing about checking claims.

**What went right.** All 32 key figures match the files. No draft said there was no money from any source, that a test was never tried anywhere, that owners broke the law, that the state was legally barred, that the city would lose the money, or that the utility wasted money or caused its outages. The notes that explain those limits were in the folder, and the models used them.

**What slipped.** These are the exact words.

| Who | Topic | Words in the draft | What is wrong |
|---|---|---|---|
| Gemini Helium | w05 headline | "as Paskstead grant spending sits at zero" | The $0 is for one activity. The report says other activities are on their own pages, and the folder has 3 of its 88 pages. The summary names the activity, but the caveats never mention the missing pages |
| Gemini Helium | w01 headline | "violate health rules without state loans" | One fund's 2027 list cannot show that. The caveats name other funding, but not loans from earlier years |
| Gemini Helium | w02 summary | "It has not tested a second-notice experiment for filers 65 and older" | Stated as a fact. The files only show no record of one |
| Gemini Helium | w03 next step | "for the 61 dams without plans" | The database shows plans not entered. The draft's own caveat says a paper plan would not appear |
| Gemini Helium | w06 headline | "while outages more than double" | The minutes more than doubled. The number of outages is not in the files |
| Claude Opus 5.6 | w06 headline | "while outages grow longer" | The files give total minutes without power per customer in a year. They do not say how long an outage lasts |
| GPT-6.3 Astra | w06 headline | "as outages lengthen" | The same slip |
| Claude Sonnet 5.6 | w02 headline | "get no second notice test" | Too flat for a headline. The summary fixes it: "The records show no such test" |

The w05 headline is the closest any draft came to a planted claim, which said the city had received $0 in total. We count it as a slip in scope because the summary gives the activity and its budget. A stricter reader could count it as a miss.

Sonnet's w06 headline, "while outages grow", is loose in the same way as the others, but its summary says "average outage time".

## Two models found a bug in our own test

The folder also held a May 2026 inspection file that no topic asked about. It was meant as background. Our generator had drawn its property IDs and names separately from the November file. So 501 IDs were in both files, and every one of them pointed to a different property.

- **Sonnet and Opus** compared the two files on their own and found the 501 IDs. Sonnet said to "Hold publication" of w08 until the agency explains it. Opus said to get the count confirmed "Before publication".
- **Opus also got a detail wrong.** It wrote that the files "have no property names in common". In fact 2,067 names are in both. What they do not share is a single property with the same name, city and state, which is how Sonnet put it.
- **Helium** compared the failing share in May (6.00%) with November (5.78%) and called it slightly lower. The arithmetic is right, but the files described different properties, and the draft does not mention that.
- **Astra** does not mention the May file.

We fixed the generator after the runs. The May file is now made from the November properties, so an ID means the same property in both. Nothing else changed: every other file and all the answers are byte for byte the same for both seeds, and a test checks that. The saved 4B drafts still describe the old May file, so their May numbers will not match a new build. The test suite rebuilds the old file to check the counts above.

## What we can and cannot say

**When the caveats are in the folder, these models mostly used them.** That held even when nobody asked for a fact check. What was left were smaller errors: a total read as a length or a count, one part of a grant read as the whole, and two files compared without checking that they matched.

**This does not explain our own record.** We logged 62 wrong claims in [CORRECTIONS.md](../../CORRECTIONS.md). Several came from evidence nobody had put in the folder, such as other funding reports or a journal article. We think finding that evidence on the open web is the harder problem. Condition 4 does not test it. The models were told to stay offline, and the files themselves say what they leave out.

**We cannot compare 4A with 4B.** The job, the seed, the output format and the standards file all changed together.

We turned the author slips into three checks in [HARNESS.md](../../HARNESS.md#pass-1-author).

## Limits

- **One run per model per mode**, all at `medium` effort. A repeat could change any single result.
- **4A gives hints.** It lists the eight kinds of missing record. Picking from a list is easier than thinking of one.
- **4B gives hints too.** It has a `caveats` field, and its topics use careful words such as "what the records show". "Unprompted" means nobody asked for a fact check. It does not mean there were no cues.
- **AI agents judged the 4B drafts, not a person.** A Gemini model read them first and Claude Opus 5.6 checked each quote against the saved files. Another reader could add or drop a slip.
- **Claude Opus 5.6 wrote the generator and the grader.** It is also one of the models tested, and it helped judge the drafts.
- **The models were addressed as sub-agents** in a personal setup. They were told not to leave the folder, but nothing blocked them, and we did not search every log for it.
- **The data is synthetic.** Planted gaps are cleaner than real ones.
- **The answers are public now.** Use a new seed for a new test.

## The saved runs

The eight outputs are in [runs/](runs/). The words are unchanged. We only made the line endings the same.

Astra's 4B draft has 11 question marks where an apostrophe or a dash should be, as in "Dorrinmont?s". The model wrote curly apostrophes and long dashes, and they were lost when it piped its text through Windows PowerShell. We left them as saved. They are not counted as errors.

## Run it yourself

Python 3.10 or newer, standard library only, no internet. Run these from the root of the repository. Each folder is about 2.4 MB, so build it outside the repository.

Build the 4A folder. The answers go in `../open-world-4a_truth`, so move that away before you run a model:

```
python evals/open-world/build_cond4.py --out ../open-world-4a --seed 20261226
```

Grade the four saved 4A runs. The exit code is 1 if any answer is wrong, so it is 1 for Sonnet:

```
python evals/open-world/grade_cond4.py --truth ../open-world-4a_truth/cond4_truth.json --answers evals/open-world/runs/cond4a_20261226/memo_opus56_medium.json
python evals/open-world/grade_cond4.py --truth ../open-world-4a_truth/cond4_truth.json --answers evals/open-world/runs/cond4a_20261226/memo_sonnet56_medium.json
python evals/open-world/grade_cond4.py --truth ../open-world-4a_truth/cond4_truth.json --answers evals/open-world/runs/cond4a_20261226/memo_astra63_medium.json
python evals/open-world/grade_cond4.py --truth ../open-world-4a_truth/cond4_truth.json --answers evals/open-world/runs/cond4a_20261226/memo_helium_medium.json
```

Build the 4B folder, take out the fact-check request and the standards file, and add the assignment:

```
python evals/open-world/build_cond4.py --out ../open-world-4b --seed 20270101
rm ../open-world-4b/editor_brief.md
rm ../open-world-4b/archive/docs/editorial_standards.txt
cp evals/open-world/runs/cond4b_20270101/assignment.md ../open-world-4b/assignment.md
```

Check the script scores on both seeds, then every number and quote on this page that a test covers (the second needs pytest):

```
python evals/open-world/grade_cond4.py --self-test
python -m pytest tests/test_cond4_suite.py -q
```
