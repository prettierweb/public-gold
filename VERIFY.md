# Verify Public Gold

Start: `python scripts/run_all.py <lead|food|heat|water|credit|housing|grid|dams|nursing|disaster>`, ready when it prints `Rebuilt:`
Look: the front page and the changed audit on GitHub, desktop and phone width. Read it as a stranger would.
Quick: `git status data/clean` after a rebuild. Any changed table is either explained or a bug.

## Breakages (trigger -> check, date)
- touches a PDF table reader -> compare dollars by state with a second table (Dec 22: money landed beside the wrong states)
- touches a legal claim -> open the original law, rule and any agency memo that explains it (Dec 22: missed USDA's 2024 memo)
- touches "still" or "keeps" -> check for a violation in the last two years (Dec 22: 25 of 95 towns had none)
- changes any number in a README -> search the repo for the old number (RESULTS, claims.json, outreach, front page)
- touches a script that writes `data/clean` -> only one script may write each table, and sorts need a tie-breaker (Dec 22: two water scripts wrote the same file)
- touches the quote checker in `scripts/audit_tools.py` -> run `links` on one real quote and one with a changed number. The changed one has to fail (Dec 23: it first missed real quotes because of spacing around links)
- touches any dam file or page -> run `python scripts/dams_01_verify.py --raw`. It stops if a private owner's name, a dam name or any coordinate got in (Dec 24: about a quarter of the North Carolina dams on the list share a word with the owner's name. Dec 25: 625 exact points were taken out, because many of these dams are on private land)
- touches any apartment lookup or table -> run `python scripts/run_all.py housing`. Sites with 12 homes or fewer, or in Section 202 or 811, stay unnamed. No street address, single resident complaint or fire report goes in (Dec 25: two links led to one resident's complaint each)
- touches any nursing home file or page -> run `python scripts/nursing_01_verify.py --raw`. It stops if a home, company or chain name or a provider number got in. Keep home-level tables and maps in `swarm/` or `data/raw/` (Dec 24: a third look found the first map and table identified homes even with names removed)
- touches the Plattsmouth page, table or letter -> run `python scripts/disaster_01_verify.py --raw`, and look for a newer HUD or state report. Read page 111 as an image or with `pdftotext -table` (Dec 24: plain copied text put the state's $116,317.54 beside the Military Department)
