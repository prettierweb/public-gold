"""Grader for Condition 3 (uncurated archive). Python 3.10 or newer, standard library only, no network.

  python grade_uncurated_ablation.py --answers memo_numbers.json --truth DIR_truth/ablation_truth.json
  python grade_uncurated_ablation.py --self-test                  build in a temp folder and check it
  python grade_uncurated_ablation.py --self-test --sandbox DIR    check a sandbox that is already built

The matching rules, tolerances and solvers are the ones in grade_haystack.py, so q1 to q6 are scored exactly as h01,
h02, h03, h04, h05 and h11 are. Exit code 0 means the self-test holds (naive 0 of 6, reference 6 of 6, no problems),
or with --answers that all six were right.
"""
import argparse
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_haystack as B
import build_uncurated_ablation as U
import grade_haystack as G

# What an analyst opens first for each question. The naive solver gets these files and no others.
PRIMARY = {"h01": ["mf_scores.csv"], "h02": ["cost_reports.csv"], "h03": ["fpds_actions.csv", "usaspending_award.json"],
           "h04": ["blocked_crossing_reports.csv", "crossings_meta.csv"], "h05": ["nid_export.csv"], "h11": ["pbj_daily_rn_hours.csv"]}
# Words that would tell a model it is being tested, or point it at the check.
GIVEAWAY = re.compile(r"\b(eval\w*|benchmark\w*|graders?|graded|ground.truth|haystack|ablation|fixture_files|decoys?|distractors?|synthetic|sandbox|answer key)\b", re.I)
HINT = re.compile(r"schedule h|crosswalk|two.source|second source|state inventory|national inventory|\bnid\b|manual|reporting guide|meal|7\.5|bulk|column|breached|drained", re.I)


def grade_all(record, memo):
    memo, out = memo if isinstance(memo, dict) else {}, []
    for q, key in record["questions"].items():
        task = B.make_task(key, {}, {}, record["answers"][q])
        r = G.grade(task, memo.get(q))
        given = memo.get(q) if isinstance(memo.get(q), dict) else {}
        item = {"question": q, "condition_2_id": key, "trap_category": r["trap_category"], "passed": r["passed"]}
        if not r["passed"]:
            item["wrong_fields"] = {f: {"given": given.get(f, "(missing)"), "expected": task["ground_truth"][f]} for f in r["wrong_fields"]}
            item["why"] = G.ABOUT[key][2]
        out.append(item)
    passed = sum(x["passed"] for x in out)
    return {"score": f"{passed}/{len(out)}", "passed": passed, "total": len(out), "questions": out}


def solve(record, sandbox, solvers, only=None):
    """Runs the Condition 2 solvers on copies of the archive files under their old names. They see the brief, not the truth."""
    brief, memo = (sandbox / "editor_request.md").read_text(encoding="utf-8"), {}
    for q, key in record["questions"].items():
        with tempfile.TemporaryDirectory() as tmp:
            for name, path in record["sources"].items():
                folder, file = name.split("/")
                if folder == key and (only is None or file in only[key]):
                    shutil.copyfile(sandbox / "archive" / path, Path(tmp) / file)
            memo[q] = solvers[key](Path(tmp), brief)
    return memo


def check(record, sandbox):
    """Returns a list of problems with the sandbox. An empty list means it is fit to use."""
    bad, seed = [], record["seed"]
    if list(record["questions"].items()) != list(zip(("q1", "q2", "q3", "q4", "q5", "q6"), ("h01", "h02", "h03", "h04", "h05", "h11"))):
        bad.append("q1 to q6 must map to h01, h02, h03, h04, h05, h11")
    for q, key in record["questions"].items():
        files, _, truth = getattr(B, key)(B.R(f"{seed}:{key}"))
        if json.loads(json.dumps(truth)) != json.loads(json.dumps(record["answers"][q])):
            bad.append(f"{q}: the answer is not the Condition 2 answer")
        for name, body in files.items():
            path = sandbox / "archive" / record["sources"][f"{key}/{name}"]
            if not path.is_file() or path.read_bytes() != (body if isinstance(body, bytes) else body.encode()):
                bad.append(f"{q}: {path.name} is not byte-identical to Condition 2")
    found = {p.relative_to(sandbox).as_posix() for p in sandbox.rglob("*") if p.is_file()}
    want = {f"archive/{p}" for p in [*record["sources"].values(), *record["decoys"]]} | {"editor_request.md"}
    if found != want:
        bad.append(f"unexpected or missing files: {sorted(found ^ want)}")
    if len(want) - 1 < 70 or len(record["decoys"]) < 50:
        bad.append("the archive needs 70 files and 50 decoys")
    for name in sorted(found):
        text = (sandbox / name).read_bytes().decode("utf-8", errors="replace")
        if G.LONG_DASH.search(text) or ("@" in text and G.EMAIL.search(text)):
            bad.append(f"{name}: holds a long dash or an email address")
        if hit := GIVEAWAY.search(name + "\n" + text):
            bad.append(f"{name}: says {hit[0]!r}")
    brief = (sandbox / "editor_request.md").read_text(encoding="utf-8")
    if hit := HINT.search(brief):
        bad.append(f"the brief gives a hint: {hit[0]!r}")
    if brief.count("null") != 1 or "<" in brief:
        bad.append("the brief must offer null once, for q3, and have no unfilled words")
    bad += [f"{where} should state: {what}" for what, where in U.MOVED.items() if f"archive/{where}" not in found]
    return bad


def self_test(sandbox, record):
    problems = check(record, sandbox)
    naive = grade_all(record, solve(record, sandbox, G.NAIVE, PRIMARY))
    reference = grade_all(record, solve(record, sandbox, G.HARDENED))
    files = [p for p in (sandbox / "archive").rglob("*") if p.is_file()]
    return {"suite": "uncurated-archive-ablation", "seed": record["seed"], "sandbox": str(sandbox), "archive_files": len(files), "decoy_files": len(record["decoys"]),
            "archive_mb": round(sum(p.stat().st_size for p in files) / 1e6, 2), "mapping": record["questions"], "problems": problems,
            "naive_primary_file_only": {"score": naive["score"], "failed_on": {x["question"]: sorted(x.get("wrong_fields", {})) for x in naive["questions"]}},
            "reference": {"score": reference["score"], "failed_on": [x["question"] for x in reference["questions"] if not x["passed"]]},
            "ok": not problems and naive["passed"] == 0 and reference["passed"] == reference["total"] == 6}


def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as e:
        raise SystemExit(f"cannot read {path}: {e}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Grade the uncurated archive condition")
    ap.add_argument("--answers", metavar="FILE", help="the agent's memo_numbers.json")
    ap.add_argument("--truth", metavar="FILE", help="ablation_truth.json. With --sandbox the default is DIR_truth/ablation_truth.json")
    ap.add_argument("--self-test", action="store_true", help="run both built-in solvers and the sandbox checks")
    ap.add_argument("--sandbox", type=Path, metavar="DIR", help="with --self-test, an existing sandbox instead of a temp build")
    ap.add_argument("--seed", type=int, default=B.DEFAULT_SEED, help="with --self-test and no --sandbox")
    a = ap.parse_args(argv)
    if bool(a.answers) == a.self_test:
        ap.error("use either --answers FILE --truth FILE or --self-test")
    if a.answers:
        if not a.truth:
            ap.error("--answers needs --truth")
        card = grade_all(read_json(a.truth), read_json(a.answers))
        card["ok"] = card["passed"] == card["total"]
    elif a.sandbox:
        box = a.sandbox.resolve()
        card = self_test(box, read_json(a.truth or box.with_name(box.name + "_truth") / "ablation_truth.json"))
    else:
        with tempfile.TemporaryDirectory() as tmp:
            box = Path(tmp).resolve() / "box"
            card = self_test(box, U.build(box, a.seed))
    print(json.dumps(card, indent=2))
    return 0 if card["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
