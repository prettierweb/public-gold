"""Rerun the audits and stop if a stated number does not match. scripts/README.md says what each one does.
lead, food, heat, water, credit and housing start from the original files and need pdftotext (Poppler) and requirements.txt.
grid, dams, nursing and disaster only check small tables that are already in this repo. For those, Python 3.10+ is enough, and grid also needs pandas.
  python scripts/run_all.py            every audit
  python scripts/run_all.py lead heat  only these (lead, food, heat, water, credit, housing, grid, dams, nursing, disaster)
The water audit reads EPA's full drinking water file, about 560 MB."""
import glob,os,subprocess,sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); os.environ["PYTHONUTF8"]="1"  # every path below starts at the repo folder, wherever this was started
A={"lead":["00_fetch","02_build_tables","03_which_counts","04_effects","05_robust","06_chart","07_check_claims"]}
for k in("food","heat","water"): A[k]=sorted(os.path.basename(p)[:-3] for p in glob.glob(f"scripts/{k}_0*.py"))
A["housing"]=["audit_tools.py fetch audits/06-failing-apartments","audit_tools.py quotes audits/06-failing-apartments","housing_01_overdue","housing_02_lookups","housing_03_repeat"]
A["credit"]=["audit_tools.py fetch audits/05-worker-credit","audit_tools.py quotes audits/05-worker-credit","credit_01_numbers"]
A["grid"]=["grid_01_analyze"]  # offline, from two small tables in data/clean. grid_01_test is the older lead and is not part of the audit
A["dams"]=["dams_01_verify"]  # offline, from three small files in this repo. Add --raw to the script itself to rebuild those from the originals
A["nursing"]=["nursing_01_verify","nursing_02_inspection_age"]  # offline, from two small tables of totals and the numbers on the page. Add --raw to each script itself to recount them from the originals, about 1.9 GB
A["disaster"]=["disaster_01_verify"]  # offline, from one small table. Add --raw to the script itself to check that table against the original reports
OFFLINE={"grid","dams","nursing","disaster"}  # never opens an original file, so never say it was rebuilt
want=sys.argv[1:] or list(A)
if set(want)-set(A): sys.exit(f"pick from: {', '.join(A)}")
if empty:=[k for k in want if not A[k]]: sys.exit(f"no scripts found for: {', '.join(empty)}")
for k in want:
    for s in A[k]:
        print(f"\n== {k}: {s}",flush=True)
        if subprocess.run([sys.executable,*(["scripts/"+s.split()[0],*s.split()[1:]] if " " in s else [f"scripts/{s}.py"])]).returncode: sys.exit(f"{s} failed")
for says,ran in(("Rerun from the original files:",[k for k in want if k not in OFFLINE]),("Checked against the tables in this repo, not against the original files:",[k for k in want if k in OFFLINE])):
    if ran: print(f"\n{says}",", ".join(ran))
