"""Builds the 5-slide deck for question 2.1."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

D = os.path.dirname(os.path.abspath(__file__))
INK, INK2, GREY, LINE = RGBColor(0x23,0x2f,0x3e), RGBColor(0x56,0x5f,0x6b), RGBColor(0xf3,0xf3,0xf3), RGBColor(0xd5,0xd9,0xd9)
SQUID, SMILE = RGBColor(0x23,0x2f,0x3e), RGBColor(0xff,0x99,0x00)
L = {0: (RGBColor(0x00,0x71,0x85), RGBColor(0xe6,0xf2,0xf4)),
     1: (RGBColor(0xc4,0x55,0x00), RGBColor(0xff,0xf1,0xe0)),
     2: (RGBColor(0x06,0x7d,0x62), RGBColor(0xe7,0xf4,0xef)),
     3: (SQUID, RGBColor(0xea,0xed,0xed))}
RED = RGBColor(0xb1,0x27,0x04)

prs = Presentation(); prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]

def box(s, x, y, w, h, fill=None, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06):
    b = s.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE: b.adjustments[0] = radius
    if fill is None: b.fill.background()
    else: b.fill.solid(); b.fill.fore_color.rgb = fill
    if line is None: b.line.fill.background()
    else: b.line.color.rgb = line; b.line.width = Pt(1)
    b.shadow.inherit = False
    return b

def text(s, x, y, w, h, runs, size=14, color=INK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.05):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame
    tf.word_wrap = True; tf.vertical_anchor = anchor
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"): setattr(tf, m, 0)
    if isinstance(runs, str): runs = [runs]
    for i, para in enumerate(runs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.line_spacing = spacing
        parts = para if isinstance(para, list) else [(para, {})]
        for part in parts:
            t, o = (part, {}) if isinstance(part, str) else part
            r = p.add_run(); r.text = t
            r.font.size = Pt(o.get("size", size)); r.font.bold = o.get("bold", bold)
            r.font.color.rgb = o.get("color", color); r.font.name = "Arial"
    return tb

def header(s, n, title, sub):
    box(s, 0, 0, 13.333, 0.12, fill=SQUID, shape=MSO_SHAPE.RECTANGLE)
    box(s, 0.6, 1.52, 1.1, 0.05, fill=SMILE, shape=MSO_SHAPE.RECTANGLE)
    box(s, 0, 6.95, 13.333, 0.55, fill=SQUID, shape=MSO_SHAPE.RECTANGLE)
    text(s, 0.6, 0.4, 12, 0.7, title, size=28, bold=True, color=SQUID)
    text(s, 0.6, 1.08, 12, 0.5, sub, size=14, color=INK2)
    text(s, 12.2, 7.1, 0.8, 0.3, f"{n} / 5", size=10, color=RGBColor(0xff,0xff,0xff), align=PP_ALIGN.RIGHT)
    text(s, 0.6, 7.1, 9, 0.3, "CTSR reduction sprint · W19 to W26 · Question 2.1", size=10, color=SMILE, bold=True)

# ---------- Cover ----------
s = prs.slides.add_slide(BLANK)
box(s, 0, 0, 13.333, 7.5, fill=SQUID, shape=MSO_SHAPE.RECTANGLE)
text(s, 0.9, 1.55, 11, 0.4, "CUSTOMER EXPERIENCE PROJECT MANAGER \u00b7 CASE STUDY", size=13, bold=True, color=SMILE)
text(s, 0.9, 2.05, 11.5, 1.0, "CTSR reduction sprint", size=48, bold=True, color=RGBColor(0xff,0xff,0xff))
text(s, 0.9, 3.05, 11.5, 0.6, "From 638 to 300 tickets a week by W26, with no new headcount", size=22, color=RGBColor(0xd5,0xd9,0xd9))
box(s, 0.9, 3.85, 1.4, 0.07, fill=SMILE, shape=MSO_SHAPE.RECTANGLE)
names = ["Clean the intake", "Fewer escalations", "Fix repeated causes", "Sort what's left"]
for i, nm in enumerate(names):
    x = 0.9 + i * 2.95
    box(s, x, 4.35, 2.75, 0.95, fill=L[i][0] if i < 3 else RGBColor(0x37,0x47,0x5a))
    text(s, x + 0.2, 4.45, 2.4, 0.3, f"LAYER {i}", size=10, bold=True, color=RGBColor(0xff,0xff,0xff))
    text(s, x + 0.2, 4.75, 2.4, 0.4, nm, size=15, bold=True, color=RGBColor(0xff,0xff,0xff))
text(s, 0.9, 6.15, 8, 0.35, "Sergio Piqueras Raso", size=16, bold=True, color=RGBColor(0xff,0xff,0xff))
text(s, 0.9, 6.5, 8, 0.35, "Velmora Marketplace \u00b7 Answer to question 2.1 \u00b7 November 2026", size=12, color=RGBColor(0xd5,0xd9,0xd9))

# ---------- Slide 1: the answer ----------
s = prs.slides.add_slide(BLANK); header(s, 1, "CTSR to 300 tickets a week by W26, with 45.5 to spare",
    "Four layers remove work that never needed a level 2 agent. The best agents turn repeated problems into fixes.")
kpis = [("638", "tickets a week in W18", INK), ("707", "in W26 if nothing changes", RED),
        ("254.5", "in W26 with the four layers", L[1][0]), ("300", "CEO target for W26", INK)]
for i, (v, lab, c) in enumerate(kpis):
    x = 0.6 + i * 3.08
    box(s, x, 1.9, 2.85, 1.9, fill=GREY)
    text(s, x + 0.25, 2.05, 2.4, 1.0, v, size=48, bold=True, color=c)
    text(s, x + 0.25, 3.15, 2.4, 0.6, lab, size=14, color=INK2)
text(s, 0.6, 4.2, 12, 0.4, "What the data says today", size=16, bold=True)
facts = [
    ("42.9%", "of tickets get no action at all (Table A: 242.5 of 566 a week)."),
    ("15 of 150", "tickets in last week's file need an elite agent (10.0%)."),
    ("40 of 150", "tickets come from three causes with one owner each (26.7%)."),
    ("3 of 2,266", "tickets became an improvement proposal in the last 4 weeks."),
]
for i, (v, t) in enumerate(facts):
    y = 4.7 + i * 0.52
    text(s, 0.6, y, 1.8, 0.45, v, size=18, bold=True, color=L[i % 4][0])
    text(s, 2.5, y + 0.05, 10, 0.45, t, size=15)

# ---------- Slide 2: the layers diagram ----------
s = prs.slides.add_slide(BLANK); header(s, 2, "Every ticket passes through four layers, in order",
    "Each layer makes one decision, has one owner and one check every Monday.")
cards = [
 (0, "Layer 0", "Clean the intake", "Is this a CTSR customer case?",
  ["Closes spam and auto-replies", "Sends phishing to Security", "Reroutes sellers, alerts, press", "Adds follow-ups to the open ticket"],
  "198.0", "216.8", "20 auto-closed tickets reread. One real customer and the rule stops."),
 (1, "Layer 1", "Fewer escalations", "Does this really need level 2?",
  ["Policy refunds approved, up to $300", "Frontline refunds double charges", "Form: order, reason, what was tried", "Simple requests stay at frontline"],
  "183.8", "287.5", "Over 5% of refunded items not returned in 21 days: manual approval."),
 (2, "Layer 2", "Fix repeated causes", "5th ticket on one cause?",
  ["Fakes from seller S-2214", "NordPost broken tracking link", "WalletPay double charges", "Each cause gets a named owner"],
  "70.7", "103.7", "Tickets per cause must fall within 2 weeks of its fix."),
 (3, "Layer 3", "Sort what's left", "Closers or Investigators?",
  ["Fixed rules catch legal and AI tricks", "AI only suggests labels", "Never refunds, closes or replies", "Investigators own the causes"],
  "0", "0", "100% of legal cases reported to Legal within 24 hours."),
]
for i, (k, tag, title, q, does, cnt, could, chk) in enumerate(cards):
    x = 0.6 + i * 3.08; dark, light = L[k]
    box(s, x, 1.75, 2.85, 5.05, fill=light)
    text(s, x + 0.22, 1.9, 2.5, 0.3, tag.upper(), size=11, bold=True, color=dark)
    text(s, x + 0.22, 2.2, 2.5, 0.4, title, size=16, bold=True)
    text(s, x + 0.22, 2.65, 2.5, 0.35, q, size=12, color=INK2)
    text(s, x + 0.22, 3.1, 2.5, 1.4, ["\u2022 " + d_ for d_ in does], size=11, spacing=1.15)
    if cnt != "0":
        text(s, x + 0.22, 4.45, 2.5, 0.6, "\u2212" + cnt, size=30, bold=True, color=dark)
        text(s, x + 0.22, 5.05, 2.5, 0.3, f"tickets a week (of {could} possible)", size=10, color=INK2)
    else:
        text(s, x + 0.22, 4.45, 2.5, 0.6, "\u221230%", size=30, bold=True, color=dark)
        text(s, x + 0.22, 5.05, 2.5, 0.3, "handling time on standard cases", size=10, color=INK2)
    text(s, x + 0.22, 5.5, 2.5, 0.3, "Monday check", size=11, bold=True)
    text(s, x + 0.22, 5.78, 2.5, 0.9, chk, size=10, color=INK2)

# ---------- Slide 3: the numbers add up ----------
s = prs.slides.add_slide(BLANK); header(s, 3, "The numbers add up, with a buffer of 45.5 tickets a week",
    "Tickets a week at W26. Each ticket in the 150-ticket file equals 4.71 tickets a week (707 / 150).")
base_y, top_y, chart_h, vmax = 6.0, 2.1, 3.85, 707.0
def ypos(v): return base_y - v / vmax * chart_h
bars = [("No change", 0, 707, GREY, INK, "707"),
        ("Layer 0\nClean the intake", 509.0, 707, L[0][1], L[0][0], "−198.0"),
        ("Layer 1\nWhen frontline escalates", 325.2, 509.0, L[1][1], L[1][0], "−183.8"),
        ("Layer 2\nFix repeated causes", 254.5, 325.2, L[2][1], L[2][0], "−70.7"),
        ("W26 result", 0, 254.5, L[3][0], RGBColor(0xff,0xff,0xff), "254.5")]
bw, gap, x0 = 1.25, 0.35, 0.8
for i, (lab, lo, hi, fill, tc, val) in enumerate(bars):
    x = x0 + i * (bw + gap)
    b = box(s, x, ypos(hi), bw, ypos(lo) - ypos(hi), fill=fill, line=tc if fill in (GREY,) else None, shape=MSO_SHAPE.RECTANGLE)
    if i == 4: text(s, x, ypos(hi) + 0.1, bw, 0.35, val, size=16, bold=True, color=tc, align=PP_ALIGN.CENTER)
    else: text(s, x, ypos(hi) - 0.42, bw, 0.35, val, size=16, bold=True, color=INK if i == 0 else tc, align=PP_ALIGN.CENTER)
    text(s, x - 0.15, base_y + 0.1, bw + 0.3, 0.6, lab, size=11, color=INK2, align=PP_ALIGN.CENTER)
ty = ypos(300)
ln = s.shapes.add_connector(1, Inches(x0 - 0.1), Inches(ty), Inches(x0 + 5 * (bw + gap) - 0.2), Inches(ty))
ln.line.color.rgb = RED; ln.line.width = Pt(2); ln.line.dash_style = 4
text(s, x0 + 4 * (bw + gap), ty - 0.4, bw, 0.35, "Target 300", size=13, bold=True, color=RED, align=PP_ALIGN.CENTER)
# table
tx = 9.4
text(s, tx, 1.9, 3.5, 0.4, "What I count on", size=16, bold=True)
rows = [("", "Could go", "I count on"), ("Layer 0", "216.8", "198.0"), ("Layer 1", "287.5", "183.8"),
        ("Layer 2", "103.7", "70.7"), ("Total", "608.0", "452.5")]
for r, (a, b_, c) in enumerate(rows):
    y = 2.4 + r * 0.48
    if r and r < 4: box(s, tx, y - 0.05, 3.4, 0.42, fill=L[r - 1][1], shape=MSO_SHAPE.RECTANGLE)
    bold = r in (0, 4)
    text(s, tx + 0.12, y, 1.2, 0.35, a, size=13, bold=bold)
    text(s, tx + 1.3, y, 1.0, 0.35, b_, size=13, bold=bold, align=PP_ALIGN.RIGHT)
    text(s, tx + 2.25, y, 1.0, 0.35, c, size=13, bold=bold, align=PP_ALIGN.RIGHT)
text(s, tx, 4.95, 3.5, 1.4, ["The plan holds if the layers deliver at least 89.9% of what I count on.",
     "", "Of the 452.5: 193.3 fixed at the cause, 259.2 moved to the team that owns them."], size=12, color=INK2)

# ---------- Slide 4: repeated causes and the elite loop ----------
s = prs.slides.add_slide(BLANK); header(s, 4, "Three causes, three owners, and a loop that finds the next one",
    "40 of the 150 tickets in last week's file (26.7%) come from one seller, one delivery company and one payment method.")
causes = [("Fake products", "Seller S-2214", "10 tickets in the file", "Trust & Safety", "W19",
           "Arrive through 4 sources. \"Third report this week.\""),
          ("Broken tracking link", "Delivery company NordPost", "13 tickets in the file", "Logistics", "W20",
           "The chatbot keeps resending the dead link."),
          ("Double charges", "Payment method WalletPay", "17 tickets in the file", "Payments", "W20",
           "None with Card or PayLater. Agents see both charges.")]
for i, (t, who, n, owner, wk, note) in enumerate(causes):
    x = 0.6 + i * 4.1
    box(s, x, 1.85, 3.85, 2.55, fill=L[2][1])
    text(s, x + 0.25, 2.0, 3.4, 0.4, t, size=19, bold=True)
    text(s, x + 0.25, 2.45, 3.4, 0.35, who, size=13, color=INK2)
    text(s, x + 0.25, 2.85, 3.4, 0.45, n, size=22, bold=True, color=L[2][0])
    text(s, x + 0.25, 3.4, 3.4, 0.35, [[("Owner: ", {"bold": True}), owner, ("   Handed over: ", {"bold": True}), wk]], size=12)
    text(s, x + 0.25, 3.8, 3.4, 0.5, note, size=11, color=INK2)
text(s, 0.6, 4.7, 12, 0.4, "How a repeated problem becomes a fix", size=16, bold=True)
steps = [("1", "Spot it", "The alert or an Investigator finds the 5th ticket in 7 days on the same cause."),
         ("2", "Write it", "A one-page proposal: tickets, cost, the ask and a named owner."),
         ("3", "Decide it", "A weekly 30-minute review chaired by my boss answers within a week."),
         ("4", "Measure it", "Investigators are scored on the tickets their fixes remove.")]
for i, (num, t, d) in enumerate(steps):
    x = 0.6 + i * 3.08
    box(s, x, 5.15, 2.85, 1.6, fill=L[3][1])
    c = box(s, x + 0.2, 5.3, 0.45, 0.45, fill=L[3][0], shape=MSO_SHAPE.OVAL)
    text(s, x + 0.2, 5.3, 0.45, 0.45, num, size=14, bold=True, color=RGBColor(0xff,0xff,0xff), align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 0.8, 5.35, 1.9, 0.4, t, size=15, bold=True)
    text(s, x + 0.2, 5.85, 2.5, 0.85, d, size=11, color=INK2)

# ---------- Slide 5: timeline and Monday checks ----------
s = prs.slides.add_slide(BLANK); header(s, 5, "Eight weeks, and how I know on Monday that it still works",
    "What goes live each week, and the signal that makes me act.")
weeks = [f"W{w}" for w in range(19, 27)]
gx, gw, cw = 2.6, 10.1, 10.1 / 8
for i, w in enumerate(weeks):
    text(s, gx + i * cw, 1.75, cw, 0.3, w, size=12, bold=True, color=INK2, align=PP_ALIGN.CENTER)
lanes = [(0, "Layer 0", [(19, 19, "Reroute sellers and alerts"), (20, 20, "Merge follow-ups")]),
         (1, "Layer 1", [(20, 20, "Script and form"), (21, 26, "Automatic policy refunds")]),
         (2, "Layer 2", [(19, 19, "S-2214"), (20, 21, "NordPost, WalletPay"), (22, 23, "Automatic alert"), (24, 26, "NordPost fix")]),
         (3, "Layer 3", [(21, 22, "Rules sort tickets"), (23, 26, "AI suggests labels")])]
for r, (k, name, items) in enumerate(lanes):
    y = 2.15 + r * 0.6
    box(s, 0.6, y, 1.85, 0.48, fill=L[k][1], shape=MSO_SHAPE.RECTANGLE)
    text(s, 0.75, y, 1.7, 0.48, name, size=13, bold=True, color=L[k][0], anchor=MSO_ANCHOR.MIDDLE)
    for a, b_, lab in items:
        x = gx + (a - 19) * cw + 0.04; w = (b_ - a + 1) * cw - 0.08
        box(s, x, y + 0.03, w, 0.42, fill=L[k][0], radius=0.25)
        text(s, x + 0.08, y + 0.03, w - 0.16, 0.42, lab, size=10, bold=True, color=RGBColor(0xff,0xff,0xff), align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.6, 4.75, 6, 0.4, "Monday checks", size=16, bold=True)
checks = [(0, "20 auto-closed tickets reread: one real customer and the rule stops acting alone."),
          (1, "More than 5% of refunded items not back within 21 days: refunds go to manual approval."),
          (2, "Tickets per cause must fall within 2 weeks of its fix, or the case reopens."),
          (3, "100% of legal cases reported to Legal within 24 hours.")]
for i, (k, t) in enumerate(checks):
    y = 5.2 + i * 0.42
    box(s, 0.6, y + 0.07, 0.22, 0.22, fill=L[k][0], shape=MSO_SHAPE.OVAL)
    text(s, 0.95, y, 6.6, 0.4, t, size=12)
box(s, 8.0, 4.75, 4.75, 2.05, fill=GREY)
text(s, 8.25, 4.9, 4.3, 0.4, "The silent failure", size=16, bold=True, color=RED)
text(s, 8.25, 5.35, 4.3, 1.4, ["An automatic refund for an item that was actually opened. Nobody complains, and the cost appears in Finance months later.",
     "", "I check every automatic refund against the warehouse return scan."], size=12)

out = os.path.join(D, "Q2_1_slides.pptx"); prs.save(out); print("saved", out)
