# Standards

Every audit in this repo has to clear these before it is called done.

1. **Original source or it does not go in.** Every number links to the agency, law, or dataset it came from. News articles and search summaries can point to a source. They are never the source.
2. **Reproducible.** Numbers we calculated come out of a script in `scripts/`. Raw files are fetched by script and listed with their web address and SHA-256 in `data/SOURCES.csv`.
3. **Every claim is labeled.**
   - `PROVEN`: an original document says it, or a script shows it from original data.
   - `LIKELY`: the evidence points this way, with a named gap.
   - `UNKNOWN`: we could not find out. We say so.
4. **Look for the reason we are wrong.** Each audit has a "How this could be wrong" section, and has to include the strongest case for the way things work now.
5. **No villains.** Say what the rule or number does. Do not guess at motives.
6. **A fix needs an owner.** Name the office or role that can make the change, the exact words or action, what it costs, and the next date it matters.
7. **Say what the money buys.** Turn dollars into homes, meals, or bills, and show the assumption used.
8. **Plain words.** Someone with no policy background should be able to read it once and get it.

## The "can it really get built" test

A fix is not finished until the audit answers all of these:

- **The exact change.** The words, the rule, or the equipment.
- **Who does it.** The office that decides, and the kind of contractor or free help that does the work.
- **What it costs.** Real prices paid or requested by similar places, not a guess.
- **How it could make things worse.** And the check that prevents it.
- **How it stays lean.** One measurable result, a date, and someone who has to report it.
- **What could stall it.** Named, with a way around it.

We do not recommend specific companies. Public work has to be bid, and a public repo should not look like an ad. We say what to ask for and how to check it.
