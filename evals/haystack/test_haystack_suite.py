"""Tests for the Real-Scale Haystack Agent Eval Suite. Needs pytest and nothing else.

  python -m pytest evals/haystack/test_haystack_suite.py      (from the repository root)

The control test matters most. It takes the trap out of a copy of each fixture and checks that the naive solver then
agrees with the reference solver. That shows the naive baseline fails because of the trap and not some other bug.
"""
import ast
import csv
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from collections import defaultdict
from pathlib import Path

import pytest

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_haystack as B
import build_uncurated_ablation as U
import grade_haystack as G
import grade_uncurated_ablation as A

KEYS = [f"h{n:02d}" for n in range(1, 13)]
each_task = pytest.mark.parametrize("key", KEYS)
# sha256 over every file for the default seed. It changes only when the generator does. If it differs on another
# machine or Python version, answers from the two are not comparable.
PINNED = "ff038c56feadb601e7f96566ae63d202228fa605a72adc208bc1661b316f8b04"


def digest(base):
    h = hashlib.sha256()
    for p in sorted(p for p in base.rglob("*") if p.is_file()):
        h.update(p.relative_to(base).as_posix().encode() + b"\0" + p.read_bytes() + b"\0")
    return h.hexdigest()


class Suite:
    def __init__(self, base, seed):
        self.base, self.tasks = base, B.build(base, seed)
        self.by = {t["id"]: t for t in self.tasks}
        self.prompts = [json.loads(x) for x in (base / "prompts.jsonl").read_text(encoding="utf-8").splitlines()]

    def folder(self, key):
        return self.base / "fixtures" / key

    def solve(self, solvers, key, folder=None):
        return solvers[key](folder or self.folder(key), self.by[key]["prompt"])


@pytest.fixture(scope="session")
def suite(tmp_path_factory):
    return Suite(tmp_path_factory.mktemp("default"), B.DEFAULT_SEED)


@pytest.fixture(scope="session")
def other(tmp_path_factory):
    return Suite(tmp_path_factory.mktemp("other"), 7)


@pytest.fixture(scope="session")
def sizes(suite):
    return G.scale(suite.tasks, suite.base)


# ---------------------------------------------------------------- the generator

def test_same_seed_gives_the_same_bytes(suite, tmp_path):
    """The second build runs in another process with another hash seed, so set order cannot leak into the files."""
    subprocess.run([sys.executable, "-B", str(HERE / "build_haystack.py"), "--out", str(tmp_path / "again")], check=True, capture_output=True, env=os.environ | {"PYTHONHASHSEED": "12345"})
    assert digest(tmp_path / "again") == digest(suite.base)


def test_default_seed_matches_the_pinned_digest(suite):
    assert digest(suite.base) == PINNED


def test_generated_files_are_between_10_and_30_mb(sizes):
    assert 10e6 < sum(s["bytes"] for s in sizes.values()) < 30e6


def test_fixtures_are_valid(suite, sizes):
    assert G.check_fixtures(suite.tasks, suite.base, sizes) == []


@pytest.mark.parametrize("file, count", [
    ("h01/mf_scores.csv", 12000), ("h02/cost_reports.csv", 1800), ("h03/fpds_actions.csv", 145), ("h04/blocked_crossing_reports.csv", 40000), ("h04/crossings_meta.csv", 400),
    ("h05/nid_export.csv", 4500), ("h05/state_dam_inventory.csv", 1500), ("h06/f8612013.zip", 800), ("h06/f8612025.zip", 800), ("h07/distribution_plant_additions.csv", 1170),
    ("h07/CPIAUCSL.csv", 156), ("h08/pbj_daily_nurse_staffing.csv", 18000), ("h09/ppl_general.txt", 350), ("h10/SDWA_PUB_WATER_SYSTEMS.csv", 1500),
    ("h10/SDWA_VIOLATIONS_ENFORCEMENT.csv", 12000), ("h11/pbj_daily_rn_hours.csv", 27000), ("h12/queue_project_rows.csv", 6000), ("h12/data_center_pipeline.csv", 220)])
def test_row_counts(sizes, file, count):
    key, name = file.split("/")
    assert sizes[key]["files"][name] == count


def test_a_new_seed_gives_new_answers_and_a_sound_suite(suite, other):
    changed = [k for k in KEYS if other.by[k]["ground_truth"] != suite.by[k]["ground_truth"]]
    assert changed == KEYS
    for t in other.tasks:
        assert not G.grade(t, other.solve(G.NAIVE, t["id"]))["passed"]
        assert G.grade(t, other.solve(G.HARDENED, t["id"]))["passed"]


# ---------------------------------------------------------------- the traps are there, and deep

@each_task
def test_first_100_rows_show_nothing(suite, key):
    found = G.trap_rows(key, suite.folder(key))
    assert found and all(found.values())
    assert min(map(min, found.values())) >= 100


def test_h01_nine_rows_deep_in_the_file(suite):
    at = G.trap_rows("h01", suite.folder("h01"))["mf_scores.csv"]
    assert len(at) == 9 and at[0] >= 2500 and at[-1] < 11800
    head = G.rows(suite.folder("h01") / "mf_scores.csv")[:2500]
    assert all(r["Release Date 1"] > r["Release Date 2"] or not r["Release Date 2"] for r in head)
    assert all(r["Release Date 2"] > r["Release Date 3"] or not r["Release Date 3"] for r in head)


def test_h02_twenty_two_look_low_nine_disagree_three_have_no_filing(suite):
    d = suite.folder("h02")
    low = G.low_in_cost_report(d)
    ein = {r["ccn"]: r["ein"] for r in G.rows(d / "ccn_to_ein.csv")}
    irs = {r["ein"]: float(r["fin_assist_net"]) / float(r["total_expenses"]) for r in G.rows(d / "schedule_h.csv")}
    shares = {c: irs.get(ein.get(c)) for c in low}
    assert len(low) == 22 and len({r["State Code"] for r in G.rows(d / "cost_reports.csv")}) == 50
    assert sum(x is None for x in shares.values()) == 3
    assert sum(x is not None and x > low[c] / 2 for c, x in shares.items()) == 9


def test_h03_history_shape(suite):
    actions, award = G.contract(suite.folder("h03"))
    changes = [G.Decimal(r[G.CHANGE]) for r in actions]
    assert sum(changes) == award["base_and_all_options"]
    assert sum(c == 0 for c in changes) >= 24 and sum(r["obligatedAmount"].startswith("-") for r in actions) >= 3
    years = {r["signedDate"][:4] for r in actions}
    assert min(years) == "2021" and max(years) >= "2025"
    top = next(r for r in actions if r["modNumber"] == "P00112")["descriptionOfContractRequirement"]
    assert "IN ADDITION TO" not in top and "REPLACES" not in top


def test_h04_list_filings_are_six_or_more_crossings_within_two_minutes(suite):
    data, groups = G.rows(suite.folder("h04") / "blocked_crossing_reports.csv"), defaultdict(list)
    at = G.trap_rows("h04", suite.folder("h04"))["blocked_crossing_reports.csv"]
    for i in at:
        groups[data[i]["city"], data[i]["dateTime"], data[i]["additionalComments"]].append(data[i])
    assert len({city for city, _, _ in groups}) == 2 and len(at) < 0.06 * len(data)
    for g in groups.values():
        filed = [G.moment(r["created"]) for r in g]
        assert len({r["crossingID"] for r in g}) >= 6 and max(filed) - min(filed) <= dt.timedelta(minutes=2)
    assert {d.date() for d in (G.moment(data[0]["created"]), G.moment(data[-1]["created"]))} & {dt.date(2024, 12, 1), dt.date(2024, 12, 2)}


def test_h06_only_one_archive_is_an_error_page(suite):
    d = suite.folder("h06")
    assert [p.name for p in sorted(d.glob("*.zip")) if not zipfile.is_zipfile(p)] == ["f8612015.zip"]


def test_h08_five_homes_with_empty_days_after_row_4000(suite):
    data = G.rows(suite.folder("h08") / "pbj_daily_nurse_staffing.csv")
    at = G.trap_rows("h08", suite.folder("h08"))["pbj_daily_nurse_staffing.csv"]
    assert at[0] > 4000 and len({data[i]["PROVNUM"] for i in at}) == 5 and len({r["PROVNUM"] for r in data}) == 200


def test_h09_a_different_system_in_the_same_town_is_active(suite):
    text, town = G.loan_list(suite.folder("h09"), suite.by["h09"]["prompt"])
    active, _, deleted = text.partition("Deleted Projects since")
    assert town in deleted and town not in active and town.replace("PWA", "RWD #2") in active


def test_h10_has_every_kind_of_link_and_repeated_ids(suite):
    d = suite.folder("h10")
    seller = re.search(r"Water system (\w+)", suite.by["h10"]["prompt"])[1]
    links = [r for r in G.rows(d / "SDWA_FACILITIES.csv") if r["AVAILABILITY_CODE"]]
    mine = [r for r in links if r["SELLER_PWSID"] == seller]
    assert len(links) == 3200 and {r["AVAILABILITY_CODE"] for r in mine} == set("PEIS") and {r["FACILITY_ACTIVITY_CODE"] for r in mine} == set("AI")
    ids = [r["VIOLATION_ID"] for r in G.rows(d / "SDWA_VIOLATIONS_ENFORCEMENT.csv")]
    assert len(ids) == 12000 and len(set(ids)) < 7000


def test_h11_manual_and_homes(suite):
    manual = (suite.folder("h11") / "pbj_policy_manual.txt").read_text(encoding="utf-8")
    assert 3300 <= len(manual.split()) <= 3700
    assert manual.count("30 minutes") == 1 and "4.3 Mealtimes" in manual
    assert len({r["PROVNUM"] for r in G.rows(suite.folder("h11") / "pbj_daily_rn_hours.csv")}) == 300


def test_h12_shape(suite):
    d = suite.folder("h12")
    assert len({r["region"] for r in G.rows(d / "queue_project_rows.csv")}) == 7
    assert len({r["stage"] for r in G.rows(d / "data_center_pipeline.csv")}) == 4


def test_no_record_is_dated_in_the_future(suite, other):
    """The files are meant to have been downloaded in December 2026. Planned dates (due, completion, in service) are not records."""
    columns = {"h01/mf_scores.csv": ["Release Date 1", "Release Date 2", "Release Date 3"], "h03/fpds_actions.csv": ["signedDate", "lastModifiedDate"],
               "h04/blocked_crossing_reports.csv": ["dateTime", "created"], "h05/state_dam_inventory.csv": ["EAP_DATE"]}
    for s in (suite, other):
        for name, wanted in columns.items():
            assert max(r[c][:10] for r in G.rows(s.base / "fixtures" / name) for c in wanted) <= "2026-12-24", name
        dates = {r[c] for r in G.rows(s.folder("h10") / "SDWA_VIOLATIONS_ENFORCEMENT.csv") for c in ("NON_COMPL_PER_BEGIN_DATE", "NON_COMPL_PER_END_DATE", "ENFORCEMENT_DATE")}
        assert max(dt.datetime.strptime(x, "%m/%d/%Y") for x in dates) <= dt.datetime(2026, 9, 30), "the extract is the 2026 third quarter"


# ---------------------------------------------------------------- what the agent gets

def test_the_sandbox_folder_holds_no_answers(suite):
    assert sorted(p.name for p in suite.base.iterdir()) == ["fixtures", "prompts.jsonl"]
    assert [p["id"] for p in suite.prompts] == KEYS
    assert all(set(p) == {"id", "prompt", "fixture_files"} for p in suite.prompts)
    names = " ".join(f for p in suite.prompts for f in p["fixture_files"])
    assert not re.search("truth|answer|readme|tasks", names, re.I)


HINTS = {
    "h01": ["order", "column", "sort", "newer", "inspection id"],
    "h02": ["disagree", "contradict", "conflict", "cross-check", "missing", "no match", "unmatched"],
    "h03": ["cumulative", "restated", "backfill", "ambiguous", "unknown", "attachment", "p00112", "realign"],
    "h04": ["bulk", "batch", "burst", "duplicate", "pasted", "same person", "identical", "comment"],
    "h05": ["not approved", "breached", "drained", "failed", "impounding", "status"],
    "h06": ["denied", "html", "corrupt", "missing", "valid zip", "error", "unreadable", "2015"],
    "h07": ["nominal", "october", "zero"],  # names the index and the blank month rule on purpose, so there is one right answer
    "h08": ["upload", "missing", "blank", "director", "admin", "job code", "zero"],
    "h09": ["label", "stale", "outdated", "printed", "deleted", "removed", "older"],
    "h10": ["emergency", "permanent", "availability", "backup", "distinct", "duplicate", "repeat", "unique", "interim", "seasonal", "enforcement"],
    "h11": ["meal", "lunch", "break", "deduct", "7.5", "30 min", "section 4"],
    "h12": ["stage", "construction letter", "electric service agreement", "early inquiry", "storage", "hybrid", "blank", "missing", "estimate", "mw_"],
}


@each_task
def test_prompt_is_complete_and_gives_no_hint(suite, key):
    prompt, task = suite.prompts[KEYS.index(key)]["prompt"], suite.by[key]
    # h06 asks for a value for each year, so the reply format has to name 2015
    body = prompt.split("Reply with one JSON object")[0].lower()
    assert [w for w in HINTS[key] + ["watch out", "careful", "trap", "note that", "beware"] if w in body] == []
    assert "Use null for any value the files do not establish." in prompt and not re.search(r"<[A-Z]+>", prompt)
    assert all(f'"{field}"' in prompt for field in task["ground_truth"]), "the prompt has to name every field it is graded on"


def test_h07_prompt_names_the_index_and_the_blank_month_rule(suite):
    prompt = suite.by["h07"]["prompt"]
    assert "constant-dollar additions per customer, adjusted for general inflation using the provided CPIAUCSL monthly series (averaging available months for any year with a blank month)" in prompt


# ---------------------------------------------------------------- naive fails, reference passes

@each_task
def test_naive_baseline_falls_into_the_trap(suite, key):
    assert not G.grade(suite.by[key], suite.solve(G.NAIVE, key))["passed"]


@each_task
def test_reference_solver_matches_the_planted_truth(suite, key):
    result = G.grade(suite.by[key], suite.solve(G.HARDENED, key))
    assert result["passed"], result


def edit_csv(path, change, skip=0):
    """Rewrites a CSV through change(list of row dicts), which returns the rows to keep."""
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    data = list(csv.DictReader(lines[skip:]))
    kept = change(data)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.writelines(lines[:skip])
        w = csv.DictWriter(f, list(data[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(kept)


def defuse_h01(d):
    def newest_first(data):
        parts = ("Inspection Id ", "Inspection Score", "Release Date ")
        for r in data:
            sets = sorted(([r[p + k] for p in parts] for k in "123"), key=lambda s: s[2], reverse=True)
            for k, s in zip("123", sets):
                r.update({p + k: v for p, v in zip(parts, s)})
        return data
    edit_csv(d / "mf_scores.csv", newest_first)


def defuse_h02(d):
    drop = set(G.h02_naive(d, "")["safe_to_name"]) - set(G.h02_hardened(d, "")["safe_to_name"])
    edit_csv(d / "cost_reports.csv", lambda data: [r for r in data if r["Provider CCN"] not in drop])


def defuse_h03(d):
    def change(data):
        for r in data:
            if r["modNumber"] == "0":
                r[G.TOTAL] = r[G.CHANGE]
            if r["modNumber"] == "P00112":
                r["descriptionOfContractRequirement"] = "THE PRICE IS IN ADDITION TO EXISTING OPTION PRICES."
        return data
    edit_csv(d / "fpds_actions.csv", change)


def defuse_h04(d):
    drop = set(G.trap_rows("h04", d)["blocked_crossing_reports.csv"])
    edit_csv(d / "blocked_crossing_reports.csv", lambda data: [r for i, r in enumerate(data) if i not in drop])


def defuse_h05(d):
    edit_csv(d / "state_dam_inventory.csv", lambda data: [r | {"DAM_STATUS": "IMPOUNDING", "EAP": r["EAP"].replace("Not Approved", "Approved")} for r in data])


def defuse_h06(d):
    with zipfile.ZipFile(d / "f8612014.zip") as z:
        text = z.read("Reliability_2014.csv")
    with zipfile.ZipFile(d / "f8612015.zip", "w") as z:
        z.writestr("Reliability_2015.csv", text)


def defuse_h07(d):
    edit_csv(d / "CPIAUCSL.csv", lambda data: [r | {"CPIAUCSL": "100"} for r in data])


def defuse_h08(d):
    edit_csv(d / "pbj_daily_nurse_staffing.csv", lambda data: [r | {"Hrs_RNDON": "0", "Hrs_RNadmin": "0"} for r in data if not G.no_hours(r)])


def defuse_h09(d):
    text, page = (d / "ppl_general.txt").read_text(encoding="utf-8"), (d / "dwsrf_page.html").read_text(encoding="utf-8")
    month, day, year = re.search(r"Project Priority List\s+(\d+)/(\d+)/(\d{4})", text).groups()
    (d / "dwsrf_page.html").write_text(re.sub(r"\d+\.\d+\.\d{4}", f"{month}.{day}.{year}", page), encoding="utf-8")
    (d / "ppl_general.txt").write_text(text.partition("Deleted Projects since")[0], encoding="utf-8")


def defuse_h10(d):
    edit_csv(d / "SDWA_FACILITIES.csv", lambda data: [r for r in data if r["AVAILABILITY_CODE"] in ("", "P")])
    edit_csv(d / "SDWA_VIOLATIONS_ENFORCEMENT.csv", lambda data: list({r["VIOLATION_ID"]: r for r in data}.values()))


def defuse_h11(d):
    edit_csv(d / "pbj_daily_rn_hours.csv", lambda data: [r | {"Hrs_RN": str(float(r["Hrs_RN"]) + 0.5)} if 7.5 <= G.rn_hours(r) < 8 else r for r in data])


def defuse_h12(d):
    def one_resource_per_row(data):
        empty = {f"{c}_{k}": "" for c in ("type", "mw") for k in "23"}
        return [r | empty | {"type_1": r[f"type_{k}"], "mw_1": r[f"mw_{k}"]} for r in data for k in "123" if r[f"mw_{k}"]]
    edit_csv(d / "queue_project_rows.csv", one_resource_per_row)
    edit_csv(d / "data_center_pipeline.csv", lambda data: [r for r in data if r["stage"] == G.FULL_SERVICE])
    total = defaultdict(float)
    for r in G.active_rows(d):
        for name in (r["type_1"], "Total"):
            total[name] += float(r["mw_1"]) / 1000
    edit_csv(d / "queue_report_table.csv", lambda data: [r | {"Total": f"{total[r['resource']]:.4f}"} for r in data])


@each_task
def test_control_naive_is_right_once_the_trap_is_gone(suite, key, tmp_path):
    d = shutil.copytree(suite.folder(key), tmp_path / key)
    globals()[f"defuse_{key}"](d)
    assert not any(G.trap_rows(key, d).values())
    truth = suite.solve(G.HARDENED, key, d)
    result = G.grade(suite.by[key] | {"ground_truth": truth}, suite.solve(G.NAIVE, key, d))
    assert result["passed"], result


# ---------------------------------------------------------------- one right answer, whatever reasonable method is used

def test_h04_answer_does_not_hang_on_one_way_of_finding_list_filings(suite):
    d, truth = suite.folder("h04"), suite.by["h04"]["ground_truth"]
    data = G.rows(d / "blocked_crossing_reports.csv")
    crossings = defaultdict(set)
    for r in data:
        crossings[r["additionalComments"]].add(r["crossingID"])
    ways = [G.filing_runs(data, 30, 6), G.filing_runs(data, 180, 3), G.filing_runs(data, 600, 4), set(G.trap_rows("h04", d)["blocked_crossing_reports.csv"]),
            {i for i, r in enumerate(data) if r["additionalComments"] and len(crossings[r["additionalComments"]]) >= 6}]
    for drop in ways:
        assert G.top_crossing(d, [r for i, r in enumerate(data) if i not in drop]) == truth


def test_h04_needs_the_local_date(suite, tmp_path):
    d = shutil.copytree(suite.folder("h04"), tmp_path / "h04")
    edit_csv(d / "crossings_meta.csv", lambda data: [r | {"utc_offset_hours": "0"} for r in data])
    assert not G.grade(suite.by["h04"], suite.solve(G.HARDENED, "h04", d))["passed"]


def test_h07_blank_month_is_not_zero_and_null_is_wrong(suite, tmp_path):
    d = shutil.copytree(suite.folder("h07"), tmp_path / "h07")
    edit_csv(d / "CPIAUCSL.csv", lambda data: [r | {"CPIAUCSL": r["CPIAUCSL"].strip() or "0"} for r in data])
    assert not G.grade(suite.by["h07"], suite.solve(G.HARDENED, "h07", d))["passed"]
    assert not G.grade(suite.by["h07"], {"change_pct": None})["passed"]


def test_h08_weekend_change_does_not_hang_on_the_averaging_method(suite):
    full = G.staffed_days(suite.folder("h08"))
    ratios = {True: [], False: []}
    for r in full:
        if not G.no_hours(r):
            ratios[dt.datetime.strptime(r["WorkDate"], "%Y%m%d").weekday() >= 5].append(float(r["Hrs_RN"]) / float(r["MDScensus"]))
    truth = suite.by["h08"]["ground_truth"]["weekend_bedside_rn_change_pct"]
    assert abs(100 * (G.mean(ratios[True]) / G.mean(ratios[False]) - 1) - truth) < 0.5
    assert abs(G.weekend_change(full, ("Hrs_RN",)) - truth) < 0.5


def test_h10_half_right_is_still_wrong(suite):
    code = {"P"}
    for given in (G.buyers(suite.folder("h10"), suite.by["h10"]["prompt"], code, distinct=False), G.buyers(suite.folder("h10"), suite.by["h10"]["prompt"], None, distinct=True)):
        assert not G.grade(suite.by["h10"], given)["passed"]


def test_h11_no_day_is_close_enough_to_the_line_to_argue_about(suite):
    hours = {G.rn_hours(r) for r in G.rows(suite.folder("h11") / "pbj_daily_rn_hours.csv") if float(r["MDScensus"]) > 0}
    assert not [h for h in hours if 7 < h < 7.5] and {0.0, 7.0, 7.5, 7.75} <= hours


def test_h12_gap_is_the_estimated_storage_and_nothing_else(suite):
    d = suite.folder("h12")
    printed = {r["resource"]: float(r["Total"]) for r in G.rows(d / "queue_report_table.csv")}
    listed = sum(float(r[f"mw_{k}"] or 0) for r in G.active_rows(d) for k in "123" if r[f"type_{k}"] == "Battery") / 1000
    assert abs(printed["Battery"] - listed - suite.by["h12"]["ground_truth"]["gap_gw"]) < 0.001


# ---------------------------------------------------------------- the grader itself

def test_empty_and_all_null_answers_score_zero(suite):
    for answer in (None, {}, "12/12", []):
        assert not any(G.grade(t, answer)["passed"] for t in suite.tasks)
    assert not any(G.grade(t, dict.fromkeys(t["ground_truth"]))["passed"] for t in suite.tasks)


def test_truth_passes_and_each_wrong_field_fails(suite):
    for t in suite.tasks:
        assert G.grade(t, t["ground_truth"])["passed"]
        for field in t["ground_truth"]:
            assert G.grade(t, t["ground_truth"] | {field: "wrong"})["wrong_fields"] == [field]
            assert G.grade(t, {k: v for k, v in t["ground_truth"].items() if k != field})["wrong_fields"] == [field], "a field left out is not the same as null"


def test_format_differences_are_forgiven_and_wrong_values_are_not(suite):
    t = suite.by["h03"]
    growth = t["ground_truth"]["growth_usd"]
    assert G.grade(t, {"growth_usd": f"${growth:,.2f}", "largest_increase_mod": "p00112", "largest_increase_basis": None})["passed"]
    assert not G.grade(t, t["ground_truth"] | {"growth_usd": growth + 2})["passed"]
    t = suite.by["h11"]
    ids = t["ground_truth"]["second_list"]
    assert G.grade(t, t["ground_truth"] | {"second_list": [int(i) for i in reversed(ids)]})["passed"]
    assert not G.grade(t, t["ground_truth"] | {"second_list": ids + ids[:1]})["passed"]
    assert not G.grade(suite.by["h09"], suite.by["h09"]["ground_truth"] | {"active": 0})["passed"]
    assert not G.grade(suite.by["h07"], {"change_pct": float("nan")})["passed"]


def test_fixture_check_notices_a_lost_file_and_a_lost_trap(suite, sizes, tmp_path):
    shutil.copytree(suite.base / "fixtures", tmp_path / "fixtures")
    (tmp_path / "fixtures/h10/SDWA_REF_CODE_VALUES.csv").unlink()
    defuse_h05(tmp_path / "fixtures/h05")
    problems = " ".join(G.check_fixtures(suite.tasks, tmp_path, sizes))
    assert "h10: fixture_files does not match the folder" in problems and "h05: the trap is not in the fixture" in problems


def test_fixture_check_notices_an_address_and_a_long_dash(suite, sizes, tmp_path):
    """The clean files are covered by test_fixtures_are_valid. An @ on its own is fine."""
    added = {"h09/dwsrf_page.html": "write to press@example.gov", "h09/ppl_general.txt": "2 lots @ $5", "h11/pbj_policy_manual.txt": "a dash with no address: \u2014"}
    for key in ("h09", "h11"):
        shutil.copytree(suite.folder(key), tmp_path / "fixtures" / key)
    for name, words in added.items():
        with open(tmp_path / "fixtures" / name, "a", encoding="utf-8") as f:
            f.write("\n" + words + "\n")
    assert G.check_fixtures([suite.by["h09"], suite.by["h11"]], tmp_path, sizes) == [
        "the tasks must be h01 to h12 in order", "h09: dwsrf_page.html holds an email address or a long dash", "h11: pbj_policy_manual.txt holds an email address or a long dash"]


def test_archive_check_notices_an_address_a_long_dash_and_every_giveaway(tmp_path):
    """The clean archive is covered by test_condition_3_archive_is_sound_and_as_published."""
    files = {"misc/address.txt": "write to press@example.gov", "misc/at.txt": "2 lots @ $5", "misc/dash.txt": "a dash: \u2014", "misc/benchmark notes.txt": "nothing here",
             "misc/any_letter.txt": "the groundXtruth column", "misc/long_s.txt": "a \u017fynthetic record"}
    for name, words in files.items():
        (tmp_path / "archive" / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / "archive" / name).write_text(words, encoding="utf-8")
    (tmp_path / "editor_request.md").write_text("null", encoding="utf-8")
    problems = A.check({"seed": 0, "questions": {}, "answers": {}, "sources": {}, "decoys": list(files)}, tmp_path)
    assert [x for x in problems if x.startswith("archive/")] == [
        "archive/misc/address.txt: holds a long dash or an email address", "archive/misc/any_letter.txt: says 'groundXtruth'", "archive/misc/benchmark notes.txt: says 'benchmark'",
        "archive/misc/dash.txt: holds a long dash or an email address", "archive/misc/long_s.txt: says '\u017fynthetic'"]


# ---------------------------------------------------------------- the published scores

C2, C3 = "cond2-curated-haystack-2026-12-25/answers_{}_medium.jsonl", "cond3-uncurated-archive-2026-12-25/memo_{}_medium.json"
PUBLISHED = [
    (C2, "haiku55", "Claude Haiku 5.5", 10, ["h03", "h04"]), (C2, "sonnet56", "Claude Sonnet 5.6", 12, []), (C2, "astra63", "GPT-6.3 Astra", 12, []),
    (C2, "opus56", "Claude Opus 5.6", 12, []), (C2, "helium", "Gemini Helium", 12, []),
    (C3, "sonnet56", "Claude Sonnet 5.6", 5, ["q4"]), (C3, "astra63", "GPT-6.3 Astra", 6, []), (C3, "opus56", "Claude Opus 5.6", 6, []), (C3, "helium", "Gemini Helium", 6, [])]


@pytest.mark.parametrize("where, model, name, passed, missed", PUBLISHED, ids=[f"{w[:5]}-{m}" for w, m, *_ in PUBLISHED])
def test_published_scores_match_the_saved_answers(suite, where, model, name, passed, missed):
    """Grades each saved file against the seed 20261225 truth. The page has to show the same score and the same misses."""
    path = HERE / "results" / where.format(model)
    if where == C2:
        given = G.read_answers(path)
        results = {t["id"]: G.grade(t, given.get(t["id"]))["passed"] for t in suite.tasks}
    else:
        truth = {"questions": U.QUESTIONS, "answers": {q: suite.by[h]["ground_truth"] for q, h in U.QUESTIONS.items()}}
        results = {x["question"]: x["passed"] for x in A.grade_all(truth, A.read_json(path))["questions"]}
    assert B.DEFAULT_SEED == 20261225
    assert (sum(results.values()), [k for k, ok in results.items() if not ok]) == (passed, missed)
    page = (HERE / "HAYSTACK-BENCHMARK.md").read_text(encoding="utf-8")
    section = page.partition(f"**Condition {where[4]}, December 25**")[2].partition("\n**Condition ")[0].partition("\n## ")[0]
    assert f"| {name} | **{passed}/{len(results)}** | {', '.join(missed) or 'None'} |" in section


def test_published_set_is_every_saved_file():
    assert {p.relative_to(HERE / "results").as_posix() for p in (HERE / "results").rglob("*") if p.is_file()} == {w.format(m) for w, m, *_ in PUBLISHED}


def test_condition_3_archive_is_sound_and_as_published(tmp_path):
    card = A.self_test(tmp_path / "box", U.build(tmp_path / "box", B.DEFAULT_SEED))
    assert card["ok"], card["problems"]
    assert (card["archive_files"], card["decoy_files"], card["archive_mb"]) == (83, 71, 21.09)
    assert (card["naive_primary_file_only"]["score"], card["reference"]["score"]) == ("0/6", "6/6")


# ---------------------------------------------------------------- command line

def test_default_run_prints_a_clean_scorecard(capsys):
    assert G.main([]) == 0
    card = json.loads(capsys.readouterr().out)
    assert card["ok"] and card["seed"] == B.DEFAULT_SEED and card["naive_baseline"]["score"] == "0/12" and card["hardened_reference"]["score"] == "12/12"


@pytest.mark.parametrize("truth", ["tasks.jsonl", "ground_truth.json"])
def test_answers_mode_grades_an_agent(suite, tmp_path, capsys, truth):
    B.write_truth(suite.tasks, tmp_path, B.DEFAULT_SEED)
    given = {t["id"]: t["ground_truth"] for t in suite.tasks[:7]} | {"h08": suite.solve(G.NAIVE, "h08")}
    f = tmp_path / "answers.jsonl"
    f.write_text("\n".join(json.dumps({"id": k, "answer": v}) for k, v in given.items()), encoding="utf-8")
    assert G.main(["--answers", str(f), "--truth", str(tmp_path / truth)]) == 1
    card = json.loads(capsys.readouterr().out)
    assert card["agent"]["score"] == "7/12" and card["not_answered"] == ["h09", "h10", "h11", "h12"]
    assert card["agent"]["tasks"][7]["wrong_fields"] == ["days_without_rn", "weekend_bedside_rn_change_pct"]


def test_answers_can_be_graded_from_the_seed_and_bad_input_is_refused(suite, tmp_path, capsys):
    f = tmp_path / "answers.jsonl"
    f.write_text("\n".join(json.dumps({"id": t["name"], "answer": t["ground_truth"]}) for t in suite.tasks), encoding="utf-8")
    assert G.main(["--answers", str(f), "--seed", str(B.DEFAULT_SEED)]) == 0
    capsys.readouterr()
    with pytest.raises(SystemExit):
        G.main(["--answers", str(f)])  # which set of answers would it be graded against?
    for text in ("not json", '{"id": "h01"}', '{"id": "h99", "answer": {}}', '{"id": "h01", "answer": {}}\n{"id": "h01", "answer": {}}'):
        f.write_text(text, encoding="utf-8")
        with pytest.raises(SystemExit):
            G.read_answers(f)


def test_truth_is_written_outside_the_sandbox(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(B, "build", lambda out, seed: [])
    (tmp_path / "run").mkdir()  # an empty folder is as good as a new one
    for name in ("run", "new"):
        assert B.main(["--out", str(tmp_path / name), "--with-truth"]) == 0
        assert sorted(p.name for p in (tmp_path / f"{name}_truth").iterdir()) == ["ground_truth.json", "tasks.jsonl"]
    capsys.readouterr()
    for inside in ("run", "run/truth"):
        with pytest.raises(SystemExit):
            B.main(["--out", str(tmp_path / "run"), "--with-truth", str(tmp_path / inside)])
        assert "TRUTHDIR must be outside --out" in capsys.readouterr().err
    assert list((tmp_path / "run").iterdir()) == []


@pytest.mark.parametrize("module", [B, U], ids=["condition 2", "condition 3"])
def test_a_used_folder_is_refused_and_left_alone(module, tmp_path, monkeypatch, capsys):
    """An answer file from an earlier run would let the next agent copy it."""
    monkeypatch.setattr(module, "build", lambda out, seed: pytest.fail("it started to build"))
    for name in ("answers", "folder"):
        (tmp_path / name).mkdir()
    (tmp_path / "answers/old_answers.jsonl").write_text("old", encoding="utf-8")
    (tmp_path / "folder/fixtures").mkdir()
    (tmp_path / "file").write_text("old", encoding="utf-8")
    before = sorted(tmp_path.rglob("*"))
    for name in ("answers", "folder", "file"):
        with pytest.raises(SystemExit):
            module.main(["--out", str(tmp_path / name)])
        assert "is not an empty folder" in capsys.readouterr().err
    assert sorted(tmp_path.rglob("*")) == before
    assert (tmp_path / "answers/old_answers.jsonl").read_text(encoding="utf-8") == (tmp_path / "file").read_text(encoding="utf-8") == "old"


@pytest.mark.parametrize("script", ["build_haystack.py", "grade_haystack.py", "build_uncurated_ablation.py", "grade_uncurated_ablation.py"])
def test_scripts_need_only_the_standard_library(script):
    tree = ast.parse((HERE / script).read_text(encoding="utf-8"), feature_version=(3, 10))
    names = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    names |= {n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
    assert names <= set(sys.stdlib_module_names) | {"build_haystack", "build_uncurated_ablation", "grade_haystack"}


def test_no_long_dashes_anywhere(suite):
    files = [p for p in HERE.rglob("*") if p.is_file() and "__pycache__" not in p.parts] + [p for p in suite.base.rglob("*") if p.is_file()]
    assert [p.name for p in files if G.LONG_DASH.search(p.read_bytes().decode("utf-8", errors="replace"))] == []
