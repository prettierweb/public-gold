"""Compile the Public Gold explorer data from the audits, tables and ledger in this repo.

    python docs/build_site_data.py

Reads every audit file from the newest public commit (origin/main), not from the working folder,
so the site can only say what is already on GitHub. Push an audit change first, then rebuild.
Writes only to ./data next to this file. base.json has to be there, from build_basemap.py.
Needs Python 3.10 or newer and a git clone of the repo. No other packages.
Every number typed into a sentence below is checked against its source file with
need(), so the build stops if a source changes and the sentence goes stale.
"""
import collections
import csv
import datetime
import decimal
import hashlib
import html
import io
import json
import pathlib
import posixpath
import re
import subprocess
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
OUT = HERE / "data"
REPO = "https://github.com/prettierweb/public-gold"
CHECKED = "2026-12-24"  # the day the audits were last checked against their sources
USED = {}
META = []


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout


SHA = git("rev-parse", "origin/main").decode().strip()
PUBLIC = set(git("ls-tree", "-r", "--name-only", SHA).decode("utf-8").splitlines())


# ---------- helpers

def text(rel):
    body = git("show", f"{SHA}:{rel}")
    USED[rel] = hashlib.sha256(body).hexdigest()
    return body.decode("utf-8")


def load(rel):
    return json.loads(text(rel))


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
    OUT.mkdir(exist_ok=True)
    if "legend" in obj:
        META.append({k: obj[k] for k in ("id", "title", "status", "checks")})
    body = json.dumps(clean(obj), ensure_ascii=False, separators=(",", ":"))
    if re.search("[\u2013\u2014]", body):
        raise SystemExit(f"dash left in {name}")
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


def quarter(s):
    return f"Q{s[-1]} {s[:4]}" if s else None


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
FUND_STATUS = {"gap": "Unfunded gap", "conditional": "Conditional", "funded": "Already funded"}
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
         "but not where they stand today", "The state calls it a [byproduct project]", "new plant announced August 4, 2026", "Washington Co. RWD #7 has no public location", "from January 2024 through June 2026", "Points sit inside service areas")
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
        "id": "water", "title": "Oklahoma water", "status": "Draft, not sent",
        "checks": ["Claude Opus 5.6", "Blind second look by a fresh Claude Opus 5.6. Same answer for all seven suppliers", "GPT-6.3 Astra, told to break it. Same answer, with two funding questions still open"],
        "headline": "5 Oklahoma suppliers, no funded byproduct fix found", "focus": "OK",
        "brief": [
            ["The gap", "Nationwide, 46% of towns repeatedly break disinfection byproduct limits when their water supplier does too. When it does not, 1.6% do. Of the 22 systems buying from these five, 19 have a violation since 2024."],
            ["Proposed next step", "Settle two open funding scopes, Atoka Co. #4 and Copan. Then ask the Oklahoma Department of Environmental Quality (DEQ) to review the suppliers with their buyers before its next loan plan opens for comment, likely May or June 2027."]],
        "legend": [
            {"cls": ["gap"], "label": "Supplier, unfunded gap", "n": cnt["gap"]}, {"cls": ["conditional"], "label": "Supplier, conditional", "n": cnt["conditional"]},
            {"cls": ["buyer"], "label": "Buyer, violation since 2024", "n": cnt["buyer"]}, {"cls": ["quiet"], "label": "Buyer, none since 2024", "n": cnt["quiet"]},
            {"cls": ["funded", "fbuyer", "fquiet"], "label": "Already funded: 2 suppliers, 7 buyers", "n": cnt["funded"] + cnt["fbuyer"] + cnt["fquiet"]}],
        "startHidden": ["funded", "fbuyer", "fquiet"],
        "key": "Lines show who buys from whom, not pipe routes.",
        "count": "water systems",
        "actions": [link("Audit 4, draft", on_github(A4 + "README.md")), link("Letter, not sent", on_github(WATER_ASK))],
        "notes": [
            ["Status", "Three AI checks agree on the five. No outside expert has checked them."],
            ["Conditional", "Atoka Co. #4 stays only if its March 2026 plant bid is not byproduct work. Copan stays only if its $1,100,000 grant is not. Both are open."],
            ["Already funded", "Checotah has a byproduct project and Sardis Lake a new plant. Funded does not mean finished, or that it worked."],
            ["Byproducts", "Chemicals that form when chlorine reacts with natural material in water. EPA limits them because of long-term health risk."],
            ["Map", "Points sit inside a service area, not at a plant. Washington Co. RWD #7 buys from Copan but has no public location, so it is counted and not drawn."],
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
STATES = {code: v["name"] for code, v in json.loads((OUT / "base.json").read_text(encoding="utf-8"))["states"].items()}
GRID_NOTES = {
    "PG&E": ["More minutes is not always worse. PG&E uses fast safety settings that cut power within a tenth of a second when something hits a line. The state regulator says PG&E reports that they reduced wildfire ignitions, and that they also increased the frequency and duration of outages. We cannot say how much of the increase they explain.",
             "The rate case is A.25-05-009. The regulator's case page expects a proposed decision in the second quarter of 2027. The public gets 30 days to comment once it is out. Exact dates are unknown."],
    "PNM": ["The number of interruptions per customer rose about 6%, far less than the minutes."],
    "AES Indiana": ["It has improved lately. Minutes peaked at about 112 in 2022 and were down to 76 in 2025."],
    "Entergy Texas": ["We found no 2027 public comment window that we could prove. That does not mean there is none."],
    "Entergy Mississippi": ["Minutes ended at 410 in 2025, its highest year here. We found no 2027 public comment window that we could prove."],
    "Nevada Power": ["Low base. It started near 37 minutes, and its later average is still under an hour."],
    "Portland General Electric": ["A decision is expected in June 2027."],
    "ComEd": ["It started from the highest additions of the eight, so earlier work may still be paying off. It is not a model to copy from this comparison."],
}
# One line of context and one docket line for the click panel. The longer notes stay folded.
GRID_CONTEXT = {
    "PG&E": "Fast wildfire safety settings also add outages, the state says", "PNM": "Outage minutes rose far more than the number of outages",
    "AES Indiana": "Better lately: 112 minutes in 2022, 76 in 2025", "Entergy Mississippi": "2025 was its worst year here, at 410 minutes",
    "Nevada Power": "Low base. Still under an hour a year", "ComEd": "Started from the highest additions of the eight"}
OR_DATE = ["UE 473: Feb 15, 2027", "or_ue473_notice", "Cutoff to be included in staff's rebuttal testimony. Later comments are still accepted."]
NM_DATE = ["26-0000205: Mar 12, 2027", "nm_procedural_order", "Deadline to intervene as a formal party. Written public comments have no fixed cutoff through the May 10-21 hearing."]
GRID_DOCKET = {
    "PG&E": ["A.25-05-009", "ca_rate_case_page", "Exact 2027 dates are unknown."], "PNM": NM_DATE, "Portland General Electric": OR_DATE,
    "Entergy Texas": ["No 2027 comment window found", None, None], "Entergy Mississippi": ["No 2027 comment window found", None, None]}
NO_CAUSE = "Does not prove causation or waste."
COMED = ("On July 17, 2020 the US Department of Justice announced a deferred prosecution agreement. ComEd admitted conduct in a bribery investigation and agreed to pay $200 million. "
         "It met the terms, and the charge was dismissed in 2023.")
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
         "These are eight chosen examples, not a national trend", "in 2025 dollars", "leaving out \"major event days,\"", "Ordinary bad weather still counts")
    geo = load(A7 + "utility_grid_data.geojson")
    table = {r["utility"]: r for r in rows("data/clean/grid_utilities.csv")}
    found = load(A7 + "findings.json")
    urls = {q["id"]: q["url"] for q in found["quotes"]}
    exact = {u["name"]: u for u in found["utilities"]}  # the eight named utilities, unrounded
    group = found["comparison_group"]
    same("comparison group", (group["utilities_with_enough_years"], group["pass_every_check"], group["of_the_74_more_minutes"], group["of_the_74_fewer_minutes"]), (103, 74, 43, 31))
    cases = found["dockets"]
    same("NM dates", (cases["26-0000205"]["intervene_by"], cases["26-0000205"]["comment_cutoff"]), ("2027-03-12", None))
    same("OR date", cases["UE 473"]["staff_rebuttal_receive_by"], "2027-02-15")
    pnm = exact["Public Service Company of New Mexico"]
    same("PNM minutes against frequency", pnm["minutes_change_pct"] > 40 and pnm["interruptions_change_pct"] < 6, True)
    s = lambda i: link(GRID_LABEL[i], urls[i])
    need(OR_ASK, "February 15, 2027", "identify the distribution projects in this request that it expects to reduce outages")
    need(NM_ASK, "**March 12, 2027:** deadline to ask to become a party", "no fixed cutoff", "explain which investments in this rate request would shorten the time")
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
                facts.append(["Context", GRID_CONTEXT[key]])
            if key in GRID_DOCKET:
                t, i, why = GRID_DOCKET[key]
                facts.append(["2027 rate case", t, urls[i] if i else None, why])
            notes = [*GRID_NOTES[key], f"With economy-wide prices instead of consumer prices, additions are {pct(gdp * 100)}."]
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
    counts = {"utilities": 103, "all_passes_agree": 7, "outlier": 1, "other": cnt["other"], "set_aside": cnt["aside"]}
    write("grid.json", {
        "id": "grid", "title": "Power grid", "status": "Draft, not sent",
        "checks": ["Claude Opus 5.6, all 103 utilities", "Targeted repeat check by Claude Opus 5.6, not a blind look. It was given the eight names, so it is not a separate discovery. Agreed on all eight", "GPT-6.3 Astra, told to break it. Agreed on all eight"],
        "headline": "At 7 utilities, grid plant additions and annual outage minutes both rose",
        "brief": [
            ["The gap", "Between 2013-16 and 2022-25, yearly additions per customer rose 86% to 241% after inflation, and annual outage minutes rose 41% to 125%.", NO_CAUSE],
            ["What is measured", "Additions are the value of local equipment added to plant in service, not cash bills. Annual outage minutes outside major events can rise from more frequent outages, longer outages, or both."],
            ["Proposed next step", "Ask state regulators which projects should cut outages, by how much and by when."]],
        "dates": [["Oregon Public Utility Commission (PUC)", OR_DATE[0], urls[OR_DATE[1]], OR_DATE[2]], ["New Mexico Public Regulation Commission (PRC)", NM_DATE[0], urls[NM_DATE[1]], NM_DATE[2]]],
        "regions": {"kind": "state", "jump": "Utilities in", "one": "utility", "many": "utilities"},
        "legend": [{"cls": ["held"], "label": "State with one of the 7", "n": 7}, {"cls": ["outlier"], "label": "Illinois, ComEd: additions flat, minutes fell", "n": 1},
                   {"cls": ["other"], "label": "Other utilities, first pass only", "n": cnt["other"]}, {"cls": ["aside"], "label": "Not comparable", "n": cnt["aside"]}],
        "key": "Shading marks the whole state, not a service area. Select any state for its utilities.",
        "count": "utilities", "startHidden": ["other", "aside"],
        "actions": [link("Audit 7, draft", on_github(AUDIT7)), link("Oregon comment, not sent", on_github(OR_ASK)), link("New Mexico comment, not sent", on_github(NM_ASK))],
        "notes": [
            ["Status", "Three AI checks agree on all eight. The second was given their names, so it is a targeted repeat, not a separate discovery. No outside expert has checked it."],
            ["Not a trend", "These were picked because they stand out. Among 74 comparable utilities, minutes rose at 43 and fell at 31."],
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
    base = json.loads((OUT / "base.json").read_text(encoding="utf-8"))
    code = {v["name"]: k for k, v in base["states"].items()}
    same("dam counts", (found["counts"]["national"], found["counts"]["north_carolina"], found["counts"]["meets_screen"]), (626, 120, 87))
    same("dam groups", dict(collections.Counter(r["group"] for r in table.values())), found["counts"]["groups"])
    need(AUDIT8, "We left out dam names too", "killing people or doing serious damage", "does not say how likely a failure is", "drained dams still need one", "We found no fixed deadline", "The federal ID is enough to find the public record", "OpenAI's GPT-6.3 Astra, told to break it",
         "same 120, same 87", "the state has not confirmed it", "`No` may mean \"not logged.\"", "Leaving a dam out of the 87 does not mean it needs no plan", "one West Virginia dam (WV04117) with no coordinates", "The other 506 say so",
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
        "id": "dams", "title": "NC high-hazard dams", "status": "Draft, not sent",
        "checks": ["Claude Opus 5.6, all 120 in North Carolina", "Blind second look by a fresh Claude Opus 5.6. Same 87", "GPT-6.3 Astra, told to break it. Same 87"],
        "headline": "87 NC dams where the state inventory lists No emergency plan", "focus": "NC",
        "funnel": ["626 federal records", "120 in North Carolina", "87 meet all checks"],
        "brief": [
            ["The gap", f"State inventory lists No for these 87, in {counties} counties. All are high hazard, rated Poor or Unsatisfactory, state regulated and holding water.", MAY_EXIST],
            ["Proposed next step", "Ask the North Carolina Department of Environmental Quality (DEQ) what No means for these 87, and which ones still need a plan."]],
        "caveat": OWNERS, "recordLinks": shared,
        "regions": {"kind": "county", "jump": "Dams in", "one": "dam", "many": "dams"},
        "legend": [{"cls": ["listed_no"], "label": "Meets all checks, by county", "n": cnt["listed_no"]}, {"cls": ["gone"], "label": "Set aside: drained, breached or failed", "n": cnt["gone"]},
                   {"cls": ["aside"], "label": "Set aside: other reasons", "n": cnt["aside"]},
                   {"cls": ["fed_only"], "label": "Other states, not checked", "n": cnt["fed_only"]}],
        "startHidden": ["gone", "aside", "fed_only"],
        "scale": [[1, "1 dam"], [2, "2 or 3"], [4, "4 or more"]],
        "key": "Counts by county. No dam locations are shown.",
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
    names = {"How we check": ("Our own checks", None), "Audit 1, lead pipes": ("Lead pipes", "audits/01-lead-pipes/README.md"), "Audit 2, summer food": ("Summer food", "audits/02-food/README.md"),
             "Audit 3, heating help": ("Heating help", "audits/03-heat/README.md"), "Audit 4, upstream water": ("Upstream water", "audits/04-upstream-water/README.md"),
             "Audit 5, worker credit": ("Worker credit", "audits/05-worker-credit/README.md"), "Audit 6, failing apartments": ("Failing apartments", "audits/06-failing-apartments/README.md")}
    i = 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("### "):
            audit, prev = names[ln[4:].strip()], None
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
    stated = re.search(r"logged \*\*(\d+) entries in \[CORRECTIONS\.md\]\(CORRECTIONS\.md\), including (\d+) wrong claims", text("HOW-AGENTS-FAIL.md"))
    same("ledger", (len(entries), n_claim), tuple(int(x) for x in stated.groups()))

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
    write("ledger.json", {"entries": entries, "traps": traps, "counts": counts, "caught": by.most_common(), "file": on_github("CORRECTIONS.md")})
    print("  caught by:", dict(by))
    return counts


# ---------- all ten audits

# number, name, folder, status, group, what the records show, next step and date, letter, map layer
AUDITS = [
    (2, "Indiana summer food aid", "02-food", "Sent Dec 23, 2026", "active", "The law gives states until January 1 to join the $120 per child summer grocery program. The US Department of Agriculture's 2027 page leaves that date out.",
     "Dec 28, 2026: look for a public update. Jan 1, 2027: the date in the law.", "outreach/indiana-summer-food.md", None),
    (5, "IRS worker credit", "05-worker-credit", "Ready to send", "active", "The IRS counted 452,000 returns for 2022 that looked eligible for the Earned Income Tax Credit and did not claim it when filed.",
     "Apr 15, 2027: last day to claim 2023.", "outreach/irs-worker-credit.md", None),
    (4, "Oklahoma water", "04-upstream-water", "Draft, not sent", "active", "Five water suppliers have no funded byproduct fix we could find. Two of the five are conditional.",
     "May or June 2027: likely comment window.", WATER_ASK, "water"),
    (7, "Power grid", "07-power-grid", "Draft, not sent", "active", "At seven utilities, grid plant additions and annual outage minutes both rose. This does not prove causation or waste.",
     "Feb 15, 2027: Oregon staff testimony cutoff. Mar 12, 2027: New Mexico deadline to become a party.", OR_ASK, "grid"),
    (8, "North Carolina high-hazard dams", "08-nc-high-hazard-dams", "Draft, not sent", "active", "The state inventory lists No emergency plan for 87 high-hazard dams. A plan may exist that was not logged.",
     "No fixed deadline found.", NC_ASK, "dams"),
    (9, "Nursing home nurse hours", "09-nursing-home-rn-blind-spot", "Draft, not sent", "active", "357 more homes reported four or more short nurse days that a federal alert does not count. We name no homes.",
     "Jun 11, 2027: the inspector general expects an update.", "outreach/cms-nursing-home-rn-alert.md", None),
    (10, "Plattsmouth, Nebraska flood money", "10-nebraska-disaster-match", "Draft, not sent", "active", "About $10 million in disaster money waits for a federal closeout. The grant is recorded as ending July 7, 2027.",
     "Jan 7, 2027: agreements may expire, if the 2023 manual still applies. Jul 7, 2027: recorded end.", "outreach/nebraska-ded-plattsmouth.md", None),
    (6, "Failing apartments", "06-failing-apartments", "Parked draft", "parked", "112 federally assisted properties had a failing score more than 15 months old and no newer one.",
     "No date set.", "outreach/hud-failed-inspections.md", None),
    (1, "Lead pipe money", "01-lead-pipes", "Parked draft", "parked", "$1.13 billion handed out a second time in December 2025 followed old pipe counts. Newer counts would have moved about $164 million.",
     "Sep 30, 2027: whether seven states decline 2026 money.", "outreach/epa-lead-pipes.md", None),
    (3, "Heating help", "03-heat", "Parked draft", "parked", "77.5% of states' 2026 federal energy aid still follows percentages from 1981.",
     "No date set.", "outreach/congress-heating-help.md", None),
]


def build_audits():
    need("README.md", "| **Sent Dec 23** |", "| **Ready to send** |", "**Dec 28, 2026** (check public update) / **Jan 1, 2027**", "**Apr 15, 2027** (2023 claim deadline)", "**May or June 2027** (public comment window)", "**June 11, 2027** (the inspector general expects an update from CMS)",
         "**Jan 7, 2027** (agreements may expire, if the 2023 manual still applies) / **Jul 7, 2027** (recorded end of the grant)", "357 more homes reported four or more days that were too short", "We name no homes",
         "112 properties have a failing score older than 15 months with no newer one", "whether seven states decline 2026 funds before September 30, 2027", "77.5% of states' FY2026 energy aid still follows 1981 percentages", "$1.13 billion in December 2025 reallotments followed older pipe counts (about $164 million shifted)")
    need("outreach/README.md", "One has been sent: summer food, on December 23, 2026")
    need("audits/02-food/README.md", "**Status: ready to send, not confirmed.**")
    need("audits/05-worker-credit/README.md", "**Status: ready to send.**", "found 452,000 that looked eligible and did not claim the credit when they filed")
    need("audits/10-nebraska-disaster-match/README.md", "$10,032,689.32", "recorded as ending **July 7, 2027**")
    out = []
    for n, name, folder, status, group, found, then, letter, layer in AUDITS:
        page = f"audits/{folder}/README.md"
        if "Draft" in status or "draft" in status:
            need(page, "**Status: draft. Do not rely on it yet.**")
        out.append({"n": n, "name": name, "status": status, "group": group, "found": found, "next": then, "url": on_github(page), "letter": on_github(letter), "layer": layer})
    same("audits", sorted(a["n"] for a in out), sorted(int(f.split("/")[1][:2]) for f in PUBLIC if re.fullmatch(r"audits/\d\d-[^/]+/README\.md", f)))
    need(TRAPS, "They scored 7, 8, 9 and 10 out of 10", "The naive solver scores 0 of 12. The hardened solver scores 12 of 12")
    evals = {"title": "12-task Public-Data Traps Eval Suite", "status": "Draft", "url": on_github(TRAPS),
             "text": "Twelve small tests built from traps in real agency files. A script that trusts the files gets 0 of 12, and one with every check gets 12 of 12. Four AI models took the first ten once each and scored 7, 8, 9 and 10."}
    return out, evals


# Leaflet 1.9.4 from unpkg.com, with Windows line ends removed. The originals matched the hashes Leaflet publishes.
VENDOR = {"leaflet.js": "db49d009c841f5ca34a888c96511ae936fd9f5533e90d8b2c4d57596f4e5641a", "leaflet.css": "337bfca5cabd03b39815b2700febe2b3b7edf55921c59cd49f88ecb328212303"}


def main():
    print("Building from", SHA[:12], "into", OUT)
    counts = {"water": build_water(), "grid": build_grid(), "dams": build_dams(), "ledger": build_ledger()}
    audits, evals = build_audits()
    need("STANDARDS.md", "**Ready to send:** passes every check on this page, every claim has its exact line and link, a fresh reviewer has tried to break it, a blind second look agreed or the difference was settled, and being wrong would harm no one.",
         "**Confirmed:** someone who works on the subject has read it and agreed.")
    same("date of the last check", load(A8 + "findings.json")["as_of"], CHECKED)
    same("files outside the public commit", sorted(f for f in USED if f not in PUBLIC or f.startswith("swarm")), [])
    inputs = [{"file": k, "sha256": v} for k, v in sorted(USED.items())]
    write("site.json", {"checked": day(CHECKED), "repo": REPO, "commit": SHA, "layers": META, "audits": audits, "evals": evals, "counts": counts, "inputs": inputs})
    for f in sorted(HERE.rglob("*")):
        if not f.is_file() or f.suffix in (".pyc", ".png"):
            continue
        body = f.read_text(encoding="utf-8")
        name = f.relative_to(HERE).as_posix()
        if re.search("[\u2013\u2014]", body):
            raise SystemExit(f"dash found in {name}")
        for file in re.findall(re.escape(REPO) + r'/blob/(?:main|[0-9a-f]{40})/([^\s"<>?#\\]+)', body):
            if urllib.parse.unquote(file) not in PUBLIC:
                raise SystemExit(f"{name} links to a file missing on origin/main: {file}")
    for name, want in VENDOR.items():
        got = hashlib.sha256((HERE / "vendor" / name).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        same(f"vendor/{name}", got, want)
    edited = [f for f in git("diff", "--name-only", SHA, "--", *USED).decode().split() if f]
    if edited:
        print("Not used yet, because these local edits are not on GitHub:", ", ".join(edited))
    print(json.dumps(counts, indent=1))


if __name__ == "__main__":
    main()
