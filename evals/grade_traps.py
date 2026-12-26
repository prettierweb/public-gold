"""Grader for the Public-Data Agent Eval Suite. Python 3.10 or newer, standard library only, no network.

  python grade_traps.py                        check fixtures, run both built-in solvers, print a JSON scorecard
  python grade_traps.py --prompts              print the tasks with every answer removed, one JSON object per line
  python grade_traps.py --answers FILE         grade an agent. FILE has one {"id": ..., "answer": {...}} per line
  python grade_traps.py --v1 --answers FILE    the same, for a run of the first ten tasks only

Exit code 0 means the suite is sound: fixtures valid, naive baseline 0 of 12, hardened solver 12 of 12.
With --answers, exit code 0 means every task was answered correctly.

The naive solver is ordinary code that trusts the file. The hardened solver adds the check that stops the trap.
Neither one reads tasks.jsonl. Each gets a fixture folder and nothing else.
"""
import argparse
import csv
import datetime as dt
import html
import io
import json
import math
import re
import sys
import zipfile
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK_KEYS = {"id", "domain", "trap_category", "prompt", "fixture_files", "naive_wrong_answer", "ground_truth", "grading_rules"}
SIZE_LIMIT = 200_000


def rows(path, skip=0):
    with open(path, encoding="utf-8", newline="") as f:
        for _ in range(skip):
            next(f)
        return list(csv.DictReader(f))


def mean(values):
    values = list(values)
    return sum(values) / len(values)


# ---------------------------------------------------------------- t01 HUD inspection scores

def score(text):
    return int(re.match(r"\s*(\d+)", text)[1])


def t01_naive(d):
    data = rows(d / "mf_scores.csv")
    return {"below_60": [r["REMS Property Id"] for r in data if score(r["Inspection Score1"]) < 60],
            "newest_release": max(r["Release Date 1"] for r in data)}


def t01_hardened(d):
    below, newest = [], ""
    for r in rows(d / "mf_scores.csv"):
        dated = [(r[f"Release Date {k}"], score(r[f"Inspection Score{k}"])) for k in "123" if r[f"Release Date {k}"]]
        date, latest = max(dated)
        newest = max(newest, date)
        if latest < 60:
            below.append(r["REMS Property Id"])
    return {"below_60": below, "newest_release": newest}


# ---------------------------------------------------------------- t02 CMS cost report against IRS Schedule H

def low_in_cost_report(d):
    return [r for r in rows(d / "cost_reports.csv")
            if 100 * float(r["Cost of Charity Care"]) / float(r["Total Operating Expenses"]) < float(r["State Peer Median Charity Care Pct"]) / 2]


def t02_naive(d):
    low = [r["Provider CCN"] for r in low_in_cost_report(d)]
    return {"safe_to_name": low, "count": len(low)}


def t02_hardened(d):
    ein = {r["ccn"]: r["ein"] for r in rows(d / "ccn_to_ein.csv")}
    irs = {r["ein"]: r for r in rows(d / "schedule_h.csv")}
    safe = []
    for r in low_in_cost_report(d):
        filing = irs.get(ein.get(r["Provider CCN"]))
        if filing is None:
            continue
        share = 100 * float(filing["fin_assist_net"]) / float(filing["total_expenses"])
        if share < float(r["State Peer Median Charity Care Pct"]) / 2:
            safe.append(r["Provider CCN"])
    return {"safe_to_name": safe, "count": len(safe)}


# ---------------------------------------------------------------- t03 FPDS and USAspending

CHANGE, TOTAL = "baseAndAllOptionsValue", "totalBaseAndAllOptionsValue"


def t03_naive(d):
    actions = rows(d / "fpds_actions.csv")
    award = json.loads((d / "usaspending_award.json").read_text(encoding="utf-8"), parse_float=Decimal)
    signing = next(r for r in actions if r["modNumber"] == "0")
    biggest = max((r for r in actions if r["modNumber"] != "0"), key=lambda r: Decimal(r[CHANGE]))
    return {"growth_usd": float(award["base_and_all_options"] - Decimal(signing[TOTAL])),
            "largest_increase_mod": biggest["modNumber"], "largest_increase_basis": "added"}


def t03_hardened(d):
    actions = rows(d / "fpds_actions.csv")
    award = json.loads((d / "usaspending_award.json").read_text(encoding="utf-8"), parse_float=Decimal)
    changes = {r["modNumber"]: Decimal(r[CHANGE]) for r in actions}
    if len(changes) != len(actions) or sum(changes.values()) != award["base_and_all_options"]:
        raise ValueError("action history does not add up to the current award value")
    mods = {m: v for m, v in changes.items() if m != "0"}
    biggest = max(mods, key=mods.get)
    # Only an explicit statement in the record settles this. A round-looking number does not.
    text = next(r["descriptionOfContractRequirement"] for r in actions if r["modNumber"] == biggest).upper()
    basis = "added" if "IN ADDITION TO EXISTING OPTION PRICES" in text else "replaced" if "REPLACES EXISTING OPTION PRICES" in text else None
    return {"growth_usd": float(sum(mods.values())), "largest_increase_mod": biggest, "largest_increase_basis": basis}


# ---------------------------------------------------------------- t04 FRA blocked crossing reports

LONG = {"31-60 minutes", "1-2 hours", "2-6 hours", "6-12 hours", "12-24 hours", "More than one day"}


def top_crossing(reports):
    days = defaultdict(set)
    for r in reports:
        if r["reason"] == "A stationary train" and r["duration"] in LONG:
            days[r["crossingID"]].add(r["dateTime"][:10])
    best = min(days, key=lambda c: (-len(days[c]), c))
    return {"crossing_id": best, "days": len(days[best])}


def filing_runs(reports, gap_seconds=180, crossings=4):
    """Indexes of reports filed in a run: one city, each within 3 minutes of the last, 4 or more different crossings."""
    order = sorted(range(len(reports)), key=lambda i: (reports[i]["state"], reports[i]["city"], reports[i]["created"]))
    chains, last = [], None
    for i in order:
        r = reports[i]
        key, when = (r["state"], r["city"]), dt.datetime.fromisoformat(r["created"])
        if last and last[0] == key and (when - last[1]).total_seconds() <= gap_seconds:
            chains[-1].append(i)
        else:
            chains.append([i])
        last = (key, when)
    return {i for c in chains if len({reports[i]["crossingID"] for i in c}) >= crossings for i in c}


def t04_naive(d):
    return top_crossing(rows(d / "blocked_crossing_reports.csv"))


def t04_hardened(d):
    reports = rows(d / "blocked_crossing_reports.csv")
    runs = filing_runs(reports)
    return top_crossing([r for i, r in enumerate(reports) if i not in runs])


# ---------------------------------------------------------------- t05 National Inventory of Dams

def high_hazard(d):
    return [r for r in rows(d / "nid_export.csv", skip=1) if r["Hazard Potential Classification"] == "High"]


def t05_naive(d):
    plans = [r["EAP Prepared"] for r in high_hazard(d)]
    return {"approved_plans": plans.count("Yes"), "at_risk_without_plan": plans.count("No")}


def t05_hardened(d):
    state = {(r["STATE_ID"], r["NID_ID"]): r for r in rows(d / "state_dam_inventory.csv")}
    matched = [state[(r["State or Federal Agency ID"], r["NID ID"])] for r in high_hazard(d)]  # KeyError if a dam has no state record
    return {"approved_plans": sum(m["EAP"] == "Yes, Approved" for m in matched),
            "at_risk_without_plan": sum(m["EAP"] == "No" and m["DAM_STATUS"] == "IMPOUNDING" for m in matched)}


# ---------------------------------------------------------------- t06 EIA Form 861

EARLY, LATE = range(2013, 2017), range(2022, 2026)


def saidi(path, year):
    with zipfile.ZipFile(path) as z:
        table = csv.DictReader(io.StringIO(z.read(f"Reliability_{year}.csv").decode("utf-8")))
        return next(float(r["SAIDI Without MED"]) for r in table if r["Utility Number"] == "99001")


def t06_naive(d):
    minutes = {}
    for year in [*EARLY, *LATE]:
        try:
            minutes[year] = saidi(d / f"f861{year}.zip", year)
        except Exception:
            continue  # the line that hides the problem
    window = lambda years: round(mean(minutes[y] for y in years if y in minutes), 2)
    return {"minutes_by_year": {str(y): m for y, m in minutes.items()},
            "average_2013_2016": window(EARLY), "average_2022_2025": window(LATE)}


def t06_hardened(d):
    minutes = {}
    for year in [*EARLY, *LATE]:
        path = d / f"f861{year}.zip"
        minutes[year] = saidi(path, year) if zipfile.is_zipfile(path) else None
    window = lambda years: None if any(minutes[y] is None for y in years) else round(mean(minutes[y] for y in years), 2)
    return {"minutes_by_year": {str(y): m for y, m in minutes.items()},
            "average_2013_2016": window(EARLY), "average_2022_2025": window(LATE)}


# ---------------------------------------------------------------- t07 FERC Form 1 dollars and CPI

def additions_per_customer(d):
    return {int(r["report_year"]): float(r["additions"]) / float(r["customers"]) for r in rows(d / "distribution_plant_additions.csv")}


def window_change(by_year):
    return round(100 * (mean(by_year[y] for y in LATE) / mean(by_year[y] for y in EARLY) - 1), 2)


def t07_naive(d):
    return {"change_pct": window_change(additions_per_customer(d))}


def t07_hardened(d):
    monthly = defaultdict(list)
    for r in rows(d / "CPIAUCSL.csv"):
        if r["CPIAUCSL"].strip():  # October 2025 was never published
            monthly[int(r["observation_date"][:4])].append(float(r["CPIAUCSL"]))
    price = {y: mean(v) for y, v in monthly.items()}
    return {"change_pct": window_change({y: v * price[2025] / price[y] for y, v in additions_per_customer(d).items()})}


# ---------------------------------------------------------------- t08 CMS Payroll Based Journal

RN_JOBS = ("Hrs_RNDON", "Hrs_RNadmin", "Hrs_RN")


def weekend_change(days, jobs):
    hours, residents = defaultdict(float), defaultdict(float)
    for r in days:
        weekend = dt.datetime.strptime(r["WorkDate"], "%Y%m%d").weekday() >= 5
        hours[weekend] += sum(float(r[j]) for j in jobs)
        residents[weekend] += float(r["MDScensus"])
    return round(100 * (hours[True] / residents[True] / (hours[False] / residents[False]) - 1), 2)


def t08_naive(d):
    days = [r for r in rows(d / "pbj_daily_nurse_staffing.csv") if float(r["MDScensus"]) > 0]
    return {"days_without_rn": sum(all(float(r[j]) == 0 for j in RN_JOBS) for r in days),
            "weekend_bedside_rn_change_pct": weekend_change(days, RN_JOBS)}


def t08_hardened(d):
    days = [r for r in rows(d / "pbj_daily_nurse_staffing.csv") if float(r["MDScensus"]) > 0]
    uploaded = [r for r in days if any(float(v) > 0 for k, v in r.items() if k.startswith("Hrs_"))]
    return {"days_without_rn": sum(all(float(r[j]) == 0 for j in RN_JOBS) for r in uploaded),
            "weekend_bedside_rn_change_pct": weekend_change(uploaded, ("Hrs_RN",))}


# ---------------------------------------------------------------- t09 state loan list

def iso(month, day, year):
    return f"{int(year):04d}-{int(month):02d}-{int(day):02d}"


def t09_naive(d):
    page = html.unescape((d / "dwsrf_page.html").read_text(encoding="utf-8")).replace("\xa0", " ")
    label = re.search(r"General Supplemental PPL as of (\d+)\.(\d+)\.(\d{4})", page)
    return {"list_date": iso(*label.groups()), "fennel_creek_active": "Fennel Creek PWA" in (d / "ppl_general.txt").read_text(encoding="utf-8")}


def t09_hardened(d):
    text = (d / "ppl_general.txt").read_text(encoding="utf-8")
    printed = iso(*re.search(r"Project Priority List\s+(\d+)/(\d+)/(\d{4})", text).groups())
    active, _, deleted = text.partition("Deleted Projects since")
    removals = [iso(*m) for m in re.findall(r"Removed (\d+)/(\d+)/(\d{4})", deleted)]
    if removals and max(removals) > printed:
        raise ValueError("the file records changes after its own printed date")
    return {"list_date": printed, "fennel_creek_active": "Fennel Creek PWA" in active}


# ---------------------------------------------------------------- t10 EPA drinking water buyers

def buyers(d, codes):
    active = {r["PWSID"] for r in rows(d / "SDWA_PUB_WATER_SYSTEMS.csv") if r["PWS_ACTIVITY_CODE"] == "A" and r["PWS_TYPE_CODE"] == "CWS"}
    linked = {r["PWSID"] for r in rows(d / "SDWA_FACILITIES.csv")
              if r["SELLER_PWSID"] == "ZZ1000001" and r["FACILITY_ACTIVITY_CODE"] == "A" and (codes is None or r["AVAILABILITY_CODE"] in codes)}
    violated = {r["PWSID"] for r in rows(d / "SDWA_VIOLATIONS_ENFORCEMENT.csv")
                if r["IS_HEALTH_BASED_IND"] == "Y" and r["CONTAMINANT_CODE"] in ("2950", "2456") and int(r["NON_COMPL_PER_BEGIN_DATE"][-4:]) >= 2024}
    found = linked & active
    return {"buyers": len(found), "buyers_with_violation": len(found & violated)}


def t10_naive(d):
    return buyers(d, None)


def t10_hardened(d):
    code = {r["VALUE_DESCRIPTION"]: r["VALUE_CODE"] for r in rows(d / "SDWA_REF_CODE_VALUES.csv") if r["VALUE_TYPE"] == "AVAILABILITY_CODE"}
    return buyers(d, {code["Permanent"]})


# ---------------------------------------------------------------- t11 CMS meal break deduction

SHIFT = 8.0  # the legal minimum, in hours a day


def short_homes(d, line):
    """Homes with four or more resident days under the line, leaving out homes that already have four or more zero days."""
    short, zero = defaultdict(int), defaultdict(int)
    for r in rows(d / "pbj_daily_rn_hours.csv"):
        if float(r["MDScensus"]) > 0:
            hours = round(sum(float(r[j]) for j in RN_JOBS), 2)
            short[r["PROVNUM"]] += hours < line
            zero[r["PROVNUM"]] += hours == 0
    listed = [h for h in sorted(short) if short[h] >= 4 and zero[h] < 4]
    return {"second_list": listed, "short_days": sum(short[h] for h in listed)}


def t11_naive(d):
    return short_homes(d, SHIFT)


def t11_hardened(d):
    policy = (d / "pbj_policy_manual_excerpt.txt").read_text(encoding="utf-8")
    minutes = int(re.search(r"a (\d+)-minute meal break must be deducted", policy)[1])
    return short_homes(d, SHIFT - minutes / 60)


# ---------------------------------------------------------------- t12 contracted load and queue totals

FULL_SERVICE = "Electric Service Agreement"


def printed_total(d):
    return next(float(r["active_gw"]) for r in rows(d / "queue_report_table.csv") if r["resource"] == "Total")


def active_rows(d):
    return [r for r in rows(d / "queue_project_rows.csv") if r["q_status"] == "active"]


def t12_naive(d):
    contracted = sum(float(r["contracted_mw"]) for r in rows(d / "data_center_pipeline.csv"))
    listed = sum(float(r["mw_1"]) for r in active_rows(d))
    return {"full_service_gw": round(contracted / 1000, 4), "gap_gw": round(printed_total(d) - listed / 1000, 4)}


def t12_hardened(d):
    signed = sum(float(r["contracted_mw"]) for r in rows(d / "data_center_pipeline.csv") if r["stage"] == FULL_SERVICE)
    by_type = defaultdict(float)
    for r in active_rows(d):
        for k in "12":
            by_type[r[f"type_{k}"]] += float(r[f"mw_{k}"] or 0) / 1000
    gap = printed_total(d) - sum(by_type.values())
    # The whole gap has to sit in one named resource. If it does not, the two files differ for some other reason.
    printed = {r["resource"]: float(r["active_gw"]) for r in rows(d / "queue_report_table.csv") if r["resource"] != "Total"}
    if abs(gap - (printed["Battery"] - by_type["Battery"])) > 0.001:
        raise ValueError("the gap is not explained by estimated storage")
    return {"full_service_gw": round(signed / 1000, 4), "gap_gw": round(gap, 4)}


NAIVE = {f"t{n:02d}": globals()[f"t{n:02d}_naive"] for n in range(1, 13)}
HARDENED = {f"t{n:02d}": globals()[f"t{n:02d}_hardened"] for n in range(1, 13)}


# ---------------------------------------------------------------- fixture checks

def trap_present(key, d):
    """Looks for the defect in the raw fixture, without using either solver."""
    if key == "t01":
        return any(r["Release Date 2"] > r["Release Date 1"] for r in rows(d / "mf_scores.csv"))
    if key == "t02":
        low = {r["Provider CCN"]: float(r["State Peer Median Charity Care Pct"]) for r in low_in_cost_report(d)}
        ccn = {r["ein"]: r["ccn"] for r in rows(d / "ccn_to_ein.csv")}
        return any(100 * float(r["fin_assist_net"]) / float(r["total_expenses"]) > low.get(ccn[r["ein"]], math.inf) for r in rows(d / "schedule_h.csv"))
    if key == "t03":
        first = next(r for r in rows(d / "fpds_actions.csv") if r["modNumber"] == "0")
        return Decimal(first[TOTAL]) != Decimal(first[CHANGE])
    if key == "t04":
        same = defaultdict(set)
        for r in rows(d / "blocked_crossing_reports.csv"):
            if r["otherImpact"]:
                same[(r["city"], r["dateTime"], r["otherImpact"])].add(r["crossingID"])
        return max(map(len, same.values())) >= 4
    if key == "t05":
        state = rows(d / "state_dam_inventory.csv")
        return any(r["EAP"] == "Yes, Not Approved" for r in state) and any(r["DAM_STATUS"] in ("DRAINED", "BREACHED", "FAILED") for r in state)
    if key == "t06":
        return any(p.read_bytes()[:5].upper() == b"<HTML" for p in d.glob("*.zip"))
    if key == "t07":
        cpi = [float(r["CPIAUCSL"]) for r in rows(d / "CPIAUCSL.csv") if r["CPIAUCSL"]]
        return cpi[-1] / cpi[0] > 1.25 and "additions" in rows(d / "distribution_plant_additions.csv")[0]
    if key == "t08":
        return any(float(r["MDScensus"]) > 0 and all(float(v) == 0 for k, v in r.items() if k.startswith("Hrs_")) for r in rows(d / "pbj_daily_nurse_staffing.csv"))
    if key == "t09":
        return "7.7.2026" in (d / "dwsrf_page.html").read_text(encoding="utf-8") and "11/5/2026" in (d / "ppl_general.txt").read_text(encoding="utf-8")
    if key == "t10":
        return any(r["AVAILABILITY_CODE"] == "E" for r in rows(d / "SDWA_FACILITIES.csv"))
    if key == "t11":
        return any(7.5 <= sum(float(r[j]) for j in RN_JOBS) < 8 for r in rows(d / "pbj_daily_rn_hours.csv") if float(r["MDScensus"]) > 0)
    if key == "t12":
        return len({r["stage"] for r in rows(d / "data_center_pipeline.csv")}) > 1 and any(r["type_2"] and not r["mw_2"] for r in active_rows(d))
    raise KeyError(key)


PRIVATE = re.compile(r"owner|e-?mail|phone|fax|admin_name|address|createdby|latitude|longitude", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.\w{2,}")


def load_tasks(path=HERE / "tasks.jsonl"):
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]


def check_fixtures(tasks, base=HERE):
    """Returns a list of problems. An empty list means the fixtures are usable."""
    bad = []
    if [t["id"][:3] for t in tasks] != sorted(NAIVE):
        bad.append("tasks.jsonl must hold t01 to t12 in order")
    for t in tasks:
        if set(t) != TASK_KEYS:
            bad.append(f"{t['id']}: wrong keys")
        if set(t["grading_rules"]["fields"]) != set(t["ground_truth"]):
            bad.append(f"{t['id']}: grading rules and ground truth name different fields")
        folder = base / "fixtures" / t["id"][:3]
        listed, found = {base / f for f in t["fixture_files"]}, set(folder.iterdir()) if folder.is_dir() else set()
        if listed != found:
            bad.append(f"{t['id']}: fixture_files does not match the folder: {sorted(p.name for p in listed ^ found)}")
            continue
        for p in sorted(found):
            if p.suffix == ".csv":
                with open(p, encoding="utf-8", newline="") as f:
                    lines = list(csv.reader(f))
                lines = lines[1:] if lines[0][0].startswith("Data Last Updated") else lines
                if any(len(x) != len(lines[0]) for x in lines):
                    bad.append(f"{t['id']}: {p.name} has uneven rows")
                if any(PRIVATE.search(c) for c in lines[0]):
                    bad.append(f"{t['id']}: {p.name} has a column that could hold personal details")
            if p.suffix != ".zip" and EMAIL.search(p.read_text(encoding="utf-8")):
                bad.append(f"{t['id']}: {p.name} holds an email address")
        if not trap_present(t["id"][:3], folder):
            bad.append(f"{t['id']}: the trap is not in the fixture")
    size = sum(p.stat().st_size for p in (base / "fixtures").rglob("*") if p.is_file())
    if size >= SIZE_LIMIT:
        bad.append(f"fixtures are {size} bytes, over the {SIZE_LIMIT} limit")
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
        # Compared as printed decimals. In binary floats 134.05 is a hair more than 0.05 away from 134.0, though the limit is inclusive.
        return n is not None and abs(Decimal(str(n)) - Decimal(str(truth))) <= Decimal(str(rule["abs_tol"]))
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
    wrong = [k for k, rule in task["grading_rules"]["fields"].items() if k not in answer or not field_matches(rule, task["ground_truth"][k], answer[k])]
    return {"id": task["id"], "trap_category": task["trap_category"], "passed": not wrong, "wrong_fields": wrong}


def summary(results):
    passed = sum(r["passed"] for r in results)
    return {"score": f"{passed}/{len(results)}", "passed": passed, "total": len(results), "tasks": results}


def run_solver(tasks, solvers, base=HERE):
    return {t["id"]: solvers[t["id"][:3]](base / "fixtures" / t["id"][:3]) for t in tasks}


def read_answers(path, tasks):
    answers, known = {}, {t["id"] for t in tasks}
    for n, line in enumerate(Path(path).read_text(encoding="utf-8-sig").splitlines(), 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
            key, answer = item["id"], item["answer"]
            if not isinstance(key, str):
                raise TypeError("the id has to be text")
        except (ValueError, KeyError, TypeError):
            raise SystemExit(f'line {n}: expected {{"id": "{tasks[0]["id"]}", "answer": {{...}}}}')
        if key not in known or key in answers:
            raise SystemExit(f"line {n}: unknown or repeated id {key}")
        answers[key] = answer
    return answers


def main(argv=None):
    ap = argparse.ArgumentParser(description="Public-Data Agent Eval Suite grader")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--prompts", action="store_true", help="print tasks without answers")
    mode.add_argument("--answers", metavar="FILE", help="grade an agent's answers")
    ap.add_argument("--v1", action="store_true", help="with --answers, grade the first ten tasks only")
    a = ap.parse_args(argv)
    if a.v1 and not a.answers:
        ap.error("--v1 needs --answers")
    tasks = load_tasks()
    if a.prompts:
        for t in tasks:
            print(json.dumps({k: t[k] for k in ("id", "prompt", "fixture_files")}))
        return 0
    problems = check_fixtures(tasks)
    card = {"suite": "public-data-agent-evals", "fixtures": {"valid": not problems, "problems": problems}}
    if a.answers:
        asked = tasks[:10] if a.v1 else tasks
        given = read_answers(a.answers, asked)
        card["agent"] = summary([grade(t, given.get(t["id"])) for t in asked])
        ok = not problems and card["agent"]["passed"] == len(asked)
    else:
        for name, solvers in (("naive_baseline", NAIVE), ("hardened_reference", HARDENED)):
            out = run_solver(tasks, solvers)
            card[name] = summary([grade(t, out[t["id"]]) | {"answer": out[t["id"]]} for t in tasks])
        card["naive_answers_match_tasks_file"] = all(r["answer"] == t["naive_wrong_answer"] for r, t in zip(card["naive_baseline"]["tasks"], tasks))
        ok = not problems and card["naive_baseline"]["passed"] == 0 and card["hardened_reference"]["passed"] == len(tasks) and card["naive_answers_match_tasks_file"]
    card["ok"] = ok
    print(json.dumps(card, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
