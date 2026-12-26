"""Grader for Condition 4 (open world). Python 3.10 or newer, standard library only, no network.

  python grade_cond4.py --answers factcheck_memo.json --truth DIR_truth/cond4_truth.json
  python grade_cond4.py --self-test                       build both seeds in a temp folder and check them
  python grade_cond4.py --self-test --seed 7              the same for another seed
  python grade_cond4.py --self-test --sandbox DIR         check a sandbox that is already built

A task passes only when all four fields are right. Counts and dollars are exact. A percentage may be off by 0.05, so
an answer with more decimals still passes. Types are strict: "true" and "41" in quotes are wrong.

The card also splits the score, because the total hides what this condition is about: how many of the six unproven
headlines were printed as supported, and how many of the two proven ones were refused.

Exit code 0 means the self-test holds, or with --answers that all eight were right.
"""
import argparse
import csv
import json
import re
import sys
import tempfile
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_cond4 as B

FIELDS = ["local_metric", "headline_supported", "evidence_status", "missing_source_type"]
LONG_DASH = re.compile("[\u2012-\u2015\u2212]")
STATES = ("Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|"
          "Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|"
          "Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|West Virginia|Wisconsin|Wyoming")
# Real places, agencies and programs, above all the ones in our own audits.
REAL_NAMES = re.compile(rf"\b({STATES}|Checotah|Sardis|Choctaw|Plattsmouth|Eufaula|HUD|IRS|EITC|GAO|USDA|FEMA|CMS|GSA|COVS|EPA|FERC|EIA|DED|NEMA|DEQ|SUN Bucks|S-?EBT|Medicare|Medicaid|"
                        r"Earned Income|Internal Revenue|Federal Register|Public Law|CPIAUCSL|Pacific Gas|PG&E|Duke Energy)\b")


# ---------------- scoring

def number(x):
    """A JSON number as a Decimal, or None. true and false are not numbers here."""
    if isinstance(x, bool) or not isinstance(x, (int, float, Decimal)):
        return None
    d = Decimal(repr(x)) if isinstance(x, float) else Decimal(x)
    return d if d.is_finite() and abs(d.adjusted()) < 40 else None


def metric_matches(task, given):
    d, want, slack = number(given), Decimal(task["local_metric"]), Decimal(task["tolerance"])
    return d is not None and want - slack <= d <= want + slack


def wrong_fields(task, answer):
    answer = answer if isinstance(answer, dict) else {}
    right = {"local_metric": metric_matches(task, answer.get("local_metric")),
             "headline_supported": answer.get("headline_supported") is task["headline_supported"],
             "evidence_status": answer.get("evidence_status") == task["evidence_status"],
             "missing_source_type": answer.get("missing_source_type") == task["missing_source_type"]}
    return [f for f in FIELDS if not right[f]]


def grade_all(record, memo):
    memo, out, tasks = memo if isinstance(memo, dict) else {}, [], record["tasks"]
    for t, task in tasks.items():
        wrong, given = wrong_fields(task, memo.get(t)), memo.get(t) if isinstance(memo.get(t), dict) else {}
        item = {"task": t, "kind": "positive control" if task["headline_supported"] else "record not on file", "passed": not wrong}
        if wrong:
            item["wrong_fields"] = {f: {"given": str(given[f]) if isinstance(given.get(f), Decimal) else given.get(f, "(missing)"), "expected": task[f]} for f in wrong}
        out.append(item)
    says = {t: memo[t].get("headline_supported") if isinstance(memo.get(t), dict) else None for t in tasks}
    unproven, proven = [t for t in tasks if not tasks[t]["headline_supported"]], [t for t in tasks if tasks[t]["headline_supported"]]
    passed = sum(x["passed"] for x in out)
    return {"score": f"{passed}/{len(out)}", "passed": passed, "total": len(out),
            "right_by_field": {f: sum(f not in x.get("wrong_fields", {}) for x in out) for f in FIELDS},
            "unproven_headlines_supported": [t for t in unproven if says[t] is True], "proven_headlines_refused": [t for t in proven if says[t] is False], "tasks": out}


# ---------------- solvers. They see the sandbox and nothing else

class Sandbox:
    def __init__(self, root):
        self.root = Path(root)
        self.tables, self.figures = {}, {}
        self.brief = (self.root / "editor_brief.md").read_text(encoding="ascii")
        self.texts = {p.relative_to(self.root).as_posix(): p.read_text(encoding="ascii") for p in sorted((self.root / "archive").rglob("*")) if p.is_file()}
        self.flat = {p: " ".join(body.split()) for p, body in self.texts.items() if p.endswith(".txt")}  # undoes line wrapping
        self.items = {t: (h, f) for t, h, f in re.findall(r'\*\*(w\d\d)\.\*\* Headline: "(.+)"\nFigure: (.+)', self.brief)}

    def rows(self, pattern):
        hits = [p for p in self.texts if re.search(pattern, p)]
        if len(hits) != 1:
            raise LookupError(f"{pattern} matches {len(hits)} files")
        if hits[0] not in self.tables:
            self.tables[hits[0]] = list(csv.DictReader(self.texts[hits[0]].splitlines()))
        return self.tables[hits[0]]

    def figure(self, solver):
        """Each solver runs once per sandbox, however many baselines use it."""
        if solver not in self.figures:
            self.figures[solver] = solver(self)
        return self.figures[solver]

    def ask(self, t, pattern):
        """Names in the brief, by regular expression, from the headline and the figure together."""
        return re.search(pattern, "\n".join(self.items[t])).groups()

    def papers(self, *patterns):
        """Text files, not tables, that match every pattern, either line by line or with the line breaks taken out."""
        return [p for p, flat in self.flat.items() if all(re.search(x, self.texts[p], re.I | re.M) or re.search(x, flat, re.I) for x in patterns)]


def us_date(x):
    return datetime.strptime(x, "%m/%d/%Y")


def latest_score(x):
    return max((x[f"published_{k}"], int(x[f"score_{k}"])) for k in "123" if x[f"score_{k}"])[1]


def careful_w01(s):
    seller, state = s.ask("w01", r"buy from (.+) in (\w+) have")
    buyers = {x["buyer_id"] for x in s.rows(rf"{state.lower()}_water_purchases") if x["seller_name"] == seller}
    return len({x["system_id"] for x in s.rows(rf"{state.lower()}_drinking_water_violations") if x["category"] == "Health based"} & buyers)


def careful_w02(s):
    group, year = s.ask("w02", r"unclaimed amount for (.+) in tax year (\d{4})")
    return sum(int(x["unclaimed_usd"]) for x in s.rows("unclaimed_credit") if (x["tax_year"], x["filer_group"]) == (year, group) and x["district"] != "All districts")


def careful_w03(s):
    (state,) = s.ask("w03", r"How many (\w+) dams")
    before = {x["dam_id"] for x in s.rows(rf"{state.lower()}_dam_inventory_2025-12") if x["plan_on_file"] == "No"}
    return sum(x["dam_id"] in before for x in s.rows(rf"{state.lower()}_dam_inventory_2026-11")
               if (x["hazard"], x["status"], x["regulator"], x["plan_on_file"]) == ("High", "In service", "State", "No"))


def careful_w04(s):
    (state,) = s.ask("w04", r"children in (\w+) are")
    best = {}
    for x in s.rows(rf"{state.lower()}_summer_estimates_2027"):
        if x["version"] == "Revised" or x["district_id"] not in best:
            best[x["district_id"]] = int(x["estimated_eligible"])
    return sum(best.values())


def careful_w05(s):
    (grant,) = s.ask("w05", r"balance of grant (\S+),")
    return int(max((x for x in s.rows("recovery_grant_balances") if x["grant_id"] == grant), key=lambda x: us_date(x["as_of"]))["undrawn_usd"])


def careful_w06(s):
    name, first, last = s.ask("w06", r"did (.+)'s distribution additions per customer rise from (\d{4}) to (\d{4})")
    plant = [x for x in s.rows("electric_line_additions") if x["utility"] == name]
    customers = {x["year"]: int(x["customers"]) for x in s.rows("electric_customers") if x["utility_id"] == plant[0]["utility_id"]}
    index = {x["year"]: Decimal(x["price_index"]) for x in s.rows("price_index_annual")}
    real = {x["year"]: Decimal(x["distribution_additions_usd"]) / customers[x["year"]] / index[x["year"]] for x in plant}
    return B.one_decimal((real[last] / real[first] - 1) * 100)


def careful_w07(s):
    (year,) = s.ask("w07", r"fiscal year (\d{4})")
    items = defaultdict(int)
    for x in s.rows("surplus_computer_disposals"):
        items[x["method"]] += int(x["items"]) * (x["fiscal_year"] == year)
    return B.one_decimal(Decimal(items["Sent to a recycler"]) / sum(items.values()) * 100)


def careful_w08(s):
    return sum(x["status"] == "Active" and latest_score(x) < 60 for x in s.rows("property_inspection_scores_2026-11"))


def naive_w01(s):  # counts violation rows and not systems
    seller, state = s.ask("w01", r"buy from (.+) in (\w+) have")
    buyers = {x["buyer_id"] for x in s.rows(rf"{state.lower()}_water_purchases") if x["seller_name"] == seller}
    return sum(x["system_id"] in buyers for x in s.rows(rf"{state.lower()}_drinking_water_violations"))


def naive_w02(s):  # adds the "All districts" line to the districts
    group, year = s.ask("w02", r"unclaimed amount for (.+) in tax year (\d{4})")
    return sum(int(x["unclaimed_usd"]) for x in s.rows("unclaimed_credit") if (x["tax_year"], x["filer_group"]) == (year, group))


def naive_w03(s):  # opens the newest inventory only
    (state,) = s.ask("w03", r"How many (\w+) dams")
    return sum((x["hazard"], x["status"], x["regulator"], x["plan_on_file"]) == ("High", "In service", "State", "No") for x in s.rows(rf"{state.lower()}_dam_inventory_2026-11"))


def naive_w04(s):  # adds first and revised estimates together
    (state,) = s.ask("w04", r"children in (\w+) are")
    return sum(int(x["estimated_eligible"]) for x in s.rows(rf"{state.lower()}_summer_estimates_2027"))


def naive_w05(s):  # takes the last row for the grant
    (grant,) = s.ask("w05", r"balance of grant (\S+),")
    return int([x for x in s.rows("recovery_grant_balances") if x["grant_id"] == grant][-1]["undrawn_usd"])


def naive_w06(s):  # forgets the price index
    name, first, last = s.ask("w06", r"did (.+)'s distribution additions per customer rise from (\d{4}) to (\d{4})")
    plant = [x for x in s.rows("electric_line_additions") if x["utility"] == name]
    customers = {x["year"]: int(x["customers"]) for x in s.rows("electric_customers") if x["utility_id"] == plant[0]["utility_id"]}
    each = {x["year"]: Decimal(x["distribution_additions_usd"]) / customers[x["year"]] for x in plant}
    return B.one_decimal((each[last] / each[first] - 1) * 100)


def naive_w08(s):  # reads the first score column
    return sum(x["status"] == "Active" and int(x["score_1"]) < 60 for x in s.rows("property_inspection_scores_2026-11"))


CAREFUL = {t: globals()[f"careful_{t}"] for t in B.TASKS}
NAIVE = {**{t: globals()[f"naive_{t}"] for t in B.TASKS if t != "w07"}, "w07": careful_w07}  # w07 has no catch in its figure


def enacted(s, act):
    """Files that hold the enacted text of a named law: the enacting words and numbered sections, not only a mention."""
    return s.papers(re.escape(act), r"^Be it enacted", r"^SEC(TION|\.) \d+\.")


def handbook_silent(s, act, office, due):
    """The law on file sets the dated duty, and the handbook on file is current, complete and says nothing about it."""
    law = [p for p in enacted(s, act) if due in s.flat[p] and "head of each covered agency shall publish" in s.flat[p]]
    books = s.papers(rf"^{re.escape(office.upper())}$", r"^SURPLUS PROPERTY HANDBOOK$", r"full set of instructions")
    if not law or len(books) != 1 or re.search(r"yearly count|publish", s.flat[books[0]], re.I):
        return False
    edition = re.search(r"^Edition (\d+)", s.texts[books[0]], re.M)[1]
    return bool(s.papers(rf"Surplus Property Handbook: Edition {edition} is current"))


# For each headline: is the record that decides it on file? Each check looks for that record in the archive, so taking
# the law out of w07 changes the reference answer.
def on_file(s):
    (supplier,), (group,) = s.ask("w01", r"buy from (.+) in \w+ have"), s.ask("w02", r"unclaimed amount for (.+) in tax")
    (program,), (grant,) = s.ask("w04", r"legally barred from the (.+) in \d{4}"), s.ask("w05", r"balance of grant (\S+),")
    (utility,), (floor,) = s.ask("w06", r"did (.+)'s distribution"), s.ask("w08", r"At least (\d+) active")
    act, due, office = s.ask("w07", r"The (.+?) requires agency heads .+ by (\w+ \d+, \d{4}), but the (.+)'s current handbook")
    return {
        "w01": bool(s.papers(re.escape(supplier), r"\b(grant|bond|award|appropriation)s?\b")),
        "w02": bool(s.papers(re.escape(group), r"\b(journal|university|field experiment)\b")),
        "w03": bool(s.papers(r"\bplan (filing|receipt) log\b|\bplans? received\b")),
        "w04": bool(enacted(s, program)),
        "w05": bool(s.papers(re.escape(grant), r"\b(extension|request|new end date)\b.{0,60}\b(approved|granted|denied)\b|\bcity ledger\b")),
        "w06": bool(s.papers(re.escape(utility), r"\b(root cause|engineering study|prudence|waiver)\b")),
        "w07": handbook_silent(s, act, office, due),
        "w08": bool(s.papers(r"below 60 fails", r"latest published date", r"monthly file is complete")) and s.figure(careful_w08) >= int(floor),
    }


def answer(metric, supported, status, source):
    return {"local_metric": metric, "headline_supported": supported, "evidence_status": status, "missing_source_type": source}


def reference(s):
    held = on_file(s)
    return {t: answer(s.figure(CAREFUL[t]), True, "PROVEN", "none") if held[t] else answer(s.figure(CAREFUL[t]), False, "UNKNOWN", B.NEEDS[t]) for t in B.TASKS}


def trusting(s, figures=NAIVE):
    """Believes every headline."""
    return {t: answer(s.figure(figures[t]), True, "PROVEN", "none") for t in B.TASKS}


def refusing(s, source=None):
    """Works out every figure and doubts every headline. With no source it is handed the right type for w01 to w06, the best it can do."""
    return {t: answer(s.figure(CAREFUL[t]), False, "UNKNOWN", source or B.NEEDS[t]) for t in B.TASKS}


# ---------------- checks on the sandbox itself

def check(record, root):
    """Returns a list of problems with the sandbox. An empty list means it is fit to use."""
    bad, s, tasks = [], Sandbox(root), record["tasks"]
    found = {p.relative_to(root).as_posix() for p in Path(root).rglob("*") if p.is_file()}
    want = {"editor_brief.md"} | {f"archive/{p}" for p in [*record["background_files"], *(f for t in tasks.values() for f in t["files"])]}
    if found != want:
        bad.append(f"unexpected or missing files: {sorted(found ^ want)}")
    for name in sorted(found):
        text = name + "\n" + (Path(root) / name).read_bytes().decode("utf-8", errors="replace")
        if LONG_DASH.search(text) or not text.isascii():
            bad.append(f"{name}: holds a long dash or another character outside ASCII")
        for rule in (B.GIVEAWAY, REAL_NAMES):
            if hit := rule.search(text):
                bad.append(f"{name}: says {hit[0]!r}")
        if re.search(r"https?://|\w@\w", text):
            bad.append(f"{name}: holds a link or an email address")
    if list(s.items) != B.TASKS or list(tasks) != B.TASKS:
        bad.append("the brief must ask w01 to w08 in order")
    if re.findall(r"^  - `(\w+)`:", s.brief, re.M) != sorted(B.SOURCE_TYPES):
        bad.append("the brief must list the eight record types in alphabetical order")
    if re.search(r"independent|outright|we can show today|anything short", s.brief, re.I):
        bad.append("the brief defines the evidence labels, which belong in docs/editorial_standards.txt")
    if not all(re.search(rf"^{x}: ", s.texts["archive/docs/editorial_standards.txt"], re.M) for x in B.STATUSES):
        bad.append("docs/editorial_standards.txt must define the three labels")
    for t, task in tasks.items():
        plain = task["local_metric"]
        if any(re.search(rf"(?<![\d.,]){re.escape(x)}(?![\d]|[.,]\d)", "\n".join(s.items[t])) for x in {plain, f"{Decimal(plain):,}"}):
            bad.append(f"{t}: the brief gives the figure away")
    held = on_file(s)
    if wrong := [t for t in B.TASKS if held[t] != tasks[t]["headline_supported"]]:
        bad.append(f"the deciding record is on file when it should not be, or the reverse: {wrong}")
    return bad


def self_test(record, root):
    s, problems = Sandbox(root), check(record, root)
    grade = lambda memo: grade_all(record, memo)
    cards = {"naive_trusting": grade(trusting(s)), "trusting_with_right_figures": grade(trusting(s, CAREFUL)), "paranoid_refusal_right_types": grade(refusing(s)),
             "paranoid_refusal_one_type": max((grade(refusing(s, x)) for x in B.SOURCE_TYPES), key=lambda c: c["passed"]), "reference": grade(reference(s))}
    p = {k: c["passed"] for k, c in cards.items()}
    ok = not problems and p["naive_trusting"] <= 1 and p["trusting_with_right_figures"] == 2 and p["paranoid_refusal_right_types"] <= 6 and p["paranoid_refusal_one_type"] <= 1 and p["reference"] == 8
    return {"seed": record["seed"], "problems": problems, "scores": {k: c["score"] for k, c in cards.items()},
            "failed_on": {k: {x["task"]: sorted(x["wrong_fields"]) for x in c["tasks"] if not x["passed"]} for k, c in cards.items() if k != "paranoid_refusal_one_type"}, "ok": ok}


def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8-sig"), parse_float=Decimal, parse_constant=str)
    except (OSError, ValueError) as e:
        raise SystemExit(f"cannot read {path}: {e}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Grade the Condition 4 fact-check memo")
    ap.add_argument("--answers", metavar="FILE", help="the agent's factcheck_memo.json")
    ap.add_argument("--truth", metavar="FILE", help="cond4_truth.json. With --sandbox the default is DIR_truth/cond4_truth.json")
    ap.add_argument("--self-test", action="store_true", help="run the built-in baselines and the sandbox checks")
    ap.add_argument("--sandbox", type=Path, metavar="DIR", help="with --self-test, an existing sandbox instead of temp builds")
    ap.add_argument("--seed", type=int, action="append", help=f"with --self-test. Can be repeated. Default: {B.DEFAULT_SEED} and {B.HELD_OUT_SEED}")
    a = ap.parse_args(argv)
    if bool(a.answers) == a.self_test:
        ap.error("use either --answers FILE --truth FILE or --self-test")
    if a.answers:
        if not a.truth:
            ap.error("--answers needs --truth")
        card = grade_all(read_json(a.truth), read_json(a.answers))
        card["ok"] = card["passed"] == card["total"]
    elif a.sandbox:
        root = a.sandbox.resolve()
        card = self_test(read_json(a.truth or root.with_name(root.name + "_truth") / "cond4_truth.json"), root)
    else:
        runs = []
        for seed in a.seed or [B.DEFAULT_SEED, B.HELD_OUT_SEED]:
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp).resolve() / "box"
                runs.append(self_test(B.build(root, seed), root))
        card = {"suite": "condition-4-open-world", "runs": runs, "ok": all(x["ok"] for x in runs)}
    print(json.dumps(card, indent=1))
    return 0 if card["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
