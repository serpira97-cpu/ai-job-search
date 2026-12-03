"""Reproduce what a reviewer would do, in a clean folder."""
import csv, io, os, random, re, shutil, subprocess, sys, tempfile
from collections import Counter
from docx import Document

D = os.path.dirname(os.path.abspath(__file__))
SRC_CSV = os.path.join(D, "pm_builder_case_study_v2_tickets.csv")
MD = open(os.path.join(D, "Groupon_CX_PM_case_answers.md"), encoding="utf-8").read()
results = []
def check(name, ok, detail=""):
    results.append(ok); print(("PASS " if ok else "FAIL ") + name + (f"  ({detail})" if detail else ""))

def run(script, csv_path, *args):
    p = subprocess.run([sys.executable, script, csv_path, *args], capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout, p.stderr

# Pasted answers in the doc
pasted_out = re.search(r"## Q3\.2 \(c\)\s*```\n(.*?)\n```", MD, re.S).group(1).strip().splitlines()
doc_code = re.search(r"```python\n(.*?)\n```", MD, re.S).group(1)
counts_md = dict(re.findall(r"^\| \d \| ([A-Z0-9_]+) \| (\d+) \|$", MD, re.M))

# Code as it appears in the Word doc (what they will copy from)
docx = Document(os.path.join(D, "Groupon_CX_PM_case_answers.docx"))
docx_code = next(p.text for p in docx.paragraphs if p.text.startswith('"""CTSR triage'))

tmp = tempfile.mkdtemp(prefix="reviewer_")
try:
    # 1) Clean folder, case file name from the email, code copied from the doc
    csv_path = os.path.join(tmp, "ctsr_tickets_w18.csv"); shutil.copy(SRC_CSV, csv_path)
    for label, code in [("code from the .md", doc_code), ("code from the Word doc", docx_code), ("ctsr_triage.py file", open(os.path.join(D, "ctsr_triage.py"), encoding="utf-8").read())]:
        script = os.path.join(tmp, "ctsr_triage.py"); open(script, "w", encoding="utf-8").write(code)
        rc, out, err = run(script, csv_path)
        lines = out.strip().splitlines()
        check(f"{label}: runs without error", rc == 0, err.strip()[-200:])
        check(f"{label}: 151 lines (header + 150)", len(lines) == 151, str(len(lines)))
        check(f"{label}: output identical to the pasted 3.2(c)", lines == pasted_out,
              f"{sum(a != b for a, b in zip(lines, pasted_out))} lines differ")

    script = os.path.join(tmp, "ctsr_triage.py")
    rc, out, _ = run(script, csv_path)
    rows = [l.split(",") for l in out.strip().splitlines()[1:]]

    # 2) Counts in 3.2(b) match the run
    run_counts = Counter(r[1] for r in rows)
    check("3.2(b) counts per decision match the run", {k: int(v) for k, v in counts_md.items()} == dict(run_counts),
          f"doc {len(counts_md)} labels, run {len(run_counts)}")
    elite = sum(r[2] == "yes" for r in rows)
    check("15 tickets need an elite agent", elite == 15, str(elite))
    check("every ticket id T001-T150 appears once", sorted(r[0] for r in rows) == [f"T{i:03d}" for i in range(1, 151)])
    check("needs_elite_agent is only yes/no", set(r[2] for r in rows) <= {"yes", "no"})

    # 3) --summary works and adds up
    rc, summ, err = run(script, csv_path, "--summary")
    layers = dict(re.findall(r"^(Layer \d): (\d+)$", summ, re.M))
    check("--summary runs", rc == 0, err[-200:])
    check("--summary layers 46/61/22/21", layers == {"Layer 0": "46", "Layer 1": "61", "Layer 2": "22", "Layer 3": "21"}, str(layers))

    # 4) Stability: same file twice, shuffled rows, CRLF, BOM
    _, out2, _ = run(script, csv_path)
    check("second run identical", out2 == out)
    raw = open(SRC_CSV, encoding="utf-8").read().splitlines()
    header, body = raw[0], raw[1:]
    random.seed(7); random.shuffle(body)
    variants = {
        "rows shuffled": header + "\n" + "\n".join(body) + "\n",
        "Windows line endings": "\r\n".join(raw) + "\r\n",
    }
    for name, content in variants.items():
        pth = os.path.join(tmp, "v.csv"); open(pth, "w", encoding="utf-8", newline="").write(content)
        rc, o, e = run(script, pth)
        check(f"{name}: same output", rc == 0 and o == out, e[-200:])
    pth = os.path.join(tmp, "bom.csv"); open(pth, "w", encoding="utf-8-sig", newline="").write("\n".join(raw) + "\n")
    rc, o, e = run(script, pth)
    check("file saved with a UTF-8 BOM (Excel): same output", rc == 0 and o == out, e.strip().splitlines()[-1] if e else "")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print(f"\n{sum(results)} of {len(results)} checks passed")
