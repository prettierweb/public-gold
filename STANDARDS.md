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
8. **Plain words.** Someone with no policy background should be able to read it once and get it. The first time an agency or program comes up on a page, say what it is and link it. Spell out short forms. Name every link by where it goes, like "KSHB TV, June 24, 2026," not by a bare date. Start with what happened, then the words a reader needs, then the detail.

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

## How we research and check

Written December 23, 2026, from what went wrong that day and from Anthropic's newest advice. It applies to every agent, on any machine.

1. **Give the goal, not the steps.** Tell an agent the question, why it matters, what a good answer looks like, and what it must not do. Let it choose how. Ask it to keep searches narrow and print only the lines it needs.
2. **Every finding brings its proof.** The link, the exact words, and the page's own date.
3. **The quote check has to pass.** Save findings as JSON and run `python scripts/audit_tools.py links findings.json`. It reopens every page and looks for the words. Read a blocked page by hand in a normal browser, or drop it.
4. **Then a blind second look, for claims that matter:** anything in a letter, in a headline, or about a named place or person. A fresh agent gets the question and never sees the first answer. The quote check cannot do this job. It proves we copied correctly, not that we found everything. On December 23 we looked up three buildings twice, and two came back different.
5. **If the two disagree, open the originals.** The newest dated record usually settles it. If it does not, write UNKNOWN or ask Kani.
6. **"One search found nothing" is all one search can say.** Unknown is a real answer.
7. **Check finished work once, against this page.** Do not add review rounds in the middle, or keep rechecking what passed.
8. **A person looks where it counts:** where two looks disagree, before anything leaves this repo, and at any three claims Kani picks.
9. **Stay current.** At the start of a work session, look for posts on [claude.dev/blog](https://claude.dev/blog/) newer than the last one below. Read the post itself, not a summary. If it changes how we should work, update this section and say why.

**Last read: December 21, 2026.** What the newest posts say, in short:

- [Getting the most out of Opus 5.6](https://claude.dev/blog/getting-the-most-out-of-opus-5-6/) (December 21). Hand over the whole problem, say how it will be judged, and leave the steps open. This model already checks itself, so say how much checking you want. In research it reads more than it needs, so ask for narrow searches and small outputs. Have a fresh agent critique finished work. Do not simply obey other agents.
- [Rethinking Claude Code best practices](https://claude.dev/blog/rethinking-claude-code-best-practices/) (December 16). A written rule can be skipped. A check that must pass is safer. Say why a rule exists, and drop shouting and old rules. The agent that did the work should not be the one that approves it.
- [How code review kept up](https://claude.dev/blog/our-prs-doubled-every-45-days/) (December 8). Decide what a person must look at by studying what really went wrong before. For us that record is [CORRECTIONS.md](CORRECTIONS.md).
- [Unhobbling agent harnesses](https://claude.dev/blog/unhobbling-agent-harnesses/) (December 8). "Double-check everything" instructions and reviews at every step add cost, and in their small test did not improve results. Check finished work against clear criteria.

These posts are mostly about code. The blind second look for missed facts is our own addition.

## Draft or ready

- **Draft:** where every audit starts.
- **Ready to send:** passes every check on this page, every claim has its exact line and link, a fresh reviewer has tried to break it, a blind second look agreed or the difference was settled, and being wrong would harm no one.
- **Confirmed:** someone who works on the subject has read it and agreed. Claude cannot give this label.

These checks are not edited in the same commit as an audit they judge.
