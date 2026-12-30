# Public Gold

Public Gold reads public records and asks one question: could the money and effort already there help more people? When the evidence holds up, we draft one short letter to the office that can act, and track what happens.

**December 30, 2026:** 10 audits: 1 sent, 1 ready to send, 5 drafts and 3 parked. Five have maps. No outside expert has confirmed any of them yet.

[![The Power grid map in the Civic Atlas](docs/atlas-preview.png)](https://prettierweb.github.io/public-gold/)

*The live atlas. At seven chosen utilities, equipment added and outage minutes both rose. That does not show waste or a cause.*

**[Explore the 5 maps](https://prettierweb.github.io/public-gold/)** | **[Read all 10 audits](audits/README.md)** and [results](RESULTS.md) | **[See how the AI is tested](evals/README.md)**

## One audit, start to finish

By law, states have until January 1 to tell the US Department of Agriculture (USDA) they want a $120 per child summer grocery program. USDA's 2027 page leaves that date out, and Indiana thought it was late. On December 23, 2026 we [wrote to the state](outreach/indiana-summer-food.md) with the law, the rule and what USDA said in 2024. It replied the same day, and we are waiting for a public answer, which goes in [RESULTS.md](RESULTS.md) either way. [Read the audit](audits/02-food/README.md)

## The 10 audits

**Active**

| # | Audit | What the records show | Status | Map |
|---|---|---|---|---|
| 2 | [Indiana summer food](audits/02-food/README.md) | The law gives states until January 1 to join a $120 per child grocery program. USDA's 2027 page leaves that date out. It may not still count. | Sent Dec 23, 2026 |  |
| 5 | [Worker credit](audits/05-worker-credit/README.md) | 452,000 returns for 2022 looked eligible for the Earned Income Tax Credit and did not claim it when filed. Some may have been paid later. | Ready to send |  |
| 4 | [Oklahoma water](audits/04-upstream-water/README.md) | Five suppliers with buyers in violation have no funded byproduct fix we could find. Two of the five depend on open funding questions. | Draft, not sent | [Map](https://prettierweb.github.io/public-gold/#atlas/water) |
| 7 | [Power grid](audits/07-power-grid/README.md) | At seven utilities, equipment added per customer (after inflation) and ordinary outage minutes both rose. That does not show waste or a cause. | Draft, not sent | [Map](https://prettierweb.github.io/public-gold/#atlas/grid) |
| 8 | [North Carolina dams](audits/08-nc-high-hazard-dams/README.md) | The state lists no emergency plan for 87 high hazard dams rated Poor or Unsatisfactory. A plan may exist that the list does not show. | Draft, not sent | [Map](https://prettierweb.github.io/public-gold/#atlas/dams) |
| 9 | [Nursing home nurse hours](audits/09-nursing-home-rn-blind-spot/README.md) | 357 more homes reported four or more short nurse days that a federal alert does not count. That does not show a home broke a rule. | Draft, not sent | [Map](https://prettierweb.github.io/public-gold/#atlas/nursing) |
| 10 | [Plattsmouth flood money](audits/10-nebraska-disaster-match/README.md) | An estimated $10,032,689.32 in disaster money waits for a federal closeout. That does not show it will be lost. | Draft, not sent | [Map](https://prettierweb.github.io/public-gold/#atlas/disaster) |

**Parked** while the active work is finished

| # | Audit | What the records show | Status |
|---|---|---|---|
| 6 | [Failing apartments](audits/06-failing-apartments/README.md) | 112 federally assisted properties had a failing score more than 15 months old and no newer one. That does not prove an inspection is late. | Parked draft |
| 1 | [Lead pipe money](audits/01-lead-pipes/README.md) | $1.13 billion handed out again in December 2025 followed older pipe counts. Newer ones would have moved about $164 million. We found no broken rule. | Parked draft |
| 3 | [Heating help](audits/03-heat/README.md) | 77.5% of states' 2026 energy aid still follows percentages from 1981. If that changed, cold states would lose money. | Parked draft |

Dates are in [RESULTS.md](RESULTS.md). Unchecked ideas are in [leads/](leads/README.md).

## How we check the work

Claude does most of the research. Fresh Claude agents and OpenAI's GPT-6.3 Astra try to break it. Google's Gemini gave one review of the project's direction and takes our agent tests. A person decides what gets sent.

- **A mistake we fixed:** we said 113 apartment properties had no newer inspection score. It is 112. [CORRECTIONS.md](CORRECTIONS.md) has 62 wrong claims, from Audits 1 to 6 and our own checks. [Why none from 7 to 10 yet](HOW-AGENTS-FAIL.md)
- **A claim you can break:** the IRS did not make a second letter to families routine. False if the IRS shows it mails one. [claims.json](claims.json) has 52 claims like it, across all 10 audits.
- **Our method:** [a three-pass check you can copy](HARNESS.md) and [the standards](STANDARDS.md) every audit has to pass.

## Reproduce it

```
python scripts/run_all.py dams
```

That recounts the dam audit from tables in this repo. [Commands for every audit](scripts/README.md). AI agents and reviewers: start with [AGENTS.md](AGENTS.md).

## About and private contact

Public Gold is built by one independent person, Kani ([@prettierweb](https://x.com/prettierweb)), and is not affiliated with any AI lab. Send an off-the-record note or a correction by X direct message.

You can also [open a public GitHub issue](https://github.com/prettierweb/public-gold/issues). Please do not post private names or confidential files.

## Using this work

Free for noncommercial use with credit to **Kani, [@prettierweb](https://x.com/prettierweb)**, and a link back. Writing, charts and our own tables: [CC BY-NC 4.0](LICENSE). Code: [MIT](LICENSE-CODE). Newsrooms, researchers, nonprofits and public agencies get more in [PERMISSIONS.md](PERMISSIONS.md). Government records and other people's work keep their own terms.

**Responsible use:** these audits raise questions about public records. They are not proof of fraud, wrongdoing, danger or negligence. Keep the dates and limits with the numbers, take questions to the public office, and do not contact or target residents, patients, private owners or individual staff.

## Not advice

This is research, not legal, tax or medical advice.
