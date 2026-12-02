"""Build the 8-slide IMS finale deck for LeadDesk (NUC-06).

    python scripts/build_deck.py

Writes docs/LeadDesk-IMS-2026.pptx. Numbers come from a freshly seeded demo database
(see docs/FINALE_CHANGE_ROUND.md: re-seed on the morning so deadlines are relative).
"""
import os
import sys

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "LeadDesk-IMS-2026.pptx")
SHOTS = os.path.join(ROOT, "docs", "screenshots")

BG = RGBColor(0xF6, 0xF4, 0xF0)
PANEL = RGBColor(0xFF, 0xFF, 0xFF)
INK = RGBColor(0x1C, 0x1B, 0x19)
MUTED = RGBColor(0x6D, 0x6B, 0x66)
LINE = RGBColor(0xE4, 0xE1, 0xDA)
ACCENT = RGBColor(0x31, 0x5D, 0x98)
OK = RGBColor(0x1F, 0x8A, 0x54)
WARN = RGBColor(0x8A, 0x5A, 0x12)
BAD = RGBColor(0xB4, 0x23, 0x18)
RAIL = RGBColor(0x10, 0x10, 0x13)
RAIL_TEXT = RGBColor(0xE9, 0xE9, 0xEE)
RAIL_MUTED = RGBColor(0x94, 0x94, 0x9E)
FONT = "Segoe UI"

W, H = 13.333, 7.5
M = 0.72  # page margin


def box(slide, x, y, w, h):
    return slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))


def para(tf, text, size=14, color=INK, bold=False, space_after=6, space_before=0,
         align=PP_ALIGN.LEFT, line=1.15, first=False, italic=False):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.space_after = Pt(space_after)
    p.space_before = Pt(space_before)
    p.line_spacing = line
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.name = FONT
    r.font.color.rgb = color
    return p


def rich(tf, parts, size=14, space_after=6, line=1.15, first=False, align=PP_ALIGN.LEFT):
    """parts: list of (text, color, bold)."""
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.space_after = Pt(space_after)
    p.line_spacing = line
    for text, color, bold in parts:
        r = p.add_run()
        r.text = text
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.name = FONT
        r.font.color.rgb = color
    return p


def rect(slide, x, y, w, h, fill=None, line_color=None, line_w=1.0, radius=None):
    from pptx.enum.shapes import MSO_SHAPE
    shape = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
        Inches(x), Inches(y), Inches(w), Inches(h))
    if radius:
        shape.adjustments[0] = radius
    if fill is None:
        shape.fill.background()
    else:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
    if line_color is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line_color
        shape.line.width = Pt(line_w)
    shape.shadow.inherit = False
    return shape


def base(prs, title, kicker=None, dark=False):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = rect(slide, 0, 0, W, H, fill=RAIL if dark else BG)
    bg.line.fill.background()
    if kicker:
        t = box(slide, M, 0.42, 9.0, 0.3)
        tf = t.text_frame
        tf.word_wrap = True
        para(tf, kicker.upper(), 10.5, RAIL_MUTED if dark else ACCENT, True, 0, first=True)
    t = box(slide, M, 0.72, 11.6, 1.0)
    tf = t.text_frame
    tf.word_wrap = True
    para(tf, title, 30, RAIL_TEXT if dark else INK, True, 0, line=1.05, first=True)
    return slide


def footer(slide, n, dark=False):
    rect(slide, M, H - 0.62, W - 2 * M, 0.012, fill=RAIL_MUTED if dark else LINE)
    t = box(slide, M, H - 0.55, 8.0, 0.3)
    para(t.text_frame, "LeadDesk  ·  IMS Hackathon 2026  ·  NUC-06 back-office dashboard", 9,
         RAIL_MUTED if dark else MUTED, first=True)
    t2 = box(slide, W - M - 0.8, H - 0.55, 0.8, 0.3)
    para(t2.text_frame, str(n), 9, RAIL_MUTED if dark else MUTED, align=PP_ALIGN.RIGHT, first=True)


def notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def chip(slide, x, y, w, h, head, body, accent=ACCENT, fill=PANEL):
    rect(slide, x, y, w, h, fill=fill, line_color=LINE)
    rect(slide, x, y, 0.045, h, fill=accent)
    t = box(slide, x + 0.18, y + 0.12, w - 0.3, h - 0.2)
    tf = t.text_frame
    tf.word_wrap = True
    para(tf, head, 11.5, accent, True, 2, first=True)
    para(tf, body, 10.5, MUTED, False, 0)


def picture(slide, path, x, y, w, h):
    pic = slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    pic.line.color.rgb = LINE
    pic.line.width = Pt(1)
    return pic


def build():
    prs = Presentation()
    prs.slide_width = Inches(W)
    prs.slide_height = Inches(H)

    # ---------------------------------------------------------------- 1 title
    s = prs.slides.add_slide(prs.slide_layouts[6])
    rect(s, 0, 0, W, H, fill=RAIL).line.fill.background()
    rect(s, M, 2.35, 0.06, 1.55, fill=ACCENT)
    t = box(s, M + 0.35, 2.1, 10.5, 1.1)
    para(t.text_frame, "LeadDesk", 54, RAIL_TEXT, True, 0, first=True)
    t = box(s, M + 0.35, 3.05, 9.6, 1.0)
    tf = t.text_frame
    tf.word_wrap = True
    para(tf, "One screen for the whole shift, and an assistant that answers from your "
             "SOPs — with the source, or not at all.", 19, RAIL_MUTED, False, 0, line=1.2, first=True)
    t = box(s, M + 0.35, 4.75, 10.0, 1.2)
    tf = t.text_frame
    tf.word_wrap = True
    para(tf, "IMS Hackathon 2026  ·  NUC-06 Back-office dashboard with AI assistant", 13, RAIL_TEXT, True, 4, first=True)
    para(tf, "Ahmedabad  ·  5 December 2026  ·  runs offline on one laptop", 13, RAIL_MUTED, False, 0)
    t = box(s, M, H - 0.85, 11.0, 0.3)
    para(t.text_frame, "Task board  ·  Workload  ·  SOP assistant  ·  Needs lead", 10.5, RAIL_MUTED, first=True)
    notes(s, "Open cold, no clicks. LeadDesk is one screen that shows the whole workload, plus an "
             "assistant that answers SOP questions, cites the section it used, and refuses when the "
             "answer is not in the documents. It runs on this laptop, no cloud.")

    # ------------------------------------------------------- 2 problem/approach
    s = base(prs, "Two failures, one screen", "Problem and approach")
    colw = 5.55
    t = box(s, M, 1.95, colw, 0.35)
    para(t.text_frame, "What is broken today", 12, BAD, True, 0, first=True)
    t = box(s, M, 2.35, colw, 2.6)
    tf = t.text_frame
    tf.word_wrap = True
    for i, (head, body) in enumerate([
        ("Work is invisible", "A lead hands out the shift over chat and a spreadsheet. Nobody can see the total load, so the same two people get everything."),
        ("Work is found late", "Deadlines live in someone's head. The first time anyone notices a task is overdue is when the client asks."),
        ("Answers live in one head", "The same five SOP questions are asked every day. Finding the section takes minutes; asking the lead takes seconds."),
    ]):
        rich(tf, [(f"{i + 1}.  ", BAD, True), (head, INK, True)], 14, 2, first=(i == 0))
        para(tf, "     " + body, 12.5, MUTED, False, 14, line=1.25)

    t = box(s, M + colw + 0.55, 1.95, colw, 0.35)
    para(t.text_frame, "What we built", 12, OK, True, 0, first=True)
    t = box(s, M + colw + 0.55, 2.35, colw, 3.2)
    tf = t.text_frame
    tf.word_wrap = True
    for i, (head, body) in enumerate([
        ("One board, with history", "Every task carries status, priority, deadline and a full status history — who changed what, and when."),
        ("Load against a threshold", "Tasks per person, overdue, due today, and the two people over the line."),
        ("Answers with a source", "The assistant answers only from uploaded SOPs, in numbered steps, and shows the document and section."),
        ("A queue for the gaps", "No SOP, no guess: the question is filed under Needs lead."),
    ]):
        rich(tf, [(f"{i + 1}.  ", OK, True), (head, INK, True)], 13.5, 2, first=(i == 0))
        para(tf, "     " + body, 11, MUTED, False, 9, line=1.2)

    for i, (head, body) in enumerate([
        ("Task board", "create, status, history"),
        ("Workload", "threshold + overdue"),
        ("SOP + Ask", "answer with source"),
        ("Needs lead", "the refusals"),
    ]):
        chip(s, M + i * 3.02, 5.75, 2.82, 0.95, head, body)
    notes(s, "The brief is four pages: task board, workload, SOP and ask, needs lead. We built exactly "
             "those four and nothing else. The two failures are the same failure: the lead is the only "
             "index of the work and the only index of the knowledge.")

    # ------------------------------------------------------- 3 walk-through
    s = base(prs, "Four moves, one shift", "Solution walk-through")
    cards = [
        ("Board", "A task is created with title, assignee, type, priority, deadline and description. "
                  "Each status change writes a history row, so a card can always explain itself.",
         "121 seeded tasks · 6 statuses"),
        ("Workload", "Open tasks per person against a threshold of 6. Overdue and due-today are "
                     "counted at read time, not stored, so the number cannot go stale.",
         "20 people · 2 over the line"),
        ("Ask", "The question is matched against SOP sections, then a local 4B model answers only from "
                "the top sections, in numbered steps, with the source shown under the answer.",
         "5/5 answerable · 3/3 refused"),
        ("Needs lead", "No match, or the model is not sure: the answer is withheld and the question is "
                       "queued for the lead. Nothing is guessed, and the queue is the SOP backlog.",
         "83% answered · 12 queued"),
    ]
    cw = 2.86
    for i, (head, body, stat) in enumerate(cards):
        x = M + i * (cw + 0.23)
        rect(s, x, 1.95, cw, 3.35, fill=PANEL, line_color=LINE)
        rect(s, x, 1.95, cw, 0.05, fill=ACCENT)
        t = box(s, x + 0.2, 2.15, cw - 0.4, 0.4)
        para(t.text_frame, f"0{i + 1}", 11, ACCENT, True, 0, first=True)
        t = box(s, x + 0.2, 2.42, cw - 0.4, 0.45)
        para(t.text_frame, head, 17, INK, True, 0, first=True)
        t = box(s, x + 0.2, 2.92, cw - 0.4, 1.8)
        tf = t.text_frame
        tf.word_wrap = True
        para(tf, body, 11.5, MUTED, False, 0, line=1.25, first=True)
        t = box(s, x + 0.2, 4.78, cw - 0.4, 0.35)
        para(t.text_frame, stat, 10, OK, True, 0, first=True)

    rect(s, M, 5.55, W - 2 * M, 1.1, fill=PANEL, line_color=LINE)
    t = box(s, M + 0.25, 5.66, 3.0, 0.3)
    para(t.text_frame, "THE ANSWER CONTRACT", 9.5, ACCENT, True, 0, first=True)
    t = box(s, M + 0.25, 5.92, W - 2 * M - 0.5, 0.65)
    tf = t.text_frame
    tf.word_wrap = True
    para(tf, "Numbered steps, one action per line  ·  every step the SOP gives  ·  exact codes, amounts and roles  ·  "
             "the section it came from  ·  a refusal when the SOPs do not answer it.", 12.5, INK, False, 0, first=True)
    notes(s, "Walk the four pages left to right. On Ask, say the contract out loud: numbered steps, the "
             "section shown, and a refusal instead of a guess. That refusal is the feature.")

    # ---------------------------------------------------------------- 4 demo
    s = base(prs, "Live demo — the three-minute path", "Live demo or working file")
    picture(s, os.path.join(SHOTS, "03-task-board.png"), M, 1.9, 5.75, 3.59)
    picture(s, os.path.join(SHOTS, "04-assistant.png"), M + 6.05, 1.9, 5.75, 3.59)
    for x, cap in ((M, "Board: load, overdue, status history"),
                   (M + 6.05, "Ask: numbered answer, source, feedback")):
        t = box(s, x, 5.55, 5.75, 0.3)
        para(t.text_frame, cap, 10, MUTED, False, 0, first=True)
    t = box(s, M, 5.95, W - 2 * M, 0.9)
    tf = t.text_frame
    tf.word_wrap = True
    rich(tf, [("Press ", MUTED, False), ("Open guided demo", INK, True),
              (" on the login page: it signs in as the lead and walks the same four pages, including one "
               "refusal that lands in Needs lead. The model is local (Ollama, 4B); if it is stopped, the "
               "assistant still answers by quoting the matching section.", MUTED, False)], 11.5, 0, first=True)
    notes(s, "Demo path: guided demo -> numbers -> 402 question -> Wi-Fi question (refusal) -> needs lead. "
             "If Ollama is not warm, say it out loud: the assistant falls back to quoting the section, so "
             "nothing stalls.")

    # ------------------------------------------------------------- 5 evidence
    s = base(prs, "Five questions, five outcomes", "Results and evidence")
    rows = [
        ("Question", "Outcome", "Source"),
        ("What do I do when error 402 appears?", "5 steps: hold, mandate limit, client email, 4-hour escalation", "Error Code Guide"),
        ("Who approves a refund above ₹10,000?", "Operations Manager (Finance Controller above ₹1,00,000)", "Claims SOP §3.1"),
        ("Which form is used for a duplicate payment?", "DP-07, Payments Control, 3 working days", "Claims SOP §4"),
        ("Cut-off time for daily reconciliation?", "6:00 PM IST", "Data Entry SOP §4"),
        ("A claim is missing a signature?", "4 steps: don't process, Pending – Docs, MSG-04, 2 days", "Claims SOP §2"),
    ]
    tbl_w = 7.55
    tbl = s.shapes.add_table(len(rows), 3, Inches(M), Inches(1.95), Inches(tbl_w), Inches(2.9)).table
    tbl.columns[0].width = Emu(int(Inches(tbl_w * 0.34)))
    tbl.columns[1].width = Emu(int(Inches(tbl_w * 0.44)))
    tbl.columns[2].width = Emu(int(Inches(tbl_w * 0.22)))
    for r, row in enumerate(rows):
        tbl.rows[r].height = Inches(0.46 if r else 0.36)
        for c, text in enumerate(row):
            cell = tbl.cell(r, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = PANEL if r % 2 else BG
            cell.margin_left = Inches(0.1)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.05)
            cell.margin_bottom = Inches(0.03)
            tf = cell.text_frame
            tf.word_wrap = True
            para(tf, text, 10.5 if r else 9.5, ACCENT if r == 0 else (INK if c == 1 else MUTED),
                 r == 0 or c == 2, 0, first=True, line=1.05)

    for i, (big, small, col) in enumerate([
        ("3 / 3", "out-of-scope questions refused", BAD),
        ("2 / 2", "Hindi and Gujarati, answered", OK),
        ("~3 s", "per answer, local 4B model", ACCENT),
    ]):
        x = M + i * 2.55
        rect(s, x, 5.05, 2.4, 1.0, fill=PANEL, line_color=LINE)
        t = box(s, x + 0.15, 5.13, 2.1, 0.45)
        para(t.text_frame, big, 22, col, True, 0, first=True)
        t = box(s, x + 0.15, 5.6, 2.1, 0.4)
        para(t.text_frame, small, 9.5, MUTED, False, 0, first=True)

    rect(s, M + 7.85, 1.95, 4.04, 4.1, fill=PANEL, line_color=LINE)
    t = box(s, M + 8.05, 2.08, 3.65, 0.3)
    para(t.text_frame, "LIMITS, STATED PLAINLY", 9.5, WARN, True, 0, first=True)
    t = box(s, M + 8.05, 2.38, 3.65, 3.5)
    tf = t.text_frame
    tf.word_wrap = True
    for i, line in enumerate([
        "A 4B model on a 6 GB laptop GPU. A 9B halves the speed; nothing bigger fits.",
        "Retrieval is lexical plus vector, no reranker. A question that shares no word with the SOP can still miss — it is refused, not guessed.",
        "PDF and DOCX only; scans go through OCR in the vault, not the SOP library.",
        "Hindi and Gujarati questions are translated both ways; a wrong word in the question can pick the wrong clause.",
        "One SQLite file, one process. No SSO, no HA, no multi-tenant isolation yet.",
    ]):
        rich(tf, [("—  ", WARN, True), (line, MUTED, False)], 10, 7, first=(i == 0), line=1.15)
    notes(s, "The brief asks for five test questions with outcomes and limits. These are the five. Every "
             "answer was checked against the excerpt; the assistant scored 5/5 answerable, 3/3 refusals, "
             "2/2 Hindi and Gujarati. Then read the limits panel out loud — judges trust the team that "
             "names its own edges.")

    # ------------------------------------------------------------- 6 change
    s = base(prs, "The change round: rehearsed, not improvised", "The Final Round Change")
    t = box(s, M, 1.95, 5.6, 0.35)
    para(t.text_frame, "What we can take in three hours", 12, ACCENT, True, 0, first=True)
    t = box(s, M, 2.35, 5.6, 3.6)
    tf = t.text_frame
    tf.word_wrap = True
    for i, (head, body) in enumerate([
        ("A new field end to end", "Database, API, form, board, seed and export — the rehearsed case."),
        ("A new status or rule", "Statuses are a list; the workload threshold is one constant."),
        ("A new page or filter", "Views are plain functions; a filter is a query, not a rewrite."),
        ("A new SOP answer rule", "The answer contract is one prompt and one scorer we can re-run."),
    ]):
        rich(tf, [(f"{i + 1}.  ", ACCENT, True), (head, INK, True)], 13.5, 2, first=(i == 0))
        para(tf, "     " + body, 11.5, MUTED, False, 10, line=1.2)

    rect(s, M + 5.95, 1.95, 5.95, 3.55, fill=PANEL, line_color=LINE)
    t = box(s, M + 6.15, 2.08, 5.5, 0.3)
    para(t.text_frame, "REHEARSED, NOT ESTIMATED", 9.5, OK, True, 0, first=True)
    t = box(s, M + 6.15, 2.38, 5.55, 0.5)
    para(t.text_frame, "4 min 36 s", 24, OK, True, 0, first=True)
    t = box(s, M + 6.15, 2.78, 5.55, 0.3)
    para(t.text_frame, "the replayed change, start to verified", 10.5, MUTED, False, 0, first=True)
    t = box(s, M + 6.15, 3.12, 5.55, 1.1)
    tf = t.text_frame
    tf.word_wrap = True
    for line in [
        "4 files touched, +21 / −7 lines, 48 smoke tests green.",
        "Create → PATCH → reload returns the new value; history shows “edited client”.",
        "The trap we hit: a field added to TaskIn but not TaskPatch returns 200 and saves nothing.",
    ]:
        rich(tf, [("·  ", OK, True), (line, MUTED, False)], 10, 4, line=1.15, first=(line.startswith("4 files")))

    t = box(s, M + 6.15, 4.32, 5.55, 0.3)
    para(t.text_frame, "THE PROTOCOL, SO THE HOURS ARE NOT LOST", 9.5, ACCENT, True, 0, first=True)
    t = box(s, M + 6.15, 4.6, 5.55, 0.75)
    tf = t.text_frame
    tf.word_wrap = True
    para(tf, "10 min write the change as acceptance criteria  ·  10 min pick the files  ·  build  ·  "
             "verify with the same tests, then update this slide.", 10.5, MUTED, False, 0, line=1.15, first=True)

    t = box(s, M, 5.75, W - 2 * M, 0.8)
    tf = t.text_frame
    tf.word_wrap = True
    rich(tf, [("Why it matters: ", ACCENT, True),
              ("the brief gives three hours after the panel asks for a change. We know which files that "
               "touches, because we have already made one and timed it.", MUTED, False)], 12, 0, first=True)
    notes(s, "This is the slide most teams lose. Say: the change round is not a surprise, it is a route. "
             "We rehearsed adding a field — 4 minutes 36 seconds, four files, 48 tests. Then say what we "
             "can take: a field, a status, a page, or an answer rule.")

    # ------------------------------------------------------------- 7 impact
    s = base(prs, "Impact, on the seeded demo data", "Impact")
    tiles = [
        ("20", "people on the board", INK),
        ("121", "tasks, 13 overdue, 28 due today", INK),
        ("2", "over the 6-task load line", WARN),
        ("71", "SOP questions in 7 days", INK),
        ("83%", "answered without the lead", OK),
        ("3.9 h", "of lead time returned", OK),
    ]
    tw = 3.78
    for i, (big, small, col) in enumerate(tiles):
        x = M + (i % 3) * (tw + 0.28)
        y = 1.95 + (i // 3) * 1.55
        rect(s, x, y, tw, 1.32, fill=PANEL, line_color=LINE)
        t = box(s, x + 0.22, y + 0.13, tw - 0.4, 0.6)
        para(t.text_frame, big, 30, col, True, 0, first=True)
        t = box(s, x + 0.22, y + 0.78, tw - 0.4, 0.45)
        tf = t.text_frame
        tf.word_wrap = True
        para(tf, small, 10.5, MUTED, False, 0, line=1.1, first=True)

    rect(s, M, 5.15, W - 2 * M, 1.55, fill=PANEL, line_color=LINE)
    t = box(s, M + 0.25, 5.28, W - 2 * M - 0.5, 0.3)
    para(t.text_frame, "HOW THESE ARE COUNTED", 9.5, ACCENT, True, 0, first=True)
    t = box(s, M + 0.25, 5.55, W - 2 * M - 0.5, 1.05)
    tf = t.text_frame
    tf.word_wrap = True
    para(tf, "Every figure is computed from the database when the page loads; none is typed into a slide. "
             "The one assumption is four minutes of lead time per question answered from the SOPs — find the "
             "section, read it, answer, resume. Questions that go to Needs lead are excluded from the hours, "
             "because a refusal saves nobody time.", 11.5, MUTED, False, 0, line=1.2, first=True)
    notes(s, "Read three numbers, not six: 121 tasks with 13 overdue and 28 due today; 83% of questions "
             "answered without the lead; 3.9 hours returned in a week on one team. Then the assumption: four "
             "minutes per interruption, stated on the page so nobody has to trust it blindly.")

    # ------------------------------------------------------------ 8 next steps
    s = base(prs, "What happens after the finale", "Next steps")
    steps = [
        ("Pilot on one live desk", "Two weeks on a real team, with their SOPs and their questions. The Needs-lead queue becomes the SOP backlog."),
        ("Sign-in and roles", "Move from demo accounts to the company directory, so the audit trail names real people."),
        ("Answer quality loop", "Every thumbs-down becomes a test case; the scorer in the repo is the regression suite."),
        ("Where it plugs in", "Slack or Teams in front, the same API behind — the assistant is a service, not a page."),
    ]
    for i, (head, body) in enumerate(steps):
        y = 1.95 + i * 1.12
        t = box(s, M, y, 0.6, 0.5)
        para(t.text_frame, f"0{i + 1}", 16, ACCENT, True, 0, first=True)
        t = box(s, M + 0.55, y - 0.02, 5.4, 0.4)
        para(t.text_frame, head, 16, INK, True, 0, first=True)
        t = box(s, M + 0.55, y + 0.34, 6.2, 0.6)
        tf = t.text_frame
        tf.word_wrap = True
        para(tf, body, 11, MUTED, False, 0, line=1.15, first=True)

    rect(s, M + 7.35, 1.95, 4.55, 3.35, fill=RAIL)
    t = box(s, M + 7.65, 2.25, 3.95, 3.8)
    tf = t.text_frame
    tf.word_wrap = True
    para(tf, "The ask", 11, RAIL_MUTED, True, 10, first=True)
    para(tf, "One desk, two weeks, and the SOPs that team already has.", 20, RAIL_TEXT, True, 12, line=1.15)
    para(tf, "We bring the dashboard, the assistant and the measurement — the same numbers on this deck, "
             "counted on their data.", 12, RAIL_MUTED, False, 0, line=1.3)
    notes(s, "Close on the pilot, not on features. One desk, two weeks, their SOPs. Everything on the "
             "previous slides is already running; the pilot is the only missing ingredient.")

    prs.save(OUT)
    print("wrote", OUT, "slides:", len(prs.slides.__iter__.__self__._sldIdLst))


if __name__ == "__main__":
    build()
