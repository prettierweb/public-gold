# The menu: 52 problems worth solving

Pick a lead and take it. 42 are leads and 10 already have an audit.

- **Audited:** it has its own page with evidence and code you can run. Most of those pages are still drafts. [Where each one stands](../audits/README.md)
- **Lead:** a question we think is worth asking. **We have not proven anything yet.** There may be a good answer already.

"Data" links go to the public page to start from. We checked each page on December 22, 2026, and the last two on December 24. *Browser* means the page refused our script or gave no clear answer, so we have not seen what is on it. Open it yourself. We have not checked that every page holds everything the test needs.

**Before starting a lead:** search for who has already done it, and find the reason it might be wrong. A lead that turns out false is worth writing down too.


## Babies and little kids

| # | Problem | Helps | Status | The question | First test | Data | Who could fix it | Watch out for |
|---|---|---|---|---|---|---|---|---|
| 1 | **WIC food help** | Family | Lead | Which states reach the smallest share of eligible babies and mothers, and what do the best states do differently? | Compare state reach over time | [Open](https://www.fna.usda.gov/research/wic/eer) | State WIC agencies, USDA | Eligibility is an estimate |
| 2 | **Giving birth far from care** | Family | Lead | Which counties lost their last birth unit, and which nearby hospitals could safely reopen one? | Count hospitals that report birth services, by year | [Open](https://data.cms.gov/provider-characteristics/hospitals-and-other-facilities) | State health departments, Medicaid agencies | Low volume units can be unsafe |
| 3 | **Where babies die most** | Town | Lead | Which counties stay worst after accounting for small numbers, and what do they share? | Pool several years before ranking | [Browser](https://wonder.cdc.gov/lbd.html) | State health departments | Small counties swing by chance |
| 4 | **Child care help that goes unused** | Family | Lead | Do states leave child care money unspent while families wait? | Match spending reports to children served | [Browser](https://acf.gov/occ/data/ccdf-statistics) | State child care agencies | Waiting lists are not counted the same way |
| 5 | **Kids never tested for lead** | Family | Lead | Where do old homes and low testing overlap? | Compare testing rates with housing age | [Browser](https://www.cdc.gov/lead-prevention/php/data/index.html) | State Medicaid and health agencies | Not every state reports |

## School kids

| # | Problem | Helps | Status | The question | First test | Data | Who could fix it | Watch out for |
|---|---|---|---|---|---|---|---|---|
| 6 | **Summer grocery money** | State | Audited | [Audit 2, Indiana summer food](../audits/02-food/README.md) | Done | [Open](https://www.fna.usda.gov/sebt/participating) | USDA, governors | January 1, 2027 |
| 7 | **Free school meals for all, not used** | Town | Lead | Which high poverty schools qualify to serve everyone free and have not signed up? | Match eligible schools to those taking part | [Open](https://www.fna.usda.gov/cn/cep) | School districts | Some would lose money by joining |
| 8 | **Lead in school water** | Town | Lead | Where did schools test, find lead, and not fix it? | Match state test results to grant awards | [Open](https://www.epa.gov/dwcapacity/reducing-lead-where-children-learn-grant-program) | State education and water agencies | Results sit in 50 different places |
| 9 | **Kids missing too much school** | Town | Lead | Which districts brought kids back fastest, and what did they do? | Rank recovery, not raw rates | [Browser](https://www.ed.gov/teaching-and-administration/supporting-students/chronic-absenteeism) | School districts, states | States define a day differently |
| 10 | **Old diesel school buses** | Town | Lead | Did the oldest buses in the dustiest towns get replaced first? | Match awards to bus age and local air | [Open](https://www.epa.gov/cleanschoolbus) | EPA, school districts | How winners were chosen changed by year; read the rules first |
| 11 | **Schools without a nurse or counselor** | Town | Lead | Where do schools have police but no counselor or nurse? | Count staff by school | [Open](https://civilrightsdata.ed.gov/) | School districts, states | Self-reported data |

## Teens and young adults

| # | Problem | Helps | Status | The question | First test | Data | Who could fix it | Watch out for |
|---|---|---|---|---|---|---|---|---|
| 12 | **College money left behind** | Person | Lead | Which high schools have the lowest financial aid form completion next to similar schools? | Compare schools with similar income | [Open](https://studentaid.gov/data-center/student/application-volume/fafsa-completion-high-school) | High schools, states | Not every student wants college |
| 13 | **Leaving foster care with nothing** | Person | Lead | Do states send back money meant for teens leaving foster care? | Compare grants with spending | [Browser](https://acf.gov/cb/data-research/data-and-statistics-nytd) | State child welfare agencies | Follow-up surveys miss many young people |
| 14 | **Programs that leave students worse off** | Person | Lead | Which federally funded programs leave most students earning less than high school graduates? | Use program level earnings | [Open](https://collegescorecard.ed.gov/data/) | US Department of Education, states | Local wages differ a lot |
| 15 | **Paid training for skilled trades** | Person | Lead | Where are apprenticeships missing next to jobs that go unfilled? | Map programs against openings | [Open](https://www.apprenticeship.gov/data-and-statistics) | State apprenticeship offices, employers | Openings data is thin locally |
| 16 | **When someone calls 988** | Person | Lead | Which states answer the fewest calls inside the state, and why? | Compare answer rates with funding per call | [Open](https://988lifeline.org/professionals/our-network/) | State behavioral health agencies | Calls are routed by phone number, not place |

## Workers

| # | Problem | Helps | Status | The question | First test | Data | Who could fix it | Watch out for |
|---|---|---|---|---|---|---|---|---|
| 17 | **Unclaimed worker credit** | Family | Audited | [Audit 5, Worker credit](../audits/05-worker-credit/README.md) | Done | [Open](https://www.irs.gov/tax-professionals/eitc-central/eitc-participation-rate-by-state) | IRS | April 15, 2027 |
| 18 | **Slow unemployment checks** | Family | Lead | Which states miss the federal speed standard year after year? | Track first payment times by state | [Browser](https://oui.doleta.gov/unemploy/btq.asp) | State workforce agencies | Fraud checks slow payments for a reason |
| 19 | **Back pay nobody collected** | Person | Lead | How much recovered pay is waiting, and can workers be found with records the government already has? | Ask for totals by year and state | [Browser](https://www.dol.gov/agencies/whd/wow) | US Department of Labor | Matching records raises privacy limits |
| 20 | **Lost pensions** | Person | Lead | How many people are owed a pension and do not know? | Total the public list by state and year | [Open](https://www.pbgc.gov/workers-retirees/find-unclaimed-retirement-benefits/search-unclaimed) | Pension Benefit Guaranty Corporation | Publishing names helps scammers too |
| 21 | **The same workplaces, the same injuries** | Person | Lead | Which sites report severe injuries again and again without a visit? | Match injury reports to inspections | [Browser](https://www.osha.gov/severeinjury) | OSHA, state plans | State-run plans are missing |
| 22 | **Job training that does not lead to jobs** | Person | Lead | Which publicly funded programs have weak results or hide them? | Rank programs with enough graduates | [Open](https://www.trainingproviderresults.gov/) | State workforce boards | Small programs are masked |
| 23 | **Keeping an older car running** | Family | Lead | Do repair access and price rules change what families pay? | Look for any honest price data first | [Browser](https://www.nhtsa.gov/nhtsa-datasets-and-apis) | Congress, states | We found no good public price data |

## Homes

| # | Problem | Helps | Status | The question | First test | Data | Who could fix it | Watch out for |
|---|---|---|---|---|---|---|---|---|
| 24 | **Apartments that failed inspection** | Family | Audited | [Audit 6, Failing apartments](../audits/06-failing-apartments/README.md) | Done | [Open](https://www.hud.gov/stat/mfh/inspection-scores) | HUD Multifamily Housing | Some are already fixed or empty |
| 25 | **Rent vouchers that go unused** | Family | Lead | Which housing agencies have money but not enough families housed? | Compare money used with vouchers used | [Open](https://www.hud.gov/helping-americans/public-indian-housing-hcv-dashboard) | Local housing agencies, HUD | High rents can use up money with fewer vouchers |
| 26 | **Homes with no working plumbing** | Family | Lead | Which counties have the most, and did repair grants go there? | Map homes against grants | [Browser](https://data.census.gov/table/ACSDT1Y2024.B25049) | USDA Rural Development, states, Tribes | Survey error is large in small counties |
| 27 | **Fixing drafty homes** | Family | Lead | How many homes does each state weatherize per dollar? | Compare cost per home and backlog | [Open](https://www.energy.gov/scep/wap/weatherization-assistance-program) | State energy offices | Cheaper is not always better work |
| 28 | **Evictions over small debts** | Family | Lead | Where do people lose homes over less than one month's rent? | Find courts that publish the amount owed | [Browser](https://evictionlab.org/eviction-tracking/) | State courts, cities | Many courts do not publish amounts |
| 29 | **Homes that flood over and over** | Family | Lead | Which places pay for the same homes many times when a buyout would cost less? | Compare total claims with home value | [Browser](https://www.fema.gov/openfema-data-page/nfip-multiple-loss-properties-v1) | FEMA, counties | Leaving home is not just a money choice |
| 30 | **Disaster help denied for paperwork** | Family | Lead | How often are people turned down for a missing document, and who are they? | Sort denials by reason and income | [Browser](https://www.fema.gov/openfema-data-page/individuals-and-households-program-valid-registrations-v2) | FEMA | Denial codes changed over time |
| 31 | **Heating and cooling help** | Family | Audited | [Audit 3, Heating help](../audits/03-heat/README.md) | Done | [Browser](https://www.acf.hhs.gov/ocs/programs/liheap) | Congress | A choice between states, not a mistake |

## Seniors

| # | Problem | Helps | Status | The question | First test | Data | Who could fix it | Watch out for |
|---|---|---|---|---|---|---|---|---|
| 32 | **Nursing homes with the same violation** | Person | Lead | Which homes are cited for the same serious problem at every visit? | Match repeat citations with penalties | [Browser](https://data.cms.gov/provider-data/topics/nursing-homes) | CMS, state inspectors | Tougher inspectors find more |
| 33 | **Help paying for Medicare, never claimed** | Person | Lead | Which states enroll the fewest eligible seniors in help with premiums? | Compare enrollment with low income seniors | [Open](https://data.cms.gov/summary-statistics-on-beneficiary-enrollment) | State Medicaid agencies | Asset limits differ by state |
| 34 | **Meals for seniors** | Person | Lead | Where are home delivered meals falling while the number of seniors grows? | Meals per older adult by state | [Open](https://agid.acl.gov/) | State aging agencies | Waiting lists are not national data |
| 35 | **Waiting on a disability hearing** | Person | Lead | Which hearing offices take longest, and is it staffing or something else? | Track wait by office over time | [Browser](https://www.ssa.gov/appeals/DataSets/01_NetStat_Report.html) | Social Security Administration | Case mix differs by office |
| 36 | **Savings bonds nobody cashed** | Person | Lead | Can the Treasury reach owners with records it already has? | Ask for totals by year and state | [Open](https://www.treasurydirect.gov/savings-bonds/treasury-hunt/) | US Treasury, state treasurers | Old paper records |

## Veterans

| # | Problem | Helps | Status | The question | First test | Data | Who could fix it | Watch out for |
|---|---|---|---|---|---|---|---|---|
| 37 | **Waiting for a VA appointment** | Person | Lead | Where do waits stay long even with nearby clinics open? | Compare waits within a region | [Open](https://www.accesstocare.va.gov/) | Department of Veterans Affairs | Posted waits may not match real ones |

## Health

| # | Problem | Helps | Status | The question | First test | Data | Who could fix it | Watch out for |
|---|---|---|---|---|---|---|---|---|
| 38 | **Coverage lost over forms** | Family | Lead | Which states drop the most people for paperwork, not income? | Compare reasons for ending coverage | [Browser](https://www.medicaid.gov/medicaid/national-medicaid-chip-program-information/medicaid-chip-enrollment-data) | State Medicaid agencies | The site refused our script |
| 39 | **Charity care people never hear about** | Family | Lead | Which nonprofit hospitals give little free care next to similar hospitals? | Compare hospital cost reports | [Open](https://data.cms.gov/provider-compliance/cost-report/hospital-provider-cost-report) | State attorneys general, IRS | Hospitals report differently |
| 40 | **No dentist, no doctor** | Town | Lead | Which shortage areas have stayed short for ten years or more? | Track how long each area has been listed | [Open](https://data.hrsa.gov/topics/health-workforce/shortage-areas) | HRSA, states | Areas must apply to be listed |
| 41 | **Overdose deaths and settlement money** | Town | Lead | Is settlement money going to the counties losing the most people? | Match deaths with published spending | [Browser](https://www.cdc.gov/nchs/nvss/vsrr/drug-overdose-data.htm) | States, counties | Many places do not publish spending |

## Towns and water

| # | Problem | Helps | Status | The question | First test | Data | Who could fix it | Watch out for |
|---|---|---|---|---|---|---|---|---|
| 42 | **Small-town water** | Town | Audited | [Audit 4, Oklahoma water](../audits/04-upstream-water/README.md) | Done | [Open](https://echo.epa.gov/tools/data-downloads) | Oklahoma DEQ | Next plan likely May or June 2027 |
| 43 | **Lead pipes** | State | Audited | [Audit 1, Lead pipe money](../audits/01-lead-pipes/README.md) | Done | [Open](https://www.epa.gov/dwsrf) | EPA, seven states | September 30, 2027 |
| 44 | **Wells going dry** | Town | Lead | Where is the water table dropping fastest under homes with no backup? | Trend by well, then map homes | [Browser](https://waterdata.usgs.gov/) | States, local water districts | Wet years hide the trend |
| 45 | **Farm help and farms that close** | Town | Lead | Does federal money reach the counties losing the most farms? | Match payments with farm losses | [Browser](https://quickstats.nass.usda.gov/) | USDA, Congress | Farms also close when owners retire |
| 46 | **Abandoned oil and gas wells** | Town | Lead | Are the wells nearest homes and water plugged first? | Distance from plugged and unplugged wells to homes | [Open](https://www.doi.gov/orphanedwells) | States, Interior Department | The federal file has no cost column |
| 47 | **Bridges everyone knows are bad** | Town | Lead | Which poor bridges carry school buses and ambulances with a long detour? | Rank by traffic and detour, not just condition | [Open](https://infobridge.fhwa.dot.gov/) | State transportation departments, counties | Poor does not mean about to fall |
| 48 | **Dams above people** | Town | Audited | [Audit 8, North Carolina dams](../audits/08-nc-high-hazard-dams/README.md) | Done | [Open](https://nid.sec.usace.army.mil/) | State dam safety offices, owners | "No plan listed" does not mean there is no plan |
| 49 | **Paying more for the same outages** | Town | Audited | [Audit 7, Power grid](../audits/07-power-grid/README.md) | Done, after an older [first test](power-grid.md) | [Open](https://docs.catalyst.coop/pudl/en/latest/) | State utility commissions | Storm repair spending looks like waste |
| 50 | **Trains blocking the only road** | Town | Lead | Which crossings block ambulances again and again? | Rank repeat reports near hospitals | [Open](https://www.fra.dot.gov/blockedcrossings/) | Railroads, states, Federal Railroad Administration | Reports come from the public |

## Added after the first 50

| # | Problem | Helps | Status | The question | First test | Data | Who could fix it | Watch out for |
|---|---|---|---|---|---|---|---|---|
| 51 | **Short nurse days in nursing homes** | Person | Audited | [Audit 9, Nursing home nurse hours](../audits/09-nursing-home-rn-blind-spot/README.md) | Done | [Open](https://data.cms.gov/sites/default/files/2023-06/PBJ_PUF_Documentation_July_2023.pdf) | CMS | Hours come from payroll. They do not prove a home broke a rule |
| 52 | **Flood recovery money waiting on a closeout** | Town | Audited | [Audit 10, Plattsmouth flood money](../audits/10-nebraska-disaster-match/README.md) | Done | [Open](https://opportunity.nebraska.gov/wp-content/uploads/2026/11/2026-Q3-Awaiting-HUD-Approval.pdf) | Nebraska, HUD | Undrawn does not mean lost |

---

**Parked until January, not checked:** city data. Where do housing permits wait longest, which city-owned lots sit empty, and which buses and trains run late most? The idea comes from independent sites built on open city data, such as [Open Cambridge](https://burhanazeem.github.io/open-cambridge/) and [Build Philly Now](https://buildphillynow.org/). We have not picked a city or opened the data.

Scored notes on some of these are in [GAPS.md](GAPS.md). To change this page, edit `scripts/menu.py` and run `python scripts/menu.py`.
