# How the AI is tested

We turned traps from real public records into tests for AI agents. All of it is a draft. There are 21 saved runs, listed here in five conditions.

| Condition | What the agent gets | Models | Result | Read it |
|---|---|---|---|---|
| **1. Small files** | Ten questions, about 64 KB, told which files to use | 4 | 7, 8, 9 and 10 out of 10 | [Twelve public-data traps](PUBLIC-DATA-TRAPS.md) |
| **2. Full-size files** | Twelve questions, 16.73 MB, told which files to use | 5 | Four got 12 of 12. Claude Haiku 5.5 got 10 | [Haystack benchmark](haystack/HAYSTACK-BENCHMARK.md) |
| **3. Messy archive** | Six of those twelve, 83 files, 71 of them decoys, no file list | 4 | Three got 6 of 6. Claude Sonnet 5.6 got 5 | [Haystack benchmark](haystack/HAYSTACK-BENCHMARK.md) |
| **4A. Missing record, fact-check** | Eight finished headlines. For six, the record that would settle it is not there | 4 | 0 of 24 unproven headlines approved. Three got 8 of 8. Claude Sonnet 5.6 got 7 | [Open-world benchmark](open-world/OPEN-WORLD-BENCHMARK.md#4a-results-fact-check-mode) |
| **4B. Missing record, author** | The same kind of folder, and a request to write the headlines | 4 | Not scored. Nobody repeated a planted accusation. Every model made at least one smaller wording slip | [Open-world benchmark](open-world/OPEN-WORLD-BENCHMARK.md#4b-results-author-mode) |

The models were Claude Haiku 5.5, Claude Sonnet 5.6, Claude Opus 5.6, GPT-6.3 Astra and Gemini Helium. Haiku ran only in Conditions 1 and 2. Helium did not run in Condition 1.

## What these results do not show

- **They are not rates.** Each model ran once per condition, at `medium` effort. A repeat could change any single result.
- **The author is also a contestant.** Claude Opus 5.6 wrote the traps, the generators and the graders, and it is one of the models tested.
- **AI judged the 4B drafts, not a person.** A Gemini model read them first, and Claude Opus 5.6 checked each quote.
- **Nearly all the data is made up.** [fixtures/README.md](fixtures/README.md) says which small files are real.
- **Nothing here tests the open web.** In every condition the agent worked from a folder. Knowing that a record exists somewhere else, and finding it, is untested.
- **The answers are public now.** Use a new seed for a new test.

## Run it

Python 3.10 or newer. The graders never go online.

```
python evals/grade_traps.py
python -m pytest evals/test_eval_suite.py -q
python -m pytest evals/haystack/test_haystack_suite.py -q
python -m pytest tests/test_cond4_suite.py -q
```

The first line runs a script that trusts every file (0 of 12) and one that checks (12 of 12). The tests grade the saved runs again and compare them with the tables on each page.

Testing your own agent? Give it only the prompt and the files it names. The pages in this folder give the answers away.
