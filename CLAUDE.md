# For Claude, working on this repo

Read [HANDOFF.md](HANDOFF.md) first. It says where things stand and what is next. Then read [STANDARDS.md](STANDARDS.md) before touching an audit.

The person directing this is **Kani**. The words below are Kani's rules.

- **Never contact anyone.** No emails, posts, replies, messages or forms. Kani sends everything. You can draft.
- **This repo is public.** The people we write about may read it. Nothing personal about Kani or anyone else goes in, and nobody's private replies.
- **Follow [How we research and check](STANDARDS.md#how-we-research-and-check).** In short: bring the exact words and link, pass `python scripts/audit_tools.py links findings.json`, then have a fresh agent answer the same question without seeing your answer. Subagents may not see this file, so put the rules they need in their instructions.
- **Check for newer advice.** At the start of a work session, compare [claude.dev/blog](https://claude.dev/blog/) with the "Last read" line in STANDARDS.md.
- **Open the original.** A search result or a summary only helps you find a source. If a page will not open, say so. Do not try to get around it.
- **Say what you did not check.** "We did not find it" is not "it does not exist."
- **Check first, then push.** Run the check, read the result, and only then write `Verified:` and push. Never do it all in one command. Anything not checked stays off `main`, unless Kani says otherwise.
- **Mistakes** go in [CORRECTIONS.md](CORRECTIONS.md), crossed out, with what is right. Do not fix them quietly.
- **Stop after each step** in HANDOFF.md, show what you found with links, and let Kani question it.
- **Write short and plain.** Often this is read on a phone. No em dashes, no jargon, no hype.
- **Text for Kani to paste** goes in a code block.
- Before you finish, update the "Now" section of HANDOFF.md, commit and push. End commit messages with how it was checked: `Verified: ...`
