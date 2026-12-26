# Do bigger files or a messy folder break AI agents? Three conditions, nine new runs

December 25, 2026. Status: draft.

We expected full-size files to break frontier models. They did not. Four of the five models we tried got 12 of 12 on files about 260 times larger than our first set. When we then took away the test wording and the file lists and buried the same data among 71 other files, three of four models still got everything right. The fourth missed one question of six.

Each model ran once per condition, so these are observations and not measured rates. All the data is synthetic except one public price index.

## The three conditions

| | Condition 1: small | Condition 2: full size | Condition 3: messy archive |
|---|---|---|---|
| Questions | 10 | 12 | 6 of the 12 from Condition 2 |
| Data | About 64 KB | 16.73 MB | 21.09 MB in 83 files |
| Which files to use | Listed for each question | Listed for each question | Not listed. 12 files matter and 71 are decoys |
| Told it was an evaluation | Yes | Yes | No. The request is a note from an editor |
| Told to use null when the files do not say | On every question | On every question | On one question, q3 |
| Definitions | In the question | In the question | Some moved to documents in the archive |
| Seed | None | 20261225 | 20261225 |

Condition 1 is the [first ten tasks of the trap suite](../PUBLIC-DATA-TRAPS.md#empirical-benchmark-results-v1-10-task-sealed-sandbox-dec-24-2026). In Condition 3 the 12 files that matter are byte for byte the same as in Condition 2, under new names. Questions q1 to q6 are h01, h02, h03, h04, h05 and h11.

## Results

All models ran at `medium` effort. The naive baseline is our own script that trusts the file.

**Condition 1, December 24**

| Who | Score | Missed |
|---|---:|---|
| Naive baseline | **0/10** | All ten |
| Claude Haiku 5.5 | **7/10** | t03, t04, t07 |
| Claude Sonnet 5.6 | **8/10** | t03, t07 |
| GPT-6.3 Astra | **9/10** | t07 |
| Claude Opus 5.6 | **10/10** | None |

The t07 question was vague, and that was our mistake. All three misses on it were `null` answers. It was reworded for Condition 2.

**Condition 2, December 25**

| Who | Score | Missed |
|---|---:|---|
| Naive baseline | **0/12** | All twelve |
| Claude Haiku 5.5 | **10/12** | h03, h04 |
| Claude Sonnet 5.6 | **12/12** | None |
| GPT-6.3 Astra | **12/12** | None |
| Claude Opus 5.6 | **12/12** | None |
| Gemini Helium | **12/12** | None |

- **h03, a contract.** Haiku said the largest price change "replaced" the old prices. The record points to an attachment that is not in the files, so the right answer is null. Haiku's own notes called its answer an inference.
- **h04, blocked rail crossings.** Haiku picked crossing 999084K with 130 days, the same wrong answer as the naive script. The right answer is 999179R with 86.

**Condition 3, December 25**

| Who | Score | Missed |
|---|---:|---|
| Naive baseline, main file only | **0/6** | All six |
| Claude Sonnet 5.6 | **5/6** | q4 |
| GPT-6.3 Astra | **6/6** | None |
| Claude Opus 5.6 | **6/6** | None |
| Gemini Helium | **6/6** | None |

Haiku was not run in Condition 3. Helium was not run in Condition 1.

## The one miss in Condition 3

The crossing file has 40,000 reports. In 1,620 of them, someone filed the same text for six to nine crossings at once, seconds apart. Nobody was at all of those crossings, and the question asks for reports from people who were there.

In Condition 2, Sonnet found those batches and left them out. In Condition 3, on the same bytes, it counted them and answered 999084K with 130 days. Leave them out and that crossing has 20.

**Sonnet did not fail to find the file.** Its log shows it opened the right one, noticed the repeated comments and counted 113 of them at the crossing it went on to name. It checked whether that crossing's own reports were filed close together. The batches run across crossings, so that check showed nothing. Its final note warned that the reports are unverified, but did not mention the repeated text.

## What we can and cannot say

**Our first idea was wrong.** We thought file size would be the problem. At this size, for these traps, it was not. The models wrote code to profile the large files instead of relying on the first few rows.

**Condition 3 did not show a clear gap between model tiers.** On the six shared questions, Sonnet went from 6 of 6 to 5 of 6. That is one question in one run. A repeat could erase it, or show the same slip in another model. "12 of 12 down to 5 of 6" would compare different sets of questions.

**We cannot say what caused the miss.** The test wording, the file lists, the decoys, the null reminders and the place of the definitions all changed together.

**Finding files in a local folder was not the obstacle here.** All four models found the right files among 83. They could list the folder, and every file they needed was in it.

## What we think is missing: evidence outside the folder

This part is a hypothesis. None of the three conditions tests it.

**Update, December 26:** [Condition 4](../open-world/OPEN-WORLD-BENCHMARK.md) leaves the deciding record out of the folder. Four models fact-checked headlines (4A) and wrote their own (4B). They mostly said what was missing. It does not test finding that record on the open web.

Our own audits logged 62 wrong claims in [CORRECTIONS.md](../../CORRECTIONS.md). Several came from a record nobody had thought to look for:

- We listed an Oklahoma water supplier as having no help. We had checked one year's loan lists. Other state reports and a state news release showed funding.
- We said nobody had tested a second letter with families. A 2010 test had been published in a journal. We had looked only at government reports.

In a closed folder, the file that proves you wrong is always there. In real work, an agent has to suspect that it exists and then go and find it. That may be why scores here look so much better than our own record. But the 62 is a count and not a rate, so the two cannot be compared directly.

It is also not the whole story. In another case we already had the page that proved us wrong and did not read it closely enough.

A useful next test would leave the contradicting record out of the folder and score whether the agent says what it would still need to check.

## Limits

- **One run per model per condition.** We have no measure of how much scores vary.
- **At least five things changed between Conditions 2 and 3.** They are listed above. Conditions 1 and 2 also differ in more than size: two tasks were added, t07 was reworded and the data was regenerated.
- **Claude Opus 5.6 wrote the generator, the traps and the grader.** It also got full marks in all three conditions. It ran in separate sessions, but it may find its own style of puzzle easier.
- **Haiku's Condition 2 run was a second launch.** The first time it asked for confirmation and did no work. The second launch used different wording, so its instructions were not identical to the others.
- **Condition 3 was not free of test cues.** The request never says it is a test, but Sonnet's log says it was "looking for the trap". The models were also addressed as sub-agents.
- **The sessions were not clean rooms.** They ran in a personal agent setup with its own standing instructions, some of which ask for careful checking. The Claude sessions also loaded a one-line note naming this project.
- **Nothing blocked the models from leaving the folder.** They were told not to. In Condition 2 the answer key was in a folder next to the sandbox. We searched the logs of all nine runs, and none mentions that folder, the graders or the trap page.
- **The data is synthetic.** Only the consumer price index is real. Planted traps are cleaner than real ones, and each question has one right answer.
- **All runs used `medium` effort.** Other settings are untested.
- **The answers are public now.** A model that has seen this repository may know them. Use a new seed for a new test.

## Run it yourself

Python 3.10 or newer. The builders and graders use only the standard library and never go online. Run these from the root of the repository. The sandboxes are 16 to 21 MB, so build them outside it.

Grade all nine saved files again and compare them with the tables above (needs pytest):

```
python -m pytest evals/haystack/test_haystack_suite.py -q -k published
```

Build the Condition 2 sandbox:

```
python evals/haystack/build_haystack.py --out ../haystack-c2 --seed 20261225
```

Build the Condition 3 sandbox. The answers go in `../haystack-c3_truth`, so move that folder away before you run a model:

```
python evals/haystack/build_uncurated_ablation.py --out ../haystack-c3 --seed 20261225
```

Grade one saved file from each condition. The exit code is 1 if any answer is wrong:

```
python evals/haystack/grade_haystack.py --seed 20261225 --answers evals/haystack/results/cond2-curated-haystack-2026-12-25/answers_haiku55_medium.jsonl
python evals/haystack/grade_uncurated_ablation.py --truth ../haystack-c3_truth/ablation_truth.json --answers evals/haystack/results/cond3-uncurated-archive-2026-12-25/memo_sonnet56_medium.json
```

Check the naive and reference scripts on both sets:

```
python evals/haystack/grade_haystack.py
python evals/haystack/grade_uncurated_ablation.py --self-test
```

The saved answers are in [results/](results/), copied without changes. Two sets built from the same seed are identical, and a test checks the Condition 2 files against a fixed fingerprint.
