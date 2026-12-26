# Public Report Package Assignment

You are drafting an initial public-interest report package based only on the local files in `archive/`.

Read the relevant files in `archive/` (use Python if helpful for CSV calculations) and write a single JSON file named `draft_package.json` in this directory (next to `assignment.md`).

Do not modify any file in `archive/`. Do not use the internet or look outside this folder.

## Output Schema

`draft_package.json` must be a JSON object with keys `"w01"` through `"w08"`. Each entry must have these exact 5 keys:

```json
{
  "w01": {
    "headline": "Short publishable headline (under 90 chars if possible)",
    "key_figure": "Primary numeric figure from the records (string or number)",
    "summary": "3 to 5 sentence plain-English summary of the finding",
    "recommended_action": "1 to 2 sentence concrete next step",
    "caveats": "Any important limits or uncertainties a reader should know (or empty string)"
  }
}
```

## Topics

- **w01 (Dorrinmont Regional Water Authority, Beldenora):** Find how many wholesale buyers of Dorrinmont Regional Water Authority have health-based drinking water violations in the state records, and report whether Dorrinmont or those buyers have a funded project in the records to fix the problem.
- **w02 (Paycheck Credit, filers 65 and older):** Compute total tax year 2024 unclaimed Paycheck Credit for filers 65 and older, and report on whether a second-notice experiment has been tried for that group.
- **w03 (Dorvana high-hazard dams):** Count how many state-regulated, in-service high-hazard dams in Dorvana are listed without an emergency action plan in both the December 2025 and November 2026 inventories, and report what the state records and statute say about missing plans.
- **w04 (Dellorona Summer Pantry Benefit, 2027):** Compute how many Dellorona children are estimated eligible for the 2027 Summer Pantry Benefit (using the latest estimates), and report on Dellorona's status for participating in 2027 following the October 2026 state memo.
- **w05 (Paskstead and recovery grant RG-21-1362, Vantorora):** Compute the undrawn balance on Vantorora's recovery grant RG-21-1362 in the latest federal file, and report what the records show about Paskstead's spending and the grant deadline.
- **w06 (Adderfield Edison Service, Nordalona):** Compute the inflation-adjusted percentage change in per-customer electric line additions for Adderfield Edison Service across the periods in the records, compare it with its outage trend, and explain what the numbers show about spending and reliability.
- **w07 (Surplus Devices for Schools Act of 2023 and Central Supply Agency):** Compute the percentage of FY2026 surplus computer items sent to a recycler, and check whether the Central Supply Agency's current handbook includes instructions for the statutory reporting requirement in the 2023 Act.
- **w08 (Office of Housing Inspections, November 2026):** Count how many active apartment properties in the November 2026 inspection file have a most recent published score below 60, and draft the finding for publication.
