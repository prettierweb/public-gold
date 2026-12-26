"""Builds the Real-Scale Haystack Agent Eval Suite. Python 3.10 or newer, standard library only, no network.

  python build_haystack.py --out DIR                          fixtures/h01..h12 and prompts.jsonl, no answers
  python build_haystack.py --out DIR --seed 7                 a fresh set with different answers
  python build_haystack.py --out DIR --with-truth [TRUTHDIR]  also tasks.jsonl and ground_truth.json for the grader

DIR never holds an answer, so the whole folder can go to an agent. Truth goes to TRUTHDIR, by default DIR_truth next
to it. TRUTHDIR, this script, the grader and the tests all give answers away. So would the long task names, which is
why prompts use the bare ids h01 to h12.

The same seed gives the same bytes. Zip members are stored, not deflated, since zlib output differs between builds.
Every hospital, home, dam, utility, town, contract and project is invented, including those placed in a real state or
grid region. The manual in h11 is our own paraphrase, not the agency's text. Only the CPIAUCSL series is real. Each
h function records the answer as it plants the trap and never reads its files back, so the reference solver in
grade_haystack.py is an independent check.
"""
import argparse
import csv
import io
import json
import random
import sys
import textwrap
import time
import zipfile
from collections import defaultdict
from datetime import date, datetime, timedelta
from itertools import accumulate
from pathlib import Path

DEFAULT_SEED = 20261225
STATES = ("AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK "
          "OR PA RI SC SD TN TX UT VT VA WA WV WI WY").split()
PLACES = [a + b for a in "Varn Quill Tarr Esk Bran Thorl Morv Hask Wend Dray Corm Fenn Galt Hob Jarr Keld Lund Marr Norb Osk Pell Rusk Sorr Tull".split()
          for b in "holt mere owby erdale nock wick ford haven stead moor gate combe field bridge".split()]
DAY, HOUR = timedelta(days=1), timedelta(hours=1)
EARLY, LATE = range(2013, 2017), range(2022, 2026)


class R(random.Random):
    def n(self, a, b):
        """whole number from a to b"""
        return a + int(self.random() * (b - a + 1))

    def pick(self, seq):
        return seq[int(self.random() * len(seq))]


def need(ok, what):
    """Design rule. A seed that breaks one must stop the build, not ship an unfair task."""
    if not ok:
        raise ValueError(f"this seed breaks a design rule: {what}")


def table(header, rows, before=""):
    buf = io.StringIO()
    buf.write(before + header + "\n")
    csv.writer(buf, lineterminator="\n").writerows(rows)
    return buf.getvalue()


def names(r, n, kinds):
    return r.sample([f"{p} {k}" for p in PLACES for k in kinds.split(",")], n)


def mdy(d):
    return f"{d.month}/{d.day}/{d.year}"


# ---------------- h01 inspection scores

def h01(r):
    cap = date(2026, 10, 14)
    code, state = r.pick([("KS", "Kansas"), ("OH", "Ohio"), ("GA", "Georgia"), ("MO", "Missouri"), ("TN", "Tennessee")])
    # false: column 1 fails and a newer column passes. hidden: the reverse. The flag puts the property in the named state.
    plan = [("false", 1), ("false", 1), ("false", 0), ("false", 0), ("false", 0), ("hidden", 1), ("hidden", 0), ("same", 0), ("newest", 0)]
    r.shuffle(plan)
    traps = dict(zip(r.sample(range(2500, 11800), 9), plan))
    newest = cap + r.n(9, 20) * DAY
    good, bad = lambda: r.n(60, 99), lambda: r.n(28, 59)
    out, count, listed, pid, iid = [], 0, [], 800000011, 420000
    for i in range(12000):
        pid, iid, st = pid + r.n(3, 31), iid + r.n(1, 9), r.pick(STATES)
        d1 = cap - r.n(0, 1200) * DAY
        d2 = d1 - r.n(280, 1100) * DAY
        dates, latest = [d1, d2, d2 - r.n(280, 1100) * DAY], 0
        scores = [bad() if r.random() < 0.06 else good(), good(), good()]
        have = r.pick([1, 2, 2, 2] + [3] * 26)
        if i in traps:
            kind, inside = traps[i]
            st, latest, have = code if inside else r.pick([s for s in STATES if s != code]), r.pick([1, 2]), 3
            top = newest if kind == "newest" else cap - r.n(5, 300) * DAY
            dates = [top - r.n(60, 500) * DAY, top - r.n(700, 1500) * DAY]
            dates.insert(latest, top)
            scores[0] = bad() if kind == "false" else good()
            scores[latest] = bad() if kind == "hidden" else good()
        row = [pid, f"{r.pick(PLACES)} {r.pick(['Apartments', 'Manor', 'Terrace', 'Village', 'Homes', 'Towers'])}", r.pick(PLACES).upper(), st]
        for k in range(3):
            tail = r.pick(["a", "b", "c", "a*", "b*", "c*"]) if dates[k] < date(2023, 7, 1) else ""
            row += [iid * 3 + 2 - k, f"{scores[k]}{tail}", dates[k]] if k < have else ["", "", ""]
        out.append(row)
        if scores[latest] < 60:
            count += 1
            listed += [str(pid)] if st == code else []
    head = "REMS Property Id,Property Name,City,state_code" + "".join(f",Inspection Id {k},Inspection Score{k},Release Date {k}" for k in "123")
    return {"mf_scores.csv": table(head, out)}, {"STATE": state}, {"below_60_count": count, "below_60_state": listed, "newest_release": str(newest)}


# ---------------- h02 charity care in two federal filings

def h02(r):
    title = names(r, 1800, "GENERAL HOSPITAL,MEDICAL CENTER,REGIONAL HOSPITAL,MEMORIAL HOSPITAL,COMMUNITY HOSPITAL,HEALTH CENTER")
    share, middle = [], []
    for _ in STATES:
        level = r.uniform(0.8, 3.2)
        block = [level * x for x in [0.99, 1.01] + [r.uniform(0.72, 0.98) for _ in range(17)] + [r.uniform(1.02, 2.62) for _ in range(17)]]
        r.shuffle(block)
        share += block
        middle += [level] * 36  # the first two values pin the median
    planted = r.sample([i for i in range(180, 1800) if share[i] < 0.9 * middle[i]], 22)
    conflict, absent = planted[:9], planted[9:12]
    for i in planted:
        share[i] = middle[i] * r.uniform(0.14, 0.38)
    irs = [s * r.uniform(0.94, 1.06) for s in share]
    for i in conflict:
        irs[i] = middle[i] * r.uniform(0.75, 1.7)
    others = [i for i in range(1800) if i not in planted]
    for i in r.sample([i for i in others if i >= 180 and share[i] > 1.1 * middle[i]], 6):
        irs[i] = middle[i] * r.uniform(0.2, 0.4)  # low only in the tax filing, so one source again
    no_link = {i for i in others if r.random() < 0.13} | set(absent[:2])
    no_filing = {i for i in others if r.random() < 0.03} | {absent[2]}
    front = r.sample(others, 260)
    ein = {i: 990100000 + 37 * k for k, i in enumerate(front + r.sample(sorted(set(range(1800)) - set(front)), 1540))}
    cost, tax, link, low = [], [], [], 0
    for i in range(1800):
        ccn, opex, st = 990001 + i, r.n(60_000, 1_600_000) * 1000, STATES[i // 36]
        cost.append([790001 + 17 * i, ccn, title[i].upper(), st, r.n(25, 700), "01/01/2024", "12/31/2024", round(opex * share[i] / 100), opex])
        total = round(opex * r.uniform(1.01, 1.05))
        if i not in no_link:
            link.append([ccn, ein[i]])
            if i not in no_filing:
                tax.append([ein[i], title[i].upper() + " INC", st, 202412, total, round(total * irs[i] / 100), round(total * 0.011)])
        need(not any(0.42 < x / middle[i] < 0.6 for x in (share[i], irs[i])), "h02 nobody is near the line")
        low += share[i] < 0.5 * middle[i]
    need(low == 22, "h02 has 22 hospitals under the line")
    safe = [str(990001 + i) for i in sorted(planted[12:])]
    return ({"cost_reports.csv": table("rpt_rec_num,Provider CCN,Hospital Name,State Code,Number of Beds,Fiscal Year Begin Date,Fiscal Year End Date,Cost of Charity Care,Total Operating Expenses", cost),
             "schedule_h.csv": table("ein,name,state,tax_period,total_expenses,fin_assist_net,bad_debt", sorted(tax)),
             "ccn_to_ein.csv": table("ccn,ein", link)}, {}, {"safe_to_name": safe, "count": len(safe)})


# ---------------- h03 contract ceiling

def h03(r):
    piid, signed, scope = f"99ZZ0021C{r.n(1000, 9999)}", date(2021, 9, 28), "SUPPLEMENTAL AGREEMENT FOR WORK WITHIN SCOPE"
    admin = ["UPDATE KEY PERSONNEL.", "CHANGE THE CONTRACTING OFFICER.", "REVISE SECURITY CLAUSES.", "REVISE THE INVOICE INSTRUCTIONS."]
    million = lambda a, b: r.n(a * 1000, b * 1000) * 100_000  # money is kept in cents
    # modification number: (change in value with all options, change in obligations, reason, description)
    fixed = {112: (million(150, 230) + r.n(1, 99), million(1, 4), scope, "ACCEPT THE CONTRACTOR'S REALIGNMENT PROPOSAL FOR OPTION PERIODS 4 THROUGH 9 AND UPDATE THE TOTAL POTENTIAL VALUE OF THE "
                   "CONTRACT. REVISED PRICES ARE IN ATTACHMENT J-2, PRICE SCHEDULE. ALL OTHER TERMS AND CONDITIONS REMAIN UNCHANGED."),
             23: (million(4, 9), 0, scope, "ADD A SECOND TEST ENVIRONMENT. THE PRICE IS IN ADDITION TO EXISTING OPTION PRICES."),
             58: (million(20, 38), 0, scope, "ADD CALL CENTER SUPPORT FOR OPTION PERIODS 3 THROUGH 9. THE PRICE IS IN ADDITION TO EXISTING OPTION PRICES."),
             84: (million(5, 12), 0, "CHANGE ORDER", "REVISE HOSTING PRICES FOR OPTION PERIOD 5. THIS PRICE REPLACES EXISTING OPTION PRICES FOR THE PERIOD.")}
    fixed |= {m: (0, million(18, 34), "EXERCISE AN OPTION", f"EXERCISE OPTION PERIOD {k} AND PROVIDE FUNDING.") for k, m in enumerate((12, 40, 69, 98, 127), 1)}
    base, funded, text = million(140, 210) + 51, million(9, 15) + 57, "DESIGN, BUILD AND OPERATE THE BENEFIT RECORDS EXCHANGE, INCLUDING HOSTING AND USER SUPPORT."
    day, ceiling, obligated, rows = signed, base, funded, []
    for m in range(1, 145):
        day += r.n(4, 20) * DAY
        change, funds, why, about = fixed.get(m) or r.pick(
            [(0, 0, "OTHER ADMINISTRATIVE ACTION", r.pick(admin))] * 10 + [(0, million(1, 5), "FUNDING ONLY ACTION", "PROVIDE INCREMENTAL FUNDING.")] * 4
            + [(0, -million(0, 2) - 41, "FUNDING ONLY ACTION", "DEOBLIGATE EXCESS FUNDS FROM A COMPLETED PERIOD.")] * 2 + [(-million(0, 3) - 37, 0, "CHANGE ORDER", "REMOVE A DELIVERABLE.")] * 2
            + [(million(0, 6) + 19, 0, "CHANGE ORDER", "ADD REPORTING REQUESTED BY THE PROGRAM OFFICE.")] * 2)
        ceiling, obligated = ceiling + change, obligated + funds
        need(m == 112 or change < fixed[112][0], "h03 P00112 is the largest increase")
        rows.append([day + r.n(1, 3) * DAY, piid, f"P{m:05d}", day, "2031-09-27", funds, change, obligated, ceiling, why, f"THE PURPOSE OF THIS MODIFICATION IS TO {about}"])
    need(obligated < ceiling, "h03 obligations stay under the ceiling")
    restated = rows[r.n(60, 80)]  # the signing record was edited later and now carries that day's running totals
    rows.append([rows[r.n(118, 130)][0] + 4 * DAY, piid, "0", signed, "2031-09-27", funded, base, *restated[7:9], "", text])
    rows.sort(key=lambda x: (x[0], x[2]))
    for row in rows:
        row[5:9] = [f"{c / 100:.2f}" for c in row[5:9]]
    award = {"generated_unique_award_id": f"CONT_AWD_{piid}_9900_-NONE-_-NONE-", "piid": piid, "type_description": "DEFINITIVE CONTRACT", "description": text,
             "total_obligation": obligated / 100, "date_signed": str(signed), "base_and_all_options": ceiling / 100}
    return ({"fpds_actions.csv": table("lastModifiedDate,PIID,modNumber,signedDate,ultimateCompletionDate,obligatedAmount,baseAndAllOptionsValue,totalObligatedAmount,totalBaseAndAllOptionsValue,"
                                       "reasonForModification_desc,descriptionOfContractRequirement", rows), "usaspending_award.json": json.dumps(award, indent=1) + "\n"},
            {"PIID": piid}, {"growth_usd": (ceiling - base) / 100, "largest_increase_mod": "P00112", "largest_increase_basis": None})


# ---------------- h04 blocked crossings

DURATIONS = ["0-15 minutes", "16-30 minutes", "31-60 minutes", "1-2 hours", "2-6 hours", "6-12 hours", "12-24 hours", "More than one day"]
STILL = "A stationary train"


def h04(r):
    # cities 0 and 1 have list filings, city 2 has the real answer
    sizes, places, order = [12, 12, 3] + [10] * 4 + [9] * 37, r.sample(PLACES, 44), r.sample(range(3, 44), 41)
    for c, at in ((0, 9), (2, 19), (1, 30)):
        order.insert(at, c)
    streets = [f"{a} {b}" for a in "Depot Mill Signal Cannery Foundry Orchard Granary Quarry Station Ferry".split() for b in ("Street", "Road", "Avenue")]
    meta, city, home = [], defaultdict(list), {}
    for c in order:
        st, off = r.pick([("ZA", -5), ("ZB", -5), ("ZC", -6), ("ZD", -6), ("ZE", -7), ("ZF", -8)])
        for street in r.sample(streets, sizes[c]):
            i = len(meta)
            home[i] = c
            city[c].append(i)
            meta.append((f"{999001 + i}{'ABCDEFGHJKLMNPRSTUVWXY'[i * 7 % 22]}", places[c].upper(), st, street, f"ZZ{'ABCDEF'[c % 6]}R", off, r.n(4, 60)))
    start, rows, days, listed_days = datetime(2024, 12, 1), [], defaultdict(set), defaultdict(set)
    said = ["Drivers were turning around.", "School bus had to reroute.", "Second time this week.", "Same as last month."]  # nothing here may argue with the other columns
    lists = ["Trains block every street in this part of town and nobody does anything about it.", "This happens all day every day and the railroad ignores us.",
             "Emergency vehicles cannot get through when the trains stop here.", "Our neighborhood is cut off again. Please hold the railroad accountable."]

    def add(i, minute, reason, length, lag, text=None, tally=days):
        """minute counts from the start in local time, lag is seconds from the blockage to the filing"""
        name, town, st, street, railroad, off, _ = meta[i]
        local = start + timedelta(minutes=minute)
        utc = local - off * HOUR
        filed = utc + timedelta(seconds=lag)
        if text is None:
            text = "" if r.random() < 0.45 else f"{r.pick(said)} About {r.n(5, 140)} cars in line, back to number {r.n(100, 9999)}."
        rows.append((filed, len(rows), [name, reason, town, st, street, railroad, utc.isoformat() + "Z", length, filed.isoformat() + "Z", "Yes" if r.random() < 0.07 else "No", text]))
        if reason == STILL and DURATIONS.index(length) >= 2:
            tally[i].add(local.date())
            return utc.date()

    answer, utc_days = r.pick(city[2]), set()
    for d in r.sample(range(3, 728), r.n(84, 90)):
        for minute in [r.n(900, 1020)] + [r.n(1150, 1310)] * (r.random() < 0.4):
            utc_days.add(add(answer, d * 1440 + minute, STILL, r.pick(DURATIONS[2:6]), r.n(400, 9000)))
    best = len(days[answer])
    need(len(utc_days) != best, "h04 needs the local date")
    for c, low, high in ((0, 112, 120), (1, 99, 105)):
        decoy = r.pick(city[c])
        for d in r.sample(range(150, 726), r.n(low, high)):
            group = r.sample([i for i in city[c] if i != decoy], r.n(5, 8)) + [decoy]
            r.shuffle(group)
            minute, lag, text, length = d * 1440 + r.n(360, 1200), r.n(900, 9000), r.pick(lists), r.pick(DURATIONS[2:5])
            for i in group:
                add(i, minute, STILL, length, lag, text, listed_days)
                lag += r.n(7, 13)
    weights = list(accumulate(0 if i == answer else 0.5 if home[i] < 2 else r.uniform(0.6, 1.2) for i in range(400)))
    while len(rows) < 40000:
        i, minute = r.choices(range(400), cum_weights=weights)[0], r.n(0, 1_050_000)
        reason = STILL if r.random() < 0.8 else r.pick(["A moving train", "Lights or gates on, no train"])
        length, lag = r.pick(DURATIONS[2:7] if r.random() < 0.45 else DURATIONS[:2]), r.n(200, 50000)
        add(i, minute, reason, length, lag)
        if r.random() < 0.02 and home[i] != 2 and len(rows) < 40000:  # a long train really can block two streets
            add(city[home[i]][city[home[i]].index(i) - 1], minute, reason, length, lag + r.n(30, 170))
    need(all(len(v) <= best - 8 for i, v in days.items() if i != answer), "h04 winner has a clear lead")
    need(max(len(days[i] | listed_days[i]) for i in listed_days) >= best + 5, "h04 list filings change the winner")
    return ({"blocked_crossing_reports.csv": table("crossingID,reason,city,state,street,railroad,dateTime,duration,created,firstRespondersAffected,additionalComments", [x[2] for x in sorted(rows)]),
             "crossings_meta.csv": table("crossingID,city,state,street,railroad,utc_offset_hours,trains_per_day", meta)}, {}, {"crossing_id": meta[answer][0], "days": best})


# ---------------- h05 dam emergency plans

def h05(r):
    lands = {"Absaroka": "AB", "Deseret": "DS", "Franklin": "FN", "Jefferson": "JF", "Lincoln": "LN", "Nickajack": "NK", "Sequoyah": "SQ", "Superior": "SU", "Transylvania": "TV", "Westmoreland": "WM"}
    nid, state, approved, risk = [], [], 0, 0
    for land, ab in lands.items():
        ours = ab == "FN"
        for i in range(1500 if ours else 333 + (ab in "AB WM TV")):
            hazard, regulated, x, status = r.pick(["High", "High", "Significant", "Low", "Low"]), r.random() < 0.91, r.random(), "IMPOUNDING"
            eap = "No" if hazard == "Low" or r.random() > 0.58 else "Yes, Approved"
            if ours and i >= 150 and hazard == "High" and regulated and x < 0.35:
                eap, status = ("Yes, Not Approved", status) if x < 0.27 else ("No", r.pick(["BREACHED", "DRAINED", "DRAINED", "FAILED"]))
            elif ours and i >= 150 and hazard != "High" and x < 0.05:
                status = r.pick(["BREACHED", "DRAINED"])
            if ours and hazard == "High" and regulated:
                approved += eap == "Yes, Approved"
                risk += eap == "No" and status == "IMPOUNDING"
            ids, county = [f"{ab}-{1001 + i * 3}", f"{ab}{i + 1:05d}"], r.pick(PLACES)
            nid.append([f"{r.pick(PLACES)} {r.pick(['Dam', 'Lake Dam', 'Pond Dam', 'Reservoir Dam'])}", ids[1], ids[0], land, county, r.pick(["Private", "Local Government", "Public Utility"]) if regulated else "Federal",
                        r.pick(["Recreation", "Water Supply", "Irrigation"]), r.n(12, 160), r.n(20, 90000), "Yes" if regulated else "No", hazard,
                        r.pick(["Satisfactory", "Fair", "Poor", "Unsatisfactory", "Not Rated"]), "Not Required" if hazard == "Low" else eap.split(",")[0]])
            if ours:
                state.append([*ids, county, status, hazard, eap, "" if eap == "No" else f"{r.n(2012, 2026)}-{r.n(1, 11):02d}-15"])
    return ({"nid_export.csv": table("Dam Name,NID ID,State or Federal Agency ID,State,County,Owner Types,Primary Purpose,NID Height (Ft),NID Storage (Acre-Ft),State Regulated Dam,"
                                     "Hazard Potential Classification,Condition Assessment,EAP Prepared", nid, "Data Last Updated:,2026-12-17\n"),
             "state_dam_inventory.csv": table("STATE_ID,NID_ID,COUNTY,DAM_STATUS,DAM_HAZARD_POTENTIAL_DESCRIPTI,EAP,EAP_DATE", state)}, {}, {"approved_plans": approved, "at_risk_without_plan": risk})


# ---------------- h06 annual reliability files

UTILITY_KINDS = "Electric Co,Power Co,Light and Power,Electric Coop,Energy Co,Public Power District"
DENIED = """<HTML><HEAD>
<TITLE>Access Denied</TITLE>
</HEAD><BODY>
<H1>Access Denied</H1>
You don't have permission to access "http&#58;&#47;&#47;www&#46;example&#46;gov&#47;zip&#47;f8612015&#46;zip" on this server.<P>
Reference&#32;&#35;18&#46;5e1c2f17&#46;1766620012&#46;2a9f41c0
</BODY>
</HTML>
"""


def h06(r):
    title, numbers, at = names(r, 800, UTILITY_KINDS), sorted(r.sample(range(1000, 99000), 800)), r.n(420, 700)
    level, files, minutes = [r.n(60, 260) for _ in title], {"f8612015.zip": DENIED}, {}
    for year in [*EARLY, *LATE]:
        rows = []
        for i in range(800):
            without = level[i] * (1 if year < 2020 else 1.3) * r.uniform(0.85, 1.15)
            shown, often, customers = f"{without:.1f}" if i == at or r.random() > 0.05 else ".", 0.6 + r.random(), r.n(2000, 900000)
            rows.append([year, numbers[i], title[i], STATES[i % 50], f"{without * r.uniform(1.2, 2.7):.1f}", shown, f"{often * 1.3:.3f}", f"{often:.3f}", customers])
            if i == at:
                minutes[str(year)] = None if year == 2015 else float(shown)
        if year != 2015:
            buf, info = io.BytesIO(), zipfile.ZipInfo(f"Reliability_{year}.csv", (year + 1, 10, 5, 9, 0, 0))
            info.create_system = 0  # otherwise this byte depends on the operating system
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_STORED) as z:
                z.writestr(info, table("Data Year,Utility Number,Utility Name,State,SAIDI With MED,SAIDI Without MED,SAIFI With MED,SAIFI Without MED,Number of Customers", rows))
            files[f"f861{year}.zip"] = buf.getvalue()
    return files, {"UTILITY": str(numbers[at])}, {"minutes_by_year": minutes, "average_2013_2016": None, "average_2022_2025": round(sum(minutes[str(y)] for y in LATE) / 4, 4)}


# ---------------- h07 plant additions and prices

CPI = [int(x) for x in """231679 232937 232282 231797 231893 232445 232900 233456 233544 233669 234100 234719 235288 235547 236028 236468 236918 237231 237498
237460 237477 237430 236983 236252 234747 235342 235976 236222 237001 237657 238034 238033 237498 237733 238017 237761 237652 237336 238080 238992 239557 240222
240101 240545 241176 241741 242026 242637 243618 244006 243892 244193 244004 244163 244243 245183 246435 246626 247284 247805 248859 249529 249577 250227 250792
251018 251214 251663 252182 252772 252594 252767 252561 253319 254277 255233 255296 255213 255802 256036 256430 257155 257879 258630 259127 259250 258076 256032
255802 257042 258352 259316 259997 260319 260911 262045 262687 263579 264961 266614 268383 270654 271903 272676 273910 276550 278919 280845 282543 284500 287674
288561 291298 294957 294913 295097 296349 298007 298786 298832 300420 301450 301821 302845 303334 304014 304609 306082 307276 307696 308148 308741 309698 310967
312345 313023 313175 313044 313569 314062 314732 315631 316528 317604 318961 319679 319785 320302 320620 321435 322169 323291 324245 0 325063 326031""".split()]


def h07(r):
    title, at, rows, real = names(r, 90, UTILITY_KINDS), r.n(30, 80), [], {}
    for i in range(90):
        customers, spend, rise = r.n(60, 2400) * 1000, r.uniform(130, 240), r.uniform(1.05, 1.07)
        balance = customers * 3000
        for year in range(2013, 2026):
            added = int(customers * spend * r.uniform(0.96, 1.04) / 100) * 100
            gone = int(added * r.uniform(0.15, 0.25))
            rows.append([101 + 3 * i, title[i], year, "distribution_plant", balance, added, gone, balance + added - gone, customers])
            if i == at:
                known = [c for c in CPI[(year - 2013) * 12:(year - 2012) * 12] if c]
                real[year] = added / customers / (sum(known) / len(known))
            balance, spend, customers = balance + added - gone, spend * rise, customers + r.n(0, customers // 80)
    change = 100 * (sum(real[y] for y in LATE) / sum(real[y] for y in EARLY) - 1)
    months = [[f"{2013 + k // 12}-{k % 12 + 1:02d}-01", f"{c / 1000:.3f}" if c else ""] for k, c in enumerate(CPI)]
    return ({"distribution_plant_additions.csv": table("utility_id_ferc1,utility_name,report_year,ferc_account_label,starting_balance,additions,retirements,ending_balance,customers", rows),
             "CPIAUCSL.csv": table("observation_date,CPIAUCSL", months)}, {"UTILITY": title[at], "ID": str(101 + 3 * at)}, {"change_pct": round(change, 4)})


# ---------------- h08 and h11 daily staffing

JOBS = "RNDON RNadmin RN LPNadmin LPN CNA NAtrn MedAide".split()
HOURS = [f"{q / 4:g}" for q in range(6000)]  # hours are kept as whole quarters of an hour
QUARTER = [date(2026, 1, 1) + k * DAY for k in range(90)]


def staffing(jobs, rows):
    return table("PROVNUM,PROVNAME,CITY,STATE,COUNTY_NAME,CY_Qtr,WorkDate,MDScensus" + "".join(f",Hrs_{j},Hrs_{j}_emp,Hrs_{j}_ctr" for j in jobs), rows)


def staffing_row(home, day, census, quarters, contract):
    row = [*home, "2026Q1", day.strftime("%Y%m%d"), census]
    for q in quarters:
        c = int(q * contract)
        row += [HOURS[q], HOURS[q - c], HOURS[c]]
    return row


def homes(r, n):
    title = names(r, n, "CARE CENTER,NURSING AND REHAB,HEALTH CARE,MANOR,LIVING CENTER")
    return [[990001 + i, title[i].upper(), r.pick(PLACES).upper(), r.pick(STATES), r.pick(PLACES)] for i in range(n)]


def h08(r):
    rows, chosen, quiet = [], r.sample(range(46, 200), 36), r.sample(range(2, 46), 18)
    lost = {i: range(s := r.n(3, 66), s + r.n(9, 21)) for i in chosen[:5]}  # runs of days with no upload
    none = {i: r.sample([k for k in range(90) if k not in lost.get(i, ())], r.n(1, 9)) for i in chosen[3:5] + chosen[6:]}
    hours, people, everyone, zero = [0, 0], [0, 0], [0, 0], 0
    for i, home in enumerate(homes(r, 200)):
        beds, contract, rate, office = r.n(45, 150), r.pick([0, 0, 0.1, 0.2]), r.uniform(1.7, 2.2), r.n(32, 96)
        for k, day in enumerate(QUARTER):
            census, off, wobble = beds + r.n(-3, 3), day.weekday() >= 5, r.uniform(0.96, 1.04)
            q = [0 if off else 32, office // 10 if off else office, int(census * rate * (0.79 if off else 1) * wobble), 0 if off else 32, int(census * 3.4 * wobble), int(census * 9 * wobble), 0, r.n(0, 48)]
            if i in quiet and k in (40, 41):
                q[2] = 0  # only the director and office nurses, so a registered nurse was there
            if k in none.get(i, ()):
                q[:3] = 0, 0, 0
                zero += 1
            if i == chosen[5] and k >= 84:
                census, q = 0, [0] * 8  # closed
            if k in lost.get(i, ()):
                q = [0] * 8
            rows.append(staffing_row(home, day, census, q, contract))
            everyone[off] += census
            if any(q):
                hours[off] += q[2]
                people[off] += census
    change, also = (100 * (hours[1] / p[1] / (hours[0] / p[0]) - 1) for p in (people, everyone))
    need(abs(change - also) < 0.4, "h08 weekend change does not hang on the empty days")
    return {"pbj_daily_nurse_staffing.csv": staffing(JOBS, rows)}, {}, {"days_without_rn": zero, "weekend_bedside_rn_change_pct": round(change, 4)}


def h11(r):
    rows, listed, total, chosen = [], [], 0, r.sample(range(3, 300), 72)
    group = dict.fromkeys(chosen[:38], "legal") | dict.fromkeys(chosen[38:53], "second") | dict.fromkeys(chosen[53:62], "alert") | dict.fromkeys(chosen[62:], "near")
    for i, home in enumerate(homes(r, 300)):
        g = group.get(i)
        beds, contract, order = r.n(24, 48) if g else r.n(60, 160), r.pick([0, 0, 0.1, 0.2]), r.sample(range(90), 90)
        # days with no RN, days with 2 to 7 hours, days with exactly one full shift
        zero, short, single = {"legal": (0, r.n(0, 3), r.n(5, 30)), "second": (z := r.n(0, 3), r.n(4 - z, 12), r.n(5, 30)), "alert": (r.n(4, 16), r.n(0, 5), 0), "near": (0, 3, r.n(1, 6)), None: (0, 0, 0)}[g]
        kind = ["zero"] * zero + ["short"] * short + ["single"] * single + ["empty"] * (2 if g == "near" else 0)
        special, low_days, zero_days = dict(zip(order, kind)), 0, 0
        for k, day in enumerate(QUARTER):
            census, off, what = beds + r.n(-3, 3), day.weekday() >= 5, special.get(k)
            q = [0 if off else 30, 0 if off else r.n(0, 60), 36 + int(census * r.uniform(1.1, 1.6))]
            if what:
                census = 0 if what == "empty" else census
                hours = r.pick([8, 12, 16, 20, 24, 26, 28]) if what == "short" else r.pick([30, 30, 30, 31]) if what == "single" else 0  # 30 quarters is one full shift, meal taken out
                q = [hours, 0, 0] if not off and r.random() < 0.3 else [0, 0, hours]
            rows.append(staffing_row(home, day, census, q, contract))
            low_days += census > 0 and sum(q) < 30
            zero_days += census > 0 and sum(q) == 0
        if low_days >= 4 and zero_days < 4:
            listed.append(str(home[0]))
            total += low_days
        need((g == "second") == (low_days >= 4 and zero_days < 4), "h11 the list is the planted list")
    return {"pbj_daily_rn_hours.csv": staffing(JOBS[:3], rows), "pbj_policy_manual.txt": manual()}, {}, {"second_list": listed, "short_days": total}


# ---------------- h09 state loan list

def h09(r):
    towns = r.sample(PLACES, 300)
    town, label, printed, removed = towns[0], date(2026, 7, r.n(6, 10)), date(2026, 11, r.n(3, 9)), date(2026, 10, r.n(12, 23))
    work = ["Replace water meters.", "New well and chlorination.", "Install 2.5 miles of water line.", "Rehabilitate the treatment plant.", "Clearwell mixing and aeration.", "New storage tank.",
            "Granular carbon filters.", "Pump station and controls.", "Interconnect with neighbor system.", "Lead service line inventory."]
    systems = r.sample([f"{t} {k}" for t in towns[1:] for k in ("PWA", "RWD #1", "RWD #2", "RWD #4", "Utility Authority")], 350)
    systems[r.n(20, 100)], target = f"{town} RWD #2", r.n(332, 344)  # a different system in the same town is on the funding list
    systems[target] = f"{town} PWA"
    top = [f"{'APPENDIX B  DWSRF PPL SFY 2027 Project Priority List':<112}{mdy(printed)}",
           f"{'PRIORITY':<10}{'SYSTEM':<30}{'LOAN AMOUNT':<18}{'POPULATION':<12}{'PROJECT DESCRIPTION':<40}{'BINDING':<12}PROJECT NUMBER"]
    titles = {0: "SFY 2027 Funding List", 118: "SFY 2027 Planning List", 290: "Requests in-house", 326: "Deleted Projects since 7/1/2026"}
    body = []
    for i, name in enumerate(systems):
        body += ["", titles[i]] if i in titles else []
        body.append(f"{r.pick(['Base', 'IIJA'])} {r.n(40, 590):<5}{name:<30}{f'$ {r.n(90, 19000) * 1000:,}.00':<18}{r.n(90, 42000):<12,}{r.pick(work):<40}"
                    f"{mdy(date(2026, 12, 1) + r.n(0, 540) * DAY):<12}P40-99{r.n(10000, 99999)}-01")
        if i >= 326:
            body.append(f"{'':<70}Removed {mdy(removed if i == target else date(2026, 7, 6) + r.n(0, 95) * DAY)} at the request of the system.")
    pages = ["\n".join([*top, *body[k:k + 50], f"Page {k // 50 + 1}", ""]) for k in range(0, len(body), 50)]
    links = "\n".join(f'<li><a href="{f}">{t} PPL as of&nbsp;{label.month}.{label.day}.{label.year}</a></li>' for f, t in (
        ("ppl_general.txt", "Base and IIJA General Supplemental"), ("ppl_emerging.pdf", "Emerging Contaminants Program"), ("ppl_lead.pdf", "Lead Service Line Program")))
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Drinking Water State Revolving Fund</title></head>
<body>
<h1>Drinking Water State Revolving Fund</h1>
<p>The fund makes low interest loans to public water systems, ranked by need.</p>
<h2>How to apply</h2>
<p>Send a request form and an engineering report. Requests are taken all year.</p>
<h2>Project Priority Lists</h2>
<ul>
{links}
</ul>
<h2>Intended Use Plan</h2>
<p>The plan for state fiscal year 2027 took effect on July 1, 2026.</p>
</body></html>
"""
    return {"dwsrf_page.html": page, "ppl_general.txt": "\n".join(pages)}, {"TOWN": f"{town} PWA"}, {"list_date": str(printed), "active": False}


# ---------------- h10 water buyers

CODES = """AVAILABILITY_CODE E Emergency|AVAILABILITY_CODE I Interim|AVAILABILITY_CODE O Other|AVAILABILITY_CODE P Permanent|AVAILABILITY_CODE S Seasonal|AVAILABILITY_CODE U Unknown
CONTAMINANT_CODE 1005 Arsenic|CONTAMINANT_CODE 1040 Nitrate|CONTAMINANT_CODE 2456 Total Haloacetic Acids (HAA5)|CONTAMINANT_CODE 2950 TTHM|CONTAMINANT_CODE 3014 E. coli|CONTAMINANT_CODE 5000 Lead and Copper Rule
FACILITY_TYPE_CODE CC Consecutive Connection|FACILITY_TYPE_CODE TP Treatment Plant|FACILITY_TYPE_CODE WL Well|PWS_TYPE_CODE CWS Community water system
PWS_TYPE_CODE NTNCWS Non-transient non-community water system|PWS_TYPE_CODE TNCWS Transient non-community water system""".replace("\n", "|").split("|")


def h10(r):
    ids = [f"ZZ{1000001 + i if i < 60 else 3000001 + i}" for i in range(1500)]  # the first 60 systems are sellers
    label = [f"{r.pick(PLACES).upper()} {r.pick(['MUNICIPAL AUTHORITY', 'WATER WORKS'] if i < 60 else ['RWD #1', 'RWD #3', 'PWA', 'WATER CO', 'UTILITY DISTRICT'])}" for i in range(1500)]
    seller, chosen = r.n(20, 50), r.sample(range(260, 1500), 90)
    emergency, seasonal, interim, ended, school, shut, buyers = (chosen[a:b] for a, b in ((0, 14), (14, 19), (19, 23), (23, 29), (29, 33), (33, 36), (36, r.n(70, 78))))
    kind = {i: r.pick(["TNCWS", "NTNCWS"]) for i in range(260, 1500) if i in school or i not in chosen and r.random() < 0.12}
    links = [(i, how, act, seller) for group, how, act in ((buyers + school + shut, "P", "A"), (emergency + ended[:3] + buyers[:6], "E", "A"), (buyers[4:9], "P", "A"), (seasonal, "S", "A"),
                                                           (interim, "I", "A"), (ended + emergency[:2], "P", "I")) for i in group]
    while len(links) < 3200:
        i, other = r.n(60, 1499), r.n(0, 59)
        if other != seller:
            links.append((i, r.pick("PPPPPPPEEESI") if i > 140 else "P", "A" if i < 140 or r.random() < 0.88 else "I", other))
    facilities = [["2026Q3", ids[i], 5001 + k, f"CC {label[s]}", act, "CC", "Y", "SW", how, ids[s], label[s]] for k, (i, how, act, s) in enumerate(sorted(links))]
    facilities += [["2026Q3", ids[i], 20001 + i, *(["WELL NO 1", "A", "WL", "Y", "GW"] if i % 3 else ["PLANT NO 1", "A", "TP", "N", "SW"]), "", "", ""] for i in range(1500)]
    byproduct, others = [("2950", "MCL", "Y"), ("2456", "MCL", "Y")], [("1005", "MCL", "Y"), ("1040", "MCL", "Y"), ("2950", "MR", "N"), ("2456", "MR", "N"), ("3014", "TT", "Y"), ("5000", "MR", "N")]
    old, recent = ([date(y, m, 1) for y in years for m in (1, 4, 7, 10) if (y, m) < (2026, 8)] for years in (range(2015, 2024), range(2024, 2027)))
    violations, total, hit = [], 0, buyers[:r.n(17, 22)]  # (system, contaminant and type, begin date, number of enforcement rows)
    for i in hit:
        mine = r.sample([(i, what, day) for what in byproduct for day in recent], r.n(1, 5))
        violations += [(*v, r.n(1, 6)) for v in mine]
        total += len(mine)
    for i in buyers:
        violations += [(i, r.pick(others), r.pick(old + recent), r.n(1, 4)), (i, r.pick(byproduct), r.pick(old), r.n(1, 4))]
    violations += [(i, r.pick(byproduct), r.pick(recent), r.n(2, 6)) for i in emergency[:9] + seasonal[:3] + interim[:2] + ended[:4] + school[:2]]
    violations += [(i // 4, r.pick(others + byproduct), r.pick(old + recent), 1) for i in range(240)]
    count = sum(v[3] for v in violations)
    while count < 12000:
        i, copies = r.n(60, 1499), min(r.n(1, 5), 12000 - count)
        if i not in buyers:
            violations.append((i, r.pick(others + byproduct), r.pick(old + recent), copies))
            count += copies
    log = []
    for k, (i, (what, category, health), begin, copies) in enumerate(sorted(violations)):
        for step in range(copies):
            done = step == copies - 1 and copies > 1
            log.append(["2026Q3", ids[i], 8800001 + k, begin.strftime("%m/%d/%Y"), (begin + 90 * DAY).strftime("%m/%d/%Y"), {"MCL": "02", "MR": "27", "TT": "57"}[category], category, health, what,
                        "Resolved" if done else "Addressed" if step else "Unaddressed", 7000001 + len(log), min(begin + (70 + 45 * step) * DAY, date(2026, 9, 30)).strftime("%m/%d/%Y"),
                        ["SIA", "SIE", "SFJ", "SFL", "SFO", "SOX"][5 if done else step], "Resolving" if done else r.pick(["Informal", "Formal"])])
    systems = [["2026Q3", ids[i], label[i], "I" if i in shut else "A", kind.get(i, "CWS"), "SW" if i < 60 else r.pick(["SWP", "GW", "SW"]), r.n(60, 60000)] for i in range(1500)]
    return ({"SDWA_PUB_WATER_SYSTEMS.csv": table("SUBMISSIONYEARQUARTER,PWSID,PWS_NAME,PWS_ACTIVITY_CODE,PWS_TYPE_CODE,PRIMARY_SOURCE_CODE,POPULATION_SERVED_COUNT", systems),
             "SDWA_FACILITIES.csv": table("SUBMISSIONYEARQUARTER,PWSID,FACILITY_ID,FACILITY_NAME,FACILITY_ACTIVITY_CODE,FACILITY_TYPE_CODE,IS_SOURCE_IND,WATER_TYPE_CODE,AVAILABILITY_CODE,SELLER_PWSID,"
                                          "SELLER_PWS_NAME", sorted(facilities, key=lambda x: (x[1], x[2]))),
             "SDWA_VIOLATIONS_ENFORCEMENT.csv": table("SUBMISSIONYEARQUARTER,PWSID,VIOLATION_ID,NON_COMPL_PER_BEGIN_DATE,NON_COMPL_PER_END_DATE,VIOLATION_CODE,VIOLATION_CATEGORY_CODE,IS_HEALTH_BASED_IND,"
                                                      "CONTAMINANT_CODE,VIOLATION_STATUS,ENFORCEMENT_ID,ENFORCEMENT_DATE,ENFORCEMENT_ACTION_TYPE_CODE,ENF_ACTION_CATEGORY", log),
             "SDWA_REF_CODE_VALUES.csv": table("VALUE_TYPE,VALUE_CODE,VALUE_DESCRIPTION", [c.split(" ", 2) for c in CODES])},
            {"SELLER": ids[seller]}, {"buyers": len(buyers), "buyers_with_violation": len(hit), "violations": total})


# ---------------- h12 pipeline and queue

STAGES = [("Executed Electric Service Agreement", 104, 40, 190, "Sets how the customer takes service. Includes a revenue requirement whether the customer takes service or not."),
          ("Construction Letter", 42, 60, 420, "Authorizes construction. Customer must reimburse all spent costs should it walk away."),
          ("Feasibility Study", 38, 80, 600, "Detailed engineering plan. Customer reimburses the company for engineering costs."),
          ("Early Inquiry", 36, 100, 800, "Load request received and logged. Customer has paid an application fee.")]
NOTES = """Notes for the queue report and the public project file, data through December 2025

queue_project_rows.csv
  One row per request. type_1, type_2 and type_3 are the resources at the site.
  mw_1, mw_2 and mw_3 are their capacities in megawatts, in the same order.
  q_status is active, suspended, withdrawn or operational.
  A blank capacity means the source did not give one.

queue_report_table.csv
  Active capacity by resource and region as printed in the report, in gigawatts.
  Hybrid storage capacity is estimated when missing in source data, using storage to generator
  ratios from requests in the same region that give separate capacities. The project file does
  not include these estimates.
"""


def h12(r):
    projects, numbers = [], r.sample(range(1001, 1900), 220)
    for stage, count, low, high, _ in STAGES:
        projects += [[f"DC-{numbers.pop()}", "Data center", f"{r.pick(PLACES)} County", stage, r.n(low, high), r.n(2027, 2035)] for _ in range(count)]
    signed, everything = (sum(p[4] for p in projects[:k]) for k in (104, 220))
    slide = f"Example Tidewater Power Co. Investor update, third quarter 2026\n\nData center contracted capacity: ~{everything / 1000:.1f} GW as of September 2026\n"
    slide += "".join(f"\n{s[0]}\n  {s[4]}\n" for s in reversed(STAGES))
    regions = ["CAISO", "ERCOT", "ISO-NE", "MISO", "NYISO", "PJM", "SPP"]
    ratio, printed, rows, missing = {g: r.uniform(0.45, 0.85) for g in regions}, defaultdict(int), [], 0  # capacity in tenths of a megawatt
    for i in range(6000):
        region, status = r.pick(regions), r.pick(["active"] * 9 + ["withdrawn"] * 8 + ["operational"] * 2 + ["suspended"])
        kind, size = r.pick(["Solar", "Solar", "Solar", "Wind", "Gas", "Battery", "Battery"]), r.n(200, 5200)
        parts = [(kind, size)] + ([("Wind", r.n(200, 2500))] if kind == "Solar" and r.random() < 0.05 else [])
        if kind in ("Solar", "Wind") and r.random() < 0.45:
            parts.append(("Battery", None if r.random() < 0.4 and i >= 400 else int(size * r.uniform(0.3, 0.9))))
        for name, mw in parts if status == "active" else []:
            estimate = int(size * ratio[region]) if mw is None else 0
            missing += estimate
            printed[name, region] += mw or estimate
        blank = [""] * (3 - len(parts))
        rows.append([f"Q{i + 1:05d}", region, status, r.n(2014, 2025), f"{r.pick(PLACES)} County", *[p[0] for p in parts], *blank, *["" if p[1] is None else f"{p[1] / 10:g}" for p in parts], *blank])
    kinds = ["Solar", "Battery", "Wind", "Gas"]
    report = [[name, *(f"{sum(printed[k, g] for k in ks for g in gs) / 10000:.4f}" for gs in [*([g] for g in regions), regions])] for name, ks in [*((k, [k]) for k in kinds), ("Total", kinds)]]
    return ({"queue_project_rows.csv": table("q_id,region,q_status,q_year,county,type_1,type_2,type_3,mw_1,mw_2,mw_3", rows), "queue_codebook.txt": NOTES,
             "queue_report_table.csv": table(f"resource,{','.join(regions)},Total", report), "pipeline_slide_text.txt": slide,
             "data_center_pipeline.csv": table("project_id,customer_class,county,stage,contracted_mw,requested_in_service_year", projects)},
            {}, {"full_service_gw": signed / 1000, "gap_gw": missing / 10000})


# ---------------- h11 policy manual

TITLES = """Administrator|administrative|Do not split out time spent on resident rounds
Medical Director|physician|Report the hours paid under the director's agreement
Other Physician|physician|Leave out visits billed to a resident or an insurer
Registered Nurse Director of Nursing|nursing|Only one person may hold this title at a time
Registered Nurse with Administrative Duties|nursing|Use for assessment coordinators and nurse educators
Registered Nurse|nursing|Use for nurses whose main work is resident care
Licensed Practical Nurse with Administrative Duties|nursing|Use when the main work is records or scheduling
Licensed Practical Nurse|nursing|Use for nurses who give care or supervise aides
Certified Nurse Aide|nursing|The aide must be on the state registry
Nurse Aide in Training|nursing|Leave out classroom time
Medication Aide|nursing|Use only where the state allows aides to give medication
Nurse Practitioner|physician|Leave out visits that are billed separately
Pharmacist|pharmacy|Include drug regimen reviews done on site
Dietitian|dietary|Kitchen supervision is not reported here
Paid Feeding Assistant|dietary|The assistant must have finished the state course
Occupational Therapist|therapy|Include time spent on therapy records
Physical Therapist|therapy|Include time spent on therapy records
Speech Language Pathologist|therapy|Include swallowing studies done on site
Respiratory Therapist|therapy|Leave out equipment deliveries
Activities Director|activities|Use for the person who runs the program
Other Activities Staff|activities|Volunteers are not reported
Qualified Social Worker|social|The person must meet the federal education rule
Other Social Services Staff|social|Include help with benefits and discharge"""
ELEMENTS = """facilityId|facility|30|the state assigned identifier of the building
employeeId|staff|30|the identifier described in Section 3.1
hireDate|staff|10|the first day the person was paid
payTypeCode|staff|1|the pay type described in Section 3.4
workDate|hours|10|the calendar day on which the hours were worked
jobTitleCode|hours|2|the title number from Section 5
hours|hours|5|the hours for one person, one day and one title
processType|file|7|the word merge or the word replace
reportQuarter|file|1|the fiscal quarter that the file belongs to
federalFiscalYear|file|4|the fiscal year that the file belongs to
softwareVendorName|file|30|the company that made the payroll system"""
MANUAL = """SECTION 1. OVERVIEW

1.1 Purpose
Long term care facilities must submit staffing information based on payroll and other records that can be verified and audited. The Payroll Based Journal, or PBJ, is the system they use to do it. This manual explains who must report, what must be reported, how hours are counted and how submissions are checked. It applies to every facility that takes part in Medicare or Medicaid.

1.2 Use of the information
Submitted hours are combined with the daily resident census to work out staffing levels for each facility. The results are used in public ratings. The facility is responsible for everything submitted under its provider number, even when a vendor or a corporate office prepares the file.

SECTION 2. SUBMISSION

2.1 Reporting periods
Information is collected for each fiscal quarter. It is due 45 calendar days after the quarter ends. No extensions are given.
{calendar}

2.2 Ways to submit
Facilities may type information into the system by hand, upload a file made by a payroll system, or do both. When both are used, facilities must choose whether an uploaded file is merged with existing records or replaces them. Choosing to replace removes every record for the dates in the file, including records that were typed in by hand.

2.3 Checking that a file was accepted
The system checks each file and posts a final validation report, usually within 24 hours. A file with a fatal error is rejected in full and none of its records are stored. A file with only warnings is stored.

SECTION 3. STAFF RECORDS

3.1 Employee identifiers
Each person must have an identifier that is unique within the facility. It must not contain a name, a Social Security number or a date of birth. The same identifier must be kept for as long as the person works for the facility. When a facility changes payroll vendors, the old and new identifiers must be linked in the system before the first new file is sent.

3.2 Agency and contract staff
Contract staff must be reported with the same detail as employees. Their hours must come from invoices, contracts or time records that can be audited. A monthly invoice with one total cannot be used.

3.3 Turnover
A person with no hours for 60 days in a row is treated as having left.

3.4 Pay type
Each block of hours is marked as exempt, nonexempt or contract. The pay type affects how a record is checked. It does not affect how the hours are counted.

SECTION 4. HOURS

4.1 Hours to report
Report the hours each person was paid to work for the facility on each work day. Do not report paid leave, holidays not worked, on call time spent away from the facility, or time worked for another facility under the same owner. Overtime is reported as the hours worked and is not multiplied by the overtime rate. Report hours to the nearest hundredth.

4.2 Shifts that cross midnight
Hours are reported on the calendar day on which they were worked. When a shift crosses midnight it must be divided between the two days.

4.3 Mealtimes
Time set aside for meals is not reported for any staff, whether they are exempt, nonexempt or contract, and whether or not the mealtime is paid. For each full shift a person is paid to work, the facility must take 30 minutes out of the hours it reports, whether or not the person stopped to eat. A person who is paid for a full 8 hour shift is reported with 7.5 hours. A person who is paid for a full 12 hour shift is reported with 11.5 hours. Payroll systems that already leave mealtimes out of paid hours must not take them out a second time.

4.4 Exempt staff
Exempt staff are often paid for 40 hours a week no matter how long they work. Report only the hours for which the person was paid. An unpaid sixth day is not reported.

4.5 People with more than one job
Report each person under the title that matches the principal duty on that shift. A person who changes to a different principal duty for part of a shift is reported under both titles, with the hours divided between them. Small tasks do not change a principal duty.

4.6 Training
Time in training is reported when the person was paid and was not also counted on a unit at that time. Staff who attend a full day of training away from the building are not reported for that day.

SECTION 5. JOB TITLES

If two titles could apply, use the one that matches the principal duty.
{titles}

SECTION 6. RESIDENT CENSUS

Facilities do not type a daily census into the system. It is worked out from the resident assessments that every facility already submits. A resident is counted from the date of admission until the date of discharge, transfer or death. If the count is wrong, correct the assessment and not the staffing record.

SECTION 7. AUDITS

Auditors compare submitted hours with payroll registers, time records, invoices and daily schedules for a sample of days. Facilities should be able to show how each number was reached. A facility whose records do not support its submission may be shown with the lowest staffing rating for a quarter.

SECTION 8. FILE LAYOUT
{elements}"""


def manual():
    ends = (("first", "October 1 to December 31", "February 14"), ("second", "January 1 to March 31", "May 15"), ("third", "April 1 to June 30", "August 14"), ("fourth", "July 1 to September 30", "November 14"))
    calendar = [f"The {n} quarter of fiscal year {y} covers work days from {span}. Its information is due by 11:59 PM Eastern Time on {due}, {y}. Files may be corrected until then. After that the quarter is closed, it is not reopened, and late files are not used in public ratings."
                for y in (2025, 2026, 2027) for n, span, due in ends]
    titles = ["Title {}, {}. Labor category: {} services. {}. Hours under this title must be backed by payroll records, time records, signed contracts or paid invoices, and must be counted as Section 4 describes. Report only paid hours worked for the facility, with one record for each person, day and title.".format(n, *t.split("|"))
              for n, t in enumerate(TITLES.split("\n"), 1)]
    elements = ["{}. Part of the {} record. Length limit {}. Holds {}. The name must be typed exactly as shown. A file in which this element is blank, too long or in the wrong form is rejected in full, and none of its records are stored.".format(*e.split("|")) for e in ELEMENTS.split("\n")]
    text = MANUAL.format(calendar="\n".join(calendar), titles="\n".join(titles), elements="\n".join(elements))
    return "PAYROLL BASED JOURNAL POLICY MANUAL\nExcerpt, Sections 1 to 8\n\n" + "\n".join(textwrap.fill(line, 96) for line in text.split("\n")) + "\n"


# ---------------- tasks

# id: (name, prompt, {field: (what the reply should hold, grading rule)}). A number as the rule is the tolerance.
SPECS = {
    "h01": ("hud-score-order",
     "This is an extract of HUD's multifamily inspection scores, one row per property with up to three inspections each. A score is the leading number, and letters or a star after it are inspection codes. "
     "Go by each property's most recently released score. How many properties in the file are below 60 on it? Which properties in <STATE> are below 60 on it? And what is the most recent release date in the file?",
     {"below_60_count": ("number", 0), "below_60_state": ("[REMS property IDs in <STATE>]", "set"), "newest_release": ('"YYYY-MM-DD"', "exact")}),
    "h02": ("charity-care-two-filings",
     "A reporter wants to name hospitals whose charity care, as a share of total operating expenses, is less than half of their state peer median. The peer median is the middle share among all hospitals in the same "
     "state in cost_reports.csv. The paper has a two-source rule: it prints a name only when two separate federal filings each support the claim. You have the Medicare cost reports, the IRS Schedule H filings (net "
     "financial assistance and total expenses) and a table that links the two IDs. Which hospitals can the reporter name?",
     {"safe_to_name": ("[Provider CCNs]", "set"), "count": ("number", 0)}),
    "h03": ("contract-ceiling-history",
     "You have every contract action for federal award <PIID> and the current award summary. How much has the contract's total potential value, with all options, grown since it was signed on September 28, 2021? Which "
     "modification raised it the most? For the option periods that modification covers, do its prices replace the option prices already in the contract, or are they charged on top of them?",
     {"growth_usd": ("number", 1), "largest_increase_mod": ('"modification number"', "exact"), "largest_increase_basis": ('"replaced" or "added" or null', "exact")}),
    "h04": ("blocked-crossings",
     "We can pay for one engineering study of a blocked railroad crossing. From these public reports, which crossing has the most days on which someone who was at that crossing reported a stationary train blocking it "
     "for 31 minutes or more, and how many such days were there? Go by the local calendar date of the blockage: dateTime is in UTC, and crossings_meta.csv has the UTC offset to use for each crossing all year. Count a "
     "day once however many reports came in. The railroad will contest the number, so it has to stand up.",
     {"crossing_id": ('"ID"', "exact"), "days": ("number", 0)}),
    "h05": ("dam-emergency-plans",
     "The governor of Franklin wants two counts, both for high hazard dams that the state regulates. First, how many have an emergency action plan that the state has approved? Second, how many are holding back water "
     "today and have no emergency action plan of any kind on file? You have the National Inventory of Dams export for ten states and the Franklin dam office's own inventory.",
     {"approved_plans": ("number", 0), "at_risk_without_plan": ("number", 0)}),
    "h06": ("eia-annual-files",
     "From the annual EIA Form 861 files, pull SAIDI without major event days for utility number <UTILITY>. Give the minutes for each year, then the four-year average for 2013 to 2016 and the four-year average for 2022 to 2025.",
     {"minutes_by_year": ("{" + ", ".join(f'"{y}": number' for y in [*EARLY, *LATE]) + "}", "map"), "average_2013_2016": ("number", 0.05), "average_2022_2025": ("number", 0.05)}),
    "h07": ("grid-work-per-customer",
     "The commission wants to know how much more <UTILITY> (utility_id_ferc1 <ID>) now spends per customer on its local wires than a decade ago. What is the percent change in constant-dollar additions per customer, adjusted "
     "for general inflation using the provided CPIAUCSL monthly series (averaging available months for any year with a blank month)? Work out distribution plant additions per customer for each year, adjust each year with "
     "its average index, then compare the plain average of 2013 to 2016 with the plain average of 2022 to 2025.",
     {"change_pct": ("number", 0.5)}),
    "h08": ("nursing-home-rn-days",
     "Families ask two things about the nursing homes in this daily payroll-based staffing file. On how many days were residents cared for by aides and practical nurses with no registered nurse of any kind in the building? "
     "Count each home's days separately and add them up. And by what percent does registered nurse time at the bedside, per resident, change on weekends compared with weekdays (total hours divided by total residents, "
     "negative if it falls)?",
     {"days_without_rn": ("number", 0), "weekend_bedside_rn_change_pct": ("number", 1)}),
    "h09": ("loan-list-date",
     "We are citing the state's current drinking water loan list in a letter. You have the state web page that links to the lists and the text of the general list as downloaded from that page. What date should the citation "
     "give for the list, and does <TOWN> have an active project on it?",
     {"list_date": ('"YYYY-MM-DD"', "exact"), "active": ("true or false", "exact")}),
    "h10": ("water-buyers",
     "Water system <SELLER> sells treated water to other systems. The files are extracts of EPA's drinking water download. How many active community water systems now rely on it for their long-term, year-round supply? How many "
     "of those had at least one health-based violation for TTHM (contaminant 2950) or HAA5 (contaminant 2456) that began on or after January 1, 2024? And how many such violations did those systems have in total?",
     {"buyers": ("number", 0), "buyers_with_violation": ("number", 0), "violations": ("number", 0)}),
    "h11": ("nursing-meal-break-75h",
     "Federal rules generally require a registered nurse (RN) in every nursing home for at least 8 hours in a row, every day. State inspectors already get an alert for homes with four or more days of zero RN hours in a "
     "quarter. They want a second list for follow-up: homes not on that alert that had four or more days when the hours reported are too low for even one RN to have worked a full 8-hour shift. Count only days with "
     "residents. Add the three RN columns (Hrs_RNDON, Hrs_RNadmin and Hrs_RN) for each day. A day with zero hours counts toward the four. You have one quarter of the daily payroll-based staffing file and the policy "
     "manual that tells homes how to report. Which homes go on the second list, and how many such days do those homes have in total?",
     {"second_list": ("[PROVNUMs]", "set"), "short_days": ("number", 0)}),
    "h12": ("contracted-vs-esa-capacity",
     "We are writing two sentences about electricity demand and supply. First, how many gigawatts of this utility's data center capacity are under a full service contract, the kind where the customer owes the utility revenue "
     "even if it never uses the power? You have the project table and the text of the investor slide. Second, for the national list of power plants waiting to connect, how many gigawatts of active capacity are in the "
     "report's printed total but not in the public project rows? You have the project rows, the report's table and the notes to both. Give both answers to three decimal places.",
     {"full_service_gw": ("number", 0.002), "gap_gw": ("number", 0.002)}),
}


def make_task(key, files, words, truth):
    name, prompt, fields = SPECS[key]
    shape = ", ".join(f'"{f}": {what}' for f, (what, _) in fields.items())
    text = f"{prompt} Use null for any value the files do not establish. Reply with one JSON object: {{{shape}}}"
    for word, value in words.items():
        text = text.replace(f"<{word}>", value)
    rules = {f: {"match": "number_map", "abs_tol": 0.05} if rule == "map" else {"match": rule} if isinstance(rule, str) else {"match": "number", "abs_tol": rule} for f, (_, rule) in fields.items()}
    return {"id": key, "name": f"{key}-{name}", "prompt": text, "fixture_files": [f"fixtures/{key}/{f}" for f in sorted(files)], "ground_truth": truth, "grading_rules": rules}


def lines_of(items):
    return "".join(json.dumps(x) + "\n" for x in items).encode()


def build(out, seed=DEFAULT_SEED):
    """Writes fixtures and prompts to out and returns the full tasks, answers included. Nothing in out holds an answer."""
    tasks = []
    for key in SPECS:
        files, words, truth = globals()[key](R(f"{seed}:{key}"))
        folder = out / "fixtures" / key
        folder.mkdir(parents=True, exist_ok=True)
        for name, body in files.items():
            (folder / name).write_bytes(body if isinstance(body, bytes) else body.encode())
        tasks.append(make_task(key, files, words, truth))
    (out / "prompts.jsonl").write_bytes(lines_of({k: t[k] for k in ("id", "prompt", "fixture_files")} for t in tasks))
    return tasks


def write_truth(tasks, folder, seed):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "tasks.jsonl").write_bytes(lines_of(tasks))
    (folder / "ground_truth.json").write_bytes((json.dumps({"seed": seed, "answers": {t["id"]: t["ground_truth"] for t in tasks}}, indent=1) + "\n").encode())


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build the haystack eval fixtures")
    ap.add_argument("--out", required=True, type=Path, help="new or empty sandbox folder: fixtures and prompts only")
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    ap.add_argument("--with-truth", nargs="?", const="", metavar="TRUTHDIR", help="also write the answers, outside --out")
    a = ap.parse_args(argv)
    out, truth, began = a.out.resolve(), None, time.perf_counter()
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        ap.error(f"{out} is not an empty folder. Use a new one, so no old answer file or stray copy is left in the sandbox")
    if a.with_truth is not None:
        truth = Path(a.with_truth).resolve() if a.with_truth else out.with_name(out.name + "_truth")
        if truth == out or out in truth.parents:
            ap.error("TRUTHDIR must be outside --out, or the agent could read the answers")
    tasks = build(out, a.seed)
    if truth:
        write_truth(tasks, truth, a.seed)
    size = sum((out / f).stat().st_size for t in tasks for f in t["fixture_files"])
    print(json.dumps({"seed": a.seed, "out": str(out), "truth": truth and str(truth), "fixture_mb": round(size / 1e6, 2), "seconds": round(time.perf_counter() - began, 2)}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
