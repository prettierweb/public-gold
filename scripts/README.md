# Which command checks which audit

Run everything from the root of the repository. Each command stops if a number we state does not match.

| # | Audit | Command | Starts from |
|---|---|---|---|
| 1 | [Lead pipe money](../audits/01-lead-pipes/README.md) | `python scripts/run_all.py lead` | EPA's files. Downloads what is missing |
| 2 | [Indiana summer food](../audits/02-food/README.md) | `python scripts/run_all.py food` | USDA and state pages. Downloads what is missing |
| 3 | [Heating help](../audits/03-heat/README.md) | `python scripts/run_all.py heat` | HHS and Census files. Downloads what is missing |
| 4 | [Oklahoma water](../audits/04-upstream-water/README.md) | `python scripts/run_all.py water` | EPA's full file, about 560 MB, and Oklahoma's lists |
| 5 | [Worker credit](../audits/05-worker-credit/README.md) | `python scripts/run_all.py credit` | IRS and Taxpayer Advocate reports. Downloads what is missing |
| 6 | [Failing apartments](../audits/06-failing-apartments/README.md) | `python scripts/run_all.py housing` | HUD's score and contract files. Downloads what is missing |
| 7 | [Power grid](../audits/07-power-grid/README.md) | `python scripts/run_all.py grid` | **Tables in this repo** |
| 8 | [North Carolina dams](../audits/08-nc-high-hazard-dams/README.md) | `python scripts/run_all.py dams` | **Tables in this repo** |
| 9 | [Nursing home nurse hours](../audits/09-nursing-home-rn-blind-spot/README.md) | `python scripts/run_all.py nursing` | **Tables in this repo** |
| 10 | [Plattsmouth flood money](../audits/10-nebraska-disaster-match/README.md) | `python scripts/run_all.py disaster` | **Tables in this repo** |

`python scripts/run_all.py` with no name runs all ten.

## Offline check or full rebuild

For Audits 7 to 10, the command above only shows that our tables, pages and letters agree with each other. It never opens an original file. These do:

| # | Full check against the originals | What it needs |
|---|---|---|
| 7 | `python scripts/grid_01_analyze.py --pudl` | Public copies of EIA and FERC files |
| 8 | `python scripts/dams_01_verify.py --raw` | The federal and state dam lists. Both change often, so a new download will probably stop with "CHANGED" |
| 9 | `python scripts/nursing_01_verify.py --raw` and `python scripts/nursing_02_inspection_age.py --raw` | About 1.9 GB of CMS files |
| 10 | `python scripts/disaster_01_verify.py --raw` | State and HUD reports. The site refuses scripts, so two HUD balances are read from text copied out by hand |

Audits 1 to 6 need `pip install -r requirements.txt` and `pdftotext` from Poppler. Audit 7 needs pandas. Offline, Audits 8 to 10 need only Python 3.10 or newer.

## The other files

- File names start with the audit they belong to: `food_`, `heat_`, `water_`, `credit_`, `housing_`, `grid_`, `dams_`, `nursing_`, `disaster_`. Audit 1 came first, so its files start with a number.
- [audit_tools.py](audit_tools.py): safe downloads, file fingerprints and the quote checker.
- [menu.py](menu.py): writes [leads/MENU.md](../leads/MENU.md).
- [grid_01_test.py](grid_01_test.py): an older first test. It is not part of Audit 7.
- [docs/build_site_data.py](../docs/build_site_data.py): builds the website's data and checks every sentence on it.
