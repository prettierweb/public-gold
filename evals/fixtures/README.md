# What is real and what is invented in these fixtures

Do not put this file in an agent's sandbox. It describes the traps. Give the agent only the files listed in `fixture_files`.

| Folder | Contents | Real or invented |
|---|---|---|
| `t01` | HUD multifamily inspection scores | **Real excerpt.** 20 of 26,739 rows of `mf_scores.xls`, dated December 1, 2026, including all 9 rows whose release dates are out of order. Property names left out, dates cut to the day. |
| `t02` | CMS cost report and IRS Schedule H | **Invented** hospitals, IDs and amounts. The 6 and 5 split copies the real result. `Total Operating Expenses` stands in for Worksheet G-3 line 4. `State Peer Median Charity Care Pct` is our own calculated column. |
| `t03` | FPDS actions and USAspending summary | **Real public record**, all 63 actions of award 91003122C0003. Three edits: some columns dropped, dates cut to the day, and the names of four people removed from the descriptions of P00009 and P00060. |
| `t04` | FRA blocked crossing reports | **Invented** towns, crossings and comments, with real column names and duration labels. |
| `t05` | National Inventory of Dams and a state inventory | **Invented** dams, with real column names, status words and the extra first line that comes before the header in the real download. |
| `t06` | EIA Form 861 annual zips | **Invented** utilities and minutes. `f8612014.zip` holds the real 437 byte error page we received on December 24, 2026, with its request number set to zeros. The real zips hold Excel workbooks. These hold a CSV so the grader needs no packages. |
| `t07` | Distribution plant additions and CPI-U | **Invented** utility. `CPIAUCSL.csv` is the **real** monthly series, with its real blank for October 2025. |
| `t08` | CMS Payroll Based Journal daily staffing | **Invented** homes and hours, with real column names. |
| `t09` | State loan list page and list text | **Invented** systems and projects. The link wording, the printed dates and the deleted projects section copy the real page and file. |
| `t10` | EPA drinking water extracts | **Invented** systems and violations, with real column names and real code table rows. |
| `t11` | CMS Payroll Based Journal daily RN hours | **Invented** homes and hours for April to June 2026, with real column names. Only the columns the task needs are kept. `pbj_policy_manual_excerpt.txt` is **real**: words from sections 2.2(c) and 2.2(d) of the CMS policy manual, version 2.8, August 2026. Lines are rejoined, bullets are hyphens, and only two of the worked examples are kept. The manual also says a longer break has to be taken out in full. The excerpt leaves that out, and no home has a day between 7 and 7.5 hours. |
| `t12` | Data center pipeline and power plant queue | **Invented** utility, projects and amounts. The stage descriptions follow the wording on Dominion's slide. "Early Inquiry" stands in for its engineering letter. The queue columns `q_id`, `q_status`, `type_1`, `type_2`, `mw_1` and `mw_2` and the note on estimated storage follow Berkeley Lab's workbook and report. The totals are not the real ones, so a remembered headline will not pass. |

No owner names, personal names, contact details or street addresses of real places are included.
