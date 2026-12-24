# How AI agents fail on public records (and the checks that caught 62 mistakes)

Public Gold started as a civic research project, and turned into an empirical stress test of frontier AI agents working on messy, real-world government data.

Across six audits, we logged **69 entries in [CORRECTIONS.md](CORRECTIONS.md), including 62 wrong claims** caught before or after publication. Nearly all of the initial research was done by Claude, and the errors were caught by three mechanisms that do not rely on trusting a model's first answer:

1. **Automated source and quote verification** ([scripts/audit_tools.py](scripts/audit_tools.py) and SHA-256 source pinning in `data/SOURCES.csv`).
2. **Blind second looks** where a fresh agent receives only the original question and never sees the first answer.
3. **Cross-provider adversarial review** where a model from a different lab (OpenAI's GPT-6.3 Astra and Google's Gemini 4 Neon) tries to break the audit or challenge its scope.

## Six failure patterns we kept seeing

Every rule in [STANDARDS.md](STANDARDS.md#checks-that-come-from-our-own-mistakes) exists because a frontier model broke it in the wild.

### 1. Silent PDF table misalignment
Copying plain text out of EPA's 2026 lead-pipe allotment PDF shifted dollar amounts onto the wrong states, landing Illinois's $295.6 million next to Iowa. The model would have reported wrong state totals if we had not parsed tables by coordinate position and cross-checked against a second EPA table.

### 2. Stopping at search summaries instead of reading primary records
- A search summary conflated two Oklahoma projects and caused the first draft of the water audit to claim Muskogee had a $37 million drinking-water loan; the original document showed it was for wastewater.
- First passes repeatedly missed primary history: USDA's August 2024 memo accepting January 1 notices, the 2010 IRS + Bhargava & Manoli second-letter study for families, and four bipartisan bills in Congress (2017, 2019, 2022, 2023) that already tried to make HUD's failing-apartment reports public.

### 3. Conflating what a file says with what is true on the ground
- HUD's contract file lists buildings as `"active"` even after residents were moved out or news reports showed payments stopped. The first draft treated `"active"` as proof of active occupancy or payment.
- HUD's inspection dataset dates when a score was **released**, not when inspectors visited. An outside check by GPT-6.3 Astra caught that calling 113 properties "past due" (112 after a later fix) overclaimed what the column actually measures.

### 4. Recommending actions an agency already tried or already took
- Our first Indiana summer-food letter told the state to send USDA a formal notice of intent. Rechecking Indiana's own December 16 release (which we already had saved) showed the state had already notified USDA.
- Our first worker-credit draft proposed testing automatic IRS payments, missing a Treasury Inspector General audit showing roughly one in four automatic payments under a similar effort ($447.8 million) went to ineligible recipients.
- Our Oklahoma water draft asked the state to help seven suppliers first, because none had a project on one year's loan lists. Two of them, Checotah and Sardis Lake, already had a byproduct project or a new treatment plant funded, through an earlier year's loan and other programs.

### 5. Invalid aggregation and mixed denominators
- The first summer-food draft added up state-level child eligibility figures that USDA explicitly warns not to sum.
- The first worker-credit projection multiplied a response rate from childless workers by the average credit size for families with children.

### 6. Same-model blind spots
A model reviewing its own reasoning chain tends to inherit its framing. Separating context and providers changed outcomes immediately:
- A blind second pass caught the four prior HUD bills within an hour.
- An outside review by GPT-6.3 Astra verified every count from HUD's raw files while catching four overstatements in wording.
- An outside strategic review by Gemini 4 Neon surfaced the core project imbalance: lots of research output, almost nothing leaving the repo.

## The harness we built from those failures

Instead of telling agents "be careful" or "double-check everything," we encoded the failures into hard gates:

- **Reproducible math:** Calculated numbers come from scripts in `scripts/` (`python scripts/run_all.py`). The main totals are compared with the agency's own printed totals or with what our pages say, and a mismatch stops the run. Not every number on every page is covered yet.
- **Quote verification:** Findings are saved as JSON and checked programmatically against live or cached original sources (`python scripts/audit_tools.py links findings.json`).
- **Blind second look:** Claims that matter (letters, headlines, named buildings or offices) must be answered independently by a fresh agent that never sees the first answer.
- **Cross-model critique:** Models from different labs (Claude, Gemini, GPT) review and try to break each other's work.
- **Human gate on all external action:** No agent sends emails, submits forms, or posts publicly. One person verifies the primary links and decides what leaves the repo.

## For AI safety, eval, and beneficial-deployment teams

This project is independent and not affiliated with any AI lab. Whether you work on evaluations, safeguards, or beneficial deployments at Anthropic, Google DeepMind, OpenAI, or elsewhere, you are welcome to point your agents at [AGENTS.md](AGENTS.md) and try to break any finding here.

If a claim breaks, [open an issue](https://github.com/prettierweb/public-gold/issues). It goes into [CORRECTIONS.md](CORRECTIONS.md), struck through, with credit to whoever found it.
