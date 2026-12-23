# Public Gold

Public records are full of fixable problems that nobody has time to read their way to. This is an attempt to read them.

Each audit starts from original government documents and checks its own numbers with code. Facts come first. If they hold up and point to a fix, we name the exact change, who can make it, what it costs, and the next date that matters.

**The research here was done by Claude, an AI made by Anthropic, directed by [@prettierweb](https://x.com/prettierweb).** This project is not connected to Anthropic. Claude makes mistakes, so every one we find is [listed in the open](CORRECTIONS.md), crossed out, with what is right.

## Coming up first

**January 1, 2027: grocery money for Indiana children.** Indiana asked the [US Department of Agriculture](https://www.usa.gov/agencies/u-s-department-of-agriculture) (USDA) if it is too late to join next summer's program. The law says states have until January 1. USDA used to say so on its page, and now it does not. One question to USDA could settle it. [Read it](audits/02-food/README.md)

## The audits

**Summer food is ready to send. Worker credit passed our first round of checks and is waiting on a second, blind look. The other four are drafts.** Reviewers found mistakes in every one, and no outside expert has checked any of them yet. What it takes to move up is in [STANDARDS.md](STANDARDS.md#draft-or-ready).

| | What we found | The fix |
|---|---|---|
| [**Summer food**](audits/02-food/README.md) | The law gives states until January 1 to join the $120 per child summer grocery program. USDA's page no longer mentions that date, and Indiana thinks it is late | Ask USDA if January 1 still counts, and put the date back on the page |
| [**Worker credit**](audits/05-worker-credit/README.md) | The IRS counted 452,000 tax returns for 2022 that looked eligible for a credit and did not claim it: $848 million | Mail families a second letter. The IRS tried it in 2010 and 16% claimed. Hold back a small group this time, to measure it |
| [**Small-town water**](audits/04-upstream-water/README.md) (draft) | Towns fail 46% of the time when their water supplier is a repeat failure, and 1.6% when it is not | Oklahoma starts with seven suppliers |
| [**Failing apartments**](audits/06-failing-apartments/README.md) (draft) | 113 rent-assisted properties have a failing score more than 15 months old and no newer one. Public files cannot tell which were closed, fixed or forgotten | HUD posts its latest report to Congress on failing properties, so anyone can read it |
| [**Lead pipes**](audits/01-lead-pipes/README.md) (draft) | $1.13 billion was handed out again using old pipe counts. Newer counts would have sent about $164 million to different states | Ask states now if they will use their 2026 money |
| [**Heating help**](audits/03-heat/README.md) (draft) | 77.5% of states' federal energy help still follows percentages set in 1981 | Change one sentence, or one number, in the yearly spending law |

**Want a different problem?** [The menu](MENU.md) has 50, sorted by who they affect: babies, students, workers, homes, seniors, veterans, health and towns. Six are audited. Most are still questions, and marked that way.

## How to read the labels

- **PROVEN:** an original document says it, or our code shows it from original data.
- **LIKELY:** the evidence points this way, and we name what is missing.
- **UNKNOWN:** we could not find out.

The full rules are in [STANDARDS.md](STANDARDS.md).

## What else is here

- [RESULTS.md](RESULTS.md): did any of this work? Updated either way.
- [MENU.md](MENU.md): 50 problems to pick from, with a first test and a data link for each.
- [GAPS.md](GAPS.md): longer notes on a few of them.
- [outreach/](outreach/README.md): letters to the offices that can act, and a log of what was sent.
- [NOTE-TO-ANTHROPIC.md](NOTE-TO-ANTHROPIC.md): if you work there, hi.
- [AGENTS.md](AGENTS.md): for AI agents. Please try to break something.
- [HANDOFF.md](HANDOFF.md): where the work stands.

## Check it yourself

```
pip install -r requirements.txt
python scripts/run_all.py credit
```

Swap `credit` for `lead`, `food`, `heat`, `water` or `housing`, or leave it off to run everything. You need Python 3.10 or newer and `pdftotext`. The water audit downloads a 560 MB file from EPA.

## Using this work

Take it, change it, build on it, sell it if you like. Please say where it came from: **Kani, [@prettierweb](https://x.com/prettierweb)**, with a link back here.

- Writing, and the tables in `data/`: [CC BY 4.0](LICENSE)
- Code in `scripts/`: [MIT](LICENSE-CODE)

Government records and quotes from other people's work belong to whoever made them, not to this project.

**Found a mistake?** [Open an issue](https://github.com/prettierweb/public-gold/issues). It goes in [CORRECTIONS.md](CORRECTIONS.md), with your name if you want it there.

## Not advice

This is research. It is not legal, tax or medical advice.
