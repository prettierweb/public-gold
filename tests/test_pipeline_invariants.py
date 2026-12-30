"""Checks for Public Gold's own pipeline. Reads the repo, never writes to it. Standard library only.

  python -m pytest tests/test_pipeline_invariants.py
  python -B tests/test_pipeline_invariants.py            the same without pytest. Known bugs show as "skipped"
  python -B tests/test_pipeline_invariants.py --strict   known bugs count as failures
  set PUBLIC_GOLD=C:/path/to/repo                  if this file is moved out of the repo

A known bug that stops reproducing FAILS on purpose: remove its @known_bug marker so the test guards the fix.
Tests that need data/raw skip on a fresh clone. A few also need the packages in requirements.txt, and skip without them."""
import collections, contextlib, csv, datetime, functools, hashlib, html, io, json, os, re, runpy, shutil, subprocess, sys, tempfile, types, unittest, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
STRICT = "--strict" in sys.argv
REPO = Path(os.environ.get("PUBLIC_GOLD") or next(p for p in Path(__file__).resolve().parents if (p / "scripts/audit_tools.py").exists()))
sys.path.insert(0, str(REPO / "scripts"))
import audit_tools as T

EMPTY_SHA = hashlib.sha256(b"").hexdigest()
START = os.getcwd()


def known_bug(number, what):
    def deco(f):
        @functools.wraps(f)
        def run(self):
            if STRICT:
                return f(self)
            try:
                f(self)
            except AssertionError:
                self.skipTest(f"KNOWN BUG {number}: {what}")
            self.fail(f"Bug {number} no longer reproduces. Remove its @known_bug marker.")
        return run
    return deco


def rows(rel):
    with open(REPO / rel, encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


def clean(name):
    return rows(f"data/clean/{name}.csv")


def num(v):
    return float(v) if v != "" else 0.0


def text(rel):
    return (REPO / rel).read_text(encoding="utf8")


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def quiet(f, *a):
    """Run f, return (exit code, printed text). 0 means it did not stop."""
    b = io.StringIO()
    with contextlib.redirect_stdout(b):
        try:
            f(*a)
            code = 0
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    return code, b.getvalue()


class Sandbox(unittest.TestCase):
    """Each test runs inside its own empty temp folder, so relative writes never land in the repo."""
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="pg_")
        os.chdir(self.d)

    def tearDown(self):
        os.chdir(START)
        shutil.rmtree(self.d, ignore_errors=True)

    def quotes(self, page, *q):
        os.makedirs("data/raw/a", exist_ok=True)
        os.makedirs("audits/a", exist_ok=True)
        Path("data/raw/a/p.html").write_text(page, encoding="utf8")
        Path("audits/a/quotes.txt").write_text("# header\n" + "".join(f"p.html | {x}\n" for x in q), encoding="utf8")
        return quiet(T.quotes, "audits/a")[0] == 0

    def links(self, page, *sources):
        Path("p.html").write_text(page, encoding="utf8")
        Path("f.json").write_text(json.dumps([s if isinstance(s, dict) else {"url": "u", "quote": s} for s in sources]), encoding="utf8")
        old = T.page
        T.page = lambda u: ("200", T.text("p.html"), T.norm(html.unescape(page)))  # same three values page() returns, no network
        try:
            return quiet(T.links, "f.json")[0] == 0
        finally:
            T.page = old

    def rejects(self, mode, cases):
        passed = [name for name, page, quote in cases if getattr(self, mode)(page, quote)]
        self.assertEqual([], passed, f"{mode} accepted altered text")


class QuoteChecker(Sandbox):
    def test_controls(self):
        page = "<p>The IRS counted 452,000 returns worth <b>$848 million</b>.</p>"
        for m in (self.quotes, self.links):
            self.assertTrue(m(page, "counted 452,000 returns"))
            self.assertFalse(m(page, "counted 453,000 returns"))
            self.assertFalse(m(page, "counted 452,000 people"))

    def test_links_stops_when_there_is_nothing_to_check(self):
        self.assertFalse(self.links("x"))

    def test_links_reports_unopened_page(self):
        Path("f.json").write_text('[{"url":"u","quote":"q"}]')
        old, T.page = T.page, lambda u: ("403", "", "")
        try:
            code, out = quiet(T.links, "f.json")
        finally:
            T.page = old
        self.assertEqual(1, code)
        self.assertIn("BLOCKED", out)

    def test_quotes_truncated_numbers(self):
        self.rejects("quotes", [("front", "counted 452,000 returns", "52,000 returns"), ("end", "paid $1,531 each", "paid $1,53"),
                                ("thousands", "paid $1,531,000 total", "paid $1,531"), ("decimals", "rate of 14.9% overall", "rate of 14")])

    def test_quotes_signs(self):
        self.rejects("quotes", [("minus lost", "changed -7.1 percent", "changed 7.1 percent"), ("minus added", "changed 7.1 percent", "changed -7.1 percent"),
                                ("range", "ages 19-23 only", "ages 1923 only")])

    def test_links_altered_numbers(self):
        self.rejects("links", [("thousands", "paid $1,531,000 total", "paid $1,531"), ("point for comma", "about 2.500 homes", "about 2,500 homes"),
                               ("sign", "changed -7.1 percent", "changed 7.1 percent"), ("percent to dollars", "fell 16% in 2010", "fell $16 in 2010"),
                               ("direction", "score \u2264 60 fails", "score \u2265 60 fails"), ("decimals", "rate of 14.9% overall", "rate of 14")])

    def test_quotes_blank(self):
        self.assertEqual([False, False, False], [self.quotes("anything", ""), self.quotes("anything", "-"), self.quotes("anything")])

    def test_links_skipped_sources(self):
        self.assertFalse(self.links("the cat sat", "the cat sat", {"url": "v", "quote": ""}, {"url": "w"}))

    def test_links_hidden_text(self):
        self.rejects("links", [("comment", "<p>x</p><!-- the rule was repealed -->", "the rule was repealed"),
                               ("script", "<p>x</p><script>var a='the rule was repealed'</script>", "the rule was repealed")])

    def test_struck_text(self):
        for m in ("quotes", "links"):
            self.rejects(m, [("struck", "<del>the fee is $5</del> the fee is $9", "the fee is $5")])

    def test_hidden_other_ways(self):
        q = "the rule was repealed"
        for m in ("quotes", "links"):
            self.rejects(m, [("s", f"<p><s>{q}</s></p>", q), ("s with no end tag, next paragraph", f"<p><s>x</p><p>{q}</p>", q), ("strike", f"<strike><b>{q}</b></strike>", q),
                             ("display none", f"<div style='color:red; DISPLAY : none'><p>{q}</p></div>", q), ("hidden", f"<div hidden><br>{q}</div>", q), ("line through", f"<span style='text-decoration:line-through'>{q}</span>", q),
                             ("template", f"<template>{q}</template>", q), ("attribute", f"<img alt='{q}'>", q), ("comment", f"<!-- {q} -->x", q), ("style", f"<style>{q}</style>x", q)])

    def test_text_after_hidden_part_still_counts(self):
        q = "the fee is $9"
        for page in (f"<del>the fee is $5</del> {q}", f"<p hidden>x<p>{q}", f"<ul><li style='display:none'>x<li>{q}</ul>", f"<input hidden>{q}", f"<div hidden><p>x</div>{q}",
                     f"<script>if(a<b)'</p>'</script>{q}", f"<p>the <a href=x>fee</a> is <b>$9</b>", f"<!-- a > b -->{q}", f"<table><tr><td><s>x<td>{q}</table>", "the fee is &#36;9"):
            for m in (self.quotes, self.links):
                self.assertTrue(m(page, q), page)

    def test_tag_inside_a_number(self):
        for m in ("quotes", "links"):
            self.rejects(m, [("thousands", "paid $1,531<b>,000</b> total", "paid $1,531"), ("digits", "about 45<span>2</span> homes", "about 45"), ("percent", "rate 14<i>.9%</i>", "rate 14")])

    def test_footnote_after_a_price(self):
        for m in (self.quotes, self.links):
            self.assertTrue(m("an adjustment is $2.02.34 The cost", "an adjustment is $2.02"))
            self.assertTrue(m("an adjustment is $2.02<sup>34</sup> now", "an adjustment is $2.02"))
            self.assertFalse(m("an adjustment is $2.023 now", "an adjustment is $2.02"))

    def test_quote_checker_needs_no_extra_packages(self):
        code = ("import sys\nfor m in ('lxml','bs4','html5lib'): sys.modules[m]=None\n"
                "sys.path.insert(0,sys.argv[1]); import audit_tools as T; assert T.visible('<p>a<del>b</del> c</p>').split()==['a','c']")
        r = subprocess.run([sys.executable, "-B", "-c", code, str(REPO / "scripts")], capture_output=True, text=True)
        self.assertEqual(0, r.returncode, r.stderr)

    def test_links_glued_word(self):
        self.assertTrue(self.links("The current status of the subsidy contractfrom TRACS.", "The current status of the subsidy contract"))


class FetchAndRun(Sandbox):
    def test_00_fetch_failure_does_not_repin(self):
        """Run the real script with the network down. It has to stop, name the file, and leave the list and the folder as they were."""
        os.makedirs("data")
        before = (REPO / "data/SOURCES.csv").read_bytes()
        Path("data/SOURCES.csv").write_bytes(before)
        with mock.patch("urllib.request.urlopen", side_effect=OSError("no network")) as net, contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(SystemExit) as stop:
                runpy.run_path(str(REPO / "scripts/00_fetch.py"), run_name="__main__")
        self.assertTrue(net.called, "it has to try the download")
        for w in ("FAILED", rows("data/SOURCES.csv")[0]["file"]):
            self.assertIn(w, str(stop.exception.code))
        self.assertEqual(before, Path("data/SOURCES.csv").read_bytes())
        self.assertEqual([], [str(p) for p in Path("data/raw/epa").rglob("*") if p.is_file()])

    def test_fetch_keeps_pin(self):
        os.makedirs("data/raw/a")
        os.makedirs("audits/a")
        Path("audits/a/sources.txt").write_text("p.html | http://127.0.0.1:9/ | t\n")
        Path("data/raw/a/p.html").write_text("one")
        quiet(T.fetch, "audits/a")
        Path("data/raw/a/p.html").write_text("two")
        first, second = quiet(T.fetch, "audits/a"), quiet(T.fetch, "audits/a")
        self.assertIn("CHANGED", first[1])
        self.assertTrue(second[0] != 0 or "CHANGED" in second[1])

    def test_food_fetch_failure(self):
        os.makedirs("data/raw/food")
        os.makedirs("audits/02-food")
        os.makedirs("scripts")
        Path("data/raw/food/a.html").write_text("a")
        Path("scripts/food_sources.txt").write_text("a.html|http://127.0.0.1:9/a|A\nb.html|http://127.0.0.1:9/b|B\n")
        r = subprocess.run([sys.executable, "-B", str(REPO / "scripts/food_00_fetch.py")], capture_output=True, text=True)
        self.assertNotEqual(0, r.returncode)

    def test_run_all_finds_the_repo_from_any_folder(self):
        """A stand-in repo with one tiny script, so the real tables are never rebuilt here."""
        os.makedirs("repo/scripts")
        os.makedirs("elsewhere")
        shutil.copy(REPO / "scripts/run_all.py", "repo/scripts/run_all.py")
        run = lambda k: subprocess.run([sys.executable, "-B", "../repo/scripts/run_all.py", k], cwd="elsewhere", capture_output=True, text=True)
        self.assertNotEqual(0, run("food").returncode, "nothing to run has to be an error")
        Path("repo/scripts/food_00_x.py").write_text("open('ran.txt','w').write('x')")
        r = run("food")
        self.assertEqual(0, r.returncode, r.stderr)
        self.assertTrue(Path("repo/ran.txt").exists())
        Path("repo/scripts/food_00_x.py").write_text("raise SystemExit(1)")
        self.assertNotEqual(0, run("food").returncode)

    def test_failed_download_leaves_nothing_and_keeps_the_old_copy(self):
        class Reply(io.BytesIO):
            def __init__(self, body, status=200, size=None):
                super().__init__(body)
                self.status, self.headers = status, {"Content-Length": str(len(body) if size is None else size)}
        old = urllib.request.urlopen
        try:
            for name, body, status, size in (("empty", b"", 200, None), ("error page as a PDF", b"<html>403</html>", 200, None), ("blocked", b"%PDF-1.7", 403, None), ("cut short", b"%PDF-1.7", 200, 99)):
                urllib.request.urlopen = lambda *a, **k: Reply(body, status, size)
                Path("old.pdf").write_bytes(b"%PDF good")
                for p in ("new.pdf", "old.pdf"):
                    self.assertNotEqual(0, quiet(T.download, p, "http://x/")[0], name)
                self.assertEqual(["old.pdf"], sorted(os.listdir(".")), name)
                self.assertEqual(b"%PDF good", Path("old.pdf").read_bytes(), name)
            urllib.request.urlopen = lambda *a, **k: Reply(b"%PDF-1.7 fine")
            self.assertEqual(0, quiet(T.download, "new.pdf", "http://x/")[0])
            self.assertEqual(b"%PDF-1.7 fine", Path("new.pdf").read_bytes())
        finally:
            urllib.request.urlopen = old

    def test_changed_source_stops_every_fetcher(self):
        """Each list gets one wrong saved fingerprint. The script has to stop and leave the list alone. The four run side by side, each in its own folder."""
        def case(job):
            script, out, base = job
            root = Path(self.d).resolve() / f"case {script}"
            R = rows(out)
            for p in (root / out, root / "scripts/food_sources.txt"):
                p.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(REPO / "scripts/food_sources.txt", root / "scripts/food_sources.txt")
            for r in R:  # small stand-ins, so nothing is downloaded
                p = root / (base + r["file"])
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(r["file"].encode())
                r["sha256"] = sha(p)
            want, R[0]["sha256"] = R[0]["sha256"], "0" * 64
            with open(root / out, "w", newline="", encoding="utf8") as f:
                w = csv.DictWriter(f, list(R[0]))
                w.writeheader()
                w.writerows(R)
            before, runs = (root / out).read_bytes(), []
            for extra in ([], [], ["--accept"]):  # in this order: it has to refuse twice before a person says yes
                r = subprocess.run([sys.executable, "-B", str(REPO / f"scripts/{script}.py"), *extra], cwd=root, capture_output=True, text=True)
                runs.append((r.returncode, r.stdout, r.stderr, (root / out).read_bytes() == before))
            with open(root / out, encoding="utf8", newline="") as f:
                got = {r["file"]: r["sha256"] for r in csv.DictReader(f)}
            return script, runs, want, got[R[0]["file"]]
        jobs = (("00_fetch", "data/SOURCES.csv", "data/raw/epa/"), ("heat_00_fetch", "audits/03-heat/sources.csv", ""),
                ("water_00_fetch", "audits/04-upstream-water/sources.csv", ""), ("food_00_fetch", "audits/02-food/sources.csv", ""))
        with ThreadPoolExecutor(max_workers=4) as pool:
            done = list(pool.map(case, jobs))
        self.assertEqual([j[0] for j in jobs], [d[0] for d in done])
        for script, (*refused, accepted), want, got in done:
            for code, out, _, same in refused:
                self.assertNotEqual(0, code, script)
                self.assertIn("CHANGED", out, script)
                self.assertTrue(same, script + " changed the list")
            self.assertEqual(0, accepted[0], script + accepted[2])
            self.assertEqual(want, got, script)


def needs(*mods):
    import importlib.util
    gone = [m for m in mods if importlib.util.find_spec(m) is None]
    return unittest.skipIf(gone, "needs " + ", ".join(gone))


class LoudChecks(Sandbox):
    @needs("pdfplumber")
    def test_absent_needs_the_right_page(self):
        import food_03_check_quotes as F
        os.makedirs(F.R)
        fails = lambda f: [m for ok, m in F.check(f) if not ok]
        for f in F.ABSENT:
            Path(F.R + f).write_text("<html><body><h1>403 Forbidden</h1></body></html>")
            self.assertTrue([m for m in fails(f) if m.startswith("CANNOT TELL")], f)
        f = "farm_bill_2026_enrolled.html"
        good = "<pre>" + " x ".join(F.C[f])
        Path(F.R + f).write_text(good)
        self.assertEqual([], fails(f))
        Path(F.R + f).write_text(good + " summer EBT")
        self.assertTrue(fails(f))

    @needs("pdfplumber")
    def test_food_numbers_match_whole(self):
        import food_03_check_quotes as F
        os.makedirs(F.R)
        F.C["n.html"] = ["902.7"]
        try:
            Path(F.R + "n.html").write_text("total 1,902.75")
            self.assertFalse(F.check("n.html")[0][0])
            Path(F.R + "n.html").write_text("total 902.7 more")
            self.assertTrue(F.check("n.html")[0][0])
        finally:
            del F.C["n.html"]

    @needs("pdfplumber", "pandas")
    def test_heat_totals_stop_on_a_gap(self):
        import heat_01_extract as H
        self.assertEqual(0, quiet(H.total, "26", "cr", "states", 100, 100)[0])
        self.assertNotEqual(0, quiet(H.total, "26", "cr", "states", 98, 100)[0])
        self.assertNotEqual(0, quiet(H.total, "26", "cr", "tribes", 100, 100, 10783)[0])

    @needs("pandas")
    def test_housing_notices_a_stale_page(self):
        import housing_01_overdue as H
        Path("page.md").write_text("113 properties", encoding="utf8")
        self.assertEqual([], H.stale({"page.md": ["113 properties"]}))
        self.assertEqual(1, len(H.stale({"page.md": ["112 properties"]})))

    @needs("pandas")
    def test_housing_puts_newest_score_first(self):
        import pandas as pd
        import housing_01_overdue as H
        d = pd.Timestamp
        x = H.newest_first(pd.DataFrame([[1, 0, "Y", 9, "59b", d("2024-12-06"), 8, "96a", d("2026-10-01"), 7, "62c", d("2022-01-01"), "a", "b", "c", "d"],
                                         [2, 0, "Y", 9, "70b", d("2024-12-06"), 8, None, None, 7, None, None, "a", "b", "c", "d"]]))
        self.assertEqual([96, 59, 62], x.loc[0, ["n1", "n2", "n3"]].tolist())
        self.assertEqual(["96a", 8], x.loc[0, ["s1", "i1"]].tolist())
        self.assertEqual(70, x.loc[1, "n1"])

    def small_water(self, failing_buyers=0):
        """One supplier and one town that buys from it."""
        for d in ("data/raw/sdwa", "data/raw/water", "data/clean"):
            os.makedirs(d, exist_ok=True)
        T1 = dict(SDWA_PUB_WATER_SYSTEMS=("PWSID,PWS_ACTIVITY_CODE,PRIMARY_SOURCE_CODE,PWS_TYPE_CODE", "OK1020104,A,SW,CWS", "OK2000001,A,SWP,CWS"),
                  SDWA_FACILITIES=("PWSID,FACILITY_ACTIVITY_CODE,SELLER_PWSID,AVAILABILITY_CODE", "OK2000001,A,OK1020104,P"),
                  SDWA_VIOLATIONS_ENFORCEMENT=("PWSID,IS_HEALTH_BASED_IND,CONTAMINANT_CODE,COMPL_PER_BEGIN_DATE", "OK2000001,Y,2950,01/01/2025"))
        with zipfile.ZipFile("data/raw/sdwa/SDWA_latest.zip", "w") as z:
            for name, lines in T1.items():
                z.writestr(name + ".csv", "".join(",".join(f'"{v}"' for v in line.split(",")) + "\n" for line in lines))
        Path("data/clean/water_repeat.csv").write_text("pwsid,years,rule\nOK2000001,1,Stage 2 Disinfectants and Disinfection Byproducts Rule\n")
        Path("data/clean/water_upstream.csv").write_text(f"supplier,name,state,failing_buyers,buyers,buyer_people\nOK1020104,MADE UP SUPPLIER,OK,{failing_buyers},1,10\n")
        Path("data/clean/water_ok_projects.csv").write_text("id\nOK9999999\n")
        Path("data/clean/water_ok_priority.csv").write_bytes(b"old copy")

    def water_priority(self, plan="", code=0, optimize=0):
        """Run the real script with a stand-in for pdftotext. Returns the table it wrote. optimize=1 drops assert statements, as python -O does."""
        def convert(cmd, check=False, **k):
            self.assertEqual(["pdftotext", "-layout", "-enc", "UTF-8", "data/raw/water/ok_iup_2027.pdf", "-"], cmd)
            r = subprocess.CompletedProcess(cmd, code, plan.encode())
            if check:
                r.check_returncode()
            return r
        script = REPO / "scripts/water_06_recent.py"
        with mock.patch("subprocess.run", convert), contextlib.redirect_stdout(io.StringIO()):
            exec(compile(script.read_text(encoding="utf8"), str(script), "exec", optimize=optimize), {"__name__": "__main__"})
        with open("data/clean/water_ok_priority.csv", encoding="utf8", newline="") as f:
            return list(csv.DictReader(f))

    @needs("pandas")
    def test_water_reads_the_plan_itself(self):
        """An old text copy next to the PDF, just as new as the PDF, must not be used. A failed conversion must not publish."""
        self.small_water()
        P, out = Path("data/raw/water/ok_iup_2027.pdf"), Path("data/clean/water_ok_priority.csv")
        def old_copy(words):
            for p, t in ((P, "%PDF"), (P.with_suffix(".txt"), words)):
                p.write_text(t)
                os.utime(p, (1_790_000_000, 1_790_000_000))
        old_copy("project P40-1020104-01")
        self.assertEqual(["False"], [r["on_any_list"] for r in self.water_priority("nothing for this supplier")])
        old_copy("nothing for this supplier")
        self.assertEqual(["True"], [r["on_any_list"] for r in self.water_priority("project P40-1020104-01")])
        before = out.read_bytes()
        with self.assertRaises(subprocess.CalledProcessError):
            self.water_priority(code=1)
        self.assertEqual(before, out.read_bytes())

    @needs("pandas")
    def test_water_stops_before_writing_bad_counts(self):
        out = Path("data/clean/water_ok_priority.csv")
        for optimize in (0, 1):
            self.small_water(failing_buyers=1)
            with self.assertRaises(SystemExit) as stop:
                self.water_priority(optimize=optimize)
            self.assertIn("MADE UP SUPPLIER", stop.exception.code)
            self.assertEqual(b"old copy", out.read_bytes())
            self.small_water(failing_buyers=0)
            self.assertEqual(["OK1020104"], [r["supplier"] for r in self.water_priority(optimize=optimize)])

    @needs("pandas")
    def test_nursing_pool_cannot_point_to_one_state(self):
        """Counts are (state, zero group, additional group). The pooled row needs two states and 11 homes in both groups, or nothing is returned or written."""
        import pandas as pd
        import nursing_01_verify as V
        def homes(*states):
            return pd.DataFrame([(s, k) for s, z, a in states for k in ["zero"] * z + ["additional"] * a], columns=["state", "kind"])
        good = homes(("OH", 11, 11), ("AL", 10, 1), ("AK", 1, 10))
        self.assertEqual([(q, s, 22, 11, 11) for q in V.STATE_QUARTERS for s in ("OH", V.POOL)], [tuple(r.values()) for r in V.by_state(dict.fromkeys(V.STATE_QUARTERS, good))])
        os.makedirs("data/clean")
        for q in V.STATE_QUARTERS:
            for small in ([], [("AL", 10, 1)], [("AL", 2, 1), ("AK", 1, 2)], [("AL", 10, 1), ("AK", 10, 1)], [("AL", 1, 10), ("AK", 1, 10)]):
                H = dict.fromkeys(V.QUARTERS, good) | {q: homes(("OH", 11, 11), *small)}
                with self.assertRaises(SystemExit) as stop:
                    V.by_state(H)
                self.assertIn(q, stop.exception.code)
                class Pool:  # hands back made-up homes in place of the original files
                    __init__ = __exit__ = lambda self, *a: None
                    __enter__ = lambda self: self
                    map = lambda self, f, items: [{V.original: "", V.quarter: (H.get(x), pd.DataFrame(), set()), V.release: ()}[f] for x in items]
                with mock.patch.multiple(V, ProcessPoolExecutor=Pool, rows=lambda p: [], recount=lambda *a: {k: v[:2] for k, v in V.N.items()}), self.assertRaises(SystemExit) as stop:
                    V.originals()
                self.assertIn(q, stop.exception.code)
                self.assertEqual([], os.listdir("data/clean"))


class Claims(unittest.TestCase):
    def setUp(self):
        self.c = json.loads(text("claims.json"))

    def test_shape(self):
        for c in self.c:
            self.assertIn(c["label"], ("PROVEN", "LIKELY", "UNKNOWN"))
            self.assertTrue((REPO / c["audit"] / "README.md").exists(), c["id"])
            self.assertTrue(c["evidence"] and c["claim"] and c["would_be_false_if"])

    def test_ids_unique(self):
        self.assertEqual([], [k for k, n in collections.Counter(c["id"] for c in self.c).items() if n > 1])

    def test_evidence_paths(self):
        bad = [(c["id"], e) for c in self.c for e in c["evidence"]
               if not e.startswith("http") and not e.startswith("data/raw/") and not (REPO / e.split(" ")[0]).exists()]
        self.assertEqual([], bad)

    def test_corrections_count_matches_failure_page(self):
        t = text("CORRECTIONS.md")
        page = text("HOW-AGENTS-FAIL.md")
        self.assertIn(f"{len(re.findall(r'^- ', t, re.M))} entries", page)
        self.assertIn(f"{len(re.findall(r'^- ~~', t, re.M))} wrong claims", page)


class Sources(unittest.TestCase):
    LISTS = [("data/SOURCES.csv", "data/raw/epa/"), ("audits/02-food/sources.csv", ""), ("audits/03-heat/sources.csv", ""),
             ("audits/04-upstream-water/sources.csv", ""), ("audits/05-worker-credit/sources.csv", "data/raw/05-worker-credit/"),
             ("audits/06-failing-apartments/sources.csv", "data/raw/06-failing-apartments/"), ("audits/07-power-grid/sources.csv", "data/raw/07-power-grid/"),
             ("audits/08-nc-high-hazard-dams/sources.csv", "data/raw/08-nc-high-hazard-dams/"),
             ("audits/09-nursing-home-rn-blind-spot/sources.csv", "data/raw/09-nursing-home-rn-blind-spot/"),
             ("audits/10-nebraska-disaster-match/sources.csv", "data/raw/10-nebraska-disaster-match/")]

    def test_listed_once_with_real_fingerprints(self):
        for f, _ in self.LISTS:
            R = rows(f)
            self.assertEqual(len(R), len({r["file"] for r in R}), f)
            for r in R:
                self.assertRegex(r["sha256"], r"^[0-9a-f]{64}$")
                self.assertNotEqual(EMPTY_SHA, r["sha256"], r["file"])
                self.assertTrue(r["url"].startswith("https://"), r["file"])

    def test_local_files_match(self):
        n = 0
        for f, base in self.LISTS:
            for r in rows(f):
                p = REPO / (base + r["file"])
                if p.exists():
                    n += 1
                    self.assertEqual(r["sha256"], sha(p), p.name)
        if not n:
            self.skipTest("no data/raw here")


class CleanTables(unittest.TestCase):
    KEYS = dict(heat_formula_check=("fy", "state"), water_ok_projects=("id", "system", "points", "amount"), nursing_home_rn_states=("quarter", "state"),
                housing_past_due=("id", "state", "failed_on", "score"))  # the ID is blank on the rows we do not name

    def test_shape_and_keys(self):
        for p in sorted((REPO / "data/clean").glob("*.csv")):
            with open(p, encoding="utf8", newline="") as f:
                R = list(csv.reader(f))
            self.assertEqual({len(R[0])}, {len(r) for r in R}, p.name)
            self.assertFalse([v for r in R for v in r if v.lower() in ("nan", "inf", "-inf", "none")], p.name)
            key = [R[0].index(k) for k in self.KEYS.get(p.stem, (R[0][0],))]
            k = [tuple(r[i] for i in key) for r in R[1:]]
            self.assertEqual(len(k), len(set(k)), p.name)

    def test_state_tables_have_every_state(self):
        want = {r["state"] for r in clean("heat_allotments")}
        self.assertEqual(51, len(want))
        for t in ("heat_census_need", "heat_hhs_fy2019_bills", "heat_need_share_vintages", "heat_shutoffs", "heat_state_split", "food_summer_ebt_by_state"):
            self.assertEqual(want, {r["state"] for r in clean(t)}, t)
        for t in ("state_lead_lines", "reallotment_gap_by_state"):
            self.assertEqual(want | {"Puerto Rico"}, {r["state"] for r in clean(t)}, t)

    def test_lead(self):
        R = clean("state_lead_lines")
        s = lambda k: sum(num(r[k]) for r in R)
        self.assertEqual(9188545, s("lines_2021_survey"))
        self.assertEqual(3956383 - 329, s("lines_2025_inventory"))  # EPA's total less the Virgin Islands
        self.assertEqual(1132031000, s("reallot_fy23_dec2025") + s("reallot_fy24_dec2025"))
        for y in ("fy23", "fy24", "fy25", "fy26"):
            low = min(num(r["allot_" + y]) for r in R)
            self.assertAlmostEqual(.01, low / s("allot_" + y) * (.985 if y != "fy26" else 1), delta=.0003, msg=y)  # 1% legal minimum
        g = clean("reallotment_gap_by_state")
        for r in g:
            self.assertAlmostEqual(num(r["total"]), num(r["fy23"]) + num(r["fy24"]), delta=.01)
        self.assertAlmostEqual(0, sum(num(r["total"]) for r in g), delta=5)
        self.assertEqual(164, round(sum(max(num(r["total"]), 0) for r in g) / 1e6))

    def test_heat(self):
        A = clean("heat_allotments")
        for k in ("pct_1981", "pct_need_fy21"):
            self.assertAlmostEqual(100, sum(num(r[k]) for r in A), delta=.01)
        for r in A:
            for y in ("25", "26"):
                self.assertAlmostEqual(num(r[f"fy{y}_regular_gross"]), sum(num(r[f"fy{y}_{a}_{b}"]) for a in ("cr", "final") for b in ("state", "tribal")), delta=1)
        S = clean("heat_state_split")
        for k in ("paid_share", "pct_need_census24"):
            self.assertAlmostEqual(100, sum(num(r[k]) for r in S), delta=.01)
        for k in ("override_removed", "straight_need_hhs21", "straight_need_census24"):  # money moves, none appears
            self.assertAlmostEqual(0, sum(num(r["chg_" + k]) for r in S), delta=20000)  # need shares are stored to 4 decimals of a percent
        self.assertEqual(29, sum(num(r["chg_override_removed"]) < 0 for r in S))  # README: 28 states and DC

    def test_heat_state_totals_match_printed(self):
        A = clean("heat_allotments")
        for k, want in (("fy26_cr_state", 3554500706), ("fy26_final_state", 414657319), ("fy27_first90_state", 3569741735), ("fy25_cr_tribal", 41088527), ("fy27_first90_tribal", 43965767)):
            self.assertEqual(want, sum(num(r[k]) for r in A), k)

    def test_heat_fy26_tribal_totals_match_printed(self):
        A = clean("heat_allotments")
        self.assertEqual((41289948, 4803963), tuple(sum(num(r[k]) for r in A) for k in ("fy26_cr_tribal", "fy26_final_tribal")))
        wa = next(r for r in A if r["state"] == "Washington")
        self.assertEqual((2810018, 314147), (num(wa["fy26_cr_tribal"]), num(wa["fy26_final_tribal"])))

    def test_food(self):
        E = {r["state"].lower().replace(" ", "-").replace("district-of-columbia", "dc"): r for r in clean("food_summer_ebt_by_state")}
        M = {r["state"]: r for r in clean("food_usda_map_by_date")}
        self.assertEqual(set(E), set(M))
        for s, r in E.items():
            self.assertAlmostEqual(120 * num(r["eligible_children_usda"]), num(r["benefit_dollars_usda"]), delta=60000, msg=s)
            self.assertEqual(r["status_2024"], M[s]["2024-08-01"])
            self.assertEqual(r["status_2026"], M[s]["live 2026-12-22"])
            self.assertEqual(r["status_2026"] == "Not participating", r["scaled_dollars_2026"] != "", s)
        self.assertEqual(11, sum(r["status_2026"] == "Not participating" for r in E.values()))
        self.assertTrue(M["oklahoma"]["live 2026-12-22"].startswith("Tribes"))

    def test_water(self):
        W = clean("water_repeat")
        for r in W:
            self.assertRegex(r["pwsid"], r"^([A-Z]{2}|\d\d)[A-Z0-9]{7}$")  # nine characters, leading zeros kept
            self.assertTrue(1 <= int(r["years"]) <= 11 and int(r["since2022"]) <= int(r["years"]) and 2016 <= int(r["last"]) <= 2026)
        five = [r for r in W if int(r["years"]) >= 5]
        self.assertEqual(1604, len(five))
        self.assertAlmostEqual(6.9, sum(int(r["people"]) for r in five) / 1e6, delta=.05)
        U = clean("water_upstream")
        self.assertTrue(all(0 < int(r["failing_buyers"]) <= int(r["buyers"]) for r in U))
        ok = {r["supplier"]: r for r in U if r["state"] == "OK"}
        P = clean("water_ok_priority")
        self.assertEqual(set(ok), {r["supplier"] for r in P})
        self.assertEqual(43, len(P))
        for r in P:
            self.assertEqual(r["failing_buyers"], ok[r["supplier"]]["failing_buyers"])
            self.assertLessEqual(int(r["still_failing_since_2024"]), int(r["failing_seen"]))
            self.assertFalse(r["on_general_list"] == "True" and r["on_any_list"] == "False")
        two = [r for r in P if int(r["still_failing_since_2024"]) >= 2]
        self.assertEqual((13, 7), (len(two), sum(r["on_any_list"] == "False" for r in two)))
        L = [r for r in clean("water_ok_projects") if r["fundable"] == "True"]
        self.assertEqual((76, 216903537), (len(L), round(sum(num(r["amount"]) for r in L))))

    def test_water_sort_is_total(self):
        W = clean("water_repeat")
        self.assertTrue(W == sorted(W, key=lambda r: (-int(r["years"]), -int(r["people"]), r["pwsid"])))  # assertEqual would diff 14,804 rows and hang

    def test_grid(self):
        for t in ("grid_utilities", "grid_first_test"):
            for r in clean(t):
                self.assertAlmostEqual(num(r["change"]), num(r["minutes_2022_25"]) / num(r["minutes_2013_16"]) - 1, delta=.01, msg=r["utility"])

    @needs("pandas", "numpy")
    def test_grid_rebuild_rejects_bad_minutes(self):
        """Run the real script on small copies. A number that does not match has to stop it before the published table is touched."""
        audit, table, gaz = "audits/07-power-grid", "data/clean/grid_utilities.csv", "data/raw/07-power-grid/2025_Gaz_state_national.zip"
        G = json.loads(text(audit + "/utility_grid_data.geojson"))
        states = {f["properties"]["states"].split("/")[0]: tuple(f["geometry"]["coordinates"]) for f in G["features"]}
        G["features"][0]["geometry"]["coordinates"][0] += 1
        with tempfile.TemporaryDirectory(prefix="pg_") as top:
            def start(name, old=None, minutes=False, census=False, moved=False):
                d = Path(top) / name
                for p in ("scripts/grid_01_analyze.py", "data/clean/grid_yearly.csv", "data/clean/grid_prices.csv", "outreach/oregon-ue473-pge.md", "outreach/new-mexico-26-0000205-pnm.md"):
                    (d / p).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy(REPO / p, d / p)
                shutil.copytree(REPO / audit, d / audit)
                if old:
                    (d / table).write_bytes(old)
                if minutes:
                    with open(d / "data/clean/grid_yearly.csv", encoding="utf8", newline="") as f:
                        R = list(csv.DictReader(f))
                    row, = [r for r in R if r["utility_year"] == "146-2013"]
                    self.assertEqual(48, float(row["minutes"]))
                    row["minutes"] = "999"
                    with open(d / "data/clean/grid_yearly.csv", "w", encoding="utf8", newline="") as f:
                        w = csv.DictWriter(f, list(R[0]), lineterminator="\n")
                        w.writeheader()
                        w.writerows(R)
                if census:
                    (d / gaz).parent.mkdir(parents=True)
                    with zipfile.ZipFile(d / gaz, "w") as z:
                        z.writestr("states.txt", "USPS\tINTPTLAT\tINTPTLONG  \n" + "".join(f"{s}\t{lat}\t{lon}\n" for s, (lon, lat) in states.items()))
                if moved:
                    (d / audit / "utility_grid_data.geojson").write_text(json.dumps(G), encoding="utf8")
                files = sorted(os.listdir(d / "data/clean"))
                return d, files, subprocess.Popen([sys.executable, "-B", str(d / "scripts/grid_01_analyze.py")], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            d, _, r = start("good")
            out, done, map_ok = r.communicate()[0], "ALL STATED NUMBERS MATCH", "map points match the Census"
            self.assertEqual(0, r.returncode, out)
            self.assertIn(done, out)
            self.assertRegex(out, "skipped.*" + re.escape(gaz))
            self.assertNotIn(map_ok, out)
            good = (d / table).read_bytes()
            R = list(csv.DictReader(io.StringIO(good.decode("utf8"))))
            self.assertEqual((103, 8), (len(R), sum(r["reviewed"] == "True" for r in R)))
            # Side by side: name, how it is changed, what it has to say
            cases = [("table", dict(old=good, minutes=True), "MISMATCH AES Indiana"), ("no table", dict(minutes=True), "MISMATCH AES Indiana"),
                     ("census", dict(old=good, census=True), map_ok), ("moved point", dict(old=good, census=True, moved=True), "MISMATCH map point")]
            runs = [start(name, **how) for name, how, _ in cases]
            outs = [r.communicate()[0] for _, _, r in runs]
            for (name, how, says), (d, files, r), out in zip(cases, runs, outs):
                self.assertEqual(name == "census", r.returncode == 0, f"{name}: {out}")
                self.assertEqual((name == "census",) * 2, (done in out, map_ok in out), f"{name}: {out}")
                self.assertIn(says, out, name)
                self.assertEqual(files, sorted(os.listdir(d / "data/clean")), name)
                if "old" in how:
                    self.assertEqual(good, (d / table).read_bytes(), name)

    def test_dams(self):
        import dams_01_verify as V
        D, P = clean("nc_dams_reconciled"), clean("nc_dams_plan_answers")
        self.assertEqual((120, 1435), (len(D), len(P)))
        self.assertEqual(V.GROUPS, dict(collections.Counter(r["group"] for r in D)))
        self.assertEqual([], [r["nid_id"] for r in D if r["group"] != V.group(r)])
        ok = [r for r in D if r["group"] == V.SCREEN]
        self.assertEqual({"Private": 84, "Local Government": 3}, dict(collections.Counter(r["owner_type"] for r in ok)))
        self.assertEqual(81, sum(r["state_hazard_2023"] == "High" and r["state_eap_2023"] == "N" for r in ok))
        trap = {r["nid_id"] for r in P if r["nid_eap"] == "Yes" and r["state_eap"] == "Yes, Not Approved" and r["state_id_in_nid"] == r["state_id_in_state_file"]}
        self.assertEqual((437, set()), (len(trap), trap & {r["nid_id"] for r in D}))
        F = json.loads(text("audits/08-nc-high-hazard-dams/high_hazard_dams.geojson"))["features"]
        self.assertEqual((626, 626), (len(F), sum(f["geometry"] is None for f in F)))
        self.assertEqual({r["nid_id"]: r["group"] for r in D}, {f["properties"]["nid_id"]: f["properties"]["state_check"] for f in F if f["properties"]["state"] == "North Carolina"})

    def test_dams_check_stops_on_a_changed_number(self):
        """Run the real script on a small copy: it has to pass, then fail after one plan entry is changed."""
        with tempfile.TemporaryDirectory(prefix="pg_") as d:
            d = Path(d)
            for p in ("scripts/dams_01_verify.py", "data/clean/nc_dams_reconciled.csv", "data/clean/nc_dams_plan_answers.csv", "outreach/nc-deq-high-hazard-dams.md"):
                (d / p).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(REPO / p, d / p)
            shutil.copytree(REPO / "audits/08-nc-high-hazard-dams", d / "audits/08-nc-high-hazard-dams")
            run = lambda: subprocess.run([sys.executable, "-B", str(d / "scripts/dams_01_verify.py")], capture_output=True, text=True)
            r = run()
            self.assertEqual(0, r.returncode, r.stdout + r.stderr)
            p = d / "data/clean/nc_dams_plan_answers.csv"
            t = p.read_text(encoding="utf8")
            p.write_text(t.replace("Yes, Not Approved", "Yes, Approved", 1), encoding="utf8")
            r = run()
            self.assertNotEqual(0, r.returncode)
            self.assertIn("MISMATCH", r.stdout)

    def test_dams_have_no_room_for_a_name(self):
        """Every column is an ID, a date, a county or a word from a short fixed list, so an owner's name or a dam's name cannot slip in."""
        import dams_01_verify as V
        nid, sid, day = r"[A-Z]{2,3}[A-Z0-9]?\d{4,6}", r"[A-Z]{3,5}-\d{3}", r"(\d{4}-\d\d-\d\d)?"
        words = lambda *w: "(" + "|".join(map(re.escape, w)) + ")?"
        owner, cond = words("Private", "Local Government", "State", "Federal", "Public Utility", "Not Listed"), words("Poor", "Unsatisfactory", "Fair", "Satisfactory", "Not Rated", "Not Available")
        haz, eap, yn = words("High", "Intermediate", "Low"), words("No", "Yes, Approved", "Yes, Not Approved"), words("Yes", "No")
        status = words("IMPOUNDING", "DRAINED", "BREACHED", "FAILED", "RECLAIMED", "DRY DETENTION", "PROPOSED")
        want = dict(zip(V.NC_FIELDS, (nid, sid, r"[A-Z][A-Za-z ]+", owner, cond, yn, yn, status, haz, cond, eap, day, day, day, haz, words("N", "Y"), words(*V.GROUPS))))
        plans = dict(zip(V.PLAN_FIELDS, (nid, r"([A-Za-z]{3,5}-\d{3}|[\d -]+)", f"({sid})?", cond, yn, eap, haz, status)))
        for t, w in (("nc_dams_reconciled", want), ("nc_dams_plan_answers", plans)):
            R = clean(t)
            self.assertEqual(list(w), list(R[0]), t)
            self.assertEqual([], [(r["nid_id"], k) for r in R for k, pat in w.items() if not re.fullmatch(pat, r[k])], t)
        for r in clean("nc_dams_reconciled"):
            self.assertEqual(r["state_id"].split("-")[0], r["county"].replace(" ", "")[:5].upper(), r["nid_id"])
        G = json.loads(text("audits/08-nc-high-hazard-dams/high_hazard_dams.geojson"))
        self.assertEqual({"type", "name", "description", "metadata", "features"}, set(G))
        for f in G["features"]:
            q = f["properties"]
            self.assertEqual({"type", "geometry", "properties"}, set(f))
            self.assertEqual(V.MAP_FIELDS, list(q))
            for k, pat in dict(nid_id=nid, owner_type=owner, condition=cond, condition_date=day, last_inspection_date=day, record_updated=day, state_check=words(V.UNCHECKED, *V.GROUPS), eap_state=eap, status_state=status).items():
                self.assertRegex(q[k] or "", f"^{pat}$", q["nid_id"])
        for p in ("audits/08-nc-high-hazard-dams/README.md", "audits/08-nc-high-hazard-dams/findings.json", "outreach/nc-deq-high-hazard-dams.md"):
            self.assertEqual([], re.findall(r"\b[A-Z][a-z]+ (?:#?\d+ )?Dam\b(?! Safety)", text(p)), p)

    def test_dams_names_against_the_federal_file(self):
        import dams_01_verify as V
        if not (REPO / V.R / "nid_nation.csv").exists():
            raise unittest.SkipTest("no data/raw here")
        os.chdir(REPO)
        try:
            hits, n = V.named({r["NID ID"]: r for r in V.national()[1] if V.on_screen(r)})
        finally:
            os.chdir(START)
        self.assertGreater(n, 800)
        self.assertEqual([], hits)

    def test_nursing_counts(self):
        """Recount the arithmetic without the script's own list of stated numbers."""
        N = {r["measure"]: (num(r["value"]), num(r["out_of"])) for r in clean("nursing_home_rn_summary")}
        want = dict(additional_2026Q2=(357, 14474), zero_2026Q2=(269, 14474), additional_2022Q4=(804, 14703), zero_2022Q4=(1013, 14703), cited_additional=(44, 351), cited_none=(152, 10457),
                    icon_oct08_4_plus=(0, 38), icon_oct28_4_plus=(0, 37), icon_dec02_4_plus=(0, 38), christmas_zero=(216, 14355), christmas_some_staff=(194, 216), thursday_zero_median=(42, 0), thursday_some_staff_mean=(28.5, 0))
        self.assertEqual(want, {k: N[k] for k in want})
        self.assertEqual((626, 1817), tuple(N["zero_" + q][0] + N["additional_" + q][0] for q in ("2026Q2", "2022Q4")))
        rate = lambda k: N[k][0] / N[k][1]
        self.assertEqual("8.62", f"{rate('cited_additional') / rate('cited_none'):.2f}")
        S = clean("nursing_home_rn_states")
        for q in ("2022Q4", "2026Q2"):
            tot = lambda k: sum(int(r[k]) for r in S if r["quarter"] == q)
            self.assertEqual((N["zero_" + q][1], N["zero_" + q][0], N["additional_" + q][0]), (tot("homes_with_residents"), tot("zero_group"), tot("additional_group")), q)
        by = {c["id"]: c for c in json.loads(text("claims.json")) if c["audit"] == "audits/09-nursing-home-rn-blind-spot"}
        self.assertEqual(["09-" + x for x in "abcdefg"], list(by))
        self.assertEqual("LIKELY", by["09-e"]["label"])

    def test_nursing_check_stops_on_a_changed_number_or_a_provider_number(self):
        """Run the real script on small copies, side by side: the clean one has to pass, and each broken one has to fail."""
        def spoil(d, p, a, b):
            t = (d / p).read_text(encoding="utf8")
            self.assertIn(a, t, p)
            (d / p).write_text(t.replace(a, b, 1), encoding="utf8")
        page = "audits/09-nursing-home-rn-blind-spot/README.md"
        broken = [None, ("data/clean/nursing_home_rn_summary.csv", "additional_2026Q2,357", "additional_2026Q2,358"), ("data/clean/nursing_home_rn_states.csv", "OH,920,18,49", "OH,920,18,48"), (page, "**0 of 37**", "**1 of 37**"),
                  (page, "## The short version", "## The short version\n\nHome 015" + "009"), ("outreach/cms-nursing-home-rn-alert.md", "DRAFT / NOT SENT", "SENT")]
        with tempfile.TemporaryDirectory(prefix="pg_") as top:
            runs = []
            for i, b in enumerate(broken):
                d = Path(top) / str(i)
                for p in ("scripts/nursing_01_verify.py", "data/clean/nursing_home_rn_summary.csv", "data/clean/nursing_home_rn_states.csv", "outreach/cms-nursing-home-rn-alert.md"):
                    (d / p).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy(REPO / p, d / p)
                shutil.copytree(REPO / "audits/09-nursing-home-rn-blind-spot", d / "audits/09-nursing-home-rn-blind-spot")
                if b:
                    spoil(d, *b)
                runs.append(subprocess.Popen([sys.executable, "-B", str(d / "scripts/nursing_01_verify.py")], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
            for b, r in zip(broken, runs):
                out = r.communicate()[0]
                self.assertEqual(bool(b), r.returncode != 0, f"{b}: {out}")
                self.assertEqual(bool(b), "MISMATCH" in out, f"{b}: {out}")

    def test_nursing_names_no_home(self):
        """Totals only: fixed files, fixed columns, state codes or the pooled row, no small state count, and nothing shaped like a provider number or a home's name."""
        import nursing_01_verify as V
        folder = "audits/09-nursing-home-rn-blind-spot/"
        self.assertEqual(["README.md", "findings.json", "sources.csv"], sorted(os.listdir(REPO / folder)))
        N, S = clean("nursing_home_rn_summary"), clean("nursing_home_rn_states")
        self.assertEqual([["measure", "value", "out_of", "what_it_is"], ["quarter", "state", "homes_with_residents", "zero_group", "additional_group"]], [list(N[0]), list(S[0])])
        self.assertLess(len(N), 100)
        for r in N:
            self.assertRegex(r["value"] + "|" + r["out_of"], r"^\d+(\.5)?\|\d*$")
        for r in S:
            self.assertRegex(r["state"], r"^([A-Z]{2}|All others, pooled)$")
            self.assertGreaterEqual(min(int(r["zero_group"]), int(r["additional_group"])), 11, r["state"])
        mine = [c for c in json.loads(text("claims.json")) if c["audit"] == folder[:-1]]
        files = {p: text(p) for p in ("data/clean/nursing_home_rn_summary.csv", "data/clean/nursing_home_rn_states.csv", "outreach/cms-nursing-home-rn-alert.md", "scripts/nursing_01_verify.py", *[folder + f for f in os.listdir(REPO / folder)])}
        for p, t in {**files, "claims.json": json.dumps(mine, ensure_ascii=False)}.items():
            self.assertEqual(0, len(re.findall(V.CCN, t)), p)
            self.assertEqual([], re.findall("[\u2012-\u2015]", t), p)
            self.assertEqual([], re.findall(r"\b[A-Z][a-z]+ (?:Nursing (?:Home|Center|and)|Care Center|Rehab\w*|Manor|Healthcare|Health Care)\b", t.replace("Skilled Nursing", "")), p)
        self.assertRegex("home 015" + "009 here", V.CCN)
        found = [str(p.relative_to(REPO)) for d in ("audits", "data/clean", "outreach", "leads", "scripts") for p in (REPO / d).rglob("*") if re.search(r"nursing_homes_(staffing|flagged)|nurs.*geojson", p.name)]
        self.assertEqual([], found)

    def test_nursing_names_against_the_federal_file(self):
        import nursing_01_verify as V
        os.chdir(REPO)
        try:
            f = V.path("pdc/NH_ProviderInfo_Nov2026.csv")
            if not os.path.exists(f):
                raise unittest.SkipTest("no data/raw here")
            with open(f, encoding="utf-8-sig", newline="") as o:
                R = list(csv.DictReader(o))
            ids = {r["CMS Certification Number (CCN)"] for r in R}
            names = {r[k] for r in R for k in ("Provider Name", "Legal Business Name", "Chain Name") if r[k]}
            self.assertGreater(len(ids), 14000)
            self.assertEqual([], [i for i in ids if not re.fullmatch(V.CCN, i)])
            self.assertEqual([], V.leaks(ids, names))
            self.assertTrue(V.leaks(ids | {"official"}, names), "the search itself has to work")
            self.assertTrue(V.leaks(ids, names | {"Registered Nurse"}), "the search itself has to work")
        finally:
            os.chdir(START)

    def test_disaster_counts(self):
        """Add up the table without the script's own list of stated numbers."""
        R = clean("cdbg_dr_2027_grants")
        G = [r for r in R if r["kind"] == "grant"]
        V = {r["id"]: Decimal(r["value"]) for r in R if r["kind"] != "grant"}
        self.assertEqual((8, 133444000, 120609921), (len(G), *(sum(int(r[k]) for r in G) for k in ("undrawn_2026_09_01", "undrawn_2026_11_01"))))
        ne = next(r for r in G if r["id"] == "B-19-DF-31-0001")
        self.assertEqual(("2027-07-07", "48660033"), (ne["end_date"], ne["undrawn_2026_11_01"]))
        self.assertTrue(all(r["end_date"].startswith("2027-") and int(r["undrawn_2026_11_01"]) <= int(r["undrawn_2026_09_01"]) <= int(r["award"]) for r in G))
        self.assertEqual(Decimal("52604783.19"), V["nebraska_award"] - V["nebraska_drawn"])
        self.assertEqual((Decimal("116317.54"), Decimal("0.00"), Decimal("10032689.32")), (V["plattsmouth_spent_ded"], V["plattsmouth_spent_military"], V["plattsmouth_estimate"]))
        self.assertEqual(V["plattsmouth_drawn"], V["plattsmouth_spent_ded"] + V["plattsmouth_spent_military"])
        by = {c["id"]: c for c in json.loads(text("claims.json")) if c["audit"] == "audits/10-nebraska-disaster-match"}
        self.assertEqual(["10-" + x for x in "abcdefg"], list(by))
        self.assertEqual(("LIKELY", "UNKNOWN"), (by["10-f"]["label"], by["10-g"]["label"]))

    def test_disaster_check_stops_on_a_changed_number(self):
        """Run the real script on small copies, side by side: the clean one has to pass, and each broken one has to fail."""
        a, t, letter = "audits/10-nebraska-disaster-match", "data/clean/cdbg_dr_2027_grants.csv", "outreach/nebraska-ded-plattsmouth.md"
        broken = [None, (t, "48660033", "48660034"), (t, "2027-07-07", "2028-07-07"), (t, "plattsmouth_spent_military,plattsmouth,NE,,,,,,,0.00", "plattsmouth_spent_military,plattsmouth,NE,,,,,,,116317.54"), (t, "10032689.32", "10032639.32"), (a + "/README.md", "$120,609,921", "$120,609,912"),
                  (a + "/findings.json", '"undrawn_2026_11_01": 48660033', '"undrawn_2026_11_01": 1'), (a + "/grants_2027.geojson", '"state":"NE"', '"state":"IA"'), (letter, "DRAFT / NOT SENT", "SENT")]
        with tempfile.TemporaryDirectory(prefix="pg_") as top:
            runs = []
            for i, b in enumerate(broken):
                d = Path(top) / str(i)
                for p in ("scripts/disaster_01_verify.py", t, letter):
                    (d / p).parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy(REPO / p, d / p)
                shutil.copytree(REPO / a, d / a)
                if b:
                    s = (d / b[0]).read_text(encoding="utf8")
                    self.assertIn(b[1], s, b[0])
                    (d / b[0]).write_text(s.replace(b[1], b[2], 1), encoding="utf8")
                runs.append(subprocess.Popen([sys.executable, "-B", str(d / "scripts/disaster_01_verify.py")], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
            for b, r in zip(broken, runs):
                out = r.communicate()[0]
                self.assertEqual(bool(b), r.returncode != 0, f"{b}: {out}")
                self.assertEqual(bool(b), "MISMATCH" in out, f"{b}: {out}")

    def test_disaster_stays_small_and_a_draft(self):
        """Four small files, no long dashes, no dollars on the map, and the limits stay on the page."""
        a = "audits/10-nebraska-disaster-match/"
        self.assertEqual(["README.md", "findings.json", "grants_2027.geojson", "sources.csv"], sorted(os.listdir(REPO / a)))
        self.assertLess(sum((REPO / a / f).stat().st_size for f in os.listdir(REPO / a)), 500_000)
        mine = json.dumps([c for c in json.loads(text("claims.json")) if c["audit"] == a[:-1]], ensure_ascii=False)
        for p, t in {"claims.json": mine, **{p: text(p) for p in ("data/clean/cdbg_dr_2027_grants.csv", "outreach/nebraska-ded-plattsmouth.md", "scripts/disaster_01_verify.py", *[a + f for f in os.listdir(REPO / a)])}}.items():
            self.assertEqual([], re.findall("[\u2012-\u2015]", t), p)
        for f in json.loads(text(a + "grants_2027.geojson"))["features"]:
            self.assertLessEqual(set(f["properties"]), {"fips", "county", "state", "fema_disasters", "grants", "grant_end_dates", "place"})
        page = text(a + "README.md")
        for w in ("**Status: draft.", "This is not a national total.", "housing included", "It is not the city's own ledger", "nothing has been sent"):
            self.assertIn(w, page)
        self.assertTrue(text("outreach/nebraska-ded-plattsmouth.md").startswith("# DRAFT / NOT SENT"))

    def test_housing(self):
        H = clean("housing_past_due")
        ids = {r["id"]: r for r in H if r["id"]}
        self.assertTrue(all(num(r["score"]) < 60 and int(r["months_since"]) >= 15 for r in H))
        A = [r for r in H if int(r["homes_active_contract"])]
        page = text("audits/06-failing-apartments/README.md")
        for n in (f"**{len(H)} properties had a failing score", f"| **{len(A)}** | **{sum(int(r['homes_active_contract']) for r in A):,}** |"):
            self.assertIn(n, page)
        *L, held = json.loads(text("audits/06-failing-apartments/lookups.json"))
        low = [r for r in A if num(r["score"]) <= 30]
        self.assertEqual((27, 3168), (len(low), sum(int(r["homes_active_contract"]) for r in low)))
        self.assertEqual({r["id"] for r in low if r["id"]}, {r["id"] for r in L})
        unnamed = [int(r["homes_active_contract"]) for r in low if not r["id"]]  # counted, not named
        self.assertEqual((held["properties"], held["homes"]), (len(unnamed), sum(unnamed)))
        for k in ("properties", "homes"):
            self.assertEqual(held[k], sum(o[k] for o in held["outcomes"].values()))
        for r in L:
            self.assertEqual((r["homes"], float(r["score"]), r["failed_on"]), (int(ids[str(r["id"])]["homes_active_contract"]), num(ids[str(r["id"])]["score"]), ids[str(r["id"])]["failed_on"]))
        self.assertLessEqual({r["id"] for r in rows("audits/06-failing-apartments/known_outcomes.csv")}, set(ids))

    def test_housing_no_newer_score_in_hud_file(self):
        f = REPO / "data/raw/06-failing-apartments/mf_scores.xls"
        try:
            import pandas as pd, xlrd  # noqa: F401
        except ImportError:
            raise unittest.SkipTest("needs pandas and xlrd")
        if not f.exists():
            raise unittest.SkipTest("no data/raw here")
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            x = pd.read_excel(f)
        H = {r["id"]: r["failed_on"] for r in clean("housing_past_due") if r["id"]}  # rows we do not name have no ID to look up
        x = x[x["REMS Property Id"].astype(str).isin(H)]
        newer = x[(x["Release Date 2"] > x["Release Date 1"]) | (x["Release Date 3"] > x["Release Date 1"])]
        self.assertEqual([], newer["Property Name"].str.strip().tolist())
        newest = x.set_index(x["REMS Property Id"].astype(str))[["Release Date 1", "Release Date 2", "Release Date 3"]].max(axis=1).dt.date.astype(str)
        self.assertEqual(H, newest.to_dict())


class SiteBuilder(unittest.TestCase):
    """docs/build_site_data.py in check mode. A stand-in for git serves the files in this folder, so what you have not committed yet is tested too."""
    SCRIPT = REPO / "docs/build_site_data.py"
    PAGE, SENTENCE = "audits/09-nursing-home-rn-blind-spot/README.md", "without setting off the zero-hour alert"

    def setUp(self):
        r = subprocess.run(["git", "-c", "core.quotepath=off", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=REPO, capture_output=True) if shutil.which("git") else None
        if not r or r.returncode:
            self.skipTest("needs a git checkout")
        here = [f for f in r.stdout.decode("utf8").splitlines() if (REPO / f).exists()]  # new files count, deleted ones do not
        self.files, self.shown = "\n".join(here).encode("utf8"), []

    @contextlib.contextmanager
    def commits(self, **without):
        """origin/main and HEAD both hold the files here. without names one where an audit page has lost a sentence the site relies on."""
        names = {"origin/main": "a" * 40, "HEAD": "b" * 40}
        def git(cmd, **k):
            _, what, *rest = cmd
            if what == "rev-parse":
                out = names[rest[0]].encode()
            elif what == "show":
                self.shown.append(rest[0])
                commit, path = rest[0].split(":")
                out = (REPO / path).read_bytes().replace(b"\r\n", b"\n")
                if path == self.PAGE and commit == names.get(without.get("without")):
                    out = out.replace(self.SENTENCE.encode(), b"")
            else:
                out = {"ls-tree": self.files, "diff": b""}[what]
            return types.SimpleNamespace(stdout=out)
        with mock.patch("subprocess.run", git), mock.patch("pathlib.Path.write_text", side_effect=AssertionError("check mode wrote a file")), mock.patch("pathlib.Path.mkdir", side_effect=AssertionError("check mode made a folder")):
            yield

    def build(self, *args, **without):
        """Run it the way the command line does. Returns why it stopped, or None, and what it printed."""
        said = io.StringIO()
        with self.commits(**without), mock.patch("sys.argv", [str(self.SCRIPT), *args]), contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
            try:
                runpy.run_path(str(self.SCRIPT), run_name="__main__")
                return None, said.getvalue()
            except SystemExit as e:
                return e.code, said.getvalue()

    def test_check_reads_the_commit_it_is_given(self):
        self.assertIn(self.SENTENCE, text(self.PAGE))
        stopped, said = self.build("--check", "--ref", "HEAD", without="origin/main")
        self.assertIsNone(stopped, said)
        self.assertIn("Every check passed. Nothing was written.", said)
        self.assertEqual(len(set(self.shown)), len(self.shown), "each file is read from git once")
        self.assertEqual({"b" * 40}, {x.split(":")[0] for x in self.shown})
        read = {x.split(":")[1] for x in self.shown}
        self.assertEqual(set(), read & {"README.md", "HANDOFF.md"}, "the front page and the diary are not sources for the site")
        self.assertLessEqual({"audits/index.json", "RESULTS.md", "STANDARDS.md", "HARNESS.md", "HOW-AGENTS-FAIL.md", "CORRECTIONS.md"} | {f"audits/{a['slug']}/README.md" for a in json.loads(text("audits/index.json"))}, read)
        stopped, _ = self.build("--check", "--ref", "HEAD", without="HEAD")
        self.assertIn(self.PAGE + " no longer contains", stopped)
        stopped, said = self.build("--check", without="HEAD")
        self.assertIsNone(stopped, said)  # origin/main unless told otherwise

    def test_only_a_check_can_read_another_commit(self):
        self.assertEqual(2, self.build("--ref", "HEAD")[0])
        self.assertEqual([], self.shown)

    def test_counts_the_pages_state_in_words(self):
        """index.html says ten audits and five maps in its title, its link preview and the text shown without JavaScript."""
        import importlib.util
        for what, add in (("audit count in public copy: got 11, expected 10", lambda B, audits: audits.append(audits[0])), ("map count in public copy: got 6, expected 5", lambda B, audits: B.META.append(B.META[0]))):
            with self.commits(), contextlib.redirect_stdout(io.StringIO()):
                spec = importlib.util.spec_from_file_location("site_builder", self.SCRIPT)
                B = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(B)
                B.ARGS.check, real = True, B.build_audits
                def one_more():
                    audits, example = real()
                    add(B, audits)
                    return audits, example
                B.build_audits = one_more
                with self.assertRaises(SystemExit) as stop:
                    B.main()
            self.assertEqual(what, stop.exception.code)


def register_problems(read=text):
    """Everything that disagrees with audits/index.json. read returns the text of a file, so a test can hand in a changed one."""
    I, bad = json.loads(read("audits/index.json")), []
    def check(ok, what):
        if not ok:
            bad.append(what)
    def table(rel, name, path):
        """The one table row that links to this audit by its name."""
        found = [ln for ln in read(rel).splitlines() if ln.startswith("|") and f"[{name}]({path})" in ln]
        check(len(found) == 1, f"{rel}: {len(found)} rows for {name}")
        return found[0] if found else ""
    fields = {"n", "slug", "name", "group", "review_status", "outreach_state", "summary", "what_it_does_not_show", "ask", "outcome", "next_date", "next_why", "letters", "layer", "why_parked"}
    status = {"Ready to send": "**Status: ready to send.**", "Draft, not sent": "**Status: draft.", "Parked draft": "**Status: draft."}
    for a in I:  # "Sent Dec 23, 2026" has to read "sent December 23, 2026" on the audit's page
        if a["review_status"].startswith("Sent "):
            d = datetime.datetime.strptime(a["review_status"], "Sent %b %d, %Y")
            status[a["review_status"]] = f"**Status: sent {d:%B} {d.day}, {d.year}"
    check(sorted(a["n"] for a in I) == list(range(1, 11)), "numbers 1 to 10, once each")
    check(sorted(a["slug"] for a in I) == sorted(p.name for p in (REPO / "audits").iterdir() if p.is_dir()), "one entry per audit folder")
    check([a["group"] for a in I] == ["active"] * 7 + ["parked"] * 3, "active audits first, then parked")
    check(len({a["name"] for a in I}) == 10, "names are unique")
    letters = [x["path"] for a in I for x in a["letters"]]
    check(sorted(letters) == sorted("outreach/" + p.name for p in (REPO / "outreach").glob("*.md") if p.name != "README.md"), "every letter belongs to one audit")
    for a in I:
        n, page = a["name"], f"audits/{a['slug']}/README.md"
        check(set(a) == fields, f"{n}: fields")
        check(a["slug"].startswith(f"{a['n']:02d}-"), f"{n}: number and folder")
        check(a["review_status"] in status, f"{n}: review_status")
        check((a["group"] == "parked") == bool(a["why_parked"]) == (a["review_status"] == "Parked draft"), f"{n}: parked")
        check(a["layer"] in ("water", "grid", "dams", "nursing", "disaster", None), f"{n}: layer")
        check(bool(a["letters"]) and all(a[k] for k in fields - {"layer", "why_parked"}), f"{n}: empty field")
        lines = [ln for ln in read(page).splitlines() if ln.startswith("**Status:")]
        check(len(lines) == 1 and lines[0].startswith(status.get(a["review_status"], "?")), f"{page}: status line")
        for v in re.findall(r"\$?\d[\d,.]*\d%?", a["summary"]):  # every number of two digits or more is on the audit's own page
            check(re.search(rf"(?<![\d.,]){re.escape(v)}(?![\d%]|[.,]\d)", read(page)), f"{page}: {v}")
        sent = a["review_status"].startswith("Sent")
        check(a["outreach_state"].startswith(status[a["review_status"]].replace("**Status: s", "S") if sent else "Not sent."), f"{n}: outreach_state")
        for x in a["letters"]:
            check(("sent" in read(x["path"])[:200].lower()) if sent else re.match(r"# (Draft, not sent|DRAFT / NOT SENT)", read(x["path"])), f"{x['path']}: sent or not")
        row = table("RESULTS.md", n, page)
        for k in ("ask", "next_date", "next_why", "outreach_state", "outcome"):
            check(a[k] in row, f"RESULTS.md, {n}: {k}")
        check((read("RESULTS.md").index(row or "#") < read("RESULTS.md").index("## Parked drafts")) == (a["group"] == "active"), f"RESULTS.md, {n}: section")
        row = table("README.md", n, page)
        check(row.startswith(f"| {a['n']} | ") and f"| {a['summary']} | {a['review_status']} |" in row, f"README.md, {n}: number, finding or status")
        check((f"#atlas/{a['layer']})" in row) if a["layer"] else "#atlas" not in row, f"README.md, {n}: map")
        row = table("audits/README.md", n, a["slug"] + "/README.md")
        check(row.startswith(f"| {a['n']} | ") and f"| {a['review_status']} | {a['next_date']} |" in row and all(f"](../{x['path']})" in row for x in a["letters"]), f"audits/README.md, {n}")
        check(f"[Audit {a['n']}, {n}](../{page})" in read("leads/MENU.md"), f"leads/MENU.md, {n}")
        check(f"[{n}](../{page})" in read("scripts/README.md"), f"scripts/README.md, {n}")
    N = collections.Counter("Sent" if a["review_status"].startswith("Sent ") else a["review_status"] for a in I)
    front = f"{len(I)} audits: {N['Sent']} sent, {N['Ready to send']} ready to send, {N['Draft, not sent']} drafts and {N['Parked draft']} parked."
    check(front in read("README.md"), "README.md: the count of audits")
    check(f"has {len(json.loads(read('claims.json')))} claims" in read("README.md"), "README.md: the count of claims")
    check(f"has {len(re.findall('^- ~~', read('CORRECTIONS.md'), re.M))} wrong claims" in read("README.md"), "README.md: the count of wrong claims")
    return bad


def anchors(md):
    """The heading links GitHub makes for a page."""
    seen, out = collections.Counter(), set()
    for h in re.findall(r"^#{1,6} (.+?)\s*$", re.sub(r"^```.*?^```", "", md, flags=re.S | re.M), re.M):
        h = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", h).lower()
        s = re.sub(r"[^\w\- ]", "", h).replace(" ", "-")
        out.add(s + (f"-{seen[s]}" if seen[s] else ""))
        seen[s] += 1
    return out


class Register(unittest.TestCase):
    """audits/index.json is the one place an audit's name, status and dates are set. Every other page has to agree with it."""

    def test_every_page_agrees(self):
        self.assertEqual([], register_problems())

    def test_it_notices_a_change_anywhere(self):
        """Each of these really happened, or is one edit away."""
        cases = [("audits/02-food/README.md", "**Status: sent December 23, 2026", "**Status: ready to send"),
                 ("audits/08-nc-high-hazard-dams/README.md", "**Status: draft.", "**Status: ready to send.**"),
                 ("audits/06-failing-apartments/README.md", "112", "113"),
                 ("RESULTS.md", "**April 2027.**", "**May 2027.**"),
                 ("RESULTS.md", "[Oklahoma water](audits", "[Water](audits"),
                 ("README.md", "[Oklahoma water](audits", "[Small-town water](audits"),
                 ("README.md", "| Ready to send |", "| Sent Dec 23, 2026 |"),
                 ("README.md", "5 drafts", "6 drafts"),
                 ("README.md", "#atlas/dams", "#atlas/grid"),
                 ("audits/README.md", "| January 1, 2027 |", "| December 28, 2026 |"),
                 ("audits/README.md", ", [Comment to New Mexico](../outreach/new-mexico-26-0000205-pnm.md)", ""),
                 ("audits/index.json", '"slug": "10-nebraska-disaster-match"', '"slug": "10-gone"'),
                 ("audits/index.json", "$10,032,689.32", "$10,032,639.32"),
                 ("outreach/irs-worker-credit.md", "# Draft, not sent", "# Sent January 4, 2027")]
        for rel, old, new in cases:
            self.assertIn(old, text(rel), rel)
            def read(p):
                if p.startswith("audits/10-gone"):
                    p = p.replace("10-gone", "10-nebraska-disaster-match")
                return text(p).replace(old, new) if p == rel else text(p)
            self.assertTrue(register_problems(read), f"{rel}: {old} became {new} and nothing noticed")

    def test_front_page_and_site_ask_the_same_question(self):
        for p in ("README.md", "docs/index.html"):
            self.assertIn("could the money and effort already there help more people?", text(p).lower(), p)

    def test_links_and_plain_punctuation(self):
        """Every relative link in our own pages opens a real file, and a real heading if it names one."""
        pages = []
        for folder, below, files in os.walk(REPO):
            below[:] = [d for d in below if d not in (".venv", ".git", "swarm", "raw")]  # not ours, or not published
            pages += [Path(folder) / f for f in files if f.endswith(".md")]
        self.assertGreater(len(pages), 40)
        bad = []
        for p in pages:
            t, rel = p.read_text(encoding="utf8"), p.relative_to(REPO).as_posix()
            bad += [f"{rel}: long dash" for _ in re.findall("[\u2012-\u2015]", t)]
            for url in re.findall(r"\]\(<?([^)>\s]+)>?\)", re.sub(r"^```.*?^```|`[^`\n]*`", "", t, flags=re.S | re.M)) + re.findall(r"^\[[^\]]+\]: (\S+)", t, re.M):
                if re.match(r"[a-z]+:", url):
                    continue
                path, _, head = url.partition("#")
                to = (p.parent / path).resolve() if path else p
                if not to.exists():
                    bad.append(f"{rel}: {url}")
                elif head and to.suffix == ".md" and head not in anchors(to.read_text(encoding="utf8")):
                    bad.append(f"{rel}: {url} has no such heading")
        self.assertEqual([], bad)


def keys(v):
    """Every key in a JSON file, at any depth."""
    if isinstance(v, dict):
        return set(v).union(*map(keys, v.values()))
    return set().union(*map(keys, v)) if isinstance(v, list) else set()


class Guardrails(unittest.TestCase):
    """What we took out on December 25, 2026 has to stay out. If one of these fails, do not loosen it. Take the data out."""
    LICENSE_SHA = "41003d4a74749c0220e33dd415042164b5a1093ed401f36277234f772d22d3d0"  # creativecommons.org/licenses/by-nc/4.0/legalcode.txt, unchanged

    def test_dams_publish_no_location(self):
        G = json.loads(text("audits/08-nc-high-hazard-dams/high_hazard_dams.geojson"))
        self.assertEqual((626, {None}), (len(G["features"]), {f["geometry"] for f in G["features"]}))
        place = {"coordinates", "lat", "lon", "lng", "latitude", "longitude"}
        for v in (G, json.loads(text("docs/data/dams.json"))):
            self.assertEqual(set(), place & {k.lower() for k in keys(v)})
        for t in ("nc_dams_reconciled", "nc_dams_plan_answers"):
            self.assertEqual(set(), place & {k.lower() for k in clean(t)[0]}, t)

    def test_water_repeat_drops_private_names(self):
        self.assertEqual("pwsid agency owner people years last since2022 rule open".split(), list(clean("water_repeat")[0]))

    def test_ok_water_coordinates_rounded(self):
        F = json.loads(text("audits/04-upstream-water/ok_water_network.geojson"))["features"]
        flat = lambda v: [x for y in v for x in flat(y)] if isinstance(v, list) else [v]
        C = [flat(f["geometry"]["coordinates"]) for f in F if f["geometry"]]
        self.assertEqual((66, 64), (len(F), len(C)))
        self.assertEqual([], [v for c in C for v in c if round(v, 2) != v])

    def test_housing_protects_vulnerable_sites(self):
        import housing_02_lookups as V
        hide = "Withheld (small/supportive site)"
        H, a = clean("housing_past_due"), "audits/06-failing-apartments/"
        self.assertEqual(20, sum(r["name"] == hide for r in H))
        for r in H:
            self.assertEqual({(hide, "Withheld", "")} if r["name"] == hide else set(), {(r["name"], r["city"], r["id"])} if hide == r["name"] or not r["id"] or r["city"] == "Withheld" else set())
            if 0 < int(r["homes_active_contract"]) <= 12:
                self.assertEqual(hide, r["name"], "a site with 12 homes or fewer is named")
        kind = r"(?i)group home|supportive|disab|special needs|elderly|senior|\b811\b"
        *L, held = json.loads(text(a + "lookups.json"))
        self.assertEqual([], [n for n in [r["name"] for r in H if r["name"] != hide] + [r["name"] for r in L] if re.search(kind, n)])
        self.assertGreater(min(r["homes"] for r in L), 12)
        self.assertEqual({"withheld", "properties", "homes", "looked_up_twice", "outcomes"}, set(held), "totals only")
        for p in (REPO / a).iterdir():
            t = p.read_text(encoding="utf8")
            self.assertNotIn("reported_issue=", t, p.name)
            self.assertEqual([], V.pointers(t), p.name)
        for bad in ("https://x.gov/a.json?reported_issue=1", "located at 4006 Example Oak Drive", "?id=1&q=8630+example&limit=60", "An arson report", "four fires", "outFields=ADDRESS_LINE1_TEXT"):
            self.assertTrue(V.pointers(bad), "the search itself has to work: " + bad)

    @needs("pandas")
    def test_housing_withholds_by_the_rule(self):
        """12 homes or fewer by either count, or any sign of Section 202 or 811, in small made-up files."""
        import pandas as pd
        import housing_01_overdue as H
        c = pd.DataFrame([(1, 100, "LMSA   "), (2, 12, "LMSA"), (3, 90, "202/8 NC  "), (4, 50, "PRAC/811 "), (5, 50, "811 PRA DEMO"), (6, 50, "RAD PRAC Conv"), (7, 80, "LMSA"), (8, 80, "LMSA"), (9, 13, "515/8 NC"), (10, 60, "LMSA")], columns=["property_id", "assisted_units_count", "program_type_name"])
        p = pd.DataFrame([(i, 100, "HUD Held", "N") for i in range(1, 7)] + [(7, 6, "HUD Held", "N"), (8, 80, "Subsidized - Previously 202/811 ", "N"), (9, 13, "HUD Held", "N"), (10, 60, "HUD Held", "Y ")],
                         columns=["property_id", "property_total_unit_count", "property_category_name", "is_202_811_ind"])
        self.assertEqual({2, 3, 4, 5, 6, 7, 8, 10}, H.withheld(c, p))

    def test_unsent_outreach_no_premature_human_review(self):
        n = 0
        for p in sorted((REPO / "outreach").glob("*.md")):
            t = p.read_text(encoding="utf8")
            if re.search(r"(?i)\bdraft\b|not sent", t):
                n += 1
                left = re.sub(r"\[Add only once true:[^\]]*\]", "", t)
                self.assertEqual([], re.findall(r"(?i)\ba (?:person|human)(?: has)? (?:reviewed|checked|approved)\b|\b(?:human|person)[- ]reviewed\b|\breviewed by a (?:person|human)\b", left), p.name)
        self.assertGreater(n, 8)

    def test_license_and_permissions(self):
        t = text("LICENSE")
        self.assertTrue(t.startswith("Attribution-NonCommercial 4.0 International\n"))
        self.assertEqual(self.LICENSE_SHA, hashlib.sha256(t.encode("utf8")).hexdigest(), "the legal text has to stay word for word")
        self.assertTrue(text("LICENSE-CODE").startswith("MIT License"))
        page = text("README.md")
        for w in ("CC BY 4.0", "sell it"):
            self.assertNotIn(w, page)
        for w in ("[CC BY-NC 4.0](LICENSE)", "[PERMISSIONS.md](PERMISSIONS.md)", "**Responsible use:**"):
            self.assertIn(w, page)
        more = text("PERMISSIONS.md")
        for w in ("## Additional permission for journalism, research and public service", "## Responsible use", "This is a request, not a license term."):
            self.assertIn(w, more)


if __name__ == "__main__":
    watch = [p for d in ("scripts", "data/clean") for p in sorted((REPO / d).glob("*.*"))] + sorted(REPO.glob("*.md")) + [REPO / "claims.json", REPO / "data/SOURCES.csv"]
    before = {p: sha(p) for p in watch}
    r = unittest.main(argv=[a for a in sys.argv if a != "--strict"], verbosity=2, exit=False, warnings="ignore").result
    changed = [p.name for p in watch if not p.exists() or sha(p) != before[p]]
    known = [w for _, w in r.skipped if w.startswith("KNOWN BUG")]
    print(f"\n{r.testsRun} tests | {len(r.failures) + len(r.errors)} failed | {len(known)} known-bug tests still reproduce | {len(r.skipped) - len(known)} skipped for missing files or packages")
    print("Repo files changed by this run:", changed or "none")
    sys.exit(bool(r.failures or r.errors or changed))
