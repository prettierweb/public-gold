# Standards

Every audit in this repo has to clear these before it is called done.

**Facts first. A fix is optional.** An audit can end with "here is what is true, and here is what we could not find out." We do not write a fix until the facts have been checked, and we do not add one just to have an ending.

**The same fact reads the same everywhere.** A number, date or name has one source. If it changes, it changes in every file that uses it, in the same commit. If two sources disagree, we show both.

1. **Original source or it does not go in.** Every number links to the agency, law, or dataset it came from. News articles and search summaries can point to a source. They are never the source.
2. **Reproducible.** Numbers we calculated come out of a script in `scripts/`. Raw files are fetched by script and listed with their web address and SHA-256 in `data/SOURCES.csv`.
3. **Every claim is labeled.**
   - `PROVEN`: an original document says it, or a script shows it from original data.
   - `LIKELY`: the evidence points this way, with a named gap.
   - `UNKNOWN`: we could not find out. We say so.
4. **Look for the reason we are wrong.** Each audit has a "How this could be wrong" section, and has to include the strongest case for the way things work now.
5. **No villains.** Say what the rule or number does. Do not guess at motives.
6. **If there is a fix, it needs an owner.** Name the office or role that can make the change, the exact words or action, what it costs, and the next date it matters.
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

## Checks that come from our own mistakes

Every one of these is here because we got it wrong once. See [CORRECTIONS.md](CORRECTIONS.md). An audit has to pass all of them.

1. **Has this fix been tried?** Find out who tried it or asked for it, what happened, and what the agency answered. Do this before writing the fix. (Automatic tax credit payments, second letters, the 2024 USDA memo.)
2. **Read everything the office has said about the rule.** The law, the rule, the memos, the forms, and the web page, for this year and past years. If they disagree, say so. (Lead pipe formula, summer food dates.)
3. **Is it still true this week?** Open the newest statement from the office we are writing to. Never tell someone to do what they already did. (Indiana's notice, 2026 pipe money, towns with no recent violation.)
4. **A file says what the file says.** "Listed as active" is not "active." (Apartment contracts, "privately owned.")
5. **Do not promise a result.** Say what a fix did where it was tried, or call it a test. ("Fix one plant, help nine towns.")
6. **Name exactly what was counted, once.** Suppliers or plants, states or states plus DC, unclaimed at filing or unclaimed for good. Do not add up numbers the source says not to add. (43 suppliers, $172 million, 30 states, $1.0 billion.)
7. **"We did not find" is not "there is none."** (No public plan, nobody broke a rule.)
8. **Read the sentences around any words we want changed.** (Heating help bill.)
9. **Check the first year, not only the end point.** (The "gentler" heating change.)
10. **Give the office its best answer before we criticize it.** (HUD's inspection order.)
11. **Could acting on this hurt the person who acts?** Say so before they act. (Late filers, the sworn statement on Schedule 3-A.)
12. **Could chance explain it?** Test that, and say how. (Towns behind shared suppliers.)

## Draft or ready

- **Draft:** where every audit starts.
- **Ready to send:** passes every check on this page, every claim has its exact line and link, a fresh reviewer has tried to break it, and being wrong would harm no one.
- **Confirmed:** someone who works on the subject has read it and agreed. Claude cannot give this label.

These checks are not edited in the same commit as an audit they judge.
