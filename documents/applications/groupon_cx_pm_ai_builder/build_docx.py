"""Rebuilds Groupon_CX_PM_case_answers.docx from Groupon_CX_PM_case_answers.md."""
import os, re
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

D = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(D, "Groupon_CX_PM_case_answers.md")
s = open(F, encoding="utf-8").read()

# Arithmetic wording: no references to "steps"
s = s.replace(
    "4) Result: 1.1 under target, but only if steps 2 and 3 are 100% done. At 90%, 40.8 tickets come back.",
    "4) Result: 298.9 is 1.1 under target, but only if every no-action ticket and every repeat contact is removed. If only 90% of them are removed, 40.8 tickets come back.")
s = s.replace(
    "5) Steps 2 and 3 leave almost no buffer below 300.",
    "5) So removing no-action tickets and merging repeat contacts leaves almost no buffer below 300.")
open(F, "w", encoding="utf-8").write(s)

doc = Document()
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
for sec in doc.sections:
    sec.left_margin = sec.right_margin = Inches(0.9)

INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|`[^`]+`)")
def add_runs(p, text):
    for part in INLINE.split(text):
        if not part: continue
        if part.startswith("**"):
            p.add_run(part[2:-2]).bold = True
        elif part.startswith("`"):
            r = p.add_run(part[1:-1]); r.font.name = "Consolas"; r.font.size = Pt(10)
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            p.add_run(part[1:-1]).italic = True
        else:
            p.add_run(part)

def flush_table(rows):
    rows = [r for r in rows if not re.match(r"^\|[\s:|-]+\|$", r)]
    cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows]
    t = doc.add_table(rows=len(cells), cols=len(cells[0])); t.style = "Table Grid"
    for i, row in enumerate(cells):
        for j, c in enumerate(row):
            par = t.cell(i, j).paragraphs[0]; add_runs(par, c)
            for r in par.runs:
                r.font.size = Pt(9)
                if i == 0: r.bold = True
    doc.add_paragraph()

in_code, code, table = False, [], []
for ln in s.splitlines():
    if ln.startswith("|") and not in_code:
        table.append(ln); continue
    if table:
        flush_table(table); table = []
    if ln.startswith("```"):
        if in_code:
            r = doc.add_paragraph().add_run("\n".join(code)); r.font.name = "Consolas"; r.font.size = Pt(8)
            code, in_code = [], False
        else:
            in_code = True
        continue
    if in_code: code.append(ln); continue
    if not ln.strip() or ln.strip() == "---": continue
    if ln.startswith("# "): doc.add_heading(ln[2:], 0); continue
    if ln.startswith("## "):
        doc.add_heading(ln[3:], 1)
        if ln[3:].strip() == "Q2.1":
            doc.add_picture(os.path.join(D, "Q2_1_layers_diagram.png"), width=Inches(6.7))
            doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
        continue
    m = re.match(r"^(\s*)- (.*)", ln)
    if m:
        add_runs(doc.add_paragraph(style="List Bullet 2" if len(m.group(1)) >= 2 else "List Bullet"), m.group(2)); continue
    m = re.match(r"^(\d+[.)]) (.*)", ln)
    if m:
        p = doc.add_paragraph(); p.paragraph_format.left_indent = Inches(0.25)
        add_runs(p, m.group(1) + " " + m.group(2)); continue
    add_runs(doc.add_paragraph(), ln)

doc.save(os.path.join(D, "Groupon_CX_PM_case_answers.docx"))
print("ok")
