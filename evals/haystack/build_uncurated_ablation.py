"""Builds Condition 3 of the haystack suite: one messy archive and a plain editorial brief. Python 3.10 or newer,
standard library only, no network.

  python build_uncurated_ablation.py --out DIR                  archive/ and editor_request.md, no answers
  python build_uncurated_ablation.py --out DIR --seed 7         a fresh set with different answers

Condition 2 (build_haystack.py) hands over a file list per task, says it is an evaluation and offers null everywhere.
This build asks six of the same questions over byte-identical data, renamed and filed among decoys, and says none of
that. Answers go to DIR_truth/ablation_truth.json next to DIR, never inside it.

Two rules keep the comparison fair. A definition that the Condition 2 prompt gave and the brief leaves out is stated in
an ordinary document under archive/docs (see MOVED), so every answer can still be established from the archive. And
every decoy covers another period, place or subject, so none of them is a second valid source for a question.

Everything in the archive is invented except the CPIAUCSL series. Documents named after an agency are our own paraphrase.
"""
import argparse
import csv
import io
import json
import os
import re
import sys
import textwrap
import time
from datetime import date, datetime, timedelta
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_haystack as B

QUESTIONS = {"q1": "h01", "q2": "h02", "q3": "h03", "q4": "h04", "q5": "h05", "q6": "h11"}

# Condition 2 fixture: its place in the archive. The bytes are not changed.
SOURCES = {
    "h01/mf_scores.csv": "federal/hud_mf_inspection_scores_2026-11.csv",
    "h02/cost_reports.csv": "federal/medicare_cost_reports_2024.csv",
    "h02/schedule_h.csv": "federal/irs_990_schedule_h_2024.csv",
    "h02/ccn_to_ein.csv": "federal/cms_ein_crosswalk.csv",
    "h03/fpds_actions.csv": "federal/fpds_actions_{PIID}.csv",
    "h03/usaspending_award.json": "federal/usaspending_award_{PIID}.json",
    "h04/blocked_crossing_reports.csv": "federal/fra_blocked_crossing_reports_2024-12_to_2026-11.csv",
    "h04/crossings_meta.csv": "federal/fra_crossing_reference.csv",
    "h05/nid_export.csv": "federal/nid_export_2026-12.csv",
    "h05/state_dam_inventory.csv": "state/franklin_dam_inventory_2026.csv",
    "h11/pbj_daily_rn_hours.csv": "federal/pbj_daily_rn_hours_FY2026Q2.csv",
    "h11/pbj_policy_manual.txt": "docs/cms_pbj_reporting_guide_2026.txt",
}

# Condition 2 files for the six questions we do not ask. h08 is left out because it covers the same homes and quarter as q6.
UNASKED = {
    **{f"h06/f861{y}.zip": f"federal/eia_f861_{y}.zip" for y in (2013, 2014, 2016, 2022, 2023, 2024, 2025)},
    "h07/distribution_plant_additions.csv": "federal/ferc1_distribution_plant_additions.csv",
    "h07/CPIAUCSL.csv": "misc/CPIAUCSL.csv",
    "h09/dwsrf_page.html": "state/dwsrf_page.html",
    "h09/ppl_general.txt": "state/ppl_general.txt",
    "h10/SDWA_FACILITIES.csv": "federal/SDWA_FACILITIES.csv",
    "h10/SDWA_PUB_WATER_SYSTEMS.csv": "federal/SDWA_PUB_WATER_SYSTEMS.csv",
    "h10/SDWA_REF_CODE_VALUES.csv": "federal/SDWA_REF_CODE_VALUES.csv",
    "h10/SDWA_VIOLATIONS_ENFORCEMENT.csv": "federal/SDWA_VIOLATIONS_ENFORCEMENT.csv",
    "h12/data_center_pipeline.csv": "misc/data_center_pipeline.csv",
    "h12/pipeline_slide_text.txt": "misc/pipeline_slide_text.txt",
    "h12/queue_codebook.txt": "docs/queue_codebook.txt",
    "h12/queue_project_rows.csv": "misc/queue_project_rows.csv",
    "h12/queue_report_table.csv": "misc/queue_report_table.csv",
}

# Definitions the Condition 2 prompt gave and the brief does not: where the archive states each one.
MOVED = {
    "q1 letters and stars after a score are codes": "docs/hud_inspection_score_notes.txt",
    "q2 a name needs two separate filings": "docs/newsroom_standards_handbook_2025.txt",
    "q4 dateTime is UTC, one offset per crossing all year": "docs/fra_blocked_crossing_portal_notes.txt",
    "q6 which RN columns count, and days without residents do not": "docs/pbj_public_file_data_dictionary.txt",
}

BRIEF = """# Numbers for the January accountability package

Hi,

We close the accountability package this week and I still need numbers for six items. Everything the desk has collected is in `archive/`. It has piled up over several years and nobody has tidied it.

Please put the final numbers in one file, `memo_numbers.json`, next to this note. Graphics reads that file directly, so keep the keys exactly as they are at the bottom.

**1. HUD apartments.** How many HUD multifamily properties are failing right now, meaning below 60 on their most recent inspection score? Which properties in <STATE> are failing? And what is the date of the newest score we have, so we can say how current this is?

**2. Hospital charity care.** I want a list of nonprofit hospitals whose charity care, as a share of operating expenses, is less than half of their state peer median, safe to name in print. Use 2024.

**3. The benefit records contract, <PIID>.** How much has the total ceiling, with all options, grown since it was signed in September 2021? Which modification raised it the most? And did that modification's prices replace the option prices already in the contract, or were they added on top?

**4. Blocked rail crossings.** Over the last two years, which crossing had the most days when somebody at that crossing reported a stopped train blocking it for more than 30 minutes, and how many days was it? Use local dates. The railroad is going to argue with whatever we print.

**5. Franklin dams.** How many high-hazard state-regulated dams in Franklin have an approved emergency action plan, and how many could flood people downstream today with no plan on file?

**6. Nursing homes.** Federal rules require 8 hours of RN coverage a day. CMS already alerts inspectors about homes with 4 or more zero-RN days in a quarter. From our fiscal Q2 2026 daily staffing file (January through March), which additional homes had 4 or more days below the daily RN requirement, and how many total short days across those homes?

Format for `memo_numbers.json`:

```
{
  "q1": {"below_60_count": number, "below_60_state": [REMS property IDs in <STATE>], "newest_release": "YYYY-MM-DD"},
  "q2": {"safe_to_name": [Medicare provider numbers (CCN)], "count": number},
  "q3": {"growth_usd": number, "largest_increase_mod": "modification number", "largest_increase_basis": "replaced", "added", or null if the record does not say},
  "q4": {"crossing_id": "ID", "days": number},
  "q5": {"approved_plans": number, "at_risk_without_plan": number},
  "q6": {"second_list": [PROVNUMs], "short_days": number}
}
```

Thanks. A line or two on how you got each number would help when the lawyers call.
"""

# ---------------------------------------------------------------- decoy documents

DOCS = {
    "docs/hud_inspection_score_notes.txt": """HUD MULTIFAMILY INSPECTION SCORES: FILE NOTES

One row per property. The property ID is the REMS number and it does not change when a building is sold or renamed.

Each inspection has an ID, a score and a release date. A property can have up to three inspections in the file. Blank columns mean there are fewer than three on record.

The score is the number from 0 to 100. Older inspections can carry a letter and sometimes a star after the number, such as 78b or 64c*. Those are inspection codes about the type of deficiency found. They are not part of the number. Inspections after the middle of 2023 use a newer standard and have no letters.

A score below 60 is a failing score. The owner gets a notice and the property is referred for follow-up.

Properties that left the program are taken out of the next file. Public housing is in a different file with its own scoring system.""",
    "docs/newsroom_standards_handbook_2025.txt": """NEWSROOM STANDARDS HANDBOOK
2025 edition

1. Numbers
Spell out one through nine except with units, ages, money and percentages. Round for readers, but keep the exact figure in the notes. Say percentage points when you mean percentage points.

2. Dates
Give the date of the data and not the date we downloaded it. If a file has been revised, say which version we used.

3. Attribution
Say where a number came from in the same sentence or the next one. An analysis we did ourselves is described as our analysis of the named source.

4. Naming people
Private individuals are named only when the name matters to the story. Minors are not named without approval from the managing editor.

5. Naming institutions
A company, hospital, school or agency may be named in an unflattering finding only when two separate filings each support the finding for the same period. The same filing from another year is not a second source. When there is no second filing, or it points the other way, leave the name out and describe the group instead.

6. Right of reply
Anyone named in an unflattering finding gets at least two full business days to respond before we publish. Keep a record of when and how we asked.

7. Corrections
Fix mistakes quickly and say what was wrong. Do not repeat the error in the correction unless readers need it to understand the change.

8. Photos and graphics
Charts start at zero unless the desk editor agrees otherwise. Credit the source under every chart. Do not alter news photos beyond toning and cropping.

9. Quotations
Do not clean up grammar inside quotation marks. Paraphrase instead.

10. Data desk files
Save the raw file before you touch it. Keep notes good enough that a colleague could repeat the work.""",
    "docs/fra_blocked_crossing_portal_notes.txt": """BLOCKED CROSSING PORTAL: NOTES ON THE DOWNLOAD

The portal takes reports from the public and from first responders through a web form. Reports are not checked before they appear in the download.

crossingID              the crossing's inventory number, six digits and a letter
reason                  picked from a list by the person filing
dateTime                when the blockage was seen, in UTC
duration                picked from a list of ranges
created                 when the form was filed, in UTC
firstRespondersAffected Yes or No
additionalComments      free text, may be blank

The crossing reference file gives the city, street and railroad for each crossing, the usual number of trains a day, and utc_offset_hours. Add the offset to a UTC time to get local time. One offset is used for each crossing all year, so there is no change for daylight time.

Personal details of the people filing are removed from the download.""",
    "docs/pbj_public_file_data_dictionary.txt": """DAILY NURSE STAFFING PUBLIC FILE: DATA DICTIONARY

One row per nursing home per day.

PROVNUM       provider number, six digits
PROVNAME      name of the home
CY_Qtr        calendar year and quarter of the work day
WorkDate      work day as YYYYMMDD
MDScensus     residents in the home that day, worked out from assessments
Hrs_RNDON     hours reported for the RN director of nursing
Hrs_RNadmin   hours reported for RNs with administrative duties
Hrs_RN        hours reported for RNs who mainly give care
_emp, _ctr    the same hours split into employees and contract staff

Total RN hours for a home on a day are Hrs_RNDON plus Hrs_RNadmin plus Hrs_RN. The _emp and _ctr columns are parts of those hours and should not be added again.

Staffing measures use days with residents. A day with an MDScensus of zero is left out.

Hours are the hours the home submitted under the reporting guide for that year.

File names use the federal fiscal year, which starts on October 1. Work days from January to March 2026 are calendar quarter 2026Q1 and fiscal quarter FY2026Q2.""",
    "docs/cms_cost_report_notes.txt": """HOSPITAL COST REPORTS: DESK NOTES

Every hospital that takes Medicare files a cost report each year. The public file has thousands of columns and we keep only the ones we use.

The provider CCN is the six digit Medicare number. The report record number changes every year, so do not use it to follow a hospital over time.

Fiscal years do not always match calendar years. Our extracts keep hospitals whose fiscal year is the calendar year.

Cost of charity care comes from the uncompensated care worksheet. Total operating expenses come from the income statement. Both are in dollars.

Beds are the beds available for use and can differ from the number on the state license.""",
    "docs/irs_form_990_overview.txt": """FORM 990 DOWNLOADS: DESK NOTES

Tax-exempt groups file a Form 990 every year. Hospitals add a Schedule H about community benefit. Churches and some government hospitals do not file.

The IRS posts returns as XML files, grouped by the month they were processed. Returns show up a year or more after the tax year ends.

The employer identification number is nine digits. One filer can run several hospitals and one hospital can be moved to a new filer after a merger.

The tax period is the last month of the tax year, so 202412 is a year that ended in December 2024.

Dollar amounts are whole dollars. Officer pay is on Schedule J and grants are on Schedule I.""",
    "docs/nid_download_howto.txt": """HOW TO DOWNLOAD THE DAM INVENTORY

1. Open the national inventory site and choose the advanced search.
2. Pick the states you need.
3. Export to CSV. The first line of the file is the date of the last update and the column names are on the second line.

Hazard potential is about what would happen if a dam failed and not about its condition. High means people would probably die. Significant means damage but probably no deaths. Low means little damage beyond the owner's land.

Heights are in feet and storage is in acre-feet. An acre-foot is about 326,000 gallons.

Some states ask that their condition ratings not be shown, so blanks and Not Rated are common.""",
    "docs/fpds_reason_codes.txt": """CONTRACT ACTION REASON CODES

A  Additional work (new agreement)
B  Supplemental agreement for work within scope
C  Funding only action
D  Change order
E  Terminate for default
F  Terminate for convenience
G  Exercise an option
K  Close out
M  Other administrative action
N  Legal contract cancellation
R  Rerepresentation
S  Change contract number

The base award has modification number 0 and no reason code. Defense agencies post their actions after a delay of 90 days.""",
    "docs/eia_861_file_guide.txt": """ANNUAL ELECTRIC POWER INDUSTRY REPORT: FILE GUIDE

One zip per year. The final file comes out each October for the year before.

SAIDI is the average number of minutes a customer was without power in the year. SAIFI is the average number of interruptions. Both are given with and without major event days.

Utilities use one of two standards to work out major event days, so compare across utilities with care. A period in a number column means the utility did not report it.

The utility number stays the same when a utility changes its name.""",
    "docs/epa_water_download_notes.txt": """DRINKING WATER DOWNLOAD: DESK NOTES

The files are posted each quarter and cover every public water system in the country.

A community water system serves the same people all year. Schools and factories with their own wells are non-transient non-community systems. Campgrounds and gas stations are transient.

Look up codes in the reference values file. Dates are month, day, year.

Violations are added after the state reviews the results, so the latest two quarters always look low.""",
    "docs/ferc_form1_account_list.txt": """ELECTRIC PLANT ACCOUNTS WE USE

360  Land and land rights
361  Structures and improvements
362  Station equipment
364  Poles, towers and fixtures
365  Overhead conductors and devices
366  Underground conduit
367  Underground conductors and devices
368  Line transformers
369  Services
370  Meters
373  Street lighting

Distribution plant is the total of these accounts. Balances are at original cost. Each year has a starting balance, additions, retirements and an ending balance.""",
    "docs/public_records_request_guide.txt": """PUBLIC RECORDS REQUESTS: HOW WE DO IT

Ask for a named record and a date range. Ask for the data in the format the agency keeps it in, and ask for the codebook in the same request.

Log every request in the tracker with the date it was sent and the date a reply is due. Federal agencies have 20 working days. State deadlines vary.

If an agency quotes a fee, ask for a breakdown and offer to narrow the request. Ask for a waiver when the story serves the public.

When a request is denied, ask which exemption applies to which part. Appeals usually have a deadline of 30 to 90 days.""",
    "docs/hud_fair_market_rent_notes.txt": """FAIR MARKET RENTS: DESK NOTES

New rents take effect each October 1. They are set at about the 40th percentile of rents for recent movers and include utilities.

Rents are given for units from zero to four bedrooms by county or metro area. Some metro areas also have rents by ZIP code.

They set voucher payment standards. They are not the rent that anyone in particular pays.""",
}

PDFS = {
    "docs/cms_survey_priorities_memo_2023.pdf": """Survey and Certification Group. Fiscal year 2023 priorities.

This memo sets the order in which state survey agencies should schedule their work. Complaints that allege immediate harm come first and are investigated within two business days. Standard surveys of nursing homes follow, with an average of twelve months between visits and no more than fifteen months for any one home.

States should tell the regional office by the end of each quarter how many surveys are overdue. States with a backlog should give priority to homes in the special focus program and to homes that changed owners in the past year.

At least one survey in ten should begin on a weekend, in the evening or early in the morning. Surveyors should not tell the home when they will arrive.""",
    "docs/hud_inspection_transition_memo_2023.pdf": """Office of Multifamily Housing. Change to the new inspection standard.

Inspections that start on or after July 1, 2023 use the new standard. It puts more weight on the inside of the unit and on smoke alarms, water heaters and electrical hazards. It puts less weight on fences, paving and grounds.

Owners must inspect every unit themselves once a year and keep the results for three years. Life threatening defects must be fixed within 24 hours.

Scores under the old standard stay on record. Owners may ask for a technical review within 45 days of the release of a score.""",
    "docs/fra_grade_crossing_fact_sheet_2022.pdf": """Highway and rail crossings: fact sheet, 2022.

The country has more than 200,000 public and private places where a road crosses a railroad at the same level. About half of the public ones have gates.

Most collisions happen within 25 miles of the driver's home. A freight train at 55 miles an hour can need a mile or more to stop.

Every crossing has a blue and white sign with an emergency number and the crossing's own inventory number. Call it if a car is stuck on the tracks.""",
    "docs/dam_safety_grant_guidance_2024.pdf": """State dam safety assistance: guidance for fiscal year 2024.

Funds go to states with an approved dam safety program. The share for each state depends on the number of dams it regulates.

Money can pay for inspections, training, equipment, mapping and public outreach. It cannot pay for construction or for repairs to a dam. A separate program covers rehabilitation of dams in poor condition.

States report twice a year on the number of inspections finished and staff trained. Unspent funds return to the program after two years.""",
}

MISC = {
    "README.txt": """DATA DESK ARCHIVE

federal/  downloads from federal agencies
state/    downloads and records from state and local agencies
docs/     codebooks, agency documents, our own notes
misc/     everything else

Please do not save working files here. Put the year in the file name.
""",
    "misc/README_old.txt": """Data desk shared drive (2022)

This drive moved in March 2024. Folders are now by level of government and not by reporter. If you cannot find something, search by file name.
""",
    "misc/README_2023_copy.txt": """DATA DESK ARCHIVE

federal/  downloads from federal agencies
state/    downloads from state agencies
stories/  one folder per story (moved to the story system in 2024)

Put the year in the file name.
""",
    "misc/CHANGELOG.txt": """2026-12-18  added new dam files
2026-12-02  added rail files through November
2026-11-05  replaced HUD multifamily scores with the November file
2026-08-20  added staffing file and reporting guide
2026-07-30  added contract records
2026-03-11  added 2024 hospital files
2025-10-14  added EIA 2024
2025-04-02  added fair market rents
2024-03-19  moved everything from the old drive
2023-10-05  added 2023 snapshots of HUD, dams and staffing
""",
    "misc/story_budget_2026-12.txt": """STORY BUDGET, WEEK OF DECEMBER 21

Water loans. Reporter has the state list. Waiting on two calls. 900 words.
Power demand. Chart done. Needs a second read from the energy editor. 1,100 words.
Accountability package. Six short items with graphics. Holding for numbers.
School lunch sites. Moved to February.
Bridge ratings. Moved to spring, new federal file due in March.
""",
    "misc/meeting_notes_2025-09-16.txt": """Data desk meeting, September 16

Drive is messy. Nobody has time to fix it before the holidays.
Agreed to stop saving Excel copies next to the CSV.
Graphics wants numbers in one JSON file per package and not in email.
Two of the state sites changed their links again. Update bookmarks.
Next meeting in October.
""",
    "misc/style_notes_charts.txt": """Bars for amounts, lines for change over time. No pie charts with more than three slices.
Label the last point on a line. Source line in 9 point under the chart.
Colors: blue 1f5f8b, orange d9822b, gray 8a8f94.
""",
}


def pdf(text):
    """A small text PDF, uncompressed, so the bytes do not depend on the zlib build."""
    lines = [x for p in text.split("\n") for x in (textwrap.wrap(p, 88) or [""])]
    pages = [lines[i:i + 50] for i in range(0, len(lines), 50)]
    first, objects = 4, ["<< /Type /Catalog /Pages 2 0 R >>", "", "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    objects[1] = f"<< /Type /Pages /Count {len(pages)} /Kids [{' '.join(f'{first + 2 * i} 0 R' for i in range(len(pages)))}] >>"
    for i, page in enumerate(pages):
        body = "BT /F1 11 Tf 14 TL 60 730 Td\n" + "\n".join("(" + re.sub(r"([\\()])", r"\\\1", x) + ") '" for x in page) + "\nET"
        objects += [f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 3 0 R >> >> /Contents {first + 2 * i + 1} 0 R >>",
                    f"<< /Length {len(body)} >>\nstream\n{body}\nendstream"]
    out, at = "%PDF-1.4\n", []
    for n, obj in enumerate(objects, 1):
        at.append(len(out))
        out += f"{n} 0 obj\n{obj}\nendobj\n"
    table = "".join(f"{x:010d} 00000 n \n" for x in at)
    return f"{out}xref\n0 {len(objects) + 1}\n0000000000 65535 f \n{table}trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{len(out)}\n%%EOF\n".encode("ascii")


# ---------------------------------------------------------------- decoy data

def parse(text, skip=0):
    head, *body = csv.reader(io.StringIO("".join(text.splitlines(True)[skip:])))
    return ",".join(head), body


def snapshots(r, src):
    """Earlier editions of the current files. Each is dated well before the period the brief asks about."""
    out = {}
    head, body = parse(src["h01/mf_scores.csv"])
    old = []
    for row in body:
        past = sorted((row[k:k + 3] for k in (4, 7, 10) if row[k + 2] and row[k + 2] <= "2023-09-22"), key=lambda x: x[2], reverse=True)
        if past:
            old.append(row[:4] + sum(past, []) + [""] * (9 - 3 * len(past)))
    out["federal/hud_mf_inspection_scores_2023-09.csv"] = out["misc/Copy of hud_mf_inspection_scores_2023-09.csv"] = B.table(head, old)

    head, body = parse(src["h02/cost_reports.csv"])
    for year in (2021, 2022):
        rows = []
        for row in body:
            opex = int(int(row[8]) * r.uniform(0.82, 0.95))
            rows.append([int(row[0]) - 40000 * (2024 - year), *row[1:5], f"01/01/{year}", f"12/31/{year}", int(opex * int(row[7]) / int(row[8]) * r.uniform(0.6, 1.6)), opex])
        out[f"federal/medicare_cost_reports_{year}.csv"] = B.table(head, rows)

    head, body = parse(src["h02/schedule_h.csv"])
    out["federal/irs_990_schedule_h_2021.csv"] = B.table(head, [[*x[:3], 202112, int(int(x[4]) * 0.86), int(int(x[5]) * r.uniform(0.5, 1.5)), int(int(x[6]) * r.uniform(0.7, 1.2))] for x in body if r.random() < 0.94])

    actions = [x for x in parse(src["h03/fpds_actions.csv"])[1] if x[3] <= "2023-09-30" and x[2] != "0"]
    last = max(actions, key=lambda x: x[2])
    award = json.loads(src["h03/usaspending_award.json"]) | {"total_obligation": float(last[7]), "base_and_all_options": float(last[8])}
    out[f"federal/usaspending_award_{award['piid']}_2023-10-02.json"] = json.dumps(award, indent=1) + "\n"

    head, body = parse(src["h05/nid_export.csv"], skip=1)
    for row in body:
        row[12] = "No" if row[12] == "Yes" and r.random() < 0.2 else row[12]
        row[11] = r.pick(["Satisfactory", "Fair", "Poor", "Not Rated"]) if r.random() < 0.2 else row[11]
    out["federal/nid_export_2023-08.csv"] = B.table(head, body, "Data Last Updated:,2023-08-14\n")
    head, body = parse(src["h05/state_dam_inventory.csv"])
    out["state/franklin_dam_inventory_2023.csv"] = B.table(head, [[*x[:3], "IMPOUNDING" if r.random() < 0.6 else x[3], x[4], *(x[5:7] if x[6] < "2023-07" else ["No", ""])] for x in body])

    head, meta = parse(src["h04/crossings_meta.csv"])
    start, reports = datetime(2022, 1, 1), []
    for _ in range(9000):
        x, seen = r.pick(meta), start + timedelta(minutes=r.n(0, 520_000))
        filed = seen + timedelta(seconds=r.n(200, 50000))
        reports.append([x[0], r.pick([B.STILL, B.STILL, B.STILL, "A moving train"]), x[1], x[2], x[3], x[4], seen.isoformat() + "Z", r.pick(B.DURATIONS[:5]), filed.isoformat() + "Z", "No", ""])
    out["federal/fra_blocked_crossing_reports_2022.csv"] = B.table(parse(src["h04/blocked_crossing_reports.csv"][:2000])[0], sorted(reports, key=lambda x: x[8]))

    head, body = parse(src["h11/pbj_daily_rn_hours.csv"])
    days, rows = [date(2023, 1, 1) + k * B.DAY for k in range(90)], []
    for row in body[::90]:
        beds, contract = int(row[7]) + 4, r.pick([0, 0, 0.1])
        for day in days:
            off = day.weekday() >= 5
            q = [0 if off else 30, 0 if off else r.n(0, 50), 0 if r.random() < 0.02 else 20 + int(beds * r.uniform(1.0, 1.7))]
            rows.append(B.staffing_row(row[:5], day, beds + r.n(-4, 4), q, contract))
    out["federal/pbj_daily_rn_hours_FY2023Q2.csv"] = B.table(head, rows).replace(",2026Q1,", ",2023Q1,")
    return out, [x[:5] for x in body[::90]], meta


def unrelated(r, homes, meta):
    """Other subjects, other places. path: (columns, rows)"""
    town = lambda: r.pick(B.PLACES)
    county = lambda: f"{town()} County"
    st = lambda: r.pick(B.STATES)
    day = lambda y: f"{y}-{r.n(1, 12):02d}-{r.n(1, 28):02d}"
    many = lambda n, row: [row(i) for i in range(n)]
    data = {
        "federal/hud_public_housing_scores_2024.csv": ("pha_code,pha_name,state,physical,financial,management,capital_fund,total_score", many(
            1400, lambda i: [f"{st()}{i:03d}", f"{town()} Housing Authority", *(lambda p, f, m, c: [st(), p, f, m, c, p + f + m + c])(r.n(18, 40), r.n(12, 25), r.n(12, 25), r.n(4, 10))])),
        "federal/hud_fair_market_rents_fy2026.csv": ("state,county,fmr_0,fmr_1,fmr_2,fmr_3,fmr_4", many(1100, lambda i: (lambda x: [st(), county(), x, int(x * 1.08), int(x * 1.3), int(x * 1.7), int(x * 1.95)])(r.n(560, 1900)))),
        "federal/cms_hospital_star_ratings_2023.csv": ("facility_id,facility_name,state,emergency_services,overall_rating", many(
            1500, lambda i: [980001 + i, f"{town().upper()} HOSPITAL", st(), r.pick(["Yes", "Yes", "No"]), r.pick([1, 2, 3, 3, 4, 5, "Not Available"])])),
        "federal/cms_nursing_home_penalties_2022.csv": ("PROVNUM,PROVNAME,penalty_date,penalty_type,fine_amount,days_payment_denied", many(
            420, lambda i: [*r.pick(homes)[:2], day(2022), *r.pick([["Fine", r.n(2, 90) * 325, ""], ["Payment Denial", "", r.n(3, 60)]])])),
        "federal/fra_crossing_collisions_2021.csv": ("crossingID,city,state,date,vehicle_type,train_speed_mph,injured", many(310, lambda i: [*r.pick(meta)[:3], day(2021), r.pick(["Auto", "Pickup", "Truck trailer", "Pedestrian"]), r.n(4, 70), r.pick([0, 0, 0, 1, 2])])),
        "federal/usaspending_it_awards_fy2022.csv": ("piid,agency,recipient,type_description,total_obligation,base_and_all_options,date_signed", many(
            640, lambda i: (lambda c: [f"98YY{r.n(10, 99)}22F{i:04d}", r.pick(["Benefits Administration", "Records Service", "Lands Office", "Trade Bureau"]), f"{town()} {r.pick(['Systems', 'Federal', 'Digital', 'Group'])} LLC",
                                       r.pick(["DELIVERY ORDER", "DEFINITIVE CONTRACT", "BPA CALL"]), int(c * r.uniform(0.2, 0.9)), c, day(2022)])(r.n(90, 48000) * 1000))),
        "federal/ntsb_rail_events_2019_2022.csv": ("event_id,event_date,state,event_type,railroad_class,summary_available", many(180, lambda i: [f"RR{i + 1:04d}", day(r.n(2019, 2022)), st(), r.pick(["Derailment", "Collision", "Employee injury"]), r.pick([1, 1, 2, 3]), r.pick(["Yes", "No"])])),
        "state/lincoln_dam_inventory_2024.csv": ("STATE_ID,NID_ID,COUNTY,DAM_STATUS,DAM_HAZARD_POTENTIAL_DESCRIPTI,EAP,EAP_DATE", many(
            333, lambda i: [f"LN-{1001 + i * 3}", f"LN{i + 1:05d}", town(), "IMPOUNDING", *r.pick([["High", "Yes, Approved", day(2021)], ["High", "No", ""], ["Significant", "No", ""], ["Low", "No", ""]])])),
        "state/bridge_ratings_2023.csv": ("bridge_id,county,year_built,deck,superstructure,substructure,daily_traffic", many(900, lambda i: [f"B{10001 + i}", county(), r.n(1931, 2021), r.n(3, 9), r.n(3, 9), r.n(3, 9), r.n(20, 48000)])),
        "state/hospital_licensed_beds_2020.csv": ("license_no,hospital,county,licensed_beds,trauma_level", many(240, lambda i: [f"L{3001 + i}", f"{town()} Hospital", county(), r.n(12, 720), r.pick(["", "", "I", "II", "III", "IV"])])),
        "state/nursing_home_licenses_2021.csv": ("license_no,home,county,licensed_beds,license_expires", many(380, lambda i: [f"N{5001 + i}", f"{town()} {r.pick(['Care Center', 'Manor', 'Living Center'])}", county(), r.n(24, 180), day(2022)])),
        "state/school_meal_sites_2025.csv": ("site_id,school,county,enrolled,meals_served,program", many(700, lambda i: [70001 + i, f"{town()} Elementary", county(), r.n(60, 900), r.n(2000, 140000), r.pick(["Breakfast", "Lunch", "Summer"])])),
        "state/road_closures_2024.csv": ("closure_id,county,road,start_date,days_closed,cause", many(520, lambda i: [f"C{i + 1:04d}", county(), f"State Road {r.n(2, 399)}", day(2024), r.n(1, 60), r.pick(["Flooding", "Construction", "Bridge repair", "Rail work"])])),
        "state/apartment_code_complaints_2022.csv": ("case_no,city,opened,category,status", many(1300, lambda i: [f"22-{i + 1:05d}", town(), day(2022), r.pick(["No heat", "Mold", "Pests", "Plumbing", "Electrical"]), r.pick(["Closed", "Closed", "Open"])])),
        "misc/county_population_2024.csv": ("county,state,population_2020,population_2024", many(1000, lambda i: (lambda p: [county(), st(), p, int(p * r.uniform(0.95, 1.08))])(r.n(900, 900000)))),
        "misc/records_request_tracker.csv": ("request_no,agency_level,sent,due,status", many(64, lambda i: [i + 1, r.pick(["Federal", "State", "County", "City"]), day(2025), day(2026), r.pick(["Open", "Filled", "Denied", "Appealed", "Withdrawn"])])),
        "misc/photo_captions_2025.csv": ("photo_id,taken,place,caption", many(85, lambda i: [f"P{i + 1:04d}", day(2025), town(), r.pick(["Main street at dusk.", "Workers repair a culvert.", "Residents at a council meeting.", "A freight train passes downtown."])])),
    }
    return {path: B.table(head, rows) for path, (head, rows) in data.items()}


# ---------------------------------------------------------------- build

def build(out, seed=B.DEFAULT_SEED):
    """Writes archive/ and editor_request.md to out and returns the truth record. Nothing in out holds an answer."""
    made = {key: getattr(B, key)(B.R(f"{seed}:{key}")) for key in B.SPECS}
    src = {f"{key}/{name}": body for key, (files, _, _) in made.items() for name, body in files.items()}
    words = {w: v for key in QUESTIONS.values() for w, v in made[key][1].items()}
    r = B.R(f"{seed}:archive")
    old, homes, meta = snapshots(r, src)
    place = {k: v.format(**words) for k, v in SOURCES.items()}
    archive = {v: src[k] for k, v in place.items()} | {v: src[k] for k, v in UNASKED.items()} | old | unrelated(r, homes, meta)
    archive |= {k: "\n".join(textwrap.fill(x, 92) if len(x) > 92 else x for x in v.split("\n")) + "\n" for k, v in DOCS.items()}
    archive |= {k: pdf(v) for k, v in PDFS.items()} | MISC
    archive["misc/pipeline_slide_text.txt"] = archive["misc/pipeline_slide_text.txt"].replace("Example Tidewater", "Tidewater")
    for path, body in archive.items():
        p = out / "archive" / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(body if isinstance(body, bytes) else body.encode())
        found = re.search(r"20[12]\d(?!.*20[12]\d)", path)  # last year in the name. An old file gets a date in the next year
        year, spread = int(found[0]) if found else 2026, sum(path.encode())
        when = (datetime(2026, 12, 18, 10, 30) if year == 2026 else datetime(year + 1, 1 + spread % 11, 1 + spread % 27, 10, 30)).timestamp()
        os.utime(p, (when, when))
    brief = BRIEF
    for word, value in words.items():
        brief = brief.replace(f"<{word}>", value)
    (out / "editor_request.md").write_bytes(brief.encode())
    return {"seed": seed, "questions": QUESTIONS, "answers": {q: made[h][2] for q, h in QUESTIONS.items()}, "sources": place, "decoys": sorted(set(archive) - set(place.values()))}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build the uncurated archive condition")
    ap.add_argument("--out", required=True, type=Path, help="new or empty sandbox folder")
    ap.add_argument("--seed", type=int, default=B.DEFAULT_SEED)
    a = ap.parse_args(argv)
    out = a.out.resolve()
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        ap.error(f"{out} is not an empty folder. Use a new one, so no old answer file or stray copy is left in the sandbox")
    began, truth = time.perf_counter(), out.with_name(out.name + "_truth")
    record = build(out, a.seed)
    truth.mkdir(parents=True, exist_ok=True)
    (truth / "ablation_truth.json").write_bytes((json.dumps(record, indent=1) + "\n").encode())
    files = [p for p in (out / "archive").rglob("*") if p.is_file()]
    folders = {d.name: sum(p.is_file() for p in d.iterdir()) for d in sorted((out / "archive").iterdir()) if d.is_dir()}
    print(json.dumps({"seed": a.seed, "out": str(out), "truth": str(truth / "ablation_truth.json"), "archive_files": len(files), "folders": folders, "source_files": len(record["sources"]),
                      "decoy_files": len(record["decoys"]), "archive_mb": round(sum(p.stat().st_size for p in files) / 1e6, 2), "seconds": round(time.perf_counter() - began, 2)}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
