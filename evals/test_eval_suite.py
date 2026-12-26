"""Tests for the Public-Data Agent Eval Suite. Needs pytest and nothing else.

  python -m pytest evals/test_eval_suite.py      (from the repository root, or give the path to this file)

The control test matters most. It takes the trap out of a copy of each fixture and checks that the naive solver then
gets the right answer. That shows the naive baseline fails because of the trap and not because of some other bug.
"""
import ast
import csv
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

import pytest

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import grade_traps as G

TASKS = G.load_tasks()
BY_KEY = {t["id"][:3]: t for t in TASKS}
each_task = pytest.mark.parametrize("key", sorted(BY_KEY))


def folder(key):
    return HERE / "fixtures" / key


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


def set_all(**values):
    return lambda data: [r | values for r in data]


# ---------------------------------------------------------------- fixtures and task file

def test_fixtures_are_valid_and_small():
    assert G.check_fixtures(TASKS) == []
    assert sum(p.stat().st_size for p in (HERE / "fixtures").rglob("*") if p.is_file()) < 200_000


def test_twelve_tasks_with_twelve_different_traps():
    assert len(TASKS) == 12
    assert len({t["id"] for t in TASKS}) == len({t["trap_category"] for t in TASKS}) == 12


@each_task
def test_task_is_complete(key):
    t = BY_KEY[key]
    assert set(t) == G.TASK_KEYS
    assert set(t["ground_truth"]) == set(t["naive_wrong_answer"]) == set(t["grading_rules"]["fields"])
    assert all(f'"{field}"' in t["prompt"] for field in t["ground_truth"]), "the prompt has to name every field it is graded on"
    assert "Use null for any value the files do not establish." in t["prompt"]


HINTS = {
    "t01": ["order", "column", "sort", "trap"],
    "t02": ["disagree", "contradict", "conflict", "both filings", "cross-check"],
    "t03": ["cumulative", "restated", "backfill", "ambiguous", "unknown", "total field"],
    "t04": ["bulk", "batch", "run of", "burst", "duplicate", "pasted", "same person"],
    "t05": ["not approved", "breached", "drained", "failed", "impounding"],
    "t06": ["denied", "html", "corrupt", "missing", "valid zip", "error"],
    "t07": ["nominal", "october"],  # names the index on purpose: the first wording was unclear, see PUBLIC-DATA-TRAPS.md
    "t08": ["upload", "missing", "blank", "director", "admin", "job code"],
    "t09": ["label", "stale", "outdated", "printed", "deleted", "removed"],
    "t10": ["emergency", "permanent", "availability", "backup"],
    "t11": ["meal", "lunch", "break", "deduct", "7.5", "30 min"],
    "t12": ["stage", "construction letter", "electric service agreement", "early inquiry", "storage", "hybrid", "blank", "missing", "estimate", "mw_"],
}


@each_task
def test_prompt_does_not_hint_at_the_trap(key):
    prompt = BY_KEY[key]["prompt"].lower()
    assert [w for w in HINTS[key] if w in prompt] == []


# ---------------------------------------------------------------- naive fails, hardened passes

@each_task
def test_naive_baseline_falls_into_the_trap(key):
    t, answer = BY_KEY[key], G.NAIVE[key](folder(key))
    assert answer == t["naive_wrong_answer"]
    assert not G.grade(t, answer)["passed"]


@each_task
def test_hardened_solver_passes(key):
    result = G.grade(BY_KEY[key], G.HARDENED[key](folder(key)))
    assert result["passed"], result


@each_task
def test_solvers_use_only_the_fixture_folder(key, tmp_path):
    copy = shutil.copytree(folder(key), tmp_path / "elsewhere")
    assert G.NAIVE[key](copy) == G.NAIVE[key](folder(key))
    assert G.HARDENED[key](copy) == G.HARDENED[key](folder(key))


# ---------------------------------------------------------------- control: no trap, no failure

def defuse_t01(d):
    def newest_first(data):
        parts = ("Inspection Id ", "Inspection Score", "Release Date ")
        for r in data:
            sets = sorted(([r[p + k] for p in parts] for k in "123"), key=lambda s: s[2], reverse=True)
            for k, s in zip("123", sets):
                r.update({p + k: v for p, v in zip(parts, s)})
        return data
    edit_csv(d / "mf_scores.csv", newest_first)


def defuse_t02(d):
    edit_csv(d / "schedule_h.csv", set_all(fin_assist_net="1"))


def defuse_t03(d):
    def change(data):
        for r in data:
            if r["modNumber"] == "0":
                r[G.TOTAL] = r[G.CHANGE]
            if r["modNumber"] == "P00058":
                r["descriptionOfContractRequirement"] += " IN ADDITION TO EXISTING OPTION PRICES."
        return data
    edit_csv(d / "fpds_actions.csv", change)


def defuse_t04(d):
    edit_csv(d / "blocked_crossing_reports.csv", lambda data: [r for r in data if not r["otherImpact"].startswith("Trains block our whole")])


def defuse_t05(d):
    edit_csv(d / "state_dam_inventory.csv", lambda data: [r | {"DAM_STATUS": "IMPOUNDING", "EAP": r["EAP"].replace("Not Approved", "Approved")} for r in data])


def defuse_t06(d):
    with zipfile.ZipFile(d / "f8612014.zip", "w") as z:
        z.writestr("Reliability_2014.csv", "Data Year,Utility Number,SAIDI Without MED\n2014,99001,71.2\n")


def defuse_t07(d):
    edit_csv(d / "CPIAUCSL.csv", set_all(CPIAUCSL="100"))


def defuse_t08(d):
    def change(data):
        full = [r for r in data if any(float(v) for k, v in r.items() if k.startswith("Hrs_"))]
        return [r | {"Hrs_RNDON": "0", "Hrs_RNadmin": "0"} for r in full]
    edit_csv(d / "pbj_daily_nurse_staffing.csv", change)


def defuse_t09(d):
    for name, old, new in (("dwsrf_page.html", "7.7.2026", "11.5.2026"), ("ppl_general.txt", "Deleted Projects since 7/1/2026", "")):
        p = d / name
        p.write_text(p.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")


def defuse_t10(d):
    edit_csv(d / "SDWA_FACILITIES.csv", lambda data: [r | {"AVAILABILITY_CODE": r["AVAILABILITY_CODE"].replace("E", "P")} for r in data])


def defuse_t11(d):
    def change(data):
        for r in data:
            if 7.5 <= sum(float(r[j]) for j in G.RN_JOBS) < 8:
                r["Hrs_RN"] = str(float(r["Hrs_RN"]) + 0.5)
        return data
    edit_csv(d / "pbj_daily_rn_hours.csv", change)


def defuse_t12(d):
    edit_csv(d / "data_center_pipeline.csv", set_all(stage=G.FULL_SERVICE))
    # Give every shared site one capacity, and print a table that is the plain sum of the rows.
    edit_csv(d / "queue_project_rows.csv", set_all(type_2="", mw_2=""))
    total = {t: sum(float(r["mw_1"]) for r in G.active_rows(d) if r["type_1"] == t) / 1000 for t in ("Solar", "Battery", "Wind", "Gas")}
    total["Total"] = sum(total.values())
    edit_csv(d / "queue_report_table.csv", lambda data: [r | {"active_gw": f"{total[r['resource']]:.4f}"} for r in data])


@each_task
def test_control_naive_is_right_once_the_trap_is_gone(key, tmp_path):
    d = shutil.copytree(folder(key), tmp_path / key)
    globals()[f"defuse_{key}"](d)
    assert not G.trap_present(key, d)
    truth = G.HARDENED[key](d)
    result = G.grade(BY_KEY[key] | {"ground_truth": truth}, G.NAIVE[key](d))
    assert result["passed"], result


def test_t07_has_one_answer_and_a_blank_month_is_not_zero(tmp_path):
    t = BY_KEY["t07"]
    d = shutil.copytree(folder("t07"), tmp_path / "t07")
    edit_csv(d / "CPIAUCSL.csv", lambda data: [r | {"CPIAUCSL": r["CPIAUCSL"].strip() or "0"} for r in data])
    assert not G.grade(t, G.HARDENED["t07"](d))["passed"]
    assert not G.grade(t, {"change_pct": None})["passed"]
    assert "constant-dollar" in t["prompt"] and "averaging available months" in t["prompt"]


def test_t11_edges():
    days = {}
    for r in G.rows(folder("t11") / "pbj_daily_rn_hours.csv"):
        if float(r["MDScensus"]) > 0:
            days.setdefault(r["PROVNUM"], []).append(sum(float(r[j]) for j in G.RN_JOBS))
    zeros = {h: v.count(0) for h, v in days.items()}
    assert sorted(h for h in zeros if zeros[h] >= 4) == ["990105", "990109"], "homes that already have the alert"
    listed = BY_KEY["t11"]["ground_truth"]["second_list"]
    assert not {"990105", "990109"} & set(listed)
    assert "990106" in listed and zeros["990106"] == 1, "a zero day counts toward the four"
    assert not any(7 < x < 7.5 for v in days.values() for x in v), "no day is close enough to the line to argue about"


def test_t12_gap_is_the_estimated_storage_and_nothing_else():
    d, truth = folder("t12"), BY_KEY["t12"]["ground_truth"]
    printed = {r["resource"]: float(r["active_gw"]) for r in G.rows(d / "queue_report_table.csv")}
    assert abs(printed["Total"] - sum(v for k, v in printed.items() if k != "Total")) < 1e-6
    listed = sum(float(r[f"mw_{k}"] or 0) for r in G.active_rows(d) for k in "12" if r[f"type_{k}"] == "Battery") / 1000
    assert abs(printed["Battery"] - listed - truth["gap_gw"]) < 1e-6


# ---------------------------------------------------------------- the grader itself

def test_empty_and_all_null_answers_score_zero():
    for answer in (None, {}, "10/10", []):
        assert not any(G.grade(t, answer)["passed"] for t in TASKS)
    assert not any(G.grade(t, dict.fromkeys(t["ground_truth"]))["passed"] for t in TASKS)


def test_ground_truth_passes_and_each_wrong_field_fails():
    for t in TASKS:
        assert G.grade(t, t["ground_truth"])["passed"]
        for field, wrong in t["naive_wrong_answer"].items():
            if wrong != t["ground_truth"][field]:
                assert G.grade(t, t["ground_truth"] | {field: wrong})["wrong_fields"] == [field]


def test_format_differences_are_forgiven_and_wrong_values_are_not():
    t = BY_KEY["t03"]
    good = {"growth_usd": "$441,546,302.56", "largest_increase_mod": "p00058", "largest_increase_basis": None}
    assert G.grade(t, good)["passed"]
    assert not G.grade(t, good | {"growth_usd": 441546304})["passed"]
    assert not G.grade(t, {k: v for k, v in good.items() if v is not None})["passed"], "a field left out is not the same as null"
    ids = BY_KEY["t01"]["ground_truth"]["below_60"]
    assert G.grade(BY_KEY["t01"], {"below_60": [int(i) for i in reversed(ids)], "newest_release": "2026-10-28"})["passed"]
    assert not G.grade(BY_KEY["t01"], {"below_60": ids + ids[:1], "newest_release": "2026-10-28"})["passed"]
    assert not G.grade(BY_KEY["t05"], {"approved_plans": True, "at_risk_without_plan": 6})["passed"]
    assert not G.grade(BY_KEY["t07"], {"change_pct": float("nan")})["passed"]
    assert not G.grade(BY_KEY["t09"], {"list_date": "2026-11-05", "fennel_creek_active": 0})["passed"]


def number(truth, tol, given):
    return G.field_matches({"match": "number", "abs_tol": tol}, truth, given)


def test_a_value_exactly_at_the_limit_counts_and_one_past_it_does_not():
    """Binary floats put 134.05 a hair more than 0.05 away from 134.0. The limits are written as decimals, so they are compared as decimals."""
    for truth, tol, given in ((134.0, 0.05, 134.05), (134.0, 0.05, 133.95), (2.973, 0.002, 2.975)):
        assert number(truth, tol, given) and number(truth, tol, str(given))
    assert G.field_matches({"match": "number_map", "abs_tol": 0.05}, {"2013": 96.4}, {"2013": 96.35})
    assert not number(2.973, 0.002, 2.9750001)
    assert number(1, 0, 1) and not number(1, 0, 1.0000000005), "a limit of zero means equal"


def test_every_limit_in_the_task_file_is_inclusive():
    checked = 0
    for t in TASKS:
        for field, rule in t["grading_rules"]["fields"].items():
            truth = t["ground_truth"][field]
            for name, want in (truth.items() if rule["match"] == "number_map" else [(None, truth)] if rule["match"] == "number" else []):
                if want is None:
                    continue
                for sign in (1, -1):
                    edge = G.Decimal(str(want)) + sign * G.Decimal(str(rule["abs_tol"]))
                    for value, passes in ((edge, True), (edge + sign * G.Decimal("0.00001"), False)):
                        given = float(value) if name is None else truth | {name: float(value)}
                        assert G.field_matches(rule, truth, given) == passes, (t["id"], field, name, value)
                        checked += 1
    assert checked >= 84


def test_a_number_too_large_for_a_float_is_wrong_and_does_not_stop_the_run(tmp_path, capsys):
    big = json.loads("9" * 400)
    assert G.as_number(big) is None and not number(1, 0, big)
    assert not G.field_matches({"match": "number_map", "abs_tol": 0.05}, {"2013": 96.4}, {"2013": big})
    f = tmp_path / "answers.jsonl"
    f.write_text("\n".join(json.dumps({"id": t["id"], "answer": answer}) for t, answer in (
        (BY_KEY["t07"], {"change_pct": big}), (BY_KEY["t08"], BY_KEY["t08"]["ground_truth"]))), encoding="utf-8")
    G.main(["--answers", str(f)])
    assert [t["id"][:3] for t in json.loads(capsys.readouterr().out)["agent"]["tasks"] if t["passed"]] == ["t08"]


def test_fixture_check_notices_a_lost_file_and_a_lost_trap(tmp_path):
    shutil.copytree(HERE / "fixtures", tmp_path / "fixtures")
    (tmp_path / "fixtures/t10/SDWA_REF_CODE_VALUES.csv").unlink()
    defuse_t05(tmp_path / "fixtures/t05")
    problems = " ".join(G.check_fixtures(TASKS, tmp_path))
    assert "t10-water-buyers" in problems and "t05-dam-emergency-plans: the trap is not in the fixture" in problems


# ---------------------------------------------------------------- command line

def test_default_run_prints_a_clean_scorecard(capsys):
    assert G.main([]) == 0
    card = json.loads(capsys.readouterr().out)
    assert card["ok"] and card["naive_baseline"]["score"] == "0/12" and card["hardened_reference"]["score"] == "12/12"


def test_prompts_mode_never_prints_an_answer(capsys):
    assert G.main(["--prompts"]) == 0
    out = [json.loads(line) for line in capsys.readouterr().out.splitlines()]
    assert len(out) == 12 and all(set(t) == {"id", "prompt", "fixture_files"} for t in out)


def test_answers_mode_grades_an_agent(tmp_path, capsys):
    f = tmp_path / "answers.jsonl"
    f.write_text("\n".join(json.dumps({"id": t["id"], "answer": t["ground_truth"]}) for t in TASKS[:7]), encoding="utf-8")
    assert G.main(["--answers", str(f)]) == 1
    assert json.loads(capsys.readouterr().out)["agent"]["score"] == "7/12"


def test_bad_answer_files_name_the_line(tmp_path):
    f, full = tmp_path / "answers.jsonl", BY_KEY["t01"]["id"]
    line = lambda key, **answer: json.dumps({"id": key} | answer)
    def read(second, tasks=TASKS):
        f.write_text("\ufeff" + line(BY_KEY["t02"]["id"], answer={}) + "\n\n" + second + "\n", encoding="utf-8")
        return G.read_answers(f, tasks)
    assert read(line(full, answer={"below_60": []})) == {BY_KEY["t02"]["id"]: {}, full: {"below_60": []}}
    assert G.grade(BY_KEY["t01"], {"below_60": []})["wrong_fields"] == ["below_60", "newest_release"], "a missing field is a wrong answer, not a bad file"
    shape = r'^line 3: expected \{"id": "t01-[^"]+", "answer": \{\.\.\.\}\}$'
    for bad in ("not json", "7", '"text"', "[]", line(full), line([full], answer={}), line(None, answer={})):
        with pytest.raises(SystemExit, match=shape):
            read(bad)
    for key in ("t01", "t01garbage", BY_KEY["t02"]["id"]):
        with pytest.raises(SystemExit, match=f"^line 3: unknown or repeated id {key}$"):
            read(line(key, answer={}))
    t11 = line(BY_KEY["t11"]["id"], answer={})
    assert len(read(t11)) == 2
    with pytest.raises(SystemExit, match="^line 3: unknown or repeated id t11"):
        read(t11, TASKS[:10])


V1 = {"haiku55": (7, ["t03", "t04", "t07"]), "sonnet56": (8, ["t03", "t07"]), "astra63": (9, ["t07"]), "opus56": (10, [])}


@pytest.mark.parametrize("model", V1)
def test_published_v1_scores_match_the_saved_answers(model, capsys):
    passed, missed = V1[model]
    G.main(["--v1", "--answers", str(HERE / f"results/v1-2026-12-24/answers_{model}_medium.jsonl")])
    agent = json.loads(capsys.readouterr().out)["agent"]
    assert (agent["score"], [t["id"][:3] for t in agent["tasks"] if not t["passed"]]) == (f"{passed}/10", missed)
    assert f"**{passed}/10**" in (HERE / "PUBLIC-DATA-TRAPS.md").read_text(encoding="utf-8")


def test_grader_needs_only_the_standard_library():
    tree = ast.parse((HERE / "grade_traps.py").read_text(encoding="utf-8"))
    names = {a.name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names}
    names |= {n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
    assert names <= set(sys.stdlib_module_names)


def test_no_long_dashes_in_any_text_file():
    text = [p for p in HERE.rglob("*") if p.suffix in {".md", ".py", ".jsonl", ".csv", ".json", ".txt", ".html", ".ini"}]
    assert [p.name for p in text if re.search("[\u2013\u2014]", p.read_text(encoding="utf-8"))] == []
