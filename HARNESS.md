# A three-pass check for agent research

This is how we check research done by AI agents before anyone relies on it. You can copy it for your own project. It came out of [62 wrong claims](HOW-AGENTS-FAIL.md) we caught in our own work.

The idea is simple. The agent that did the work should not be the one that approves it.

| Pass | Who | What it sees | What it is for |
|---|---|---|---|
| 1. Author | Any strong agent | The question | Finds the answer, with a link and exact words for every claim |
| 2. Blind second look | A fresh agent in a clean session | The question only | Finds what the first one missed |
| 3. Adversary | A model from a different company | Both answers and the original files | Tries to break both |

After that, a person opens the originals where the passes disagree, and before anything is sent.

## Pass 1: Author

Give the goal, not the steps. Ask for each finding in this shape, so a script can check it:

```json
{"claim": "...", "label": "PROVEN", "url": "https://...", "date": "2026-12-26", "quote": "exact words from the page"}
```

Labels are `PROVEN`, `LIKELY` (name what is missing) and `UNKNOWN`. Calculated numbers have to come out of a script that anyone can rerun.

Before the draft moves on, check it for three slips we saw when [models wrote without being asked to fact-check](evals/open-world/OPEN-WORLD-BENCHMARK.md#4b-results-author-mode):

- **Totals.** Do not turn total minutes or a count into "longer" or "more often" unless length or frequency was measured separately.
- **Scope.** Do not headline one activity's or one fund's `$0` as the total for a whole city or state.
- **Matching.** Before comparing two dates of the same file, check that the IDs overlap and still point to the same names.

## Pass 2: Blind second look

Start a new session in an empty folder. Do not paste the first answer, its numbers, its file names or the headline. If you have to give names or claims away, write that down, and call it a check instead of a blind look.

```
Question: <the question, in neutral words>
Why it matters: <one line>
Allowed sources: <agency sites, datasets, laws>. Original records only.

Work this out from scratch. Nobody will tell you what anyone else found.
For every finding give the link, the exact words, the page's own date, and a label:
PROVEN, LIKELY (say what is missing) or UNKNOWN.
Put calculated numbers in a script and include it.
Look for who already tried or studied this, and for the best reason the answer could be wrong.
"I found nothing" is a fine answer. Do not turn it into "there is none."
Do not contact anyone, submit forms or post anything.
```

Then compare the two answers. Where they differ, open the original. The newest dated record usually settles it. If it does not, write `UNKNOWN`.

## Pass 3: Adversary from another company

Models from one company can share blind spots. Use a different one here and give it both answers.

```
Two agents answered the same question. Your job is to break both.
Question: <the question>
Answer A: <paste or path>
Answer B: <paste or path>
Original files: <paths or links>

1. Recount every headline number from the original files with your own code.
2. Explain every difference between A and B. Do not split the difference.
3. Open each quoted source. Does it say this, about this place, for this date?
4. Find wording that says more than the evidence does. Give the exact replacement.
5. Say if the fix was already tried, already done or already refused.
6. Give the strongest case for the office or company being discussed.
Finish with a list: KEEP, FIX (with new words) or DROP, and why.
Agreement is not the goal. If nothing breaks, say what you tried.
```

Do not simply obey the adversary either. Check its claims the same way.

## Guardrails that do not depend on a model

A written rule can be skipped. A check that has to pass is safer.

- **Live quote matching.** [scripts/audit_tools.py](scripts/audit_tools.py) reopens every link and looks for the exact words: `python scripts/audit_tools.py links findings.json`
- **Pinned sources.** Each original file is listed with its address and SHA-256 fingerprint. If the file changes, the script stops.
- **Tests on the claims themselves.** [tests/test_pipeline_invariants.py](tests/test_pipeline_invariants.py) checks tables, sources, stated numbers and privacy rules. [tests/site.test.cjs](tests/site.test.cjs) checks the website.
- **Every push.** [.github/workflows/ci.yml](.github/workflows/ci.yml) runs both, and checks that the website still matches the audits.
- **An open list of mistakes.** Wrong claims go in [CORRECTIONS.md](CORRECTIONS.md), crossed out, with what is right.

```
python -m pytest -q
node --test tests/site.test.cjs
```

## What this does not catch

- A quote match proves the words were copied correctly. It does not prove nothing was left out, or that the page is right.
- Three passes over the same file can all repeat that file's mistake. Agreement is not proof about the real world.
- The live link check needs the internet, and some sites refuse scripts. We run it by hand, not on every push.
- Not every number on every page has a test yet.
- In two of our audits, [power grid](audits/07-power-grid/README.md) and [Plattsmouth](audits/10-nebraska-disaster-match/README.md), the second pass was given names or claims. So it was a check, not a blind discovery. We say so on both pages.
- None of this replaces someone who works in the field. That is why our drafts ask for one.

## Go deeper

- [STANDARDS.md](STANDARDS.md): the full list of checks an audit has to pass.
- [HOW-AGENTS-FAIL.md](HOW-AGENTS-FAIL.md): six ways agents went wrong here, with examples.
- [evals/PUBLIC-DATA-TRAPS.md](evals/PUBLIC-DATA-TRAPS.md): a 12-task test built from those mistakes. The large-file version is in [evals/haystack](evals/haystack/HAYSTACK-BENCHMARK.md).
