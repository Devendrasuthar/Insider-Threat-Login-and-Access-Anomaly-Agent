"""Build deliverables/Group8B_Presentation.pptx (13 slides, 16:9) with python-pptx.

Uses the dashboard screenshots in screenshots/ and docs/architecture.png. Speaker notes are included.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "screenshots"
OUT = ROOT / "deliverables" / "Group8B_Presentation.pptx"
REPO = "github.com/farhadabbasiamiri/Insider-Threat-Login-and-Access-Anomaly-Agent"

NAVY = RGBColor(0x0B, 0x3C, 0x5D)
DEEP = RGBColor(0x07, 0x27, 0x3D)
AMBER = RGBColor(0xF0, 0xB4, 0x29)
TEAL = RGBColor(0x2B, 0x9E, 0x8F)
CORAL = RGBColor(0xE6, 0x6A, 0x6A)
INK = RGBColor(0x1F, 0x29, 0x33)
MUTED = RGBColor(0x52, 0x60, 0x6D)
PALE = RGBColor(0xEE, 0xF3, 0xF8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
HEAD, BODY = "Cambria", "Calibri"

W, H = Inches(13.333), Inches(7.5)
M = Inches(0.6)


def text(slide, x, y, w, h, content, size=16, color=INK, bold=False, font=BODY, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, name=None):
    """content: str or list of str/(str, dict) paragraphs. Returns the shape."""
    box = slide.shapes.add_textbox(x, y, w, h)
    if name:
        box.name = name
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    paras = content if isinstance(content, list) else [content]
    for i, item in enumerate(paras):
        t, opts = (item, {}) if isinstance(item, str) else item
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = opts.get("align", align)
        p.space_after = Pt(opts.get("after", 6))
        bullet = opts.get("bullet", False)
        run = p.add_run()
        run.text = ("•  " if bullet else "") + t
        f = run.font
        f.size = Pt(opts.get("size", size))
        f.bold = opts.get("bold", bold)
        f.italic = opts.get("italic", False)
        f.name = opts.get("font", font)
        f.color.rgb = opts.get("color", color)
    return box


def title(slide, t, sub=None, dark=False):
    text(slide, M, Inches(0.38), W - 2 * M, Inches(0.8), t, size=34, bold=True, font=HEAD,
         color=WHITE if dark else NAVY, name="Title")
    if sub:
        text(slide, M, Inches(1.12), W - 2 * M, Inches(0.5), sub, size=16, color=AMBER if dark else MUTED,
             name="Subtitle")


def card(slide, x, y, w, h, fill=PALE, line=None, radius=True):
    shp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE, x, y, w, h)
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    if line:
        shp.line.color.rgb = line
        shp.line.width = Pt(1.25)
    else:
        shp.line.fill.background()
    if radius:
        shp.adjustments[0] = 0.08
    shp.shadow.inherit = False
    return shp


def picture(slide, path: Path, x, y, max_w, max_h, border=True):
    """Insert an image scaled to fit the box, centred, keeping its aspect ratio."""
    iw, ih = Image.open(path).size
    scale = min(max_w / iw, max_h / ih)
    w, h = int(iw * scale), int(ih * scale)
    px, py = x + (max_w - w) // 2, y + (max_h - h) // 2
    pic = slide.shapes.add_picture(str(path), px, py, w, h)
    if border:
        pic.line.color.rgb = RGBColor(0xC9, 0xD3, 0xDD)
        pic.line.width = Pt(0.75)
    return pic


def bg(slide, color):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def footer(slide, n, dark=False):
    text(slide, M, H - Inches(0.45), Inches(8), Inches(0.3), "Group 8B · Insider Threat Login & Access Anomaly Agent",
         size=10, color=RGBColor(0x9F, 0xB3, 0xC8) if dark else MUTED)
    text(slide, W - M - Inches(1), H - Inches(0.45), Inches(1), Inches(0.3), str(n), size=10,
         color=RGBColor(0x9F, 0xB3, 0xC8) if dark else MUTED, align=PP_ALIGN.RIGHT)


def stat(slide, x, y, w, value, label, color=NAVY):
    text(slide, x, y, w, Inches(0.9), value, size=40, bold=True, font=HEAD, color=color)
    text(slide, x, y + Inches(0.85), w, Inches(0.6), label, size=13, color=MUTED)


def table(slide, x, y, w, rows, col_w, size=12, row_h=0.36):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), x, y, w, Inches(row_h * len(rows)))
    tbl = shape.table
    for j, cw in enumerate(col_w):
        tbl.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = tbl.cell(i, j)
            cell.margin_left = cell.margin_right = Inches(0.08)
            cell.margin_top = cell.margin_bottom = Inches(0.03)
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY if i == 0 else (PALE if i % 2 == 0 else WHITE)
            p = cell.text_frame.paragraphs[0]
            p.text = ""
            r = p.add_run()
            r.text = val
            r.font.size = Pt(size)
            r.font.name = BODY
            r.font.bold = i == 0
            r.font.color.rgb = WHITE if i == 0 else INK
    return shape


def build() -> Presentation:
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H
    blank = prs.slide_layouts[6]
    n = 0

    def new(dark=False):
        nonlocal n
        n += 1
        s = prs.slides.add_slide(blank)
        bg(s, DEEP if dark else WHITE)
        return s

    # 1 — Title
    s = new(dark=True)
    text(s, M, Inches(1.5), Inches(11), Inches(0.5), "GROUP 8B · AI/ML IN CYBERSECURITY CAPSTONE", size=16,
         bold=True, color=AMBER)
    text(s, M, Inches(2.0), Inches(11.5), Inches(1.9), "Insider Threat Login and Access Anomaly Agent",
         size=46, bold=True, font=HEAD, color=WHITE)
    text(s, M, Inches(3.9), Inches(11), Inches(0.6),
         "Explainable UEBA detection + a tool-using local LLM agent, with a human in the loop", size=20,
         color=RGBColor(0xCA, 0xDC, 0xFC))
    text(s, M, Inches(4.9), Inches(12), Inches(1.4), [
        ("Yash Baksheshkumar Patel · Yash Niravkumar Patel · Jay Barot · Smit Panchal · Devendra Suther", {"size": 16, "color": WHITE}),
        ("Supervisor: Farhad Abbasi Amiri  ·  Laurentian University  ·  Fall 2026", {"size": 15, "color": RGBColor(0x9F, 0xB3, 0xC8)}),
        (REPO, {"size": 14, "color": AMBER}),
    ])
    s.notes_slide.notes_text_frame.text = (
        "Introduce the team and the project: a defensive investigation assistant for SOC analysts that flags "
        "unusual login and access behaviour, explains it with evidence, and leaves every decision to a human.")

    # 2 — Problem & target user
    s = new()
    title(s, "Problem and target user", "Login anomalies can reveal compromised accounts — but analysts need evidence, not black boxes")
    cols = [
        ("The threat", CORAL, ["Stolen credentials look like insiders once logged in",
                               "Signals: odd hours, failed-login bursts, new systems, privilege use, new locations"]),
        ("Why rules alone fail", AMBER, ["“Alert on any login after midnight” floods night-shift staff",
                                         "Normal differs per person → compare each account with its own history"]),
        ("Our user", TEAL, ["SOC analyst triaging account activity",
                            "Needs: why it was flagged, which events, what to ask next — and a human decision"]),
    ]
    cw = (W - 2 * M - Inches(0.6)) / 3
    for i, (head, color, lines) in enumerate(cols):
        x = M + i * (cw + Inches(0.3))
        card(s, x, Inches(1.9), cw, Inches(3.4))
        dot = s.shapes.add_shape(MSO_SHAPE.OVAL, x + Inches(0.3), Inches(2.2), Inches(0.5), Inches(0.5))
        dot.fill.solid()
        dot.fill.fore_color.rgb = color
        dot.line.fill.background()
        text(s, x + Inches(0.3), Inches(2.85), cw - Inches(0.6), Inches(0.6), head, size=22, bold=True, font=HEAD, color=NAVY)
        text(s, x + Inches(0.3), Inches(3.5), cw - Inches(0.6), Inches(2.2),
             [(l, {"bullet": True, "size": 16, "after": 10}) for l in lines])
    text(s, M, Inches(5.65), W - 2 * M, Inches(0.5),
         "Safety boundary: synthetic data only · read-only agent · an anomaly is a reason to review, never proof of wrongdoing",
         size=15, color=MUTED)
    footer(s, n)
    s.notes_slide.notes_text_frame.text = (
        "Explain insider threat as both malicious insiders and attackers using valid credentials. Fixed global "
        "rules are noisy; UEBA compares each account with its own baseline. Our user is the SOC analyst.")

    # 3 — Dataset & pipeline
    s = new()
    title(s, "Dataset and data pipeline", "Deterministic synthetic generator — realistic routine, labelled injected scenarios, zero privacy risk")
    for i, (v, l) in enumerate([("100", "synthetic accounts, 6 departments"), ("12,635", "events over 28 days"),
                                ("14 + 14", "baseline / evaluation days"), ("7", "injected scenarios (1 benign)")]):
        stat(s, M + i * Inches(3.05), Inches(1.85), Inches(2.9), v, l, color=NAVY if i % 2 == 0 else TEAL)
    table(s, M, Inches(3.55), Inches(7.2), [
        ["Scenario", "Behaviour", "Label"],
        ["SCN-01", "Login 01:00–04:00 → admin system", "risk"],
        ["SCN-02", "6–10 failed logins → success", "risk"],
        ["SCN-03", "Failures → success → ADMIN-SERVER-9 → privileged action", "risk"],
        ["SCN-04", "Non-admin privileged action on DC-01", "risk"],
        ["SCN-05", "Unfamiliar location → BACKUP-01", "risk"],
        ["SCN-06", "Approved overnight maintenance (change record)", "benign"],
        ["SCN-07", "One quiet admin-system access (hard)", "risk"],
    ], [1.1, 5.0, 1.1], size=12, row_h=0.37)
    card(s, Inches(8.2), Inches(3.55), W - Inches(8.2) - M, Inches(2.96))
    text(s, Inches(8.45), Inches(3.7), W - Inches(8.7) - M, Inches(2.8), [
        ("Pipeline", {"bold": True, "size": 18, "font": HEAD, "color": NAVY}),
        ("Validate schema, IDs, ISO timestamps; missing → “unknown”", {"bullet": True, "size": 14}),
        ("Baselines use only days before the split (no look-ahead)", {"bullet": True, "size": 14}),
        ("One feature row per user-day, each feature keeps its event IDs", {"bullet": True, "size": 14}),
        ("Labels never used as features (test-enforced)", {"bullet": True, "size": 14}),
    ])
    footer(s, n)
    s.notes_slide.notes_text_frame.text = (
        "Why synthetic: LANL has no department/location fields and anonymised time. Point out SCN-06 is benign "
        "and SCN-07 is deliberately hard — we report both honestly.")

    # 4 — Architecture
    s = new()
    title(s, "Architecture", "Data → explainable detection → tool-using LLM agent → validated report → human decision")
    picture(s, ROOT / "docs" / "architecture.png", M, Inches(1.65), W - 2 * M, Inches(5.25), border=False)
    footer(s, n)
    s.notes_slide.notes_text_frame.text = (
        "Walk top to bottom: generator and ingest, baselines and user-day features, rule score with MITRE/NIST "
        "mapping plus Isolation Forest, four read-only tools around the local Ollama model, the validator, "
        "and finally the Gradio dashboard and human review.")

    # 5 — Detection & MITRE mapping
    s = new()
    title(s, "Detection mapped to ATT&CK and NIST", "Every point in the 0–100 review priority links to rules, techniques, controls and event IDs")
    table(s, M, Inches(1.8), Inches(8.3), [
        ["Rule", "Pts", "Candidate ATT&CK", "NIST 800-53"],
        ["off_hours_login", "20", "T1078 Valid Accounts", "AC-2(12), AU-6"],
        ["new_system", "25", "T1021 Remote Services", "AC-2(12), AC-6"],
        ["failed_login_burst", "20", "T1110.001 Password Guessing", "AC-7, SI-4"],
        ["failures_then_success", "20", "T1110, T1078", "AC-7, AU-6"],
        ["unusual_privileged_action", "20", "T1078 (priv. escalation)", "AC-6(9), AC-6(7)"],
        ["new_location", "15", "T1133 External Remote Svcs", "AC-17, AC-2(12)"],
    ], [2.6, 0.6, 3.0, 2.1], size=13, row_h=0.45)
    card(s, Inches(9.25), Inches(1.8), W - Inches(9.25) - M, Inches(3.15))
    text(s, Inches(9.45), Inches(1.95), W - Inches(9.65) - M, Inches(3.0), [
        ("Scoring", {"bold": True, "size": 18, "font": HEAD, "color": NAVY}),
        ("High ≥ 70 · Medium ≥ 40 · Low", {"bullet": True, "size": 14}),
        ("< 5 baseline days → “insufficient baseline”, novelty rules off", {"bullet": True, "size": 14}),
        ("Admins’ routine privilege use is not flagged", {"bullet": True, "size": 14}),
        ("Isolation Forest shown as a second opinion", {"bullet": True, "size": 14}),
    ])
    text(s, M, Inches(5.25), W - 2 * M, Inches(0.9),
         "ATT&CK techniques are candidates to consider, not proof the technique was used. The validator rejects any technique "
         "the fired rules did not map.", size=14, color=MUTED)
    footer(s, n)
    s.notes_slide.notes_text_frame.text = (
        "This answers the rubric's MITRE/control mapping item. Stress that the score is a review priority, "
        "and techniques are candidates — a forgotten password also triggers T1110 rules.")

    # 6 — Agent / RAG workflow
    s = new()
    title(s, "Agent and RAG workflow", "Local Ollama qwen2.5-coder:7b chooses among four read-only tools, then writes JSON that must pass validation")
    steps = [("1", "get_anomaly_evidence", "score, rules, event IDs, ATT&CK"),
             ("2", "get_user_timeline", "ordered events, flagged"),
             ("3", "get_change_records", "approved change windows"),
             ("4", "search_access_policy", "TF-IDF RAG with SP-x.y citations")]
    for i, (num, name, desc) in enumerate(steps):
        y = Inches(1.85) + i * Inches(1.05)
        dot = s.shapes.add_shape(MSO_SHAPE.OVAL, M, y, Inches(0.6), Inches(0.6))
        dot.fill.solid()
        dot.fill.fore_color.rgb = NAVY
        dot.line.fill.background()
        dot.text_frame.text = num
        dot.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
        dot.text_frame.paragraphs[0].runs[0].font.size = Pt(18)
        dot.text_frame.paragraphs[0].runs[0].font.bold = True
        dot.text_frame.paragraphs[0].runs[0].font.color.rgb = WHITE
        text(s, M + Inches(0.8), y - Inches(0.05), Inches(4.6), Inches(0.4), name, size=17, bold=True, font="Consolas", color=NAVY)
        text(s, M + Inches(0.8), y + Inches(0.33), Inches(4.6), Inches(0.4), desc, size=14, color=MUTED)
    card(s, M, Inches(6.05), Inches(5.4), Inches(0.75), fill=RGBColor(0xFF, 0xF4, 0xDB))
    text(s, M + Inches(0.15), Inches(6.12), Inches(5.1), Inches(0.65),
         "Validator: only real IDs, citations, systems and ATT&CK · no accusations · 1 repair turn · score always from detector",
         size=13, color=INK)
    picture(s, SHOTS / "04_tool_trace.png", Inches(6.4), Inches(1.75), W - Inches(6.4) - M, Inches(5.1))
    footer(s, n)
    s.notes_slide.notes_text_frame.text = (
        "The LLM never touches data directly: Python validates arguments and runs the tools. The tool trace on the "
        "right is real output from the dashboard. If Ollama is down we say so; the offline summary is labelled no-LLM.")

    # 7 — Demo: evidence
    s = new()
    title(s, "Live demo · U010 on 2026-10-29 (SCN-03)", "02:05 six failures → 02:08 success → ADMIN-SERVER-9 → privileged action · priority 100/100")
    picture(s, SHOTS / "02_u010_evidence.png", M, Inches(1.65), Inches(7.6), Inches(5.25))
    picture(s, SHOTS / "01_findings.png", Inches(8.45), Inches(1.65), W - Inches(8.45) - M, Inches(2.6))
    text(s, Inches(8.45), Inches(4.4), W - Inches(8.45) - M, Inches(2.4), [
        ("What the analyst sees", {"bold": True, "size": 17, "font": HEAD, "color": NAVY}),
        ("Filters: department, user, risk", {"bullet": True, "size": 14}),
        ("Each rule → points, ATT&CK, NIST, event IDs", {"bullet": True, "size": 14}),
        ("Baseline: usual systems, locations, failure rate", {"bullet": True, "size": 14}),
        ("Timeline with supporting events flagged", {"bullet": True, "size": 14}),
    ])
    footer(s, n)
    s.notes_slide.notes_text_frame.text = (
        "LIVE: open http://127.0.0.1:7860, keep Flagged filter, click U010 2026-10-29. Read the rule table. "
        "Backup: these screenshots.")

    # 8 — Demo: AI notes and benign case
    s = new()
    title(s, "Demo · AI notes and a false positive resolved", "Left: U010 (high) · Right: U019 SCN-06 — rules flag it, the agent finds approved change CHG-0002")
    half = (W - 2 * M - Inches(0.3)) / 2
    picture(s, SHOTS / "03_agent_notes.png", M, Inches(1.65), half, Inches(5.25))
    picture(s, SHOTS / "05_scn06_change_record.png", M + half + Inches(0.3), Inches(1.65), half, Inches(5.25))
    footer(s, n)
    s.notes_slide.notes_text_frame.text = (
        "LIVE: click Investigate with AI agent (15–30 s). Point to ✅ validation, evidence IDs, policy citations, "
        "ATT&CK candidates, unknowns and analyst questions. Then select U019 2026-10-27 and run again: the agent "
        "cites CHG-0002 — context the score does not use.")

    # 9 — Human in the loop & ethics
    s = new()
    title(s, "Human-in-the-loop, privacy and safety", "The system prioritises and explains — a person decides, and nothing is enforced automatically")
    picture(s, SHOTS / "06_human_review.png", M, Inches(1.75), Inches(7.2), Inches(3.4))
    text(s, Inches(8.1), Inches(1.75), W - Inches(8.1) - M, Inches(5.0), [
        ("Synthetic data only; fictional policy", {"bullet": True, "size": 15, "after": 9}),
        ("Local LLM — no log data leaves the machine", {"bullet": True, "size": 15, "after": 9}),
        ("Read-only tools; requires_human_review always true", {"bullet": True, "size": 15, "after": 9}),
        ("Review button only records a decision", {"bullet": True, "size": 15, "after": 9}),
        ("No accusatory or enforcement language allowed", {"bullet": True, "size": 15, "after": 9}),
        ("Prompt-injection filter on retrieved policy", {"bullet": True, "size": 15, "after": 9}),
        ("Logs show an account, not who was at the keyboard", {"bullet": True, "size": 15, "after": 9}),
    ])
    card(s, M, Inches(5.4), Inches(7.2), Inches(0.85), fill=RGBColor(0xE3, 0xF9, 0xE5))
    text(s, M + Inches(0.2), Inches(5.5), Inches(6.8), Inches(0.7),
         "Honest failure: if Ollama is unavailable the UI says so; the offline summary is always labelled “no LLM”.",
         size=15, color=INK)
    footer(s, n)
    s.notes_slide.notes_text_frame.text = "LIVE: save a review decision and show the history row. Emphasise no account changes."

    # 10 — Results
    s = new()
    title(s, "Evaluation results", "User-day level, held-out data seed 99 · injected-risk days are positives, approved maintenance counts as negative")
    data = CategoryChartData()
    data.categories = ["Precision", "Recall", "F1"]
    data.add_series("Rules", (0.824, 0.875, 0.848))
    data.add_series("Isolation Forest", (0.310, 0.562, 0.400))
    gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, M, Inches(1.75), Inches(7.0), Inches(4.9), data)
    ch = gf.chart
    ch.has_legend = True
    ch.legend.position = XL_LEGEND_POSITION.TOP
    ch.legend.include_in_layout = False
    ch.legend.font.size = Pt(13)
    ch.value_axis.maximum_scale = 1.0
    ch.value_axis.has_major_gridlines = True
    ch.value_axis.major_gridlines.format.line.color.rgb = RGBColor(0xDD, 0xE3, 0xEA)
    ch.value_axis.tick_labels.font.size = Pt(12)
    ch.value_axis.tick_labels.font.color.rgb = MUTED
    ch.category_axis.tick_labels.font.size = Pt(14)
    ch.category_axis.tick_labels.font.color.rgb = INK
    for series, color in zip(ch.series, (NAVY, AMBER)):
        series.format.fill.solid()
        series.format.fill.fore_color.rgb = color
    plot = ch.plots[0]
    plot.gap_width = 80
    plot.has_data_labels = True
    plot.data_labels.number_format = "0.00"
    plot.data_labels.number_format_is_linked = False
    plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
    plot.data_labels.font.size = Pt(12)
    x0 = Inches(7.95)
    for i, (v, l, c) in enumerate([("14 / 16", "risky user-days caught by rules (dev & held-out)", NAVY),
                                   ("10 / 10", "real-LLM end-to-end cases passed", TEAL),
                                   ("6.9 / 8", "explanation quality (clear, evidence, actionable, safe)", AMBER),
                                   ("29", "automated tests passing", NAVY)]):
        stat(s, x0, Inches(1.75) + i * Inches(1.25), W - x0 - M, v, l, color=c)
    footer(s, n)
    s.notes_slide.notes_text_frame.text = (
        "Rules beat Isolation Forest clearly; IF mostly flags busy admin days. Agent: 10/10 cases passed, median "
        "21 s. Explanation quality 6.9/8 — evidence accuracy was the weakest criterion (next slide).")

    # 11 — Limitations & error analysis
    s = new()
    title(s, "Error analysis and limitations", "What we measured going wrong — and what we changed because of it")
    table(s, M, Inches(1.8), Inches(7.4), [
        ["Observation", "Action taken"],
        ["SCN-02 burst missed (score 20)", "Added failures_then_success; checked on held-out seed"],
        ["LLM invented “FIN-SERVER-9”", "System-name grounding check in validator"],
        ["Policy search found nothing", "Rule-name query expansion for RAG"],
        ["No security framework mapping", "MITRE ATT&CK + NIST in score, UI, agent, validator"],
        ["LLM omitted known unknowns", "Detector unknowns always merged into report"],
    ], [3.2, 4.2], size=13, row_h=0.5)
    card(s, Inches(8.4), Inches(1.8), W - Inches(8.4) - M, Inches(3.55))
    text(s, Inches(8.6), Inches(1.95), W - Inches(8.8) - M, Inches(3.4), [
        ("Still open", {"bold": True, "size": 18, "font": HEAD, "color": CORAL}),
        ("SCN-07 low-and-slow missed (score 25)", {"bullet": True, "size": 14, "after": 8}),
        ("SCN-06 approved work flagged by rules (agent finds the change record)", {"bullet": True, "size": 14, "after": 8}),
        ("LLM sometimes misdescribes real facts — validator checks IDs, not wording", {"bullet": True, "size": 14, "after": 8}),
        ("Over-alerts on low days and new hires", {"bullet": True, "size": 14, "after": 8}),
        ("Synthetic data → optimistic metrics", {"bullet": True, "size": 14, "after": 8}),
    ])
    footer(s, n)
    s.notes_slide.notes_text_frame.text = (
        "Be candid: these are the failure modes we found by measuring. The validator removed fabricated "
        "identifiers but a claims-check against fired rules is the next step.")

    # 12 — Value & next steps
    s = new(dark=True)
    title(s, "Industry value and next steps", None, dark=True)
    cw = (W - 2 * M - Inches(0.6)) / 3
    blocks = [("Value", ["Faster triage: evidence, timeline and questions in one view",
                         "Every claim verifiable by event ID", "Runs locally — no data leaves the SOC"]),
              ("Next: detection", ["Multi-day accumulation for low-and-slow", "System sensitivity weights, peer groups",
                                   "Change-record-aware scoring"]),
              ("Next: agent & data", ["Claims check against fired rules", "Larger local model (qwen2.5-coder:14b)",
                                      "Evaluate on CERT insider-threat data"])]
    for i, (head, lines) in enumerate(blocks):
        x = M + i * (cw + Inches(0.3))
        card(s, x, Inches(1.6), cw, Inches(3.7), fill=RGBColor(0x0F, 0x36, 0x53))
        text(s, x + Inches(0.3), Inches(1.85), cw - Inches(0.6), Inches(0.6), head, size=22, bold=True, font=HEAD, color=AMBER)
        text(s, x + Inches(0.3), Inches(2.6), cw - Inches(0.6), Inches(3.4),
             [(l, {"bullet": True, "size": 16, "color": WHITE, "after": 12}) for l in lines])
    footer(s, n, dark=True)
    s.notes_slide.notes_text_frame.text = "Close with value and the concrete roadmap; do not overstate reliability."

    # 13 — Team & thanks
    s = new(dark=True)
    title(s, "Team and module ownership", "Thank you — questions?", dark=True)
    table(s, M, Inches(1.85), W - 2 * M, [
        ["Member", "Role", "Owns"],
        ["Devendra Suther", "Data Lead", "generate_data.py, ingest.py, data card"],
        ["Yash Baksheshkumar Patel", "AI/RAG Lead", "features, scoring + MITRE, detector, RAG, evaluate"],
        ["Smit Panchal", "Agent Lead", "agent.py: tools, prompts, JSON, validator"],
        ["Yash Niravkumar Patel", "App/Deployment Lead", "app.py (Gradio), Dockerfile, screenshots"],
        ["Jay Barot", "Evaluation/Security Lead", "tests, agent cases, evaluation, ethics, report"],
    ], [3.0, 2.9, 6.233], size=15, row_h=0.55)
    text(s, M, Inches(5.35), W - 2 * M, Inches(1.2), [
        ("Supervisor: Farhad Abbasi Amiri", {"size": 16, "color": WHITE}),
        (REPO, {"size": 16, "color": AMBER}),
    ])
    footer(s, n, dark=True)
    s.notes_slide.notes_text_frame.text = "Each member can explain their own module. Invite questions."
    return prs


def main() -> None:
    prs = build()
    OUT.parent.mkdir(exist_ok=True)
    prs.save(OUT)
    print("saved", OUT.relative_to(ROOT), "-", len(prs.slides), "slides")


if __name__ == "__main__":
    main()
