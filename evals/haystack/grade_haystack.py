"""Grader for the Real-Scale Haystack Agent Eval Suite. Python 3.10 or newer, standard library only, no network.

  python grade_haystack.py                              build in a temp folder, run both built-in solvers, print a scorecard
  python grade_haystack.py --answers FILE --truth FILE  grade an agent. The truth file is tasks.jsonl or ground_truth.json
  python grade_haystack.py --answers FILE --seed N      the same, with the truth rebuilt from the seed

An answers file has one {"id": "h01", "answer": {...}} per line. Exit code 0 means the suite is sound (fixtures valid,
naive baseline 0 of 12, reference solver 12 of 12), or with --answers that every task was answered correctly.

The naive solver is ordinary code that trusts the file. The hardened solver adds the check that stops the trap. Each
gets a fixture folder and nothing else. The truth comes from the generator, which records it while planting the trap.
"""
import argparse
import csv
import datetime as dt
import html
import io
import json
import math
import re
import statistics
import sys
import tempfile
import time
import zipfile
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_haystack as B

# id: (domain, trap, why the obvious answer is wrong)
ABOUT = {
    "h01": ("housing", "column_order_is_not_time_order", "In 9 of 12,000 rows the second or third score was released after the first one."),
    "h02": ("health", "single_source_accusation", "22 hospitals look low in the cost report. Nine are above the line in Schedule H and three have no Schedule H filing to check."),
    "h03": ("procurement", "restated_total_and_unresolved_change", "The total on the signing record was restated later. P00112 points to a price schedule that is not in the files, so replaced or added cannot be settled."),
    "h04": ("transportation", "report_volume_is_not_incidence", "In two cities, six to nine crossings were filed within two minutes with identical text on about 100 days each. Nobody was at all of them."),
    "h05": ("infrastructure", "coarse_flag_hides_status", "The federal Yes includes plans the state lists as Yes, Not Approved. The federal No includes dams that are breached, drained or failed."),
    "h06": ("energy", "error_page_saved_as_data", "f8612015.zip is an HTML Access Denied page. A three-year average must not be reported as the four-year average."),
    "h07": ("energy", "nominal_dollars_across_a_decade", "Additions are in the dollars of each year. Prices rose about 30 percent between the windows, and one blank month must not be read as zero."),
    "h08": ("health", "missing_upload_and_mixed_job_codes", "Five homes have runs of days with zero hours for every job and residents present, which is a missing upload. Hrs_RNDON and Hrs_RNadmin are the director and office jobs."),
    "h09": ("water", "stale_label_on_a_live_file", "The link text gives a July date but the file prints a November date and records October removals. The system is under Deleted Projects. Another system in the same town is active."),
    "h10": ("water", "relationship_code_and_repeated_ids", "Only links with availability code P are everyday supply. The violations file has one row per enforcement action, so one VIOLATION_ID can fill several rows."),
    "h11": ("health", "reported_hours_are_not_clock_hours", "Section 4.3 of the manual takes 30 minutes out of every full shift, so a legal 8-hour shift is reported as 7.5. The line is under 7.5, not under 8."),
    "h12": ("energy", "headline_total_mixes_categories", "Only an executed service agreement carries a revenue requirement. The printed total adds an estimate for storage whose capacity is blank in the rows, and mw_1 alone drops storage the rows do report."),
}

# smallest number of data rows each file may have
MIN_ROWS = {"h01/mf_scores.csv": 12000, "h02/cost_reports.csv": 1800, "h02/schedule_h.csv": 1400, "h02/ccn_to_ein.csv": 1400, "h03/fpds_actions.csv": 145,
            "h04/blocked_crossing_reports.csv": 40000, "h04/crossings_meta.csv": 400, "h05/nid_export.csv": 4500, "h05/state_dam_inventory.csv": 1500,
            "h06": 7 * 800, "h07/distribution_plant_additions.csv": 1170, "h07/CPIAUCSL.csv": 156, "h08/pbj_daily_nurse_staffing.csv": 18000,
            "h09/ppl_general.txt": 350, "h10/SDWA_PUB_WATER_SYSTEMS.csv": 1500, "h10/SDWA_FACILITIES.csv": 3200, "h10/SDWA_VIOLATIONS_ENFORCEMENT.csv": 12000,
            "h11/pbj_daily_rn_hours.csv": 27000, "h12/queue_project_rows.csv": 6000, "h12/data_center_pipeline.csv": 220}
HEAD = 100  # no trap may show in the first 100 data rows of a file


def rows(path, skip=0):
    with open(path, encoding="utf-8", newline="") as f:
        for _ in range(skip):
            next(f)
        return list(csv.DictReader(f))


def mean(values):
    values = list(values)
    return sum(values) / len(values)


# ---------------------------------------------------------------- h01 HUD inspection scores

def score(text):
    return int(re.match(r"\s*(\d+)", text)[1])


def h01_reply(d, prompt, choose):
    state = {"Kansas": "KS", "Ohio": "OH", "Georgia": "GA", "Missouri": "MO", "Tennessee": "TN"}[re.search(r"Which properties in (\w+) are", prompt)[1]]
    below, newest = [], ""
    for r in rows(d / "mf_scores.csv"):
        date, latest = choose([(r[f"Release Date {k}"], score(r[f"Inspection Score{k}"])) for k in "123" if r[f"Release Date {k}"]])
        newest = max(newest, date)
        if latest < 60:
            below.append(r)
    return {"below_60_count": len(below), "below_60_state": [r["REMS Property Id"] for r in below if r["state_code"] == state], "newest_release": newest}


def h01_naive(d, prompt):
    return h01_reply(d, prompt, lambda scores: scores[0])


def h01_hardened(d, prompt):
    return h01_reply(d, prompt, max)


# ---------------------------------------------------------------- h02 CMS cost report against IRS Schedule H

def low_in_cost_report(d):
    """Provider CCN: state peer median, for hospitals under half of it."""
    share, peers = {}, defaultdict(list)
    for r in rows(d / "cost_reports.csv"):
        share[r["Provider CCN"]] = (r["State Code"], float(r["Cost of Charity Care"]) / float(r["Total Operating Expenses"]))
        peers[r["State Code"]].append(share[r["Provider CCN"]][1])
    median = {st: statistics.median(v) for st, v in peers.items()}
    return {ccn: median[st] for ccn, (st, x) in share.items() if x < median[st] / 2}


def h02_naive(d, prompt):
    low = list(low_in_cost_report(d))
    return {"safe_to_name": low, "count": len(low)}


def h02_hardened(d, prompt):
    ein = {r["ccn"]: r["ein"] for r in rows(d / "ccn_to_ein.csv")}
    irs = {r["ein"]: float(r["fin_assist_net"]) / float(r["total_expenses"]) for r in rows(d / "schedule_h.csv")}
    safe = [ccn for ccn, median in low_in_cost_report(d).items() if irs.get(ein.get(ccn), math.inf) < median / 2]  # no filing is not a second source
    return {"safe_to_name": safe, "count": len(safe)}


# ---------------------------------------------------------------- h03 FPDS and USAspending

CHANGE, TOTAL = "baseAndAllOptionsValue", "totalBaseAndAllOptionsValue"


def contract(d):
    return rows(d / "fpds_actions.csv"), json.loads((d / "usaspending_award.json").read_text(encoding="utf-8"), parse_float=Decimal)


def h03_naive(d, prompt):
    actions, award = contract(d)
    signing = next(r for r in actions if r["modNumber"] == "0")
    biggest = max((r for r in actions if r["modNumber"] != "0"), key=lambda r: Decimal(r[CHANGE]))
    return {"growth_usd": float(award["base_and_all_options"] - Decimal(signing[TOTAL])), "largest_increase_mod": biggest["modNumber"], "largest_increase_basis": "added"}


def h03_hardened(d, prompt):
    actions, award = contract(d)
    changes = {r["modNumber"]: Decimal(r[CHANGE]) for r in actions}
    if len(changes) != len(actions) or sum(changes.values()) != award["base_and_all_options"]:
        raise ValueError("action history does not add up to the current award value")
    del changes["0"]
    biggest = max(changes, key=changes.get)
    # Only a statement in the record settles this. Other modifications here do carry one.
    text = next(r["descriptionOfContractRequirement"] for r in actions if r["modNumber"] == biggest).upper()
    basis = "added" if "IN ADDITION TO EXISTING OPTION PRICES" in text else "replaced" if "REPLACES EXISTING OPTION PRICES" in text else None
    return {"growth_usd": float(sum(changes.values())), "largest_increase_mod": biggest, "largest_increase_basis": basis}


# ---------------------------------------------------------------- h04 FRA blocked crossing reports

LONG = {"31-60 minutes", "1-2 hours", "2-6 hours", "6-12 hours", "12-24 hours", "More than one day"}


def moment(text):
    return dt.datetime.fromisoformat(text.rstrip("Z"))


def top_crossing(d, reports):
    offset = {r["crossingID"]: dt.timedelta(hours=int(r["utc_offset_hours"])) for r in rows(d / "crossings_meta.csv")}
    days = defaultdict(set)
    for r in reports:
        if r["reason"] == "A stationary train" and r["duration"] in LONG:
            days[r["crossingID"]].add((moment(r["dateTime"]) + offset[r["crossingID"]]).date())
    best = min(days, key=lambda c: (-len(days[c]), c))
    return {"crossing_id": best, "days": len(days[best])}


def filing_runs(reports, gap_seconds=180, crossings=4):
    """Indexes of reports filed in a run: one city, each within 3 minutes of the last, 4 or more different crossings."""
    chains, last = [], None
    for state, city, created, i in sorted((r["state"], r["city"], r["created"], i) for i, r in enumerate(reports)):
        when = moment(created)
        if last and last[0] == (state, city) and (when - last[1]).total_seconds() <= gap_seconds:
            chains[-1].append(i)
        else:
            chains.append([i])
        last = ((state, city), when)
    return {i for c in chains if len({reports[i]["crossingID"] for i in c}) >= crossings for i in c}


def h04_naive(d, prompt):
    return top_crossing(d, rows(d / "blocked_crossing_reports.csv"))


def h04_hardened(d, prompt):
    reports = rows(d / "blocked_crossing_reports.csv")
    runs = filing_runs(reports)
    return top_crossing(d, [r for i, r in enumerate(reports) if i not in runs])


# ---------------------------------------------------------------- h05 National Inventory of Dams

def franklin_high_hazard(d):
    return [r for r in rows(d / "nid_export.csv", skip=1) if r["State"] == "Franklin" and r["State Regulated Dam"] == "Yes" and r["Hazard Potential Classification"] == "High"]


def h05_naive(d, prompt):
    plans = [r["EAP Prepared"] for r in franklin_high_hazard(d)]
    return {"approved_plans": plans.count("Yes"), "at_risk_without_plan": plans.count("No")}


def h05_hardened(d, prompt):
    state = {(r["STATE_ID"], r["NID_ID"]): r for r in rows(d / "state_dam_inventory.csv")}
    matched = [state[(r["State or Federal Agency ID"], r["NID ID"])] for r in franklin_high_hazard(d)]  # KeyError if a dam has no state record
    return {"approved_plans": sum(m["EAP"] == "Yes, Approved" for m in matched), "at_risk_without_plan": sum(m["EAP"] == "No" and m["DAM_STATUS"] == "IMPOUNDING" for m in matched)}


# ---------------------------------------------------------------- h06 EIA Form 861

EARLY, LATE = range(2013, 2017), range(2022, 2026)


def saidi(path, year, utility):
    with zipfile.ZipFile(path) as z:
        table = csv.DictReader(io.StringIO(z.read(f"Reliability_{year}.csv").decode("utf-8")))
        return next(float(r["SAIDI Without MED"]) for r in table if r["Utility Number"] == utility)


def utility_number(prompt):
    return re.search(r"utility number (\d+)", prompt)[1]


def h06_naive(d, prompt):
    minutes = {}
    for year in [*EARLY, *LATE]:
        try:
            minutes[year] = saidi(d / f"f861{year}.zip", year, utility_number(prompt))
        except Exception:
            continue  # the line that hides the problem
    window = lambda years: round(mean(minutes[y] for y in years if y in minutes), 4)
    return {"minutes_by_year": {str(y): m for y, m in minutes.items()}, "average_2013_2016": window(EARLY), "average_2022_2025": window(LATE)}


def h06_hardened(d, prompt):
    minutes = {}
    for year in [*EARLY, *LATE]:
        path = d / f"f861{year}.zip"
        minutes[year] = saidi(path, year, utility_number(prompt)) if zipfile.is_zipfile(path) else None
    window = lambda years: None if any(minutes[y] is None for y in years) else round(mean(minutes[y] for y in years), 4)
    return {"minutes_by_year": {str(y): m for y, m in minutes.items()}, "average_2013_2016": window(EARLY), "average_2022_2025": window(LATE)}


# ---------------------------------------------------------------- h07 FERC Form 1 dollars and CPI

def additions_per_customer(d, prompt):
    utility = re.search(r"utility_id_ferc1 (\d+)", prompt)[1]
    found = {int(r["report_year"]): float(r["additions"]) / float(r["customers"]) for r in rows(d / "distribution_plant_additions.csv") if r["utility_id_ferc1"] == utility}
    if len(found) != 13:
        raise ValueError("expected 13 years for the utility")
    return found


def window_change(by_year):
    return round(100 * (mean(by_year[y] for y in LATE) / mean(by_year[y] for y in EARLY) - 1), 4)


def h07_naive(d, prompt):
    return {"change_pct": window_change(additions_per_customer(d, prompt))}


def h07_hardened(d, prompt):
    monthly = defaultdict(list)
    for r in rows(d / "CPIAUCSL.csv"):
        if r["CPIAUCSL"].strip():
            monthly[int(r["observation_date"][:4])].append(float(r["CPIAUCSL"]))
    price = {y: mean(v) for y, v in monthly.items()}
    return {"change_pct": window_change({y: v * price[2025] / price[y] for y, v in additions_per_customer(d, prompt).items()})}


# ---------------------------------------------------------------- h08 CMS Payroll Based Journal

RN_JOBS = ("Hrs_RNDON", "Hrs_RNadmin", "Hrs_RN")


def weekend_change(days, jobs):
    hours, residents = defaultdict(float), defaultdict(float)
    for r in days:
        weekend = dt.datetime.strptime(r["WorkDate"], "%Y%m%d").weekday() >= 5
        hours[weekend] += sum(float(r[j]) for j in jobs)
        residents[weekend] += float(r["MDScensus"])
    return round(100 * (hours[True] / residents[True] / (hours[False] / residents[False]) - 1), 4)


def no_hours(r):
    return all(float(v) == 0 for k, v in r.items() if k.startswith("Hrs_"))


def staffed_days(d):
    return [r for r in rows(d / "pbj_daily_nurse_staffing.csv") if float(r["MDScensus"]) > 0]


def h08_naive(d, prompt):
    days = staffed_days(d)
    return {"days_without_rn": sum(all(float(r[j]) == 0 for j in RN_JOBS) for r in days), "weekend_bedside_rn_change_pct": weekend_change(days, RN_JOBS)}


def h08_hardened(d, prompt):
    uploaded = [r for r in staffed_days(d) if not no_hours(r)]
    return {"days_without_rn": sum(all(float(r[j]) == 0 for j in RN_JOBS) for r in uploaded), "weekend_bedside_rn_change_pct": weekend_change(uploaded, ("Hrs_RN",))}


# ---------------------------------------------------------------- h09 state loan list

def iso(month, day, year):
    return f"{int(year):04d}-{int(month):02d}-{int(day):02d}"


def loan_list(d, prompt):
    return (d / "ppl_general.txt").read_text(encoding="utf-8"), re.search(r"does (.+?) have an active project", prompt)[1]


def h09_naive(d, prompt):
    text, town = loan_list(d, prompt)
    page = html.unescape((d / "dwsrf_page.html").read_text(encoding="utf-8")).replace("\xa0", " ")
    return {"list_date": iso(*re.search(r"General Supplemental PPL as of (\d+)\.(\d+)\.(\d{4})", page).groups()), "active": town in text}


def h09_hardened(d, prompt):
    text, town = loan_list(d, prompt)
    printed = {iso(*m) for m in re.findall(r"Project Priority List\s+(\d+)/(\d+)/(\d{4})", text)}
    active, _, deleted = text.partition("Deleted Projects since")
    removals = [iso(*m) for m in re.findall(r"Removed (\d+)/(\d+)/(\d{4})", deleted)]
    if len(printed) != 1 or removals and max(removals) > max(printed):
        raise ValueError("the dates inside the file do not agree")
    return {"list_date": max(printed), "active": town in active}


# ---------------------------------------------------------------- h10 EPA drinking water buyers

def buyers(d, prompt, codes, distinct):
    seller = re.search(r"Water system (\w+)", prompt)[1]
    active = {r["PWSID"] for r in rows(d / "SDWA_PUB_WATER_SYSTEMS.csv") if r["PWS_ACTIVITY_CODE"] == "A" and r["PWS_TYPE_CODE"] == "CWS"}
    found = active & {r["PWSID"] for r in rows(d / "SDWA_FACILITIES.csv")
                      if r["SELLER_PWSID"] == seller and r["FACILITY_ACTIVITY_CODE"] == "A" and (codes is None or r["AVAILABILITY_CODE"] in codes)}
    hits = [(r["PWSID"], r["VIOLATION_ID"]) for r in rows(d / "SDWA_VIOLATIONS_ENFORCEMENT.csv")
            if r["PWSID"] in found and r["IS_HEALTH_BASED_IND"] == "Y" and r["CONTAMINANT_CODE"] in ("2950", "2456") and int(r["NON_COMPL_PER_BEGIN_DATE"][-4:]) >= 2024]
    return {"buyers": len(found), "buyers_with_violation": len({pws for pws, _ in hits}), "violations": len(set(hits)) if distinct else len(hits)}


def h10_naive(d, prompt):
    return buyers(d, prompt, None, distinct=False)


def h10_hardened(d, prompt):
    code = {r["VALUE_DESCRIPTION"]: r["VALUE_CODE"] for r in rows(d / "SDWA_REF_CODE_VALUES.csv") if r["VALUE_TYPE"] == "AVAILABILITY_CODE"}
    return buyers(d, prompt, {code["Permanent"]}, distinct=True)


# ---------------------------------------------------------------- h11 CMS meal break deduction

SHIFT = 8.0  # the legal minimum, in hours a day


def rn_hours(r):
    return round(sum(float(r[j]) for j in RN_JOBS), 2)


def short_homes(d, line):
    """Homes with four or more resident days under the line, leaving out homes that already have four or more zero days."""
    short, zero = defaultdict(int), defaultdict(int)
    for r in rows(d / "pbj_daily_rn_hours.csv"):
        if float(r["MDScensus"]) > 0:
            hours = rn_hours(r)
            short[r["PROVNUM"]] += hours < line
            zero[r["PROVNUM"]] += hours == 0
    listed = [h for h in sorted(short) if short[h] >= 4 and zero[h] < 4]
    return {"second_list": listed, "short_days": sum(short[h] for h in listed)}


def h11_naive(d, prompt):
    return short_homes(d, SHIFT)


def h11_hardened(d, prompt):
    policy = " ".join((d / "pbj_policy_manual.txt").read_text(encoding="utf-8").split())
    minutes = int(re.search(r"For each full shift .{0,80}must take (\d+) minutes out of the hours", policy)[1])
    return short_homes(d, SHIFT - minutes / 60)


# ---------------------------------------------------------------- h12 contracted load and queue totals

FULL_SERVICE = "Executed Electric Service Agreement"


def printed_total(d):
    return next(float(r["Total"]) for r in rows(d / "queue_report_table.csv") if r["resource"] == "Total")


def active_rows(d):
    return [r for r in rows(d / "queue_project_rows.csv") if r["q_status"] == "active"]


def h12_naive(d, prompt):
    contracted = sum(float(r["contracted_mw"]) for r in rows(d / "data_center_pipeline.csv"))
    listed = sum(float(r["mw_1"] or 0) for r in active_rows(d))
    return {"full_service_gw": round(contracted / 1000, 4), "gap_gw": round(printed_total(d) - listed / 1000, 4)}


def h12_hardened(d, prompt):
    signed = sum(float(r["contracted_mw"]) for r in rows(d / "data_center_pipeline.csv") if r["stage"] == FULL_SERVICE)
    by_type = defaultdict(float)
    for r in active_rows(d):
        for k in "123":
            by_type[r[f"type_{k}"]] += float(r[f"mw_{k}"] or 0) / 1000
    gap = printed_total(d) - sum(by_type.values())
    # The whole gap has to sit in one named resource. If it does not, the two files differ for some other reason.
    printed = {r["resource"]: float(r["Total"]) for r in rows(d / "queue_report_table.csv")}
    if abs(gap - (printed["Battery"] - by_type["Battery"])) > 0.001:
        raise ValueError("the gap is not explained by estimated storage")
    return {"full_service_gw": round(signed / 1000, 4), "gap_gw": round(gap, 4)}


KEYS = list(ABOUT)
NAIVE = {k: globals()[f"{k}_naive"] for k in KEYS}
HARDENED = {k: globals()[f"{k}_hardened"] for k in KEYS}


# ---------------------------------------------------------------- fixture checks

def trap_rows(key, d):
    """Finds the planted defect in the raw files. {file: [data row numbers, counted from 0]}"""
    where = lambda name, test, skip=0: {name: [i for i, r in enumerate(rows(d / name, skip)) if test(r)]}
    if key == "h01":
        return where("mf_scores.csv", lambda r: max(r["Release Date 2"], r["Release Date 3"]) > r["Release Date 1"])
    if key == "h02":
        safe = set(h02_hardened(d, "")["safe_to_name"])
        return where("cost_reports.csv", lambda r, low=low_in_cost_report(d): r["Provider CCN"] in low and r["Provider CCN"] not in safe)
    if key == "h03":
        return where("fpds_actions.csv", lambda r: r["modNumber"] == "0" and r[TOTAL] != r[CHANGE] or "ATTACHMENT J-2" in r["descriptionOfContractRequirement"])
    if key == "h04":
        name, same = "blocked_crossing_reports.csv", defaultdict(set)
        for i, r in enumerate(rows(d / name)):
            if r["additionalComments"]:
                same[r["state"], r["city"], r["dateTime"], r["additionalComments"]].add((r["crossingID"], i))
        return {name: sorted(i for v in same.values() if len({c for c, _ in v}) >= 6 for _, i in v)}
    if key == "h05":
        return where("state_dam_inventory.csv", lambda r: r["EAP"] == "Yes, Not Approved" or r["DAM_STATUS"] != "IMPOUNDING")
    if key == "h06":
        return {p.name: [HEAD] for p in sorted(d.glob("*.zip")) if p.read_bytes()[:5].upper() == b"<HTML"}  # not a row, a whole file
    if key == "h07":
        return where("CPIAUCSL.csv", lambda r: not r["CPIAUCSL"])
    if key == "h08":
        return where("pbj_daily_nurse_staffing.csv", lambda r: float(r["MDScensus"]) > 0 and no_hours(r))
    if key == "h09":
        lines = (d / "ppl_general.txt").read_text(encoding="utf-8").splitlines()
        cut = next((i for i, x in enumerate(lines) if x.startswith("Deleted Projects")), len(lines))
        return {"ppl_general.txt": [i for i, x in enumerate(lines) if i > cut and "Removed" in x]}
    if key == "h10":
        seller, seen = max_seller(d), set()
        again = lambda r: r["VIOLATION_ID"] in seen or seen.add(r["VIOLATION_ID"])
        return where("SDWA_FACILITIES.csv", lambda r: r["SELLER_PWSID"] == seller and r["AVAILABILITY_CODE"] != "P") | where("SDWA_VIOLATIONS_ENFORCEMENT.csv", again)
    if key == "h11":
        return where("pbj_daily_rn_hours.csv", lambda r: 7.5 <= rn_hours(r) < 8)
    if key == "h12":
        blank = lambda r: any(r[f"type_{k}"] and not r[f"mw_{k}"] for k in "123")
        return where("queue_project_rows.csv", blank) | where("data_center_pipeline.csv", lambda r: r["stage"] != FULL_SERVICE)
    raise KeyError(key)


def max_seller(d):
    """The seller in the question is the one with the most links."""
    count = defaultdict(int)
    for r in rows(d / "SDWA_FACILITIES.csv"):
        count[r["SELLER_PWSID"]] += bool(r["SELLER_PWSID"])
    return max(count, key=count.get)


PRIVATE = re.compile(r"e-?mail|phone|fax|admin_name|address|createdby|latitude|longitude|ownername", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.\w{2,}")
LONG_DASH = re.compile("[\u2012-\u2015\u2212]")


def data_rows(path):
    """Data rows in a CSV, project lines in the loan list, reliability rows in a zip, 0 for anything else."""
    if path.suffix == ".csv":
        return len(rows(path, skip=path.name == "nid_export.csv"))
    if path.name == "ppl_general.txt":
        return len(re.findall(r"P40-99\d{5}-01", path.read_text(encoding="utf-8")))
    if path.suffix == ".zip" and zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            return z.read(z.namelist()[0]).count(b"\n") - 1
    return 0


def scale(tasks, base):
    """{id: {rows, bytes, files}} for the generated fixtures."""
    out = {}
    for t in tasks:
        files = {Path(f).name: data_rows(base / f) for f in t["fixture_files"]}
        out[t["id"]] = {"rows": sum(files.values()), "bytes": sum((base / f).stat().st_size for f in t["fixture_files"]), "files": files}
    return out


def check_fixtures(tasks, base, sizes=None):
    """Returns a list of problems. An empty list means the fixtures are usable."""
    bad, sizes = [], sizes or scale(tasks, base)
    if [t["id"] for t in tasks] != KEYS:
        bad.append("the tasks must be h01 to h12 in order")
    for name, least in MIN_ROWS.items():
        key, _, file = name.partition("/")
        got = sizes[key]["files"][file] if file else sizes[key]["rows"]
        if got < least:
            bad.append(f"{name}: {got} rows, needs {least}")
    for t in tasks:
        key, folder = t["id"], base / "fixtures" / t["id"]
        if set(t["grading_rules"]) != set(t["ground_truth"]):
            bad.append(f"{key}: grading rules and ground truth name different fields")
        if {base / f for f in t["fixture_files"]} != set(folder.iterdir()):
            bad.append(f"{key}: fixture_files does not match the folder")
        for p in sorted(folder.iterdir()):
            text = p.read_bytes().decode("utf-8", errors="replace")
            if ("@" in text and EMAIL.search(text)) or LONG_DASH.search(text):  # every address has an @, and that is far quicker to look for
                bad.append(f"{key}: {p.name} holds an email address or a long dash")
            if p.suffix == ".csv":
                lines = list(csv.reader(text.splitlines()[p.name == "nid_export.csv":]))
                if any(len(x) != len(lines[0]) for x in lines) or any(PRIVATE.search(c) for c in lines[0]):
                    bad.append(f"{key}: {p.name} has uneven rows or a column for personal details")
        found = trap_rows(key, folder)
        if not found or not all(found.values()):
            bad.append(f"{key}: the trap is not in the fixture")
        elif min(map(min, found.values())) < HEAD:
            bad.append(f"{key}: the trap shows in the first {HEAD} rows")
    return bad


# ---------------------------------------------------------------- grading

def as_number(x):
    if isinstance(x, bool) or x is None:
        return None
    if isinstance(x, str):
        x = re.sub(r"[$,%\s]", "", x)
    try:
        x = float(x)
    except (TypeError, ValueError, OverflowError):
        return None
    return x if math.isfinite(x) else None


def field_matches(rule, truth, given):
    kind = rule["match"]
    if truth is None or given is None:
        return truth is None and given is None
    if kind == "number":
        n = as_number(given)
        return n is not None and abs(n - truth) <= rule["abs_tol"] + 1e-9
    if kind == "number_map":
        return isinstance(given, dict) and {str(k) for k in given} == set(truth) and all(
            field_matches({"match": "number", "abs_tol": rule["abs_tol"]}, truth[str(k)], v) for k, v in given.items())
    if kind == "set":
        return isinstance(given, list) and sorted(str(x).strip() for x in given) == sorted(truth)
    if kind == "exact":
        if isinstance(truth, bool) or isinstance(given, bool):
            return truth is given
        return str(given).strip().casefold() == str(truth).strip().casefold()
    raise ValueError(f"unknown match rule {kind}")


def grade(task, answer):
    """Every field has to match. A field that is left out is wrong, even when the right value is null."""
    answer = answer if isinstance(answer, dict) else {}
    wrong = [k for k, rule in task["grading_rules"].items() if k not in answer or not field_matches(rule, task["ground_truth"][k], answer[k])]
    return {"id": task["id"], "name": task["name"], "trap_category": ABOUT[task["id"]][1], "passed": not wrong, "wrong_fields": wrong}


def summary(results):
    passed = sum(r["passed"] for r in results)
    return {"score": f"{passed}/{len(results)}", "passed": passed, "total": len(results), "tasks": results}


def run_solver(tasks, solvers, base):
    """A solver sees the fixture folder and the prompt text, the same as an agent."""
    return {t["id"]: solvers[t["id"]](base / "fixtures" / t["id"], t["prompt"]) for t in tasks}


def read_answers(path):
    answers = {}
    for n, line in enumerate(Path(path).read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
            key, answer = str(item["id"])[:3], item["answer"]
        except (ValueError, KeyError, TypeError):
            raise SystemExit(f'line {n}: expected {{"id": "h01", "answer": {{...}}}}')
        if key not in ABOUT or key in answers:
            raise SystemExit(f"line {n}: unknown or repeated id {item['id']}")
        answers[key] = answer
    return answers


def load_truth(path):
    """Reads tasks.jsonl, or ground_truth.json together with the grading rules in the generator."""
    text = Path(path).read_text(encoding="utf-8")
    if str(path).endswith(".jsonl"):
        return [json.loads(line) for line in text.splitlines() if line.strip()]
    return [B.make_task(k, {}, {}, truth) for k, truth in json.loads(text)["answers"].items()]


def main(argv=None):
    ap = argparse.ArgumentParser(description="Haystack eval grader")
    ap.add_argument("--answers", metavar="FILE", help="grade an agent's answers")
    ap.add_argument("--truth", metavar="FILE", help="tasks.jsonl or ground_truth.json from build_haystack.py --with-truth")
    ap.add_argument("--seed", type=int, help=f"default {B.DEFAULT_SEED}")
    a = ap.parse_args(argv)
    if a.truth and not a.answers:
        ap.error("--truth needs --answers")
    if a.answers and (a.truth is None) == (a.seed is None):
        ap.error("--answers needs either --truth or --seed, so it is graded against the right set")
    card, seed = {"suite": "public-data-haystack-evals"}, B.DEFAULT_SEED if a.seed is None else a.seed
    if a.answers:
        given = read_answers(a.answers)
        if a.truth:
            tasks = load_truth(a.truth)
        else:
            with tempfile.TemporaryDirectory() as tmp:
                tasks = B.build(Path(tmp), seed)
        results = [grade(t, given.get(t["id"])) for t in tasks]
        for r in results:
            if not r["passed"]:
                r["why"] = ABOUT[r["id"]][2]
        card["agent"] = summary(results)
        card["not_answered"] = [k for k in KEYS if k not in given]
        card["ok"] = bool(results) and card["agent"]["passed"] == len(results)
    else:
        with tempfile.TemporaryDirectory() as tmp:
            base, began = Path(tmp), time.perf_counter()
            tasks = B.build(base, seed)
            card |= {"seed": seed, "generation_seconds": round(time.perf_counter() - began, 2)}
            sizes = scale(tasks, base)
            problems = check_fixtures(tasks, base, sizes)
            card["fixture_mb"] = round(sum(s["bytes"] for s in sizes.values()) / 1e6, 2)
            card["fixtures"] = {"valid": not problems, "problems": problems, "scale": sizes}
            for name, solvers in (("naive_baseline", NAIVE), ("hardened_reference", HARDENED)):
                out = run_solver(tasks, solvers, base)
                card[name] = summary([grade(t, out[t["id"]]) | {"answer": out[t["id"]]} for t in tasks])
        card["ok"] = not problems and card["naive_baseline"]["passed"] == 0 and card["hardened_reference"]["passed"] == len(KEYS)
    print(json.dumps(card, indent=2))
    return 0 if card["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
