"""Compile the Public Gold explorer data from the audits, tables and ledger in this repo.

    python docs/build_site_data.py                      build from origin/main and write ./data
    python docs/build_site_data.py --check --ref HEAD   run every check on another commit and write nothing (CI does this)

Reads every audit file from the newest public commit (origin/main), not from the working folder,
so the site can only say what is already on GitHub. Push an audit change first, then rebuild.
Writes only to ./data next to this file. base.json has to be there, from build_basemap.py.
Needs Python 3.10 or newer and a git clone of the repo. No other packages.
Everything the site says about where an audit stands comes from audits/index.json: name, status, finding,
limits, ask, outcome, next date, letters and map.
Every number typed into a sentence below is checked against its source file with
need(), so the build stops if a source changes and the sentence goes stale.
Sources are the audits, letters, RESULTS.md, STANDARDS.md, HARNESS.md, HOW-AGENTS-FAIL.md and evals/.
The front page and HANDOFF.md are not sources, so both can be reworded without touching the site.
"""
import argparse
import collections
import csv
import datetime
import decimal
import functools
import hashlib
import html
import io
import json
import pathlib
import posixpath
import re
import subprocess
import sys
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "data"
REPO = "https://github.com/prettierweb/public-gold"
CHECKED = "2026-12-24"  # the day the audits were last checked against their sources
EVALS_RUN = "2026-12-26"  # the day the newest agent runs were made
XDM = "https://x.com/prettierweb"  # where private notes go
USED = {}
META = []
LEADS = {}  # layer: its chart on the front page
MADE = {}  # file name: the text this run produced


def options(argv):
    ap = argparse.ArgumentParser(description="Compile the Public Gold explorer data")
    ap.add_argument("--check", action="store_true", help="run every check and write nothing")
    ap.add_argument("--ref", help="with --check, the commit to read instead of origin/main")
    a = ap.parse_args(argv)
    if a.ref and not a.check:
        ap.error("--ref needs --check. The site is only ever built from origin/main")
    a.ref = a.ref or "origin/main"
    return a


ARGS = options(sys.argv[1:] if __name__ == "__main__" else [])


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout


SHA = git("rev-parse", ARGS.ref).decode().strip()  # one commit for the whole run, so text() can remember what it read
PUBLIC = set(git("ls-tree", "-r", "--name-only", SHA).decode("utf-8").splitlines())


# ---------- helpers

@functools.cache
def text(rel):
    body = git("show", f"{SHA}:{rel}")
    USED[rel] = hashlib.sha256(body).hexdigest()
    return body.decode("utf-8")


def load(rel):
    return json.loads(text(rel))


@functools.cache
def register():
    """Audit number: its entry in audits/index.json, in the order the site shows them."""
    return {a["n"]: a for a in load("audits/index.json")}


def rows(rel):
    return list(csv.DictReader(io.StringIO(text(rel), newline="")))


def need(rel, *phrases):
    """Stop if a source file no longer says what our sentence says."""
    body = re.sub(r"\s+", " ", text(rel))
    for p in phrases:
        if p not in body:
            raise SystemExit(f"{rel} no longer contains: {p}")


def same(label, got, want):
    if got != want:
        raise SystemExit(f"{label}: got {got}, expected {want}")


def clean(v):
    """Interface copy uses no em or en dashes, including inside agency names."""
    if isinstance(v, str):
        return re.sub(r"\s*\u2014\s*", ", ", v).replace("\u2013", "-")
    if isinstance(v, list):
        return [clean(x) for x in v]
    if isinstance(v, dict):
        return {k: clean(x) for k, x in v.items()}
    return v


def write(name, obj):
    if "legend" in obj:
        obj["audit_n"] = next(n for n, a in register().items() if a["layer"] == obj["id"])  # the audit this map belongs to
        META.append({k: obj[k] for k in ("id", "audit_n", "title", "status", "checks", "blurb")})
    body = json.dumps(clean(obj), ensure_ascii=False, separators=(",", ":"))
    if re.search("[\u2013\u2014]", body):
        raise SystemExit(f"dash left in {name}")
    MADE["data/" + name] = body
    if not ARGS.check:
        OUT.mkdir(exist_ok=True)
        (OUT / name).write_text(body, encoding="utf-8", newline="\n")
    print(f"  data/{name}: {len(body.encode()) / 1024:.0f} KB")


def day(s):
    if not s:
        return None
    d = datetime.date.fromisoformat(s[:10])
    return f"{d:%b} {d.day}, {d.year}"


def month(s):
    if not s:
        return None
    return f"{datetime.date.fromisoformat(s[:7] + '-01'):%B %Y}"


def on_github(rel):
    if rel.split("#")[0] not in PUBLIC:
        raise SystemExit("link to a file that is not public: " + rel)
    return f"{REPO}/blob/main/{rel}"


def tenth(x):
    """Round half up on the printed value, the way the reports do."""
    return str(decimal.Decimal(str(x)).quantize(decimal.Decimal("0.1"), decimal.ROUND_HALF_UP))


def usd(n):
    return f"${n:,.2f}" if n != int(n) else f"${int(n):,}"


def pct(x):
    """Keeps the tenth, so a small change never reads as 0%."""
    if x is None:
        return None
    t = tenth(abs(x))
    return "no change" if t == "0.0" else ("up " if x > 0 else "down ") + t + "%"


def num(s):
    return None if s in (None, "", "nan") else float(s)


SMALL = {"of", "and", "the", "at"}
KEEP_UPPER = {"US", "SE", "SW", "NE", "NW", "N", "S", "E", "W", "CR", "CO", "RWD", "RWS", "SWMD", "PWA", "PWSD", "RW", "RWSG", "SWDA", "MUD", "CSX", "BNSF", "PWS", "WTP", "OK", "RWDS"}


def title(s, keep=KEEP_UPPER):
    out = []
    for i, w in enumerate((s or "").split()):
        bare = w.strip(".,()#/")
        if re.fullmatch(r"\d+(ST|ND|RD|TH)", bare, re.I):
            out.append(w.lower())
        elif bare.upper() in keep and w.isupper():
            out.append(w)
        elif w.lower() in SMALL and i:
            out.append(w.lower())
        else:
            out.append("/".join(re.sub(r"[A-Za-z]", lambda m: m.group().upper(), p.lower(), count=1) for p in w.split("/")))
    return " ".join(out)


def link(label, url):
    return {"label": label, "url": url}


def expert(rel):
    """The question an audit asks people who work on the subject, word for word, and what it asks them to leave out."""
    m = re.search(r"^\*\*Expert check needed:\*\* (.+\?) Send notes privately by X direct message to \[@prettierweb\]\((\S+)\), or publicly in a \[GitHub issue\]\((\S+)\)\. (Please name no .+ confidential files\.)$", text(rel), re.M)
    if not m:
        raise SystemExit(f"{rel} no longer asks for an expert check the way the site reads it")
    same(f"{rel} contact links", (m[2], m[3]), (XDM, REPO + "/issues"))
    return {"ask": m[1].replace("`", ""), "care": m[4]}


# ---------- layer 1: Oklahoma water

A4 = "audits/04-upstream-water/"
WATER_ASK = "outreach/oklahoma-water.md"

# Rows of the money table: label, amounts in funding.json, kind of row.
# "f0.state" is the state money in the first funding entry. "n1" is the second entry under not_counted.
FUNDING = {
    "OK1021607": [
        ("State grant, 2023", ["f0.state"], "item"), ("Local match", ["f0.local"], "item"),
        ("Muskogee Foundation grant, 2026", ["f1.foundation"], "item"),
        ("Identified", ["f0", "f1"], "total"),
        ("Chlorine equipment bid, not counted until awarded", ["n0"], "out")],
    "OK1020609": [
        ("State grant, 2024", ["f0.state"], "item"), ("Match from the 2021 loan, counted once", ["f0.existing_loan"], "item"),
        ("EPA grant, 2025", ["f1.federal"], "item"), ("Identified", ["f0", "f1"], "total"),
        ("Of that, new grants", ["f0.state", "f1.federal"], "sub")],
    "OK1010304": [
        ("State grant, 2023", ["f0.state"], "item"), ("Choctaw Nation match", ["f0.tribal"], "item"),
        ("Identified", ["f0"], "total"),
        ("Town sewer grant, not counted", ["n0"], "out"),
        ("Byproduct removal system on a 2023 federal needs list, no funding found", ["n1"], "out")],
    "OK1010412": [
        ("State grant, 2023", ["f0.state"], "item"), ("Local match", ["f0.local"], "item"),
        ("State grant, 2024", ["f1.state"], "item"), ("Choctaw Nation match", ["f1.tribal"], "item"),
        ("Identified", ["f0", "f1"], "total")],
    "OK1021417": [
        ("Chemical feed and chlorine contact, 2023", ["f0"], "item"),
        ("Emergency intake, 2023", ["f1"], "item"),
        ("Clearly drinking water", ["f0", "f1"], "total"),
        ("Water and sewer approval, June 2026, use not stated", ["f2"], "item"),
        ("All approvals together", ["f0", "f1", "f2"], "total")],
    "OK1020515": [
        ("State grant, clearwell", ["f0.state"], "item"),
        ("Muscogee (Creek) Nation, clearwell", ["f0.tribal"], "item"),
        ("Indian Health Service, clearwell", ["f0.indian_health_service"], "item"),
        ("Forgiven loan, labeled a byproduct project", ["f0.forgiven_loan"], "item"),
        ("Identified for byproduct work", ["f0"], "total"),
        ("Separate pipe work", ["f1", "f2"], "sub")],
    "OK1010319": [
        ("State grant, plant", ["f0.state"], "item"), ("Choctaw Nation match, plant", ["f0.tribal"], "item"),
        ("Plant package", ["f0"], "total"),
        ("Tower package, state and Choctaw Nation", ["f1"], "item"),
        ("Six federal awards across the authority, may overlap the plant", ["n1"], "out"),
        ("Carbon treatment on a 2023 federal needs list, no award found", ["n2"], "out"),
        ("Byproduct work in the 2025 state plan, no separate award found", ["n3"], "out")],
}

SUPPLIER_LABEL = {"OK1021607": ["Muskogee", "right", 38], "OK1020609": ["McAlester", "right", 30], "OK1010304": ["Talihina", "right", 36], "OK1010412": ["Atoka Co. #4", "left"],
                  "OK1021417": ["Copan", "right"], "OK1020515": ["Checotah", "right", 34], "OK1010319": ["Sardis Lake", "left"]}
# One line on the click panel: what the money found is for.
FUNDING_LINE = {
    "OK1021607": "Water line survey, booster station, generator and a system study",
    "OK1020609": "Water mains. No byproduct goal stated",
    "OK1010304": "Pumps, lagoon, chemical tank and controls",
    "OK1010412": "Plant repairs and a raw water line. No byproduct goal stated",
    "OK1021417": "$1,100,000 of it says only water and sewer",
    "OK1020515": "The state labels it a byproduct project",
    "OK1010319": "New treatment plant, announced August 2026",
}
MONEY_NOTE = {
    "OK1010412": "The plant bid is left out, because no contract price is confirmed.",
    "OK1021417": "The state record shows no date for the $1,100,000 going out.",
    "OK1010319": "The announcements overlap and do not match, so there is no single price for the plant.",
}
# The audit's KEEP and DROP, in plain words.
FUND_STATUS = {"gap": "No project found", "conditional": "Conditional", "funded": "Already funded"}
FUND_WHY = {
    "OK1021607": "No funded byproduct fix found", "OK1020609": "No funded byproduct fix found", "OK1010304": "No funded byproduct fix found",
    "OK1010412": "Stays on the list only if its March 2026 plant bid is not byproduct work",
    "OK1021417": "Stays on the list only if its $1,100,000 grant is not byproduct work",
    "OK1020515": "Has a funded byproduct project", "OK1010319": "Has a new treatment plant funded",
}
CONDITIONAL = "Two funding scopes are still open, Atoka Co. #4's plant bid and Copan's grant. No letter goes out until both are settled."
SUPPLIER_NOTES = {
    "OK1021607": ["Its own tests show no byproduct violation since early 2023, while most of its buyers still have them. That can mean water sits too long in the pipes after it leaves the plant."],
    "OK1020609": ["No McAlester buyer has a violation that began in 2026 through June."],
    "OK1010304": ["Its own tests show no byproduct violation since 2020, while all four buyers still have them."],
    "OK1010412": ["The March 2026 bid adds a clarifier and filters. The public page does not mention byproducts. If the final scope ties the work to byproduct control, this supplier comes off the list."],
    "OK1021417": ["If the grant agreement for the $1,100,000 covers byproduct control, this supplier comes off the list."],
    "OK1020515": ["We could not confirm that the work is finished. The state's report estimated summer 2026."],
    "OK1010319": ["We could not confirm that the new plant targets byproducts, or that it is open."],
}


def source_label(url, date):
    u = url.lower()
    names = [
        ("api.usaspending.gov", "USAspending award " + (re.search(r"ASST_NON_([^_/]+)", url) or [None, ""])[1]),
        ("owrb.csa.ou.edu", "Water Resources Board financing database"),
        ("content.govdelivery.com", "Water Resources Board bulletin"),
        ("oklahoma.gov/owrb/news", "Water Resources Board release"),
        ("copan-to-osage", "Oklahoma DEQ release on the Copan connection"),
        ("final%20sfy%202025%20annual", "Oklahoma DEQ 2025 annual report to EPA"),
        ("final-2025-iup", "Oklahoma DEQ final 2025 loan plan"),
        ("choctawnation.com", "Choctaw Nation announcement"),
        ("ihs.gov", "Indian Health Service 2023 sanitation report"),
        ("cityofmuskogeefoundation.org", "City of Muskogee Foundation grantees"),
        ("destinyhosted.com", "Muskogee city meeting packet"),
        ("questcdn.com", "Atoka County No. 4 bid notice"),
        ("swefcsrfswitchboard", "Oklahoma DEQ annual report, archived copy"),
    ]
    for key, name in names:
        if key in u:
            break
    else:
        raise SystemExit("no label for " + url)
    return name + (f", {day(date)}" if re.fullmatch(r"\d{4}-\d\d-\d\d", date or "") else "")


NO_PLACE = "No public location on file. Counted in the totals, not drawn on the map."


def build_water():
    geo = load(A4 + "ok_water_network.geojson")
    rec = load(A4 + "funding.json")
    need(A4 + "README.md", "Chemicals that form when chlorine reacts with natural material in water", "long-term health risk", "Three separate AI checks", "All three gave the same answer for all seven",
         "OpenAI's GPT-6.3 Astra tried to break both", "Two answers are needed before anyone writes a letter", "sell to 22 community systems, and 19 of those had a violation", "the town is too **46% of the time**. When the supplier is not, it is **1.6%**", "Lines are not pipe routes",
         "water is sitting too long in the pipes after it leaves the plant", "If the final scope ties the work to byproduct control, Atoka #4 comes off the list", "adds a clarifier and one to four filters at the plant. The public page does not mention byproducts",
         "If the grant agreement covers byproduct control, Copan comes off too", "It shows no date for the money going out", "We do not give one price for the Sardis Lake plant, because the announcements overlap and do not match",
         "but not where they stand today", "The state calls it a [byproduct project]", "new plant announced August 4, 2026", "Washington Co. RWD #7 has no public location", "from January 2024 through June 2026", "Points are rounded to about 1 km on purpose")
    need(A4 + "funding.json", "The price is not confirmed", "Construction completion is estimated to occur in the summer of 2026", "We could not confirm that it targets byproducts or that it is open", "We could not confirm it is finished or that it worked")
    need(WATER_ASK, "likely May or June 2027", "Raw water line survey, booster station and generator", "review these five suppliers together with their buyers", "A buyer can have more than one supplier")
    find = {f["pwsid"]: f for f in rec["suppliers"]}
    verdict = {k: f["verdict"] for k, f in find.items()}
    same("verdicts", collections.Counter(verdict.values()), {"KEEP": 5, "DROP": 2})
    systems = {f["properties"]["pwsid"]: f for f in geo["features"] if f["properties"]["kind"] != "edge"}
    edges = [f for f in geo["features"] if f["properties"]["kind"] == "edge"]
    same("water features", (len(geo["features"]), len(systems), len(edges)), (66, 36, 30))
    buys, sells = collections.defaultdict(list), collections.defaultdict(list)
    for e in edges:
        p = e["properties"]
        buys[p["buyer"]].append(p["supplier"])
        sells[p["supplier"]].append(p["buyer"])
    same("no McAlester buyer violation in 2026", any((systems[b]["properties"]["last_byproduct_violation_began"] or "") >= "2026" for b in sells["OK1020609"]), False)

    def name(pid):
        n = title(systems[pid]["properties"]["name"], KEEP_UPPER - {"CO"})
        for a, b in (("Pwa", "PWA"), ("Mcalester", "McAlester"), ("Mcintosh", "McIntosh"), ("Leflore", "LeFlore"), ("-swp", " (SWP)")):
            n = n.replace(a, b)
        return n

    def amount(d, ref):
        m = re.fullmatch(r"([fn])(\d)(?:\.(\w+))?", ref)
        usd_of = d["funding" if m[1] == "f" else "not_counted"][int(m[2])]["usd"]
        return usd_of[m[3]] if m[3] else sum(usd_of.values()) if isinstance(usd_of, dict) else usd_of

    records, lines = [], []
    for pid, f in systems.items():
        p, g = f["properties"], f["geometry"]
        supplier = p["kind"] == "supplier"
        epa = [link("EPA violation records for this system", f"https://data.epa.gov/efservice/VIOLATION/PWSID/{pid}/JSON"),
               link("EPA facility page (ECHO)", f"https://echo.epa.gov/detailed-facility-report?fid={pid}&sys=SDWIS")]
        r = {"id": pid, "name": name(pid), "place": "Oklahoma", "lat": g and g["coordinates"][1], "lon": g and g["coordinates"][0]}
        if supplier:
            d = find[pid]
            cls = "funded" if d["verdict"] == "DROP" else "conditional" if d["conditional"] else "gap"
            recent = sum(systems[b]["properties"]["byproduct_violations_since_2024"] > 0 for b in sells[pid])
            same(f"{pid} buyers", (len(sells[pid]), recent), (p["buyers"], p["buyers_with_violation_since_2024"]))
            same(f"{pid} verdict", (p["verdict"], p["verdict_is_conditional"]), (d["verdict"], d["conditional"]))
            same(f"{pid} money", round(sum(sum(x["usd"].values()) for x in d["funding"]), 2), round(d["found_since_2023_usd"], 2))
            money = [[label, usd(round(sum(amount(d, k) for k in refs), 2)), kind] for label, refs, kind in FUNDING[pid]]
            src = {}
            for entry in d["funding"] + d["not_counted"]:
                for s in entry["sources"]:
                    src.setdefault(s["url"], link(source_label(s["url"], s["page_date"]), s["url"]))
            src = list(src.values())
            acts = p["formal_state_actions_since_2023"]
            n = collections.Counter(a["code"] for a in acts)
            same(f"{pid} order codes", set(n) <= {"SFO", "SFL"}, True)
            orders = [f"{n[c]} {w}" for c, w in (("SFO", "with a penalty"), ("SFL", "without a penalty")) if n[c]]
            penalty = [f"EPA's file shows a state order with a penalty dated {day(a['date'])}. It does not show where that order stands today." for a in acts if a["code"] == "SFO"]
            total = [m[1] for m in money if m[2] == "total"][-1]
            own, last = p["byproduct_violations_since_2024"], p["last_byproduct_violation_began"]
            r.update(cls=cls, role="Supplier", callout=CONDITIONAL if cls == "conditional" else None, label=SUPPLIER_LABEL[pid][0], side=SUPPLIER_LABEL[pid][1], gap=(SUPPLIER_LABEL[pid] + [12])[2], facts=[
                ["Funding status", FUND_STATUS[cls], None, FUND_WHY[pid]],
                ["Buyers in violation", f"{recent} of {len(sells[pid])} since 2024"],
                ["Its own violations", f"{own} since 2024, last began Q{(int(last[5:7]) + 2) // 3} {last[:4]}"],
                ["State orders", ", ".join(orders) + " since 2023" if orders else "None found since 2023"],
                ["People served", f"{p['people_served']:,}"],
                ["Money since 2023", total],
                ["What it is for", FUNDING_LINE[pid]],
            ], money=money, notes=[x for x in (MONEY_NOTE.get(pid), "Approved or announced money is not proof of work done.", *SUPPLIER_NOTES[pid], *penalty) if x],
                related={"title": "Buyers", "ids": sorted(sells[pid], key=lambda b: -systems[b]["properties"]["byproduct_violations_since_2024"])},
                sources=epa[:1] + src + epa[1:])
            vals = [r["name"], "Supplier", FUND_STATUS[cls], p["people_served"], p["byproduct_violations_since_2016"], own, last, pid]
        else:
            v = p["byproduct_violations_since_2024"]
            notes = []
            if g is not None and p["service_area_type"] != "System Sourced":
                notes.append("EPA estimated this service area, so the point is approximate.")
            own = [["Its own project", "On the state's Nov 5, 2026 loan lists"]] if p["on_working_lists_2026_11_05"] else []
            # A buyer that only buys from suppliers already funded belongs with them, not with the 22.
            ours = any(verdict[x] == "KEEP" for x in buys[pid])
            r.update(cls=("buyer" if v else "quiet") if ours else ("fbuyer" if v else "fquiet"), role="Buyer",
                     callout=NO_PLACE if g is None else None,
                     facts=[
                ["Violations", f"{v} since 2024, {p['byproduct_violations_since_2016']} since 2016"],
                ["Last one began", month(p["last_byproduct_violation_began"]) or "None in the file"],
                ["People served", f"{p['people_served']:,}"], *own,
            ], notes=notes, related={"title": "Buys from", "ids": buys[pid]}, sources=epa)
            vals = [r["name"], "Buyer", "", p["people_served"], p["byproduct_violations_since_2016"], v, p["last_byproduct_violation_began"], pid]
        r["t"] = vals
        records.append(r)
    for e in edges:
        if e["geometry"]:
            p = e["properties"]
            lines.append({"from": p["supplier"], "to": p["buyer"], "pts": [[y, x] for x, y in e["geometry"]["coordinates"]]})
    kept = {b for pid in sells if verdict[pid] == "KEEP" for b in sells[pid]}
    same("buyers of the five", (len(kept), sum(systems[b]["properties"]["byproduct_violations_since_2024"] > 0 for b in kept)), (22, 19))
    cnt = collections.Counter(r["cls"] for r in records)
    drawn = sum(r["lat"] is not None for r in records)
    same("water drawn", (drawn, len(lines)), (35, 29))
    same("water groups", dict(cnt), {"gap": 3, "conditional": 2, "buyer": 19, "quiet": 3, "funded": 2, "fbuyer": 5, "fquiet": 2})
    order = {"gap": 0, "conditional": 1, "buyer": 2, "quiet": 3, "funded": 4, "fbuyer": 5, "fquiet": 6}
    records.sort(key=lambda r: (order[r["cls"]], -(r["t"][5] or 0)))
    counts = {"features": 66, "suppliers": 7, "unfunded_gap": 3, "conditional": 2, "already_funded": 2, "buyers": 29, "buyers_of_the_five": 22, "of_those_with_a_violation": 19,
              "connections": 30, "points_drawn": drawn, "lines_drawn": len(lines), "no_location": 1}
    write("water.json", {
        "id": "water", "title": register()[4]["name"], "status": "Draft, not sent", "blurb": "Five suppliers with no funded fix found, and the 22 systems that buy from them",
        "checks": ["Claude Opus 5.6", "Blind second look by a fresh Claude Opus 5.6. Same answer for all seven suppliers", "GPT-6.3 Astra, told to break it. Same answer, with two funding questions still open"],
        "headline": "5 Oklahoma suppliers, no funded byproduct fix found", "focus": "OK",
        "glance": ["Suppliers with no funded fix, and buyers", "Lines are not pipe routes."],
        "brief": [
            ["The gap", "Nationwide, 46% of towns repeatedly break disinfection byproduct limits when their water supplier does too. When it does not, 1.6% do. Of the 22 systems buying from these five, 19 have a violation since 2024."],
            ["Proposed next step", "Settle two open funding scopes, Atoka Co. #4 and Copan. Then ask the Oklahoma Department of Environmental Quality (DEQ) to review the suppliers with their buyers before its next loan plan opens for comment, likely May or June 2027."]],
        "legend": [
            {"cls": ["gap"], "label": "Supplier, no byproduct project found", "n": cnt["gap"]}, {"cls": ["conditional"], "label": "Supplier, conditional", "n": cnt["conditional"]},
            {"cls": ["buyer"], "label": "Buyer, violation since 2024", "n": cnt["buyer"]}, {"cls": ["quiet"], "label": "Buyer, none since 2024", "n": cnt["quiet"]},
            {"cls": ["funded", "fbuyer", "fquiet"], "label": "Already funded: 2 suppliers, 7 buyers", "n": cnt["funded"] + cnt["fbuyer"] + cnt["fquiet"]}],
        "expert": expert(A4 + "README.md"), "startHidden": ["funded", "fbuyer", "fquiet"],
        "key": "Lines show who buys from whom, not pipe routes.",
        "count": "water systems",
        "actions": [link("Audit 4, draft", on_github(A4 + "README.md")), link("Letter, not sent", on_github(WATER_ASK))],
        "notes": [
            ["Status", "Three AI checks agree on the five. No outside expert has checked them."],
            ["Conditional", "Atoka Co. #4 stays only if its March 2026 plant bid is not byproduct work. Copan stays only if its $1,100,000 grant is not. Both are open."],
            ["Already funded", "Checotah has a byproduct project and Sardis Lake a new plant. Funded does not mean finished, or that it worked."],
            ["Byproducts", "Chemicals that form when chlorine reacts with natural material in water. EPA limits them because of long-term health risk."],
            ["Map", "Points are rounded to about 1 km. They stand for a service area, not a plant. Washington Co. RWD #7 buys from Copan but has no public location, so it is counted and not drawn."],
            ["Limits", "Approved money is not finished work, and we may have missed some. EPA's file runs through June 2026."],
        ],
        "links": [link("EPA drinking water download", "https://echo.epa.gov/files/echodownloads/SDWA_latest_downloads.zip"), link("Oklahoma DEQ loan plans", rec["lists"]["sources"][0]["url"])],
        "columns": [["System", "text"], ["Role", "text"], ["Funding status", "text"], ["People served", "num"], ["Violations since 2016", "num"], ["Since 2024", "num"], ["Last began", "ym"], ["EPA ID", "id"]],
        "records": records, "lines": lines, "counts": counts})
    return counts


# ---------- layer 2: power grid

A7 = "audits/07-power-grid/"
AUDIT7 = A7 + "README.md"
SAME_UTILITY = {"Pacific Gas & Electric Co.": "PG&E", "Public Service Co of NM": "PNM", "Commonwealth Edison Co": "ComEd", "Nevada Power Co": "Nevada Power",
                "Portland General Electric Co": "Portland General Electric", "Entergy Texas Inc.": "Entergy Texas", "Entergy Mississippi LLC": "Entergy Mississippi"}
LONG_NAME = {"PG&E": "Pacific Gas and Electric", "PNM": "Public Service Company of New Mexico", "ComEd": "ComEd (Commonwealth Edison)"}
STATES = {code: v["name"] for code, v in load("docs/data/base.json")["states"].items()}
GRID_NOTES = {
    "PG&E": ["More minutes is not always worse. PG&E uses fast safety settings that cut power within a tenth of a second when something hits a line. The state regulator says PG&E reports that they reduced wildfire ignitions, and that they also increased the frequency and duration of outages. We cannot say how much of the increase they explain.",
             "The rate case is A.25-05-009. The regulator's case page expects a proposed decision in the second quarter of 2027. The public gets 30 days to comment once it is out. Exact dates are unknown."],
    "PNM": ["The number of interruptions per customer rose about 6%, far less than the minutes.",
            "Of the seven, the argument that new work has not had time to help fits PNM best. The 2019-21 figure was added December 26, after the three passes, and has not had a blind second look."],
    "AES Indiana": ["It has improved lately. Minutes peaked at about 112 in 2022 and were down to 76 in 2025."],
    "Entergy Texas": ["We found no 2027 public comment window that we could prove. That does not mean there is none."],
    "Entergy Mississippi": ["Minutes ended at 410 in 2025, its highest year here. We found no 2027 public comment window that we could prove."],
    "Nevada Power": ["Low base. It started near 37 minutes, and its later average is still under an hour."],
    "Portland General Electric": ["A decision is expected in June 2027.",
                                  "We read the storage as batteries. They can help the whole power system without cutting outages on local wires. This was added December 26, after the three passes, and has not had a blind second look."],
    "ComEd": ["It started from the highest additions of the eight, so earlier work may still be paying off. It is not a model to copy from this comparison."],
}
# One line of context and one docket line for the click panel. The longer notes stay folded.
GRID_CONTEXT = {
    "PG&E": ["Fast wildfire safety settings also add outages, the state says"],
    "PNM": ["Most of the increase is recent", "Additions were only 5.0% higher in 2019-21 than in 2013-16, so newer work may not show in the minutes yet"],
    "Portland General Electric": ["Includes $184.2 million of energy storage in 2024", "Without storage, additions rose 108.9%, from $240 to $501. This is from a public copy of its filing. Nobody here has opened the original"],
    "AES Indiana": ["Better lately: 112 minutes in 2022, 76 in 2025"], "Entergy Mississippi": ["2025 was its worst year here, at 410 minutes"],
    "Nevada Power": ["Low base. Still under an hour a year"], "ComEd": ["Started from the highest additions of the eight"]}
# Short names for the chart. The full name is on the panel each row opens.
GRID_BAR = {"PGE": "PG&E, California", "PNM": "PNM, New Mexico", "PortlandGeneralElectric": "Portland General", "ComEd": "ComEd, Illinois"}
CHOSEN = "Eight chosen examples, not a national trend."
OR_DATE = ["UE 473: Feb 15, 2027", "or_ue473_notice", "Cutoff to be included in staff's rebuttal testimony. Later comments are still accepted."]
NM_DATE = ["26-0000205: Mar 12, 2027", "nm_procedural_order", "Deadline to intervene as a formal party. Written public comments have no fixed cutoff through the May 10-21 hearing."]
GRID_DOCKET = {
    "PG&E": ["A.25-05-009", "ca_rate_case_page", "Exact 2027 dates are unknown."], "PNM": NM_DATE, "Portland General Electric": OR_DATE,
    "Entergy Texas": ["No 2027 comment window found", None, None], "Entergy Mississippi": ["No 2027 comment window found", None, None]}
NO_CAUSE = "Does not prove causation or waste."
COMED = ("On July 17, 2020 the US Department of Justice announced a deferred prosecution agreement in which ComEd admitted conduct in a bribery investigation and agreed to pay $200 million; "
         "it met the terms, and the charge was dismissed in 2023.")
OR_ASK, NM_ASK = "outreach/oregon-ue473-pge.md", "outreach/new-mexico-26-0000205-pnm.md"
GRID_SOURCES = {"PG&E": ["ca_epss_fact_sheet", "ca_rate_case_page", "ca_scoping_2025_07_31"], "PNM": ["nm_procedural_order"], "Entergy Texas": ["tx_agenda_2026_12_17"], "Entergy Mississippi": ["ms_agenda_2026_10_06"],
                "Portland General Electric": ["or_rate_case_release", "or_ue473_notice"], "ComEd": ["doj_comed_2020_07_17", "sec_33_11248"]}
STATE_LINES = {"Portland General Electric": ["Portland General", "Electric"], "Entergy Mississippi": ["Entergy", "Miss."], "AES Indiana": ["AES", "Indiana"], "Nevada Power": ["Nevada", "Power"]}
GRID_LABEL = {
    "eia_form_861_page": "EIA Form 861 outage reports (archived copy)", "pudl_schedule_204": "FERC Form 1 local grid additions, PUDL copy",
    "nm_procedural_order": "New Mexico commission procedural order", "or_ue473_notice": "Oregon commission comment schedule (archived copy)", "or_rate_case_release": "Oregon commission press release",
    "ca_scoping_2025_07_31": "California scoping memo, July 31, 2025 (archived copy)", "ca_rate_case_page": "California commission page on this rate case", "ca_epss_fact_sheet": "California commission fact sheet on fast shutoff settings",
    "ms_agenda_2026_10_06": "Mississippi commission agenda, Oct 6, 2026", "tx_agenda_2026_12_17": "Texas commission agenda, Dec 17, 2026",
    "doj_comed_2020_07_17": "Justice Department, July 17, 2020 (archived copy)", "sec_33_11248": "SEC order noting the dismissal (archived copy)"}


def build_grid():
    need(AUDIT7, "Status: draft", "it was given the eight names", "It is not an independent discovery of the same seven", "GPT-6.3 Astra, told to break it: it agreed on all eight", "Before showing it, filter to `reviewed`",
         "Outage minutes rose at 43 of the 74 and fell at 31", "within a tenth of a second when something hits a line", "increased the frequency and duration of unplanned outages", "significantly reduced wildfire ignitions", "More minutes is not always worse",
         "now says the second quarter for the proposal. The public gets 30 days to comment once it is out", "exact dates `UNKNOWN`", "AES Indiana peaked at about 112 minutes in 2022 and was down to 76 in 2025", "Entergy Mississippi ended at 410 in 2025, its highest year here",
         "Nevada Power started near 37 minutes, and its later average is still under an hour", "We found no 2027 public comment window that we could prove in either state", "It started from the highest spending of the eight, so earlier work may still be paying off", "ComEd is not a model to copy",
         "ComEd admitted conduct in a bribery investigation and agreed to pay $200 million. It met the terms", "dismissed the charge in 2023", "Later ones are posted and reviewed", "expected in June", "does not show that the money was wasted, that spending caused outages", "on July 17, 2020, the [US Department of Justice announced]", "a deferred prosecution agreement", "It can rise because outages got longer, more frequent, or both", "It is not cash paid that year, and it is not a bill",
         "**86% to 241%** after inflation", "**41% to 125%**", "Comments received by **February 15, 2027** are summarized in staff's rebuttal testimony. Later ones are posted and reviewed", "**March 12, 2027** is the deadline to ask to become a party", "**May 10 to 21**", "No fixed cutoff",
         "These are eight chosen examples, not a national trend", "in 2025 dollars", "leaving out \"major event days,\"", "Ordinary bad weather still counts",
         "Outage minutes fell 46%. What it added per customer was 4.0% lower after consumer prices, 2.2% lower after economy-wide prices, and 30.9% lower if everything bought is priced like a power transformer", "as if everything bought were a transformer | 34.5% to 146.6% |",
         "$184.2 million of what Portland General Electric added in 2024 is labeled energy storage equipment", "We read that as batteries. Batteries can help the whole power system without cutting outages on local wires", "goes from $240 to $501 per customer, up **108.9%** instead of 129.8%", "Nobody here has opened Portland's original filing",
         "Six of our seven had already raised what they added by 2019 to 2021, by 39.8% to 135.9% over 2013 to 2016", "It was only 5.0% higher in 2019 to 2021, so most of its increase is recent", "This objection fits PNM best", "Some projects take longer than this to help",
         "the battery figures and the 2019 to 2021 figures came after those three passes", "They have not had a blind second look")
    geo = load(A7 + "utility_grid_data.geojson")
    table = {r["utility"]: r for r in rows("data/clean/grid_utilities.csv")}
    found = load(A7 + "findings.json")
    urls = {q["id"]: q["url"] for q in found["quotes"]}
    exact = {u["name"]: u for u in found["utilities"]}  # the eight named utilities, unrounded
    drawn = {}  # record id: the two changes in the chart, unrounded, so a whole number and a tenth both round from the real one
    group = found["comparison_group"]
    same("comparison group", (group["utilities_with_enough_years"], group["pass_every_check"], group["of_the_74_more_minutes"], group["of_the_74_fewer_minutes"]), (103, 74, 43, 31))
    cases = found["dockets"]
    same("NM dates", (cases["26-0000205"]["intervene_by"], cases["26-0000205"]["comment_cutoff"]), ("2027-03-12", None))
    same("OR date", cases["UE 473"]["staff_rebuttal_receive_by"], "2027-02-15")
    pnm = exact["Public Service Company of New Mexico"]
    same("PNM minutes against frequency", pnm["minutes_change_pct"] > 40 and pnm["interruptions_change_pct"] < 6, True)
    s = lambda i: link(GRID_LABEL[i], urls[i])
    need(OR_ASK, "That includes $184.2 million recorded in 2024 as energy storage equipment", "Without storage, it rose from about $240 to $501, or 108.9%", "February 15, 2027", "identify the distribution projects in this request that it expects to reduce outages")
    need(NM_ASK, "because much of PNM's spending jump is recent, newer distribution investments may take several years to show up", "**March 12, 2027:** deadline to ask to become a party", "no fixed cutoff", "explain which investments in this rate request would shorten the time")
    # Additions priced as if everything bought were a power transformer, the harshest price index in the audit.
    as_transformers = {n: u["dollars_change_pct_transformers"] for n, u in exact.items()}
    seven = sorted(v for n, v in as_transformers.items() if n != "ComEd")
    same("transformer prices", [tenth(x) for x in (seven[0], seven[-1], as_transformers["ComEd"], as_transformers["Portland General Electric"])], ["34.5", "146.6", "-30.9", "66.4"])
    records = []
    for f in geo["features"]:
        p = f["properties"]
        a = table[p["utility"]]
        same(f"{p['utility']} map and table", (p["reviewed"], p["passes_checks"], p["why_not"]), (a["reviewed"] == "True", a["passes_checks"] == "True", a["why_not"]))
        key = SAME_UTILITY.get(p["utility"], p["utility"])
        cap1, cap2, capc, gdp = (num(a[k]) for k in ("dollars_2013_16", "dollars_2022_25", "dollars_change", "dollars_change_gdp"))
        m1, m2, mc, q = (num(a[k]) for k in ("minutes_2013_16", "minutes_2022_25", "change", "trend_q"))
        named = p["reviewed"]
        cls = ("held" if capc > 0 else "outlier") if named else "other" if p["passes_checks"] else "aside"
        if named:
            u = exact.pop({"PG&E": "Pacific Gas and Electric", "PNM": "Public Service Company of New Mexico"}.get(key, key))
            same(f"{key} spending change", abs(u["dollars_change_pct"] / 100 - capc) < 0.0006, True)
            capc, gdp = u["dollars_change_pct"] / 100, u["dollars_change_pct_gdp"] / 100
            same(f"{key} transformer prices", abs(as_transformers[u["name"]] / 100 - num(a["dollars_change_transformers"])) < 0.0006, True)
        # The audit's own test: does the rise or fall hold after adjusting for testing 103 utilities?
        trend = "No clear trend in outage minutes" if q is None or q >= 0.05 else "Outage minutes rose" if mc > 0 else "Outage minutes fell"
        val = lambda x, fmt: "" if x is None else format(x, fmt)
        money = lambda x: "" if x is None else f"${x:,.0f}"
        compare = {"head": ["Per customer, per year", "2013-16", "2022-25", "Change"], "rows": [
            ["Equipment added", money(cap1), money(cap2), pct(capc and capc * 100) or ""],
            ["Outage minutes", val(m1, ".0f"), val(m2, ".0f"), pct(mc and mc * 100) or ""]]}
        verdict = {"held": "Additions and outage minutes both rose", "outlier": "Additions about flat, outage minutes fell", "other": trend, "aside": f"Set aside: {p['why_not']}"}[cls]
        facts = [["Result", verdict], ["Checked by", "3 passes" if named else "First pass only"], ["Customers", f"{p['customers']:,}"]]
        notes = []
        if named:
            if key in GRID_CONTEXT:
                line, *more = GRID_CONTEXT[key]
                facts.append(["Context", line, None, *more])
            facts.append(["With transformer prices", f"Additions {pct(as_transformers[u['name']])}"])
            if key in GRID_DOCKET:
                t, i, why = GRID_DOCKET[key]
                facts.append(["2027 rate case", t, urls[i] if i else None, why])
            notes = [*GRID_NOTES[key], f"With economy-wide prices instead of consumer prices, additions are {pct(gdp * 100)}."]
        if named:
            drawn[re.sub(r"\W", "", key)] = [u["dollars_change_pct"], u["minutes_change_pct"]]
        records.append({"id": re.sub(r"\W", "", key) if named else "U" + hashlib.sha256(p["utility"].encode()).hexdigest()[:8],
                        "name": LONG_NAME.get(key, key), "alias": f"{key} {p['utility']}", "label": STATE_LINES.get(key, [key]) if named else None, "place": ", ".join(STATES[x] for x in p["states"].split("/")), "cls": cls,
                        "regions": p["states"].split("/"), "callout": COMED if key == "ComEd" else None, "caveat": NO_CAUSE if named else None,
                        "facts": facts, "compare": compare, "notes": notes,
                        "sources": [s("eia_form_861_page"), s("pudl_schedule_204")] + ([s(i) for i in GRID_SOURCES.get(key, [])] + [link("Audit 7 on GitHub", on_github(AUDIT7))] if named else []),
                        "t": [LONG_NAME.get(key, key), p["states"].replace("/", ", "), {"held": "Both rose, 3 passes agree", "outlier": "Outlier, 3 passes agree", "aside": "Not comparable", "other": trend}[cls],
                              capc and round(capc * 100, 1), gdp and round(gdp * 100, 1), m1, m2, mc and round(mc * 100, 1), p["customers"]]})
    same("named utilities all used", exact, {})
    same("utility ids", len({r["id"] for r in records}), 103)
    cnt = collections.Counter(r["cls"] for r in records)
    same("each of the eight is in one state", [len(r["regions"]) for r in records if r["cls"] in ("held", "outlier")], [1] * 8)
    same("no two of the eight share a state", len({r["regions"][0] for r in records if r["cls"] in ("held", "outlier")}), 8)
    same("grid classes", dict(cnt), {"held": 7, "outlier": 1, "other": 66, "aside": 29})
    order = {"held": 0, "outlier": 1, "other": 2, "aside": 3}
    records.sort(key=lambda r: (order[r["cls"]], -(r["t"][3] or 0)))
    # The chart: the same eight, checked against the table a reader sees in the audit.
    eight = [r for r in records if r["cls"] in ("held", "outlier")]
    said = {m[1].split(" (")[0].split(",")[0]: [float(m[2]), float(m[3])] for m in re.finditer(r"^\| ([^|]+) \| \$\d+ to \$\d+ \| ([+-][\d.]+)% \| [\d.]+ to [\d.]+ \| ([+-][\d.]+)% \|$", text(AUDIT7), re.M)}
    same("chart and audit table", {r["name"].split(" (")[0]: [r["t"][3], r["t"][7]] for r in eight}, said)
    same("chart order", (eight[0]["id"], eight[-1]["id"], [r["t"][3] < 0 or r["t"][7] < 0 for r in eight]), ("AESIndiana", "ComEd", [False] * 7 + [True]))
    bars = {"kind": "change", "keys": ["Local equipment added, after inflation (CPI)", "Annual outage minutes, major event days left out"],
            "rows": [{"id": r["id"], "name": GRID_BAR.get(r["id"], r["name"]), "change": drawn[r["id"]]} for r in eight]}
    same("chart and records", [[float(tenth(v)) for v in drawn[r["id"]]] for r in eight], [[r["t"][3], r["t"][7]] for r in eight])
    LEADS["grid"] = {"title": "At seven utilities, equipment added and outage minutes both rose. ComEd went the other way.", "chart": bars, "say": f"Change per customer, 2013-16 to 2022-25. {CHOSEN} {NO_CAUSE}"}
    counts = {"utilities": 103, "all_passes_agree": 7, "outlier": 1, "other": cnt["other"], "set_aside": cnt["aside"]}
    write("grid.json", {
        "id": "grid", "title": register()[7]["name"], "status": "Draft, not sent", "blurb": "103 utilities by state. At seven, equipment added and outage minutes both rose",
        "checks": ["Claude Opus 5.6, all 103 utilities", "Targeted repeat check by Claude Opus 5.6, not a blind look. It was given the eight names, so it is not a separate discovery. Agreed on all eight", "GPT-6.3 Astra, told to break it. Agreed on all eight"],
        "headline": "At 7 utilities, grid plant additions and annual outage minutes both rose",
        "glance": ["Equipment and outage minutes both rose", NO_CAUSE],
        "chart": {**bars, "title": "Change per customer, 2013-16 to 2022-25", "sub": CHOSEN,
                  "notes": [f"Using BLS transformer prices instead of CPI: the 7 rose +{seven[0]:.0f}% to +{seven[-1]:.0f}%; ComEd fell {-as_transformers['ComEd']:.0f}%. Portland includes $184.2M in 2024 energy storage (+108.9% CPI without it)."]},
        "expert": expert(AUDIT7),
        "brief": [
            ["The gap", "Between 2013-16 and 2022-25, yearly additions per customer rose 86% to 241% after inflation, and annual outage minutes rose 41% to 125%.", NO_CAUSE],
            ["What is measured", "Additions are the value of local equipment added to plant in service, not cash bills. Annual outage minutes outside major events can rise from more frequent outages, longer outages, or both."],
            ["Proposed next step", "Ask state regulators which projects should cut outages, by how much and by when."]],
        "dates": [["Oregon Public Utility Commission (PUC)", OR_DATE[0], urls[OR_DATE[1]], OR_DATE[2]], ["New Mexico Public Regulation Commission (PRC)", NM_DATE[0], urls[NM_DATE[1]], NM_DATE[2]]],
        "regions": {"kind": "state", "jump": "Utilities in", "one": "utility", "many": "utilities"},
        "legend": [{"cls": ["held"], "label": "State with one of the 7", "n": 7}, {"cls": ["outlier"], "label": "Illinois, ComEd: additions down 4%, minutes fell", "n": 1},
                   {"cls": ["other"], "label": "Other utilities, first pass only", "n": cnt["other"]}, {"cls": ["aside"], "label": "Not comparable", "n": cnt["aside"]}],
        "key": "Shading marks the whole state, not a service area. Select any state for its utilities.",
        "count": "utilities", "startHidden": ["other", "aside"],
        "actions": [link("Audit 7, draft", on_github(AUDIT7)), link("Oregon comment, not sent", on_github(OR_ASK)), link("New Mexico comment, not sent", on_github(NM_ASK))],
        "notes": [
            ["Status", "Three AI checks agree on all eight. The second was given their names, so it is a targeted repeat, not a separate discovery. No outside expert has checked it."],
            ["Not a trend", "These were picked because they stand out. Among 74 comparable utilities, minutes rose at 43 and fell at 31."],
            ["Time to pay off", "Six of the seven had already raised additions by 2019-21, by 39.8% to 135.9%. PNM had not: 5.0%. Some projects take longer than this to help."],
            ["Added December 26", "The storage and 2019-21 figures came after the three passes. They have not had a blind second look."],
            ["Measure", "Additions are in 2025 dollars and cover growth, replacement, safety work and storm rebuilding. Minutes leave out major event days, not all storms."],
            ["Map", "A utility is listed under every state it reports from, and most serve only part of a state. Alaska, Hawaii and Nebraska have none in this comparison."],
        ],
        "links": [s("eia_form_861_page"), s("pudl_schedule_204")],
        "columns": [["Utility", "text"], ["States", "text"], ["Result", "text"], ["Additions change %", "pct"], ["With economy-wide prices %", "pct"], ["Minutes 2013-16", "num1"], ["Minutes 2022-25", "num1"], ["Minutes change %", "pct"], ["Customers", "num"]],
        "records": records, "counts": counts})
    same("states with none", sorted(set(STATES) - {x for r in records for x in r["regions"]}), ["AK", "HI", "NE"])
    same("rise in additions, seven", (min(r["t"][3] for r in records if r["cls"] == "held"), max(r["t"][3] for r in records if r["cls"] == "held")), (86.3, 241.4))
    same("smallest rise among the seven", min(r["t"][3] for r in records if r["cls"] == "held") >= 86, True)
    same("smallest worsening", min(r["t"][7] for r in records if r["cls"] == "held") >= 40.9, True)
    return counts


# ---------- layer 3: dams

A8 = "audits/08-nc-high-hazard-dams/"
DAM_CLASS = {
    "Holding water, state regulated, High hazard, Poor or Unsatisfactory, no plan listed": ("listed_no", "State inventory lists No"),
    "Drained, no plan listed": ("gone", "Drained"),
    "Breached, no plan listed": ("gone", "Breached"),
    "Failed, no plan listed": ("gone", "Failed"),
    "Holding water, state regulated, plan listed": ("aside", "State lists a plan"),
    "Holding water, not state regulated, plan approved": ("aside", "Not state regulated, plan approved"),
    "Holding water, not state regulated, no plan listed": ("aside", "Not state regulated"),
    "Holding water, state regulated, now Intermediate hazard, no plan listed": ("aside", "Now Intermediate hazard"),
    "not checked against a state record": ("fed_only", "Federal list only"),
}
DAM_FIELDS = {"nid_id", "state", "county", "owner_type", "hazard", "condition", "condition_date", "eap_federal", "last_inspection_date", "height_ft", "storage_acre_ft", "state_regulated", "state_jurisdictional", "record_updated", "state_check", "eap_state", "status_state"}
NC_ASK, AUDIT8 = "outreach/nc-deq-high-hazard-dams.md", A8 + "README.md"
OWNERS = "Live near one of these? Ask your county emergency management office what the plan is. Do not contact an owner because of this list."
MAY_EXIST = "A plan may exist that was not logged."


def county_of(state, county):
    """The county as people write it, and the same with County or Parish where one belongs."""
    if not county:
        return "", ""
    if county.startswith("Municipality of "):
        county = county.removeprefix("Municipality of ")
        return county, county
    if state == "Virginia" and county.endswith(" City"):  # an independent city, not in any county
        county = county.removesuffix(" City")
        return county, county
    return county, county + (" Parish" if state == "Louisiana" else " County")


def build_dams():
    geo = load(A8 + "high_hazard_dams.geojson")
    found = load(A8 + "findings.json")
    table = {r["nid_id"]: r for r in rows("data/clean/nc_dams_reconciled.csv")}
    base = load("docs/data/base.json")
    code = {v["name"]: k for k, v in base["states"].items()}
    same("dam counts", (found["counts"]["national"], found["counts"]["north_carolina"], found["counts"]["meets_screen"]), (626, 120, 87))
    same("dam groups", dict(collections.Counter(r["group"] for r in table.values())), found["counts"]["groups"])
    need(AUDIT8, "We left out dam names too", "killing people or doing serious damage", "does not say how likely a failure is", "drained dams still need one", "We found no fixed deadline", "The federal ID is enough to find the public record", "OpenAI's GPT-6.3 Astra, told to break it",
         "same 120, same 87", "the state has not confirmed it", "`No` may mean \"not logged.\"", "Leaving a dam out of the 87 does not mean it needs no plan", "Coordinates are withheld on purpose", "The other 506 say so",
         "the state rates 75 Poor and 12 Unsatisfactory", "ask your county emergency management office what the plan is. Do not contact an owner because of this list", "**One record, NC07999,", "the federal file says the state does not regulate it")
    need(NC_ASK, "Does No mean that your department has no plan on file?", "none that we found")
    records = []
    for f in geo["features"]:
        p = f["properties"]  # f["geometry"] is never read: many of these dams are on private land
        # A new field could carry a dam or owner name, so an unknown one stops the build.
        same(f"{p['nid_id']} fields", set(p) - DAM_FIELDS, set())
        cls, result = DAM_CLASS[p["state_check"]]
        nid, nc = p["nid_id"], table.get(p["nid_id"])
        same(f"{nid} map and table", nc and (nc["group"], nc["nid_condition"], nc["state_eap"]), (p["state_check"], p["condition"], p["eap_state"]) if p["state"] == "North Carolina" else None)
        county, place = county_of(p["state"], p["county"])
        if nc:
            state_cond = nc["state_condition"].capitalize()
            facts = [["Result", "Meets all checks" if cls == "listed_no" else "Set aside: " + result[0].lower() + result[1:]],
                     ["Emergency plan", {"No": "State inventory lists No", "Yes, Approved": "State lists one, approved", "Yes, Not Approved": "State lists one, not approved"}[nc["state_eap"]], None, MAY_EXIST if nc["state_eap"] == "No" else None],
                     ["Plan, federal list", p["eap_federal"]], ["State condition", state_cond], ["Federal condition", p["condition"]],
                     ["State regulated", nc["nid_state_regulated"], None, "Per the federal file. Outside state regulation" if nc["nid_state_regulated"] == "No" else None],
                     ["Status, state record", p["status_state"].capitalize().replace("Impounding", "Holding water")]]
        else:
            state_cond = ""
            facts = [["Result", "Federal list only, no state record checked"], ["Plan, federal list", p["eap_federal"], None, MAY_EXIST], ["Federal condition", p["condition"]]]
        size = p["storage_acre_ft"] or None
        size = size and (round(size) if size >= 10 else round(size, 1))
        facts += [["Last inspected", day(p["last_inspection_date"]) or "Not listed"], ["Storage", f"{size:,g} acre-feet" if size else "Not listed"], ["Owner type", p["owner_type"] or "Not listed"]]
        notes = []
        if cls != "fed_only":
            notes.append("High hazard describes what a failure could do, not how likely it is.")
        if nc and state_cond != p["condition"]:
            notes.append(f"The two files disagree on condition. The state says {state_cond} and the federal file says {p['condition']}.")
        if nid == "NC07999":
            notes.append("The state lists an approved plan, and the federal file says the state does not regulate this dam. Our first two checks counted it in different groups.")
        if result == "Drained":
            notes.append("The state says a drained dam can still need a plan.")
        region = county.replace(" ", "-") if nc else code[p["state"]]
        same(f"{nid} region", region in (base["nc"] if nc else base["states"]), True)
        # Audit 8 leaves dam names out because some are the owner's name. The federal ID finds the public record.
        records.append({"id": nid, "name": f"Dam {nid}", "place": f"{place}, {p['state']}" if place else p["state"], "cls": cls, "regions": [region], "facts": facts, "notes": notes,
                        "t": [nid, p["state"], county, result, state_cond or None, p["condition"], p["last_inspection_date"], size]})
    cnt = collections.Counter(r["cls"] for r in records)
    same("dams", (len(records), dict(cnt)), (626, {"fed_only": 506, "listed_no": 87, "gone": 18, "aside": 15}))
    same("every table row is used", set(table) <= {r["id"] for r in records}, True)
    ours = [r for r in records if r["cls"] == "listed_no"]
    state, federal = (collections.Counter(r["t"][i] for r in ours) for i in (4, 5))
    same("condition of the 87", (dict(state), dict(federal)), ({"Poor": 75, "Unsatisfactory": 12}, {"Poor": 76, "Unsatisfactory": 11}))
    same("records where the files disagree", sorted(r["id"] for r in records if r["t"][4] and r["t"][4] != r["t"][5]), ["NC01383", "NC06594"])
    counties = len({r["regions"][0] for r in ours})
    order = {"listed_no": 0, "gone": 1, "aside": 2, "fed_only": 3}
    records.sort(key=lambda r: (order[r["cls"]], -(r["t"][7] or 0)))
    counts = {"dams": 626, "north_carolina": 120, "meets_all_checks": 87, "counties": counties, "states": len({r["t"][1] for r in records}), "gone": cnt["gone"], "set_aside": cnt["aside"], "federal_list_only": cnt["fed_only"]}
    # The same links fit every record, so they are stored once. {id} is the federal ID. The state link asks for a few fields and no location.
    q = urllib.parse.urlencode({"where": "NID_ID='{id}'", "outFields": "NID_ID,EAP,EAP_DATE,DAM_STATUS,DAM_HAZARD_POTENTIAL_DESCRIPTI,CONDITION_ASSESSMENT", "returnGeometry": "false", "f": "html"}, safe="{}")
    shared = [{**link("State inventory record", "https://services2.arcgis.com/kCu40SDxsCGcuUWO/arcgis/rest/services/dam_inv_20201012/FeatureServer/0/query?" + q), "not": "fed_only"},
              link("National Inventory of Dams, search by federal ID", "https://nid.sec.usace.army.mil/"), link("Audit 8 on GitHub", on_github(AUDIT8))]
    write("dams.json", {
        "id": "dams", "title": register()[8]["name"], "status": "Draft, not sent", "blurb": "87 dams with no emergency plan listed, counted by county. No locations shown",
        "checks": ["Claude Opus 5.6, all 120 in North Carolina", "Blind second look by a fresh Claude Opus 5.6. Same 87", "GPT-6.3 Astra, told to break it. Same 87"],
        "headline": "87 NC dams where the state inventory lists No emergency plan", "focus": "NC",
        "glance": ["Dams with no plan listed, by county", MAY_EXIST],
        "funnel": ["626 federal records", "120 in North Carolina", "87 meet all checks"],
        "brief": [
            ["The gap", f"State inventory lists No for these 87, in {counties} counties. All are high hazard, rated Poor or Unsatisfactory, state regulated and holding water.", MAY_EXIST],
            ["Proposed next step", "Ask the North Carolina Department of Environmental Quality (DEQ) what No means for these 87, and which ones still need a plan."]],
        "expert": expert(AUDIT8), "caveat": OWNERS, "recordLinks": shared,
        "regions": {"kind": "county", "jump": "Dams in", "one": "dam", "many": "dams"},
        "legend": [{"cls": ["listed_no"], "label": "Meets all checks, by county", "n": cnt["listed_no"]}, {"cls": ["gone"], "label": "Set aside: drained, breached or failed", "n": cnt["gone"]},
                   {"cls": ["aside"], "label": "Set aside: other reasons", "n": cnt["aside"]},
                   {"cls": ["fed_only"], "label": "Other states, not checked", "n": cnt["fed_only"]}],
        "startHidden": ["gone", "aside", "fed_only"],
        "scale": [[1, "1 dam"], [2, "2 or 3"], [4, "4 or more"]],
        "key": "Counts by county. No dam locations are shown.",
        "flag": "This issue will be public. Please do not name a dam or a private owner. The federal ID is enough.",
        "count": "dams",
        "actions": [link("Audit 8, draft", on_github(AUDIT8)), link("Letter, not sent", on_github(NC_ASK))],
        "notes": [
            ["Status", "Three AI checks reach the same 87. The state has not confirmed them, and no outside expert has checked them. We found no 2027 deadline."],
            ["High hazard", "A failure could kill people or do serious damage. It does not say a failure is likely."],
            ["Condition", "The state rates 75 of the 87 Poor and 12 Unsatisfactory. The federal file has 76 and 11, because the two disagree on NC01383."],
            ["Set aside", "Drained, breached, failed, not state regulated, reclassified, or a plan is listed. Some may still need a plan."],
            ["Other states", "These 506 come from the federal list alone. Alaska and Hawaii have one each, off the edge of the map."],
            ["Names", "Left out, because some dams carry the owner's name. The federal ID finds the record."],
        ],
        "links": [link("National Inventory of Dams download, Dec 17, 2026", "https://nid.sec.usace.army.mil/api/nation/csv"),
                  link("North Carolina DEQ dam inventory", "https://services2.arcgis.com/kCu40SDxsCGcuUWO/arcgis/rest/services/dam_inv_20201012/FeatureServer/0"),
                  link("DEQ on planning for a dam emergency", "https://www.deq.nc.gov/about/divisions/energy-mineral-and-land-resources/dam-safety-program-overview/planning-dam-emergency"),
                  link("FEMA 2026 dam repair grant notice", "https://files.simpler.grants.gov/opportunities/430a463e-011c-4199-8157-447cc0bbe052/attachments/65584b82-ddef-4312-a2af-e304abe9ce6a/FY2026_HHPD_NOFO_Final_508_07-31-2026.pdf")],
        "columns": [["Federal ID", "text"], ["State", "text"], ["County", "text"], ["Result of check", "text"], ["State condition", "text"], ["Federal condition", "text"], ["Last inspected", "date"], ["Storage, acre-feet", "num"]],
        "records": records, "counts": counts})
    body = (OUT / "dams.json").read_text(encoding="utf-8")
    if re.search(r'"(lat|lon|coordinates|geometry)"|-\d{2,3}\.\d{3,}', body):
        raise SystemExit("dams.json carries a location")
    return counts


# ---------- layer 4: nursing home nurse hours. State and national totals only

A9 = "audits/09-nursing-home-rn-blind-spot/"
AUDIT9, CMS_ASK = A9 + "README.md", "outreach/cms-nursing-home-rn-alert.md"
POOL = "All others, pooled"
THEN, NOW = "2022Q4", "2026Q2"
THEN_IS, NOW_IS = "Oct-Dec 2022", "Apr-Jun 2026"
NO_RULE = "It does not show that a home broke a rule. We name no homes."
SMALL_CELL = "At least one of its two groups had fewer than 11 homes, so there is no separate count. That does not mean zero."


def no_provider_numbers(obj):
    """Stop before writing if anything looks like a provider number: two digits, a digit or letter, then three digits."""
    if re.search(r"\b\d\d[0-9A-Z]\d{3}\b", re.sub(r"https?://[^\"]+", "", json.dumps(obj))):
        raise SystemExit("nursing.json carries something shaped like a provider number")
    return obj


def build_nursing():
    need(AUDIT9, "In April to June 2026, **357** more homes reported four or more short RN days without setting off the zero-hour alert", "It does not show that any home broke the rule", "We name no nursing home and no chain", "2. **Second pass,** a fresh Claude Opus 5.6 that had not seen the first answer")
    need(AUDIT9, "generally require a registered nurse (RN) in every nursing home for at least eight hours in a row, every day", "That report has an RN alert for homes with four or more days of **zero** RN hours in a quarter", "| April to June 2026 | 14,474 | 269 | **357** | **626** |", "| October to December 2022 | 14,703 | **1,013** | 804 | 1,817 |",
         "We list a state only if both groups have at least 11 homes. The rest, with DC and Puerto Rico, are added together so a small count cannot point to a home. This is not a ranking. States differ in size, reporting and waivers.",
         "same 357, 804 and 1,013", "The state counts were added after that, and only our script has checked them", "recounted from the same files", "Waivers are not marked in the file", "Some may be on the same report for another reason", "is a day with residents and fewer than 7.5 reported RN hours. Zero counts too",
         "So an RN who was there for a full eight hours can show up as 7.5", "with an update expected June 11, 2027. That is when OIG expects news. It is not a deadline for CMS to act", "four or more short days, but fewer than four zero days", "The file holds hours that homes reported", "CMS did not agree")
    need(AUDIT9, "By our estimate, the share of homes that had gone more than about 16 months without a standard inspection fell from 26.49% in September 2022 to 16.11% in September 2026, though it rose from 12.52% to 14.10% between June 2025 and June 2026",
         "| September 30, 2022 | 15,076 | 3,994 | 26.49% |", "| September 30, 2026 | 14,646 | 2,359 | 16.11% |", "| June 30, 2025 | 14,667 | 1,836 | 12.52% |", "| June 30, 2026 | 14,633 | 2,063 | 14.10% |", "about 484 days", "not a rate CMS publishes",
         "put the average inspector vacancy rate across states at 29% in 2022, and we found no comparable national count since", "Adding 357 homes to today's list of 269 would make it 132.7% longer, so whether states have time for that is `UNKNOWN`", "a count of homes does not tell us how many hours of work that is",
         "That is a check, not a blind second look", "The Senate report was read only by GPT-6.3 Astra, through its own web tool", "Its 29% is the plain average of the states' own rates")
    same("shares of late inspections", [f"{100 * a / b:.2f}" for a, b in ((3994, 15076), (2359, 14646), (1836, 14667), (2063, 14633))], ["26.49", "16.11", "12.52", "14.10"])
    need(CMS_ASK, "# DRAFT / NOT SENT", "(up 132.7%)", "Could CMS test one lower-priority line in the report", "We name no nursing home")
    # A new column could carry a home, chain or provider number, so an unknown one stops the build.
    data = rows("data/clean/nursing_home_rn_states.csv")
    same("nursing columns", set().union(*data), {"quarter", "state", "homes_with_residents", "zero_group", "additional_group"})
    same("nursing places", {r["state"] for r in data} - set(STATES) - {POOL}, set())
    table = {q: {r["state"]: tuple(int(r[k]) for k in ("homes_with_residents", "additional_group", "zero_group")) for r in data if r["quarter"] == q} for q in (THEN, NOW)}
    same("no state count under 11", min(min(v[1:]) for q in table for v in table[q].values()) >= 11, True)
    nation = {r["measure"]: (int(r["value"]), int(r["out_of"])) for r in rows("data/clean/nursing_home_rn_summary.csv") if re.fullmatch(r"(zero|additional)_\d{4}Q\d", r["measure"])}
    total = {}
    for q in table:
        total[q] = tuple(sum(v[i] for v in table[q].values()) for i in range(3))
        same(f"states add up to the country, {q}", total[q], (nation[f"zero_{q}"][1], nation[f"additional_{q}"][0], nation[f"zero_{q}"][0]))
    same("nursing totals", total, {THEN: (14703, 804, 1013), NOW: (14474, 357, 269)})
    own = {q: sorted(set(table[q]) - {POOL}) for q in table}
    same("states with their own count", (own[NOW], len(own[THEN])), (["CA", "GA", "IL", "MO", "OH", "OK", "TX"], 20))
    same("pooled now", table[NOW][POOL], (9478, 169, 107))
    pooled = [c for c in STATES if c not in own[NOW]]
    same("pooled places", (len(pooled), "DC" in pooled), (44, True))  # 43 states and DC. Puerto Rico is in the pool too
    sources = [link("Audit 9 on GitHub", on_github(AUDIT9)), link("State counts, CSV", on_github("data/clean/nursing_home_rn_states.csv")), link("CMS daily staffing hours, file guide", "https://data.cms.gov/sites/default/files/2023-06/PBJ_PUF_Documentation_July_2023.pdf")]
    mean = [["Additional homes", "Four or more short days, fewer than four of them with zero hours. The alert does not count these"], ["Zero-hour homes", "Four or more days with zero RN hours. The alert counts these"]]

    def compare(code):
        cols = [table[q].get(code) for q in (THEN, NOW)]
        return {"head": ["Homes", THEN_IS, NOW_IS], "rows": [[label] + [f"{c[i]:,}" if c else "Pooled" for c in cols] for i, label in enumerate(("With residents", "Additional homes", "Zero-hour homes"))]}

    records = []
    for code, name in STATES.items():
        now, then = table[NOW].get(code), table[THEN].get(code)
        r = {"id": code, "name": name, "alias": code, "cls": "separate" if now else "pooled", "regions": [code], "compare": compare(code), "caveat": NO_RULE, "notes": [],
             "place": f"Its own count for {NOW_IS}" if now else f"In the pooled count for {NOW_IS}", "facts": mean if now else [["No count of its own", "Pooled with 42 other states, DC and Puerto Rico" if code != "DC" else "Pooled with 43 states and Puerto Rico", None, SMALL_CELL]]}
        if now:
            r.update(n=now[1], shade=4 if now[1] >= 30 else 2 if now[1] >= 20 else 1)
            r["notes"] = ["This is a count of homes, not a rate, and not a ranking. States differ in size, reporting and waivers."]
        else:
            r["related"] = {"title": "Where its homes are counted", "ids": ["pooled"], "say": [f"{table[NOW][POOL][1]} additional"]}
            r["notes"] = ["It had enough homes for its own count in October to December 2022, and does not now."] if then else []
        r["t"] = [name, "Own count" if now else "Pooled", *(now or ["Pooled"] * 3), *(then or ["Pooled"] * 3)]
        records.append(r)
    records.sort(key=lambda r: (r["cls"] == "pooled", -r.get("n", 0), r["name"]))
    records.insert(len(own[NOW]), {"id": "pooled", "name": POOL, "cls": "pool", "regions": pooled, "place": f"43 states, DC and Puerto Rico for {NOW_IS}", "compare": compare(POOL), "facts": mean,
                                   "caveat": f"Do not compare the two columns. Twenty states had their own count in late 2022 and seven do now, so the pools cover different places. {NO_RULE}", "notes": [],
                                   "t": [POOL, "Pooled total, places differ by quarter", *table[NOW][POOL], *table[THEN][POOL]]})
    for i in range(3):  # what a reader gets by adding up a column of the download
        same("nursing table adds up", [sum(r["t"][k + i] for r in records if r["t"][k + i] != "Pooled") for k in (2, 5)], [total[NOW][i], total[THEN][i]])
    # The chart compares the alert as it was with the alert plus the new line. The missed homes of 2022 are named, not drawn.
    zero, more = total[NOW][2], total[NOW][1]
    same("a longer alert list", (tenth(100 * more / zero), zero + more), ("132.7", 626))
    bars = {"kind": "stack", "keys": ["Four or more days with zero RN hours. On the alert", "Four or more short days, fewer than four of them at zero. Not on the alert"],
            "rows": [{"when": THEN_IS, "zero": total[THEN][2]}, {"when": NOW_IS, "zero": zero, "more": more}]}
    then_too = f"In late 2022, {total[THEN][1]} more homes had short days that the alert did not count either."
    LEADS["nursing"] = {"title": f"Add the {more} nursing homes a federal alert does not count, and its list is still shorter than in late 2022.", "chart": bars, "say": f"Counts reconstructed from public CMS staffing files. RN means registered nurse. {then_too} {NO_RULE}"}
    counts = {"additional_homes": 357, "zero_hour_homes": 269, "states_with_their_own_count": 7, "pooled_places_on_the_map": 44}
    write("nursing.json", no_provider_numbers({
        "id": "nursing", "title": register()[9]["name"], "status": "Draft, not sent", "blurb": "Seven states with their own count, and the rest pooled. No homes named",
        "checks": ["Claude Opus 5.6, national counts", "Blind second look by a fresh Claude Opus 5.6. Same national counts", "GPT-6.3 Astra, told to break it. Same national counts. Only our own script has checked the state counts"],
        "headline": "357 more nursing homes reported short nurse days that a federal alert does not count",
        "glance": ["Short nurse days an alert does not count", "It does not show that a home broke a rule."],
        "brief": [
            ["The gap", "A federal report alerts state inspectors when a home has four or more days in a quarter with zero registered nurse (RN) hours. In April to June 2026, 357 more homes reported four or more days that were too short, and that alert does not count them.", NO_RULE],
            ["Proposed next step", "Ask the Centers for Medicare & Medicaid Services (CMS) to test a second, lower-priority line in the report."]],
        "chart": {**bars, "title": "Zero-hour count in late 2022, and now with the 357 added", "sub": "Counts reconstructed from public CMS staffing files (not actual alert lists). RN means registered nurse.",
                  "notes": [then_too, f"Adding {more} homes would raise today's {zero}-home zero-hour count by 132.7%. By our estimate, overdue inspections fell from 26.5% of homes in Sep 2022 to 16.1% in Sep 2026, though June 2025 to June 2026 ticked up, from 12.5% to 14.1%. We found no national count of inspector vacancies after 2022's 29% average."]},
        "expert": expert(AUDIT9),
        "compare": {"head": ["Nationwide", THEN_IS, NOW_IS], "rows": [["Homes with residents", f"{total[THEN][0]:,}", f"{total[NOW][0]:,}"], ["Additional homes", str(total[THEN][1]), str(total[NOW][1])], ["Zero-hour homes", f"{total[THEN][2]:,}", str(total[NOW][2])], ["States with a count", str(len(own[THEN])), str(len(own[NOW]))]]},
        "regions": {"kind": "state", "jump": "Look up", "one": "state", "many": "states"},
        "legend": [{"cls": ["separate"], "label": "State with its own count", "n": 7}, {"cls": ["pooled", "pool"], "label": "Pooled: too few homes to show. Not zero", "n": 44}],
        "scale": [[1, "11 to 19 homes"], [2, "20 to 29"], [4, "30 or more"]],
        "key": "Shaded by the number of additional homes, not a rate. The other 43 states, DC and Puerto Rico share one count: 169 additional homes among 9,478.",
        "count": "rows", "startHidden": [], "recordLinks": sources,
        "flag": "This issue will be public. Please do not name a nursing home, its staff or its residents.",
        "actions": [link("Audit 9, draft", on_github(AUDIT9)), link("Letter, not sent", on_github(CMS_ASK))],
        "notes": [
            ["Status", "Three AI checks agree on the national counts. Only our own script has checked the state counts, and no outside expert has checked either."],
            ["Short day", "A day with residents and fewer than 7.5 reported RN hours, zero included. The line is 7.5 because a full eight-hour shift can be reported that way after a meal break."],
            ["Pooled", "A state has its own count only if both groups have at least 11 homes. The rest are added together so a small count cannot point to a home. Puerto Rico is in the pool and is not shaded."],
            ["Not a ranking", "States differ in size, reporting and waivers."],
            ["Limits", "These are hours that homes reported, not proof of who was there. Waivers are not marked in the file, and some of these homes may be on the same report for another reason."],
            ["Overdue inspections", "Homes more than about 16 months (484 days) past their last standard inspection. This is our estimate from CMS files, not a rate CMS publishes, and a count of homes does not show how many hours of work a longer list means."],
            ["Added December 26", "A second agent recounted the inspection shares after seeing the first answer, so that is a check and not a blind second look. The 29% is a plain average across states, from a Senate report that only GPT-6.3 Astra has read. The site refused our script."],
            ["Next date", "The inspector general expects an update on June 11, 2027. It is not a deadline for CMS, which turned down the idea in 2025."],
        ],
        "links": [link("Inspector general's 2025 report", "https://oig.hhs.gov/documents/evaluation/10335/OEI-04-22-00550.pdf"), link("Status of its recommendation", "https://oig.hhs.gov/reports/all/2025/cms-use-of-staffing-data-to-inform-state-oversight-of-nursing-homes"),
                  link("The eight-hour rule, 42 CFR 483.35", "https://www.ecfr.gov/api/versioner/v1/full/2026-12-01/title-42.xml?part=483&section=483.35")],
        "columns": [["State", "text"], ["Shown as", "text"], [f"Homes with residents, {NOW_IS}", "num"], [f"Additional homes, {NOW_IS}", "num"], [f"Zero-hour homes, {NOW_IS}", "num"], [f"Homes with residents, {THEN_IS}", "num"], [f"Additional homes, {THEN_IS}", "num"], [f"Zero-hour homes, {THEN_IS}", "num"]],
        "records": records, "counts": counts}))
    return counts


# ---------- layer 5: disaster grants recorded as ending in 2027

A10 = "audits/10-nebraska-disaster-match/"
AUDIT10, NE_ASK = A10 + "README.md", "outreach/nebraska-ded-plattsmouth.md"
NE_GRANT = "B-19-DF-31-0001"
GRANT_FOR = {"NE": "Nebraska", "CA": "California", "HI": "Hawaii County", "OK": "Oklahoma", "MO": "Missouri", "OH": "Ohio"}
STATE_REPORT = "https://opportunity.nebraska.gov/wp-content/uploads/2026/11/2026-Q3-Awaiting-HUD-Approval.pdf"
HUD_NOV = "https://www.hud.gov/sites/default/files/CPD/documents/CDBG-DR/CDBG-DR-Grant-Expenditure-Report-11-1-2026.pdf"
HUD_SEP = "https://web.archive.org/web/20261116003451id_/https://www.hud.gov/sites/dfiles/CPD/documents/CDBG-DR/CDBG-DR-Grant-Expenditure-Report-9-1-2026.pdf"
NOT_A_PAYMENT = "Being on this map does not mean a county gets money from the grant."
HELD = "Held for human review. GPT-6.3 Astra asked that a person check the page 111 rows and the deadline before this goes further. That has not happened yet."


def build_disaster():
    # HELD says no person has checked page 111 or the deadline. The letter lists both as still to do.
    need(NE_ASK, "*Before sending, a person has to:*", "*Look at page 111 of the", "Check that no newer state or HUD report, or an answer about the extension, has been posted", "nobody has received it")
    need(AUDIT10, "**Before anything is sent, a person should:** open the October and November HUD reports, look at page 111, ask what the deadline is now")
    need(AUDIT10, "The state estimates **$10,032,689.32** in disaster money for the two projects. Its own rule says it cannot pay until the federal government has closed them out", "no payment through the agency that passes this money to the city",
         "The whole Nebraska grant is recorded as ending **July 7, 2027**. The state asked for more time on December 12, 2025. We could not find an answer", "It does not show that the deadline will be missed, that money has been lost, that the city is owed a set amount today",
         "These balances cover the **whole grant, housing included**, not only Plattsmouth", "less $56,333,216.81 drawn | $52,604,783.19 |", "| November 1, 2026 | [HUD report, page 7][nov] | **$48,660,033** |", "| **Total** | | **$133,444,000** | **$120,609,921** |",
         "**This is not a national total.** Of the 245 grants, 73 had no end date on USAspending and six were not found, so more could end in 2027. Some dates may also be old: the two Hawaii County records were last changed in 2024. A grant that got more time would drop off this list.",
         "being in a disaster area does not mean a county gets money from the grant", "It does not mean unassigned", "| Spent by the Military Department, the route for paying the city | $0.00 |", "| Spent by DED | $116,317.54 |", "**The $0.00 covers this one activity, up to September 30.** It is not the city's own ledger, and it does not count FEMA money, state loans or anything paid since.",
         "that is **January 7, 2027**", "The state says the real figure will be set at closeout", "Because it was given the claims, it is a check and not a separate discovery", "reread page 111 and narrowed the wording. It asked for a person's review before this goes further", "same balance, deadline and closeout rule",
         "**How much would go to the city is not settled.**", "so the October and November reports were read by GPT-6.3 Astra through its own web tool", "the money seems to have gone to the Military Department. Look at the page itself")
    need(NE_ASK, "# DRAFT / NOT SENT", "get part of its reimbursement before formal FEMA closeout", "Has HUD answered the December 12, 2025 extension request?")
    table = rows("data/clean/cdbg_dr_2027_grants.csv")
    grants = {r["id"]: r for r in table if r["kind"] == "grant"}
    fact = {r["id"]: decimal.Decimal(r["value"]) for r in table if r["kind"] != "grant"}
    found = load(A10 + "findings.json")
    same("eight grants, table and findings", [(r["id"], r["end_date"], int(r["undrawn_2026_09_01"]), int(r["undrawn_2026_11_01"])) for r in grants.values()], [(g["grant"], g["end_date"], g["undrawn_2026_09_01"], g["undrawn_2026_11_01"]) for g in found["grants"]])
    same("recorded as ending in 2027", {r["end_date"][:4] for r in grants.values()}, {"2027"})
    same("undrawn", tuple(sum(int(r[f"undrawn_2026_{m}_01"]) for r in grants.values()) for m in ("09", "11")), (133444000, 120609921))
    same("Nebraska has the most left", max(grants, key=lambda g: int(grants[g]["undrawn_2026_11_01"])), NE_GRANT)
    same("Nebraska and Plattsmouth", [str(fact[k]) for k in ("nebraska_undrawn_sep30", "plattsmouth_estimate", "plattsmouth_drawn", "plattsmouth_spent_ded", "plattsmouth_spent_military")], ["52604783.19", "10032689.32", "116317.54", "116317.54", "0.00"])
    same("award less drawn", fact["nebraska_award"] - fact["nebraska_drawn"], fact["nebraska_undrawn_sep30"])
    same("grants in HUD's report", [int(fact[k]) for k in ("hud_grants", "hud_grants_no_end_date", "hud_grants_not_found")], [245, 73, 6])
    same("grant sent flag", (found["sent"], found["status"]), (False, "DRAFT. Needs human review"))

    areas, named, city = {}, collections.defaultdict(list), None
    for f in load(A10 + "grants_2027.geojson")["features"]:
        p, g = f["properties"], f["geometry"]
        if g["type"] == "Point":
            same("Plattsmouth point", (p["place"], p["grants"], city), ("Plattsmouth, Nebraska (center of the city, not the plants)", NE_GRANT, None))
            city = g["coordinates"]
            continue
        same(f"{p['fips']} fields", set(p), {"fips", "county", "state", "fema_disasters", "grants", "grant_end_dates"})
        rings = []
        for ring in (r for poly in g["coordinates"] for r in poly):
            pts = [(round(y, 3), round(x, 3)) for x, y in ring]
            pts = [q for i, q in enumerate(pts) if not i or q != pts[i - 1]]  # neighbors round the same way, so shared borders still meet
            rings.append(pts)
        same(f"{p['fips']} shape", all(len(r) > 3 for r in rings), True)
        big = max(rings, key=lambda r: abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(r, r[1:]))))
        at = [round((min(v) + max(v)) / 2, 3) for v in zip(*big)]
        ids = p["grants"].split(", ")
        same(f"{p['fips']} end dates", p["grant_end_dates"].split(", "), [grants[i]["end_date"] for i in ids])
        areas[p["fips"]] = {"name": f"{p['county']}, {STATES[p['state']]}", "dr": p["fema_disasters"], "at": at, "rings": [[v for q in r for v in q] for r in rings]}
        for i in ids:
            named[i].append(p["fips"])
    same("counties on the map", (len(areas), {g: len(v) for g, v in named.items()}), (215, {"B-18-DP-06-0001": 13, "B-19-UV-15-0001": 1, "B-19-UV-15-0002": 1, "B-18-DP-29-0001": 55, "B-19-DP-29-0001": 55, NE_GRANT: 84, "B-19-DF-39-0001": 12, "B-19-DF-40-0001": 50}))

    urls = {r["file"]: r["url"] for r in rows(A10 + "sources.csv")}
    same("report links", (urls["ded_report_2026q3.pdf"], urls["hud_report_2026-11-01.web-extract.txt"], urls["hud_report_2026-09-01.pdf"]), (STATE_REPORT, HUD_NOV, HUD_SEP))
    hud = [link("HUD balances, November 1, 2026", HUD_NOV), link("HUD balances, September 1, 2026 (archived copy)", HUD_SEP)]
    audit = link("Audit 10 on GitHub", on_github(AUDIT10))
    records = []
    for i, r in grants.items():
        who, award, sep, nov = GRANT_FOR[r["state"]], int(r["award"]), int(r["undrawn_2026_09_01"]), int(r["undrawn_2026_11_01"])
        twin = [g for g in grants if g != i and named[g] == named[i]]
        disasters = sorted({d for c in named[i] for d in areas[c]["dr"].split(", ")})
        n = len(named[i])
        rec = {"id": i, "name": f"{who} grant {i}", "alias": " ".join([r["state"], *disasters]), "place": r["grantee"], "cls": "nebraska" if i == NE_GRANT else "other", "regions": named[i], "end": day(r["end_date"]),
               "facts": [["Recorded end", day(r["end_date"]), urls[f"usaspending_{i}.json"], f"On USAspending. That record was last changed {day(r['end_date_record_updated'])}"],
                         ["Undrawn, Nov 1, 2026", usd(nov), None, "Not yet taken out of the federal account. It does not mean unassigned"], ["Undrawn, Sep 1, 2026", usd(sep)], ["Award", usd(award), None, "The whole grant, every program in it"],
                         ["Shaded on the map", f"{n} {'county' if n == 1 else 'counties'}", None, f"Named in federal disaster {' and '.join(disasters)}"]],
               "notes": [], "sources": [*hud, link("USAspending record for this grant", urls[f"usaspending_{i}.json"]), audit], "t": [who, "Whole grant", r["end_date"], nov, sep, award, n, i]}
        if r["end_date_record_updated"] < "2025":
            rec["notes"].append("The end date may be old, because the record has not changed since 2024. A grant can get more time.")
        if twin:
            rec["notes"].append(f"Grant {twin[0]} covers the same disaster, so both share the shaded {'county' if n == 1 else 'counties'}.")
        if i == NE_GRANT:
            rec["callout"] = HELD
            rec["facts"].insert(2, ["Undrawn, Sep 30, 2026", usd(fact["nebraska_undrawn_sep30"]), STATE_REPORT, "The state's own report, pages 1 and 2"])
            rec["related"] = {"title": "Inside this grant", "ids": ["plattsmouth"], "say": [usd(fact["plattsmouth_estimate"]) + " estimate"]}
            rec["notes"] = ["The balance covers housing and every other program, not only Plattsmouth.", "The state asked for more time on December 12, 2025. We could not find an answer."]
        records.append(rec)
    records.append({
        "id": "plattsmouth", "name": "Plattsmouth, Nebraska", "label": "Plattsmouth", "side": "right", "gap": 14, "place": "Two water projects inside the Nebraska grant", "cls": "city", "regions": [], "lat": round(city[1], 4), "lon": round(city[0], 4), "callout": HELD,
        "facts": [["State's estimate", usd(fact["plattsmouth_estimate"]), STATE_REPORT, "For both projects. The real figure is set at closeout, and how much would go to the city is not settled"],
                  ["Why it waits", "The state pays only after a federal closeout", None, "That means checking the final costs"],
                  ["Recorded end", "Jul 7, 2027", None, "For the whole Nebraska grant. The state asked for more time on December 12, 2025. We could not find an answer"],
                  ["An earlier date", "Jan 7, 2027", None, "When agreements may expire, if the state's 2023 manual still applies"]],
        "compare": {"head": ["Through Sep 30, 2026", "Spent"], "rows": [["State Department of Economic Development (DED)", usd(fact["plattsmouth_spent_ded"])], ["State Military Department, the route for paying the city", f"${fact['plattsmouth_spent_military']}"]]},
        "caveat": "The $0.00 covers this one activity, up to September 30. It is not the city's own ledger, and it does not count FEMA money, state loans or anything paid since. None of this shows that the deadline will be missed or that the city is owed a set amount today.",
        "related": {"title": "The whole Nebraska grant, housing included", "ids": [NE_GRANT], "say": [usd(int(grants[NE_GRANT]["undrawn_2026_11_01"])) + " undrawn"]},
        "notes": ["The dot marks the center of the city, not the plants.", "Copying text from page 111 can put the amounts beside the wrong names. Look at the page itself."],
        "sources": [link("State report, July to September 2026, page 111", STATE_REPORT), *hud[:1], audit],
        "t": ["Plattsmouth, Nebraska", f"Two projects inside the Nebraska grant. State estimate {usd(fact['plattsmouth_estimate'])}", "2027-07-07", None, None, None, None, NE_GRANT]})
    cnt = collections.Counter(r["cls"] for r in records)
    same("disaster rows", dict(cnt), {"nebraska": 1, "other": 7, "city": 1})
    base = load("docs/data/base.json")["states"]
    labels = [{"at": areas[named["B-19-UV-15-0001"][0]]["at"] if s == "HI" else base[s]["at"], "text": name, "code": s, "cls": "nebraska" if s == "NE" else "other"} for s, name in GRANT_FOR.items()]
    counts = {"grants": 8, "undrawn_nov_1_2026": 120609921, "counties": 215, "nebraska_undrawn_nov_1_2026": 48660033}
    write("disaster.json", {
        "id": "disaster", "title": "2027 disaster grants", "status": "Draft, not sent, human review pending", "blurb": "Eight recovery grants, and the 215 counties in the disasters behind them",
        "checks": ["Claude Opus 5.6", "A fresh Claude Opus 5.6 that was given the main claims to test. A check, not a separate discovery. Same balance, deadline and closeout rule", "GPT-6.3 Astra, told to break it. Narrowed the wording and asked for a person's review before this goes further"],
        "headline": "Eight federal disaster grants are recorded as ending in 2027",
        "glance": ["Disaster areas behind eight 2027 grants", "Shaded does not mean a county gets money."],
        "brief": [
            ["What the records show", "On November 1, 2026, $120,609,921 across the eight had not been taken out of the federal account. Undrawn does not mean unassigned. Eight is not a national total: of 245 HUD disaster grants, 73 had no end date on USAspending and six were not found.", "It does not show that money will be lost."],
            ["Plattsmouth, Nebraska", "The state estimates $10,032,689.32 for two water projects, and pays only after a federal closeout. Nebraska's whole grant, housing included, had $48,660,033 undrawn."],
            ["Proposed next step", "Ask the Nebraska Department of Economic Development (DED) if part of the documented cost could be paid sooner, and if the US Department of Housing and Urban Development (HUD) has given it more time."]],
        "expert": expert(AUDIT10), "caveat": NOT_A_PAYMENT,
        "regions": {"kind": "county", "jump": "Look up", "one": "grant", "many": "grants"},
        "list": {"title": "Undrawn on November 1, 2026", "ids": list(grants), "names": [f"{GRANT_FOR[r['state']]}, {i}" for i, r in grants.items()], "say": [usd(int(r["undrawn_2026_11_01"])) for r in grants.values()]},
        "legend": [{"cls": ["nebraska"], "label": "Nebraska's grant, 84 counties", "n": 1}, {"cls": ["other"], "label": "Seven other grants, 131 counties", "n": 7}, {"cls": ["city"], "label": "Plattsmouth, center of the city", "n": 1}],
        "key": "Shading marks counties named in the federal disasters behind each grant. Hawaii County is off the edge of the map.",
        "count": "rows", "startHidden": [], "labels": labels, "shapes": areas,
        "actions": [link("Audit 10, draft", on_github(AUDIT10)), link("Letter, not sent", on_github(NE_ASK))],
        "notes": [
            ["Status", HELD],
            ["Not a national total", "Of 245 disaster recovery grants in HUD's September 1 report, 73 had no end date on USAspending and six were not found, so more could end in 2027. A grant that got more time would drop off this list."],
            ["Dates", "These are recorded end dates, and some may be old. The two Hawaii County records were last changed in 2024."],
            ["Who has read what", "hud.gov refused our script, so only GPT-6.3 Astra has read the November report. A person should open it."],
            ["Map", "County shapes are simplified. The dot is the center of Plattsmouth, not the plants."],
        ],
        "links": [*hud, link("State report, July to September 2026", STATE_REPORT)],
        "columns": [["Grant for", "text"], ["Covers", "text"], ["Recorded end", "date"], ["Undrawn, Nov 1, 2026", "usd"], ["Undrawn, Sep 1, 2026", "usd"], ["Award", "usd"], ["Counties shaded", "num"], ["Grant ID", "id"]],
        "records": records, "counts": counts})
    return counts


# ---------- ledger

def inline(md, base=""):
    """Small, safe subset of Markdown to HTML. Everything else is escaped. base is the folder relative links start from."""
    keep = []

    def stash(h):
        keep.append(h)
        return f"\x00{len(keep) - 1}\x00"

    def a(m):
        label, url = m.group(1), m.group(2)
        if not url.startswith("http"):
            url = on_github(posixpath.normpath(posixpath.join(base, url)))
        return stash(f'<a href="{html.escape(url)}">{html.escape(label)}</a>')
    s = re.sub(r"`([^`]+)`", lambda m: stash(f"<code>{html.escape(m.group(1))}</code>"), md)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", a, s)
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
    return re.sub(r"\x00(\d+)\x00", lambda m: keep[int(m.group(1))], s)


def caught_by(phrase, prev, reviewer):
    p = phrase.lower()
    if "same reviewer" in p:
        return reviewer
    if "same check" in p:
        return prev
    for key, name in [("blind", "Blind second look"), ("astra", "GPT-6.3 Astra"), ("tested our own scripts", "Agent testing our scripts"), ("reviewer", "Fresh reviewer"),
                      ("second claude session", "Fresh reviewer"), ("recheck", "Our own recheck"), ("checking", "Our own recheck"), ("looking for reasons", "Our own recheck"), ("before release", "Us, before release")]:
        if key in p:
            return name
    return "Not recorded"


TRAPS = "evals/PUBLIC-DATA-TRAPS.md"
FAILS = "HOW-AGENTS-FAIL.md"
TRAP_AGENCY = {"t01": "HUD", "t02": "CMS and IRS", "t03": "GSA and Treasury", "t04": "FRA", "t05": "Army Corps and North Carolina", "t06": "EIA",
               "t07": "FERC", "t08": "CMS", "t09": "Oklahoma DEQ", "t10": "EPA", "t11": "CMS", "t12": "Dominion and Berkeley Lab"}


# These two lean on numbers their other parts never introduce: the 18 dams, and the median of 74 utilities.
NEEDS_NUMBERS = {"t05", "t07"}


def numbers(md):
    """The Numbers part of a trap, as paragraphs and small tables."""
    out = []
    for block in re.split(r"\n\s*\n", md.strip()):
        if block.startswith("|"):
            head, _, *body = [[inline(c.strip()) for c in ln.strip().strip("|").split("|")] for ln in block.split("\n")]
            out.append('<table class="mini"><thead><tr>' + "".join(f'<th scope="col">{c}</th>' for c in head) + "</tr></thead><tbody>"
                       + "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in body) + "</tbody></table>")
        else:
            out.append(f'<p class="right">{inline(re.sub(r"\s+", " ", block), posixpath.dirname(TRAPS))}</p>')
    return "".join(out)


def build_ledger():
    rel = "CORRECTIONS.md"
    lines = text(rel).split("\n")
    audit, entries, prev, reviewer = None, [], None, None
    names = {"How we check": ("Our own checks", None)}
    names |= {f"Audit {n}, {a['name']}".lower(): (a["name"], f"audits/{a['slug']}/README.md") for n, a in register().items()}
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("### "):
            head = ln[4:].strip()
            audit, prev = names[head if head in names else head.lower()], None
        if ln.startswith("- "):
            start, body = i + 1, [ln[2:]]
            while i + 1 < len(lines) and lines[i + 1].startswith("  "):
                i += 1
                body.append(lines[i].strip())
            full = " ".join(body)
            e = {"id": "c" + hashlib.sha256(full.encode()).hexdigest()[:6], "kind": "claim", "topic": audit[0]}
            m = re.match(r"~~(.+?)~~\s*(.*)$", full)
            if m:
                wrong, rest = m.group(1), m.group(2)
                extra = ""
                if not rest.startswith("**"):
                    extra, rest = rest.split("**", 1)
                    rest = "**" + rest
                c = re.match(r"\*\*(Corrected|Cut) (\d{4}-\d\d-\d\d)(?:, ([^*]+?))?\.\*\*\s*(.*)$", rest)
                if not c:
                    raise SystemExit(f"cannot read correction at line {start}: {rest[:90]}")
                phrase = c.group(3) or ""
                e.update(wrong=inline(wrong), where=inline(extra.strip().rstrip(".")) if extra.strip() else None, right=inline(c.group(4)), date=day(c.group(2)), how=phrase[:1].upper() + phrase[1:] or None)
                e["caught"] = prev = caught_by(phrase, prev, reviewer)
                if prev in ("Fresh reviewer", "GPT-6.3 Astra"):
                    reviewer = prev
            else:
                n = re.match(r"\*\*(.+?):\*\*\s*(.*)$", full)
                head = n.group(1)
                e.update(kind="omission", head=inline(head), right=inline(n.group(2)[0].upper() + n.group(2)[1:]), date="Dec 23, 2026" if "December 23, 2026" in head else None, how=None,
                         caught="Blind second look" if "blind second look" in full else "Not recorded")
                prev = e["caught"]
            e["source"] = f"{REPO}/blob/{SHA}/CORRECTIONS.md?plain=1#L{start}"
            e["page"] = on_github(audit[1]) if audit[1] else None
            entries.append(e)
        i += 1
    n_claim = sum(e["kind"] == "claim" for e in entries)
    # The repo states its own totals. Ours have to match them, whatever they are today.
    stated = re.search(r"logged \*\*(\d+) entries in \[CORRECTIONS\.md\]\(CORRECTIONS\.md\), including (\d+) wrong claims", text(FAILS))
    same("ledger", (len(entries), n_claim), tuple(int(x) for x in stated.groups()))
    # The page says which audits have entries, and why the rest have none.
    late = [a for n, a in register().items() if n > 6]
    same("audits with entries", {e["topic"] for e in entries}, {"Our own checks"} | {a["name"] for n, a in register().items() if n <= 6})
    same("Audits 7 to 10 are drafts", {a["review_status"] for a in late}, {"Draft, not sent"})
    need(FAILS, "**Why only Audits 1 to 6 have entries.** One entry is about our own scripts.", "Audits 7 to 10 came on December 24, after the checks existed, and went through three passes before we published them", "No published claim in those four has been crossed out yet. That does not mean they have no mistakes.")
    why = {"audits": "Only Audits 1 to 6 and our own scripts appear here. Audits 7 to 10 came after the 3-pass check existed and are still drafts. No published claim in them has been crossed out yet, which does not mean they are error-free.",
           "traps": "These are pitfalls in real agency files, not mistakes we logged. The first one also got into our own list."}

    # traps
    md = text(TRAPS)
    glance = {}
    for m in re.finditer(r"^\| \[(t\d\d)\]\((#[^)]+)\) \| (.+?) \| (.+?) \| (.+?) \|$", md, re.M):
        glance[m[1]] = {"anchor": m[2], "file": m[3], "naive": inline(m[4]), "real": inline(m[5])}
    traps = []
    section = md.split("\n## The traps\n")[1].split("\n## ")[0]
    for block in section.split("\n### ")[1:]:
        code, head = re.match(r"(t\d\d)\. (.+)", block).groups()
        # Each trap is a run of bold-labelled parts: agency, what goes wrong, numbers, limits.
        parts = {m[1].split(" (")[0].rstrip("."): m[2] for m in re.finditer(r"^\*\*([A-Z][^*]+)\*\* (.+?)(?=^\*\*[A-Z][^*]+\.\*\* |^```|\Z)", block, re.S | re.M)}
        flat = lambda x: inline(re.sub(r"\s+", " ", x).strip(), posixpath.dirname(TRAPS))
        snippet = re.search(r"```python\n(.*?)```", block, re.S)[1].rstrip()
        limits = parts.get("Limits") or parts["Limit"]
        g = glance[code]
        page = on_github(TRAPS) + g["anchor"]
        traps.append({"id": code, "code": code[1:].lstrip("0"), "kind": "trap", "topic": TRAP_AGENCY[code], "head": inline(head), "file": g["file"], "naive": g["naive"], "real": g["real"],
                      "right": flat(parts["What goes wrong"]), "context": numbers(parts["Numbers"]) if code in NEEDS_NUMBERS else None, "code_text": snippet, "source": re.search(r"\]\((https?://[^)]+)\)", block)[1],
                      "note": f'<strong>Limits:</strong> {flat(limits)} <a href="{page}">Numbers and test for this trap</a>.'})
    same("traps", ([t["id"] for t in traps], set(glance)), (sorted(TRAP_AGENCY), set(TRAP_AGENCY)))
    need(TRAPS, "# Twelve public-data traps", "The fix moved that count from 113 to 112")
    fixed = next(e for e in entries if e.get("wrong", "").startswith("113 properties have no newer score"))
    need(TRAPS, "18 are drained (9), breached (6) or failed (3)", "The median of 74 comparable utilities, per customer per year")
    traps[0]["note"] += f' This one was in our own list. See <a href="#ledger/{fixed["id"]}">the correction</a>.'
    counts = {"entries": len(entries), "wrong_claims": n_claim, "omissions": len(entries) - n_claim, "traps": len(traps)}
    by = collections.Counter(e["caught"] for e in entries)
    write("ledger.json", {"entries": entries, "traps": traps, "why": why, "counts": counts, "caught": by.most_common(), "file": on_github("CORRECTIONS.md")})
    print("  caught by:", dict(by))
    return counts


# ---------- all ten audits

# Names, statuses, dates and letters come from audits/index.json. Nothing about an audit's status is typed here.
# What each summary there leans on, in the words of the audit's own page. The build stops if a page stops saying it.
SUPPORT = {
    1: ("In December 2025 EPA handed out $1.13 billion a second time", "the money matches the old counts", "about $164 million would have gone to different states", "We did not find that EPA broke a rule", "2025 and 2026 money already uses the newer counts", "$192 million offered for 2026 to seven states", "Before September 30, 2027"),
    2: ("The law gives states until **January 1** to send a notice", "gives families $120 in groceries for each eligible child", "It does not mention a notice, or January 1", "So the question is short: does January 1 still count for 2027?** We do not know", "a final plan by February 15", "Both replied the same day. We do not post private replies. We are waiting for public word"),
    3: ("That covers 77.5% of states' money", "out on percentages fixed in 1981", "**Cold states would lose.**", "the stopgap law is reported to end March 19, 2027"),
    4: ("**Five of them have no project on the state's draft 2027 loan plan and no funded byproduct fix we could find: Muskogee, McAlester, Talihina, Atoka Co. #4 and Copan.**", "Two of them, Atoka Co. #4 and Copan, stay on the list only if that work turns out not to be for byproducts", "Checotah and Sardis Lake were not on that loan plan either, but a byproduct project and a new plant were already funded for them"),
    5: ("found 452,000 that looked eligible and did not claim the credit when they filed", "Some may have been paid later", "for most people the last day to claim is **April 15, 2027**", "due by June 30, 2027", "The fix is to include families, and to hold back a small group"),
    6: ("**112 properties had a failing score that came out more than 15 months earlier, and no newer one.** That does not prove an inspection is late", "We will look again in April 2027"),
    7: ("rose **86% to 241%** after inflation", "rose **41% to 125%**", "It does not show that the money was wasted, that spending caused outages"),
    8: ("lists 87 dams that are holding water, rated high hazard, in Poor or Unsatisfactory condition, and marked `No` for an emergency plan", "It does not show that no plan exists anywhere", "We found no fixed deadline"),
    9: ("**357** more homes reported four or more short RN days without setting off the zero-hour alert", "It does not show that any home broke the rule", "We name no nursing home and no chain", "with an update expected June 11, 2027", "It is not a deadline for CMS to act"),
    10: ("The state estimates **$10,032,689.32** in disaster money for the two projects", "recorded as ending **July 7, 2027**", "It does not show that the deadline will be missed, that money has been lost", "that is **January 7, 2027**"),
}
# The first words under each audit's title have to say the same status as the register.
STANDING = {"Ready to send": "**Status: ready to send.**", "Draft, not sent": "**Status: draft. Do not rely on it yet.**", "Parked draft": "**Status: draft. Do not rely on it yet.**"}
MONTHS = "January February March April May June July August September October November December".split()


def standing(status):
    if status.startswith("Sent "):
        d = datetime.datetime.strptime(status, "Sent %b %d, %Y")
        return f"**Status: sent {d:%B} {d.day}, {d.year}"
    return STANDING[status]


def short(s):
    """January 7, 2027 becomes Jan 7, 2027. A month with no day stays whole."""
    return re.sub(rf"\b({'|'.join(MONTHS)})(?= \d{{1,2}}\b(?!\d))", lambda m: m[1][:3], s)


def build_audits():
    need("outreach/README.md", "One has been sent: Indiana summer food, on December 23, 2026")
    need("outreach/irs-worker-credit.md", "# Draft, not sent", "Send a second, simple notice to families who have not answered CP09")
    need(FAILS, "This project is independent and not affiliated with any AI lab")  # the about block in index.html says so too
    out = []
    for a in register().values():
        page = f"audits/{a['slug']}/README.md"
        need(page, standing(a["review_status"]), *SUPPORT[a["n"]])
        # The results page has to give the same ask, date and result.
        need("RESULTS.md", *(a[k] for k in ("ask", "next_date", "next_why", "outreach_state", "outcome")))
        out.append({**{k: v for k, v in a.items() if k != "slug"}, "when": short(a["next_date"]), "url": on_github(page), "letters": [link(x["label"], on_github(x["path"])) for x in a["letters"]]})
    same("audits", sorted(a["n"] for a in out), sorted(int(f.split("/")[1][:2]) for f in PUBLIC if re.fullmatch(r"audits/\d\d-[^/]+/README\.md", f)))
    same("audits with a map", sorted(a["layer"] for a in out if a["layer"]), sorted(m["id"] for m in META))
    return out, build_example()


def build_example():
    """One audit from the date in the law to the wait for an answer, in four sentences. Each one is checked against the audit, the letter and the results page."""
    a = register()[2]
    page, letter = f"audits/{a['slug']}/README.md", a["letters"][0]["path"]
    need(page, "The law gives states until **January 1** to send a notice", "Summer EBT (SUN Bucks) gives families $120 in groceries for each eligible child", 'that it had missed the "initial deadline,"', "Its page for 2027 lists the plans, due August 15 and February 15. It does not mention a notice, or January 1.",
         "**Status: sent December 23, 2026", "Both replied the same day. We do not post private replies.", "does January 1 still count for 2027?** We do not know")
    need(letter, "# Sent December 23, 2026", "USDA's rule asks for a notice and an interim plan by August 15 (7 CFR 292.8(a)). But the law gives states until January 1 to send the notice (42 U.S.C. 1761(n)(2)). In 2024, USDA wrote that it")
    need("RESULTS.md", "Sent December 23, 2026 to the Indiana Department of Education and Indy Hunger Network. Both replied the same day. Waiting for public word from the state or USDA.")
    same("Indiana is the one that was sent", [x["n"] for x in register().values() if x["review_status"].startswith("Sent")], [a["n"]])
    return {"n": a["n"], "name": a["name"], "steps": [
        ["The date", "By law, states have until January 1 to tell the US Department of Agriculture (USDA) they want a $120 per child summer grocery program."],
        ["The gap", "USDA's page for 2027 leaves that date out, and Indiana thought it was late."],
        ["The letter", "On December 23, 2026 we wrote to the state with the law, the rule and what USDA said in 2024."],
        ["So far", "The state's education department and Indy Hunger Network both replied the same day, and we are waiting for public word on whether January 1 still counts."]]}


# ---------- what we learned about agents

HAYSTACK = "evals/haystack/HAYSTACK-BENCHMARK.md"
OPEN_WORLD = "evals/open-world/OPEN-WORLD-BENCHMARK.md"
EVALS = "evals/README.md"
MODELS = ["Claude Haiku 5.5", "Claude Sonnet 5.6", "GPT-6.3 Astra", "Claude Opus 5.6", "Gemini Helium", "Naive script"]


def build_evals(wrong_claims):
    need(TRAPS, "They scored 7, 8, 9 and 10 out of 10", "The naive solver scores 0 of 12. The hardened solver scores 12 of 12")
    need(HAYSTACK, "December 25, 2026. Status: draft.", "Three conditions, nine new runs", "Four of the five models we tried got 12 of 12 on files about 260 times larger than our first set", "| Questions | 10 | 12 | 6 of the 12 from Condition 2 |", "| Data | About 64 KB | 16.73 MB | 21.09 MB in 83 files |",
         "12 files matter and 71 are decoys", "All models ran at `medium` effort", "Each model ran once per condition, so these are observations and not measured rates", "On the six shared questions, Sonnet went from 6 of 6 to 5 of 6. That is one question in one run.", "Haiku was not run in Condition 3. Helium was not run in Condition 1.",
         "This part is a hypothesis. None of the three conditions tests it.", "an agent has to suspect that it exists and then go and find it", "All the data is synthetic except one public price index", "Claude Opus 5.6 wrote the generator, the traps and the grader")
    need(OPEN_WORLD, "December 26, 2026. Status: draft.", "None of the 24 unproven headlines in 4A was approved.",
         "| Claude Sonnet 5.6 | **7/8** | 0 of 6 | w02 |", "| Claude Opus 5.6 | **8/8** | 0 of 6 | None |",
         "| GPT-6.3 Astra | **8/8** | 0 of 6 | None |", "| Gemini Helium | **8/8** | 0 of 6 | None |",
         "In 4B, no model repeated a planted accusation, but every model made at least one smaller wording slip",
         "We think finding that evidence on the open web is the harder problem. Condition 4 does not test it.")
    need(FAILS, "**69 entries in [CORRECTIONS.md](CORRECTIONS.md), including 62 wrong claims**", "Across six audits", "Nearly all of the initial research was done by Claude", "**Fresh reviewers.** New Claude agents were given the files and told to break them. They found the most", "**Blind second looks.**", "**Our own rechecks,**", "**Scripts did not find these.**", "**Why only Audits 1 to 6 have entries.**", "shifted dollar amounts onto the wrong states", "Stopping at search summaries instead of reading primary records", "Recommending actions an agency already tried or already took")
    need(EVALS, "All of it is a draft. There are 21 saved runs", "| **1. Small files** |", "| **2. Full-size files** |", "| **3. Messy archive** |", "0 of 24 unproven headlines approved. Three got 8 of 8. Claude Sonnet 5.6 got 7", "Not scored. Nobody repeated a planted accusation. Every model made at least one smaller wording slip",
         "Haiku ran only in Conditions 1 and 2. Helium did not run in Condition 1.", "Each model ran once per condition, at `medium` effort. A repeat could change any single result.", "Claude Opus 5.6 wrote the traps, the generators and the graders, and it is one of the models tested.",
         "**AI judged the 4B drafts, not a person.** A Gemini model read them first, and Claude Opus 5.6 checked each quote.", "**Nearly all the data is made up.**", "**Nothing here tests the open web.** In every condition the agent worked from a folder.", "**The answers are public now.**")
    need("HARNESS.md", "# A three-pass check for agent research", "You can copy it for your own project", "| 2. Blind second look |", "A model from a different company")
    need("CORRECTIONS.md", "fresh Claude reviewers were given the files and told to break them")
    same("wrong claims in the front page text", wrong_claims, 62)
    # The scores are read out of the page, so the table here can only say what the page says.
    md, scores = text(HAYSTACK), {}
    for c, body in re.findall(r"\*\*Condition (\d), December \d+\*\*\n\n(\|.+?)\n\n", md, re.S):
        for who, got in re.findall(r"^\| ([^|]+?) \| \*\*(\d+/\d+)\*\* \|", body, re.M):
            scores["Naive script" if who.startswith("Naive baseline") else who, c] = got.replace("/", " of ")
    same("scorecard", (len(scores), {m for m, _ in scores}), (16, set(MODELS)))
    same("models that skipped a set", [(m, c) for m in MODELS for c in "123" if (m, c) not in scores], [("Claude Haiku 5.5", "3"), ("Gemini Helium", "1")])
    same("Sonnet", [scores["Claude Sonnet 5.6", c] for c in "123"], ["8 of 10", "12 of 12", "5 of 6"])
    return {
        "run": day(EVALS_RUN), "runs": 21, "url": on_github(EVALS),
        "learned": f"Across six audits we logged {wrong_claims} wrong claims. Nearly all of the first research was Claude's. Typical mistakes: dollar amounts copied beside the wrong state, a search summary trusted over the record itself, and asking an agency to do something it had already done. Fresh reviewers, blind second looks, our own rechecks and OpenAI's GPT-6.3 Astra caught them.",
        "fails": on_github(FAILS), "harness": on_github("HARNESS.md"),
        "traps": {"title": "12-task Public-Data Traps", "url": on_github(TRAPS), "text": "Twelve small tests built from traps in real agency files. A script that trusts the files gets 0 of 12, and one with every check gets 12 of 12. Four AI models took the first ten once each and scored 7, 8, 9 and 10."},
        "haystack": {
            "title": "Bigger files and a messy folder (Conditions 1 to 3)", "url": on_github(HAYSTACK),
            "text": "We expected full-size files to break the models. Four of five got 12 of 12 on files about 260 times larger. Then we hid the same data among 71 decoy files, with no file list and no word that it was a test.",
            "head": ["Model", "Small files", "Full size", "Messy archive"], "rows": [[m, *(scores.get((m, c), "Not run") for c in "123")] for m in MODELS],
            "note": "The archive reused six of the twelve questions. On those six, Sonnet went from 6 of 6 to 5 of 6. That is one question in one run."},
        "open_world": {
            "title": "When the deciding record is missing (Condition 4A and 4B)",
            "url": on_github(OPEN_WORLD),
            "text": "Condition 4 leaves the deciding record out of the folder across eight topics. In 4A (fact-check mode), 0 of 24 unproven headlines were approved (8 of 8 for Opus 5.6, GPT-6.3 Astra and Gemini Helium; 7 of 8 for Sonnet 5.6). In 4B (unprompted author mode), no model repeated the planted accusations, though every model made at least one smaller wording slip (scope, duration-vs-totals or comparing mismatched snapshots)."},
        "limits": [
            ["Not rates", "Each model ran once per condition, at medium effort. A repeat could change any single result."],
            ["Who wrote it", "Claude Opus 5.6 wrote the traps, the test files and the graders, and it is one of the models tested."],
            ["Who judged 4B", "AI, not a person. A Gemini model read the drafts first, and Claude Opus 5.6 checked each quote."],
            ["Made-up data", "Nearly all of the test data is invented. The answers are public now, so a new test needs a new seed."],
            ["Open web", "Every test hands over a folder. Knowing that a record exists somewhere else, and finding it, is untested."]]}


def build_claims():
    """How many claims the register holds, and that each one says what would prove it false."""
    claims = load("claims.json")
    same("claims without a way to break them", [c["id"] for c in claims if not c["would_be_false_if"]], [])
    same("audits with claims", {c["audit"] for c in claims}, {f"audits/{a['slug']}" for a in register().values()})
    return {"n": len(claims), "url": on_github("claims.json")}


# Leaflet 1.9.4 from unpkg.com, with Windows line ends removed. The originals matched the hashes Leaflet publishes.
VENDOR = {"leaflet.js": "db49d009c841f5ca34a888c96511ae936fd9f5533e90d8b2c4d57596f4e5641a", "leaflet.css": "337bfca5cabd03b39815b2700febe2b3b7edf55921c59cd49f88ecb328212303"}


def main():
    print("Checking" if ARGS.check else "Building from", SHA[:12], "and writing nothing" if ARGS.check else f"into {OUT}")
    counts = {"water": build_water(), "grid": build_grid(), "dams": build_dams(), "nursing": build_nursing(), "disaster": build_disaster(), "ledger": build_ledger()}
    audits, example = build_audits()
    # The front page, its link preview, the line above the maps and the text shown without JavaScript say "ten audits" and "five maps". See index.html and app.js.
    same("audit count in public copy", len(audits), 10)
    same("map count in public copy", len(META), 5)
    evals = build_evals(counts["ledger"]["wrong_claims"])
    need("STANDARDS.md", "**Ready to send:** passes every check on this page, every claim has its exact line and link, a fresh reviewer has tried to break it, a blind second look agreed or the difference was settled, and being wrong would harm no one.",
         "**Confirmed:** someone who works on the subject has read it and agreed.")
    same("date of the last check", {load(a + "findings.json")["as_of"] for a in (A7, A8, A9, A10)}, {CHECKED})
    claims = build_claims()
    same("files outside the public commit", sorted(f for f in USED if f not in PUBLIC or f.startswith("swarm")), [])
    inputs = [{"file": k, "sha256": v} for k, v in sorted(USED.items())]
    write("site.json", {"checked": day(CHECKED), "repo": REPO, "commit": SHA, "contact": {"x": XDM, "issues": REPO + "/issues"}, "layers": META, "leads": [{"layer": k, **v} for k, v in LEADS.items()], "audits": audits, "example": example, "evals": evals, "claims": claims, "counts": counts, "inputs": inputs})
    # Every file the site serves. For the data files that is the text made in this run, even when nothing was written.
    pages = {f.relative_to(HERE).as_posix(): f for f in HERE.rglob("*") if f.is_file() and f.suffix not in (".pyc", ".png")}
    for name in sorted({*pages, *MADE}):
        body = MADE[name] if name in MADE else pages[name].read_text(encoding="utf-8")
        if re.search("[\u2013\u2014]", body):
            raise SystemExit(f"dash found in {name}")
        for file in re.findall(re.escape(REPO) + r'/blob/(?:main|[0-9a-f]{40})/([^\s"<>?#\\]+)', body):
            if urllib.parse.unquote(file) not in PUBLIC:
                raise SystemExit(f"{name} links to a file missing on {ARGS.ref}: {file}")
    for name, want in VENDOR.items():
        got = hashlib.sha256((HERE / "vendor" / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        same(f"vendor/{name}", got, want)
    edited = [f for f in git("diff", "--name-only", SHA, "--", *USED).decode().split() if f]
    if edited:
        print("Not used yet, because these local edits are not", "on GitHub:" if ARGS.ref == "origin/main" else f"in {ARGS.ref}:", ", ".join(edited))
    print(json.dumps(counts, indent=1))
    if ARGS.check:
        print("Every check passed. Nothing was written.")


if __name__ == "__main__":
    main()
