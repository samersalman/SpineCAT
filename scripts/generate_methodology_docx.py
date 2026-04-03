#!/usr/bin/env python3
"""
Generate SpineCAT Methodology Document (.docx)
===============================================

Produces a publication-quality Word document describing the SpineCAT
instrument development methodology.  Reads item data from
item_bank/items_v1.json so tables stay in sync with the code.

Usage:
    python3 scripts/generate_methodology_docx.py

Output:
    docs/SpineCAT_Methodology_v1.docx
"""

import json
import os
import sys
from collections import defaultdict
from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
ITEMS_PATH = PROJECT_ROOT / "item_bank" / "items_v1.json"
OUTPUT_PATH = PROJECT_ROOT / "docs" / "SpineCAT_Methodology_v1.docx"

# ---------------------------------------------------------------------------
# Colour palette
# ---------------------------------------------------------------------------
DARK_BLUE = RGBColor(0x1F, 0x4E, 0x79)       # #1F4E79
MEDIUM_BLUE = RGBColor(0x2E, 0x75, 0xB6)     # #2E75B6
LIGHT_BLUE_BG = "D6E4F0"                       # table alt-row
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BLACK = RGBColor(0x00, 0x00, 0x00)
DARK_BLUE_HEX = "1F4E79"

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def load_items():
    with open(ITEMS_PATH) as f:
        return json.load(f)


def set_cell_shading(cell, colour_hex):
    """Apply background shading to a table cell."""
    shading = parse_xml(
        f'<w:shd {nsdecls("w")} w:fill="{colour_hex}" w:val="clear"/>'
    )
    cell._tc.get_or_add_tcPr().append(shading)


def set_cell_margins(cell, top=40, bottom=40, left=80, right=80):
    """Set inner margins (twips) on a cell."""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'  <w:top w:w="{top}" w:type="dxa"/>'
        f'  <w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'  <w:start w:w="{left}" w:type="dxa"/>'
        f'  <w:end w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcMar_old = tcPr.find(qn("w:tcMar"))
    if tcMar_old is not None:
        tcPr.remove(tcMar_old)
    tcPr.append(tcMar)


def style_header_row(row, bg_hex=DARK_BLUE_HEX):
    """Apply dark background + white bold text to a header row."""
    for cell in row.cells:
        set_cell_shading(cell, bg_hex)
        for paragraph in cell.paragraphs:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in paragraph.runs:
                run.font.color.rgb = WHITE
                run.font.bold = True
                run.font.size = Pt(9)


def add_body_cell_text(cell, text, bold=False, size=9, alignment=None):
    """Write text into a cell with consistent formatting."""
    cell.text = ""
    p = cell.paragraphs[0]
    if alignment:
        p.alignment = alignment
    run = p.add_run(str(text))
    run.font.name = "Calibri"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = BLACK
    return run


def make_table(doc, headers, rows, col_widths=None):
    """Create a formatted table and return it."""
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"

    # Header row
    hdr = table.rows[0]
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.font.name = "Calibri"
        run.font.size = Pt(9)
        run.font.bold = True
    style_header_row(hdr)

    # Data rows
    for r_idx, row_data in enumerate(rows):
        row = table.rows[r_idx + 1]
        for c_idx, val in enumerate(row_data):
            cell = row.cells[c_idx]
            align = WD_ALIGN_PARAGRAPH.CENTER if c_idx > 0 else None
            add_body_cell_text(cell, val, size=9, alignment=align)
            set_cell_margins(cell)
        # Alternate row shading
        if r_idx % 2 == 1:
            for cell in row.cells:
                set_cell_shading(cell, LIGHT_BLUE_BG)

    # Column widths
    if col_widths:
        for row in table.rows:
            for i, w in enumerate(col_widths):
                row.cells[i].width = Inches(w)

    return table


def add_heading(doc, text, level=1):
    """Add a heading with dark-blue colour."""
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        run.font.color.rgb = DARK_BLUE
        run.font.name = "Calibri"
    return h


def add_para(doc, text, bold=False, italic=False, space_after=6):
    """Add a body paragraph."""
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(11)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = BLACK
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    return p


def add_bullet(doc, text, level=0):
    """Add a bulleted list item."""
    p = doc.add_paragraph(style="List Bullet")
    p.clear()
    run = p.add_run(text)
    run.font.name = "Calibri"
    run.font.size = Pt(11)
    run.font.color.rgb = BLACK
    p.paragraph_format.space_after = Pt(3)
    if level > 0:
        p.paragraph_format.left_indent = Inches(0.25 * (level + 1))
    return p


def add_rich_para(doc, segments, space_after=6):
    """Add a paragraph with mixed bold/italic runs.

    segments: list of (text, bold, italic) tuples.
    """
    p = doc.add_paragraph()
    for text, bold, italic in segments:
        run = p.add_run(text)
        run.font.name = "Calibri"
        run.font.size = Pt(11)
        run.font.bold = bold
        run.font.italic = italic
        run.font.color.rgb = BLACK
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    return p


# ===================================================================
# DOCUMENT GENERATION
# ===================================================================

def build_document():
    data = load_items()
    items = data["items"]
    subdomains = data["subdomains"]

    doc = Document()

    # ---------------------------------------------------------------
    # Page setup
    # ---------------------------------------------------------------
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    # Default font
    style = doc.styles["Normal"]
    font = style.font
    font.name = "Calibri"
    font.size = Pt(11)
    font.color.rgb = BLACK
    style.paragraph_format.line_spacing = 1.15

    # ===============================================================
    # 1. TITLE PAGE
    # ===============================================================
    for _ in range(6):
        doc.add_paragraph()

    tp = doc.add_paragraph()
    tp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = tp.add_run("SpineCAT")
    run.font.name = "Calibri"
    run.font.size = Pt(36)
    run.font.bold = True
    run.font.color.rgb = DARK_BLUE

    tp2 = doc.add_paragraph()
    tp2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run2 = tp2.add_run(
        "A Spine-Specific Computer Adaptive Test\nfor Physical Function"
    )
    run2.font.name = "Calibri"
    run2.font.size = Pt(20)
    run2.font.color.rgb = MEDIUM_BLUE

    doc.add_paragraph()

    tp3 = doc.add_paragraph()
    tp3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run3 = tp3.add_run(
        "Instrument Development Methodology\nand Technical Documentation"
    )
    run3.font.name = "Calibri"
    run3.font.size = Pt(14)
    run3.font.color.rgb = BLACK

    for _ in range(4):
        doc.add_paragraph()

    tp4 = doc.add_paragraph()
    tp4.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run4 = tp4.add_run("[Author Name]\n[Institution]")
    run4.font.name = "Calibri"
    run4.font.size = Pt(12)
    run4.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    doc.add_paragraph()

    tp5 = doc.add_paragraph()
    tp5.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run5 = tp5.add_run("Version 1.0 \u2014 Provisional Parameters\nMarch 2026")
    run5.font.name = "Calibri"
    run5.font.size = Pt(11)
    run5.font.color.rgb = RGBColor(0x66, 0x66, 0x66)

    doc.add_page_break()

    # ===============================================================
    # 2. EXECUTIVE SUMMARY
    # ===============================================================
    add_heading(doc, "Executive Summary", level=1)

    add_rich_para(doc, [
        ("SpineCAT ", True, False),
        ("(Spine Computer Adaptive Test) is an independently developed, open-source, "
         "IRT-calibrated Computer Adaptive Test designed to measure physical function "
         "specifically in spine surgery patients. ", False, False),
    ])

    add_rich_para(doc, [
        ("The problem: ", True, False),
        ("The PROMIS Physical Function item bank, despite being the gold standard for "
         "patient-reported physical function measurement, lacks spine-specific content. "
         "PROMIS-PF contains no items assessing sitting tolerance, standing tolerance, "
         "bending/twisting, sleep positioning, or positional sensitivity \u2014 activities "
         "that are among the most disabling for spine patients and among the first to "
         "change after surgical intervention. Published evidence demonstrates that "
         "PROMIS-PF shows consistently lower responsiveness than the Oswestry Disability "
         "Index (ODI) in decompression patients (Vaishnav et al., 2020), likely because "
         "it does not capture these spine-specific functional domains.", False, False),
    ])

    add_rich_para(doc, [
        ("The solution: ", True, False),
        ("SpineCAT comprises 50 original items across 9 subdomains, including 5 "
         "spine-specific domains absent from PROMIS-PF. The instrument uses the identical "
         "psychometric framework as PROMIS: Samejima\u2019s Graded Response Model (GRM) for "
         "item calibration, Expected A Posteriori (EAP) scoring with 81 quadrature points, "
         "Maximum Fisher Information (MFI) item selection, and a T-score metric (mean = 50, "
         "SD = 10) anchored to the population. All items use capability-based stems "
         "(\u201cAre you able to\u2026\u201d) with a 5-point response scale, following PROMIS "
         "conventions.", False, False),
    ])

    add_rich_para(doc, [
        ("Current status: ", True, False),
        ("The CAT engine is fully functional with simulated IRT parameters derived from "
         "published PROMIS-PF parameter distributions. All scores are labeled ", False, False),
        ("provisional", False, True),
        (" until real calibration data from 750\u20131,000 spine surgery patients replaces "
         "the simulated parameters. A complete validation pipeline has been designed, "
         "including Monte Carlo simulation, pilot testing, IRT calibration, DIF analysis, "
         "criterion validation, and MCID determination.", False, False),
    ])

    doc.add_page_break()

    # ===============================================================
    # 3. BACKGROUND & RATIONALE
    # ===============================================================
    add_heading(doc, "Background and Rationale", level=1)

    add_heading(doc, "The Clinical Measurement Gap", level=2)

    add_para(doc,
        "Patient-reported outcome measures (PROMs) are essential for evaluating the "
        "effectiveness of spine surgery from the patient\u2019s perspective. Over the past "
        "decade, the Patient-Reported Outcomes Measurement Information System (PROMIS) "
        "has emerged as the leading platform for standardized patient-reported "
        "measurement, offering item response theory (IRT)-calibrated item banks that "
        "enable efficient Computer Adaptive Testing (CAT). The PROMIS Physical Function "
        "(PROMIS-PF) item bank has been validated in spine surgery populations across "
        "multiple large studies:"
    )

    add_bullet(doc,
        "Brodke et al. (2017, n = 1,607): PROMIS-PF CAT showed floor effects of just "
        "3.86% versus the ODI\u2019s 44.24% floor effect, with completion time averaging "
        "44 seconds versus 169 seconds."
    )
    add_bullet(doc,
        "Hung et al. (2014, n = 438): Confirmed essential unidimensionality of "
        "PROMIS-PF in spine patients with item reliability of 1.00."
    )
    add_bullet(doc,
        "Khalifeh et al. (2019, n = 2,770): The largest surgical cohort found mean "
        "preoperative PF scores of 34.9 (15.1 points below population mean) with "
        "+5.7 point improvement at late follow-up."
    )

    add_para(doc,
        "Despite these favorable cross-sectional properties, PROMIS-PF demonstrates "
        "consistently lower responsiveness than the ODI in decompression patients. "
        "Vaishnav et al. (2020, n = 421 MIS lumbar patients) found PROMIS-PF "
        "responsiveness lower than ODI at all time points in decompression cohorts, "
        "though equivalent in fusion cohorts. This responsiveness gap is the most "
        "frequently cited limitation and likely stems from content gaps \u2014 PROMIS-PF "
        "simply does not ask about the activities that change most after spine surgery."
    )

    add_heading(doc, "Critical Content Gaps", level=2)

    add_para(doc,
        "The most significant gap is sitting tolerance. The ODI directly measures "
        "sitting endurance; PROMIS-PF has no dedicated sitting items. For lumbar disc "
        "patients, sitting tolerance is often the most disabling limitation and among "
        "the first functions to improve after decompression. Similarly, standing "
        "tolerance, bending and twisting, sleep positioning, and positional sensitivity "
        "(the differential impact of flexion versus extension on symptoms \u2014 crucial "
        "for distinguishing stenosis from disc pathology) are either absent or poorly "
        "represented in PROMIS-PF."
    )

    # Content coverage comparison table
    add_para(doc, "Table 1. Content Coverage Comparison: PROMIS-PF vs. SpineCAT",
             bold=True, space_after=4)

    coverage_headers = ["Functional Domain", "PROMIS-PF Coverage", "SpineCAT Coverage"]
    coverage_rows = [
        ["Mobility / Lower Extremity", "Extensive (walking, stairs)", "12 items across 4 difficulty tiers"],
        ["Self-Care / Daily Activities", "Good (ADLs, household)", "8 items across 4 difficulty tiers"],
        ["Upper Extremity Function", "Extensive", "5 items (spine-relevant subset)"],
        ["Sitting Tolerance", "None", "5 dedicated items"],
        ["Standing Tolerance", "Minimal (1\u20132 items)", "5 dedicated items"],
        ["Bending / Twisting / Lifting", "Minimal", "5 dedicated items"],
        ["Sleep & Positioning", "None", "3 dedicated items"],
        ["Positional Sensitivity", "None", "3 dedicated items"],
        ["Transitional Movements", "Minimal", "4 dedicated items"],
    ]
    make_table(doc, coverage_headers, coverage_rows, col_widths=[2.2, 2.0, 2.3])

    add_para(doc, "")  # spacer

    add_rich_para(doc, [
        ("The unmet need: ", True, False),
        ("No IRT-calibrated item bank specifically designed for spine-related physical "
         "function in degenerative spine conditions currently exists. The SCI-QOL/SCI-FI "
         "banks cover spinal cord injury but not degenerative surgical populations. "
         "SpineCAT fills this gap by providing an IRT-calibrated, adaptive physical "
         "function measure designed specifically for the spine surgery population.",
         False, False),
    ])

    doc.add_page_break()

    # ===============================================================
    # 4. PROMIS METHODOLOGY OVERVIEW
    # ===============================================================
    add_heading(doc, "PROMIS Methodology Overview", level=1)

    add_para(doc,
        "This section provides an accessible overview of the psychometric methods "
        "underlying both PROMIS and SpineCAT. These methods may be unfamiliar to "
        "clinicians and researchers outside psychometrics, so we begin with foundational "
        "concepts before describing the technical details."
    )

    # --- What is IRT? ---
    add_heading(doc, "What Is Item Response Theory (IRT)?", level=2)

    add_para(doc,
        "Traditional measurement approaches in medicine \u2014 often called Classical "
        "Test Theory (CTT) \u2014 treat a questionnaire as a fixed unit. Every patient "
        "answers the same questions, and the score is simply the sum (or average) of "
        "responses. This approach has a fundamental limitation: the precision of the "
        "score depends on which questions happen to be on the test. A set of very easy "
        "questions cannot differentiate among high-functioning patients, and a set of "
        "very hard questions cannot differentiate among severely impaired patients."
    )

    add_para(doc,
        "Item Response Theory (IRT) takes a fundamentally different approach. Instead "
        "of treating the test as an indivisible unit, IRT models each question "
        "(called an \u201citem\u201d) individually. Each item has mathematically defined "
        "properties that describe how it behaves across the entire range of patient "
        "ability. The key insight is that a patient\u2019s probability of giving a "
        "particular response to any item depends on two things: (1) the patient\u2019s "
        "true level of the trait being measured (their \u201ctheta\u201d), and (2) the known "
        "properties of that specific item."
    )

    add_para(doc,
        "An analogy may help: imagine a standardized exam where every question has a "
        "known difficulty level. A student who answers medium-difficulty questions "
        "correctly but hard questions incorrectly can be placed on the ability scale "
        "with just a few well-chosen questions \u2014 there is no need to administer the "
        "entire exam. IRT works the same way for patient-reported outcomes: once each "
        "question\u2019s properties are calibrated, a patient\u2019s score can be estimated "
        "precisely from any informative subset of questions."
    )

    # --- The Graded Response Model ---
    add_heading(doc, "The Graded Response Model (GRM)", level=2)

    add_para(doc,
        "When items have ordered response categories (such as \u201cWithout any "
        "difficulty\u201d through \u201cUnable to do\u201d), a specialized IRT model is "
        "needed. SpineCAT and PROMIS both use Samejima\u2019s Graded Response Model "
        "(GRM; Samejima, 1969), the standard for patient-reported outcome measures "
        "with Likert-type scales."
    )

    add_para(doc, "Each item in the GRM is characterized by two types of parameters:")

    add_rich_para(doc, [
        ("Discrimination (a): ", True, False),
        ("How well the item distinguishes between patients at different ability "
         "levels. Higher values mean the item is more \u201csharp\u201d \u2014 small "
         "differences in patient ability produce large differences in expected "
         "responses. Think of it as the item\u2019s sensitivity. A discrimination of "
         "2.0 or higher is considered good; PROMIS-PF items average a = 3.17.",
         False, False),
    ])

    add_rich_para(doc, [
        ("Threshold parameters (b\u2081 through b\u2084): ", True, False),
        ("For a 5-category response scale, there are 4 threshold parameters, each "
         "representing the ability level at which a patient has a 50% chance of "
         "responding in that category or higher. The thresholds define the item\u2019s "
         "difficulty: items with low (negative) thresholds are \u201ceasy\u201d (most patients "
         "can do the activity), while items with high (positive) thresholds are "
         "\u201chard\u201d (only high-functioning patients can do the activity easily). "
         "Thresholds are ordered: b\u2081 < b\u2082 < b\u2083 < b\u2084.",
         False, False),
    ])

    add_para(doc,
        "In practical terms: when a patient with moderate impairment encounters an "
        "\u201ceasy\u201d item (like \u201cAre you able to walk continuously for 10 minutes?\u201d), "
        "they are very likely to respond \u201cWithout any difficulty\u201d or \u201cWith a "
        "little difficulty.\u201d The same patient encountering a \u201chard\u201d item "
        "(like \u201cAre you able to jog a short distance?\u201d) is more likely to "
        "respond \u201cWith much difficulty\u201d or \u201cUnable to do.\u201d The GRM captures "
        "this pattern mathematically."
    )

    # --- What is CAT? ---
    add_heading(doc, "What Is Computer Adaptive Testing (CAT)?", level=2)

    add_para(doc,
        "Computer Adaptive Testing uses the calibrated item properties to select "
        "questions in real time based on the patient\u2019s previous answers. After each "
        "response, the algorithm updates its estimate of the patient\u2019s ability and "
        "selects the next most informative question \u2014 the one that will reduce "
        "uncertainty about the patient\u2019s score by the greatest amount."
    )

    add_para(doc,
        "The analogy is a smart tutor: instead of giving every student the same "
        "worksheet, the tutor observes each answer and picks the next question that "
        "is neither too easy (providing no new information) nor too hard (the student "
        "will certainly fail), but right at the boundary of the student\u2019s ability. "
        "This is why a CAT can achieve the same measurement precision as a 20\u201330 "
        "question fixed-form test with just 4\u20136 questions."
    )

    # --- PROMIS-PF Performance ---
    add_heading(doc, "PROMIS-PF CAT Performance", level=2)

    add_para(doc,
        "The PROMIS-PF CAT demonstrates the power of this approach. Calibrated on "
        "21,133 adults (Cella et al., 2010) using marginal maximum likelihood "
        "estimation in MULTILOG, the 165-item bank achieves:"
    )
    add_bullet(doc, "Median administration: 4\u20136 items in 40\u201344 seconds")
    add_bullet(doc, "Target reliability: 0.91 (SE < 0.30 on theta scale)")
    add_bullet(doc,
        "Correlation with full bank IRT score: r = 0.98 (10-item CAT)"
    )
    add_bullet(doc,
        "Item fit evaluated with S-G\u00b2 statistics across three sub-samples"
    )
    add_bullet(doc,
        "Scores reported as T-scores: mean = 50, SD = 10, referenced to the "
        "US general population"
    )

    doc.add_page_break()

    # ===============================================================
    # 5. SpineCAT METHODOLOGY
    # ===============================================================
    add_heading(doc, "SpineCAT Instrument Development Methodology", level=1)

    add_heading(doc, "Construct Definition", level=2)

    add_para(doc,
        "SpineCAT measures physical function in spine surgery patients, defined as "
        "the self-reported ability to perform physical activities relevant to daily "
        "life, with specific emphasis on activities affected by spinal pathology. "
        "The construct is operationalized using the International Classification "
        "of Functioning, Disability and Health (ICF) framework, encompassing "
        "activities and participation domains affected by degenerative cervical, "
        "thoracic, and lumbar spine conditions."
    )

    add_para(doc,
        "The construct explicitly includes subdomains that PROMIS-PF undercovers: "
        "positional tolerance (sitting, standing), axial loading activities "
        "(bending, twisting, lifting), transitional movements (sit-to-stand, bed "
        "mobility), sleep positioning, and prolonged posture tolerance."
    )

    add_heading(doc, "Item Development", level=2)

    add_para(doc,
        "The SpineCAT item bank comprises 50 original items distributed across "
        "9 subdomains. All items were independently developed \u2014 none were copied "
        "or adapted from existing copyrighted instruments. Items were informed by "
        "review of existing spine instruments (ODI, NDI, COMI, Quebec Back Pain "
        "Disability Scale, Spine Functional Index) to identify the activity domains "
        "most relevant to spine patients, but all item stems are original compositions."
    )

    add_para(doc, "Item characteristics follow PROMIS conventions:")
    add_bullet(doc,
        "Capability-based stems: all items begin with \u201cAre you able to\u2026\u201d"
    )
    add_bullet(doc,
        "5-point response scale: Without any difficulty / With a little difficulty / "
        "With some difficulty / With much difficulty / Unable to do"
    )
    add_bullet(doc,
        "Frameless recall period: items assess current capability rather than a "
        "fixed time window"
    )
    add_bullet(doc,
        "Four difficulty tiers: easy, moderate, hard, and very hard, ensuring "
        "coverage across the full range of physical function (T-score ~20\u201380)"
    )

    add_heading(doc, "Simulated IRT Parameters", level=2)

    add_para(doc,
        "Because real calibration data have not yet been collected, IRT parameters "
        "for the current version are simulated from published PROMIS-PF parameter "
        "distributions. This allows the CAT engine to be fully functional and "
        "testable while parameters remain clearly labeled as provisional."
    )

    add_para(doc, "Parameter generation followed these distributions:")
    add_bullet(doc,
        "Discrimination (a): sampled from a truncated Normal distribution "
        "(mean = 2.8, SD = 0.6, bounds = [1.5, 4.5]), reflecting the PROMIS-PF "
        "bank\u2019s mean of 3.17 with conservative variance"
    )
    add_bullet(doc,
        "Thresholds (b\u2081\u2013b\u2084): assigned by difficulty tier with minimum "
        "0.40 spacing between adjacent thresholds, following published GRM threshold "
        "distributions"
    )
    add_bullet(doc,
        "Random seed: 42 (for reproducibility)"
    )

    # --- Methodology correspondence table ---
    add_heading(doc, "Methodology Correspondence with PROMIS", level=2)

    add_para(doc,
        "SpineCAT replicates the exact psychometric framework used by PROMIS. "
        "Table 2 provides a side-by-side comparison of every methodological component.",
        space_after=4
    )

    add_para(doc, "Table 2. Methodology Correspondence: PROMIS-PF vs. SpineCAT",
             bold=True, space_after=4)

    corr_headers = ["Component", "PROMIS-PF", "SpineCAT"]
    corr_rows = [
        ["IRT Model", "Graded Response Model (Samejima, 1969)",
         "Graded Response Model (Samejima, 1969)"],
        ["Scoring Method", "Expected A Posteriori (EAP)",
         "Expected A Posteriori (EAP)"],
        ["Prior Distribution", "Standard Normal N(0, 1)",
         "Standard Normal N(0, 1)"],
        ["Quadrature Points", "81 points, \u03b8 = \u22124.0 to +4.0, step 0.1",
         "81 points, \u03b8 = \u22124.0 to +4.0, step 0.1"],
        ["Item Selection", "Maximum Fisher Information (MFI)",
         "Maximum Fisher Information (MFI)"],
        ["Minimum Items", "4", "4"],
        ["Maximum Items", "12", "12"],
        ["Stopping Criterion", "SE < 0.30 (reliability \u2248 0.91)",
         "SE < 0.30 (reliability \u2248 0.91)"],
        ["Score Metric", "T = 10\u03b8 + 50 (mean = 50, SD = 10)",
         "T = 10\u03b8 + 50 (mean = 50, SD = 10)"],
        ["Response Scale", "5 categories (capability-based)",
         "5 categories (capability-based)"],
        ["Response Format", "\u201cAre you able to\u2026\u201d stems",
         "\u201cAre you able to\u2026\u201d stems"],
        ["Confidence Interval", "95% CI from posterior SD",
         "95% CI from posterior SD"],
        ["Content Balancing", "Optional (domain-level)",
         "Optional (subdomain-level)"],
    ]
    make_table(doc, corr_headers, corr_rows, col_widths=[1.8, 2.3, 2.3])

    doc.add_page_break()

    # ===============================================================
    # 6. ITEM BANK
    # ===============================================================
    add_heading(doc, "Item Bank: 50 Spine-Specific Physical Function Items", level=1)

    add_para(doc,
        "This section presents all 50 items organized by subdomain. Each table "
        "includes the item stem, assigned difficulty tier, discrimination parameter "
        "(a), and four threshold parameters (b\u2081\u2013b\u2084). All IRT parameters are "
        "simulated (v1.0) and will be replaced with empirically calibrated values "
        "after field testing."
    )

    # Group items by subdomain
    items_by_sub = defaultdict(list)
    for item in items:
        items_by_sub[item["subdomain"]].append(item)

    tier_labels = {
        "easy": "Easy",
        "moderate": "Moderate",
        "hard": "Hard",
        "very_hard": "Very Hard",
    }

    table_num = 3
    for subdomain in subdomains:
        sub_items = items_by_sub.get(subdomain, [])
        if not sub_items:
            continue

        add_heading(doc, subdomain, level=2)
        add_para(doc,
            f"Table {table_num}. {subdomain} Items (n = {len(sub_items)})",
            bold=True, space_after=4
        )

        headers = ["ID", "Item Stem", "Tier", "a", "b\u2081", "b\u2082", "b\u2083", "b\u2084"]
        rows = []
        for it in sub_items:
            rows.append([
                it["id"],
                it["stem"],
                tier_labels.get(it["difficulty_tier"], it["difficulty_tier"]),
                f"{it['a']:.2f}",
                f"{it['thresholds'][0]:.2f}",
                f"{it['thresholds'][1]:.2f}",
                f"{it['thresholds'][2]:.2f}",
                f"{it['thresholds'][3]:.2f}",
            ])
        make_table(doc, headers, rows,
                   col_widths=[0.5, 2.7, 0.7, 0.45, 0.45, 0.45, 0.45, 0.45])
        add_para(doc, "", space_after=2)  # spacer
        table_num += 1

    # --- Summary statistics ---
    add_heading(doc, "Item Bank Summary Statistics", level=2)
    add_para(doc,
        f"Table {table_num}. Summary Statistics by Subdomain",
        bold=True, space_after=4
    )

    sum_headers = ["Subdomain", "n Items", "Mean a", "Min a", "Max a",
                   "Threshold Range"]
    sum_rows = []
    all_a_vals = []
    all_thresholds = []
    for subdomain in subdomains:
        sub_items = items_by_sub.get(subdomain, [])
        if not sub_items:
            continue
        a_vals = [it["a"] for it in sub_items]
        all_a_vals.extend(a_vals)
        thresh_flat = [t for it in sub_items for t in it["thresholds"]]
        all_thresholds.extend(thresh_flat)
        sum_rows.append([
            subdomain,
            str(len(sub_items)),
            f"{sum(a_vals)/len(a_vals):.2f}",
            f"{min(a_vals):.2f}",
            f"{max(a_vals):.2f}",
            f"[{min(thresh_flat):.2f}, {max(thresh_flat):.2f}]",
        ])
    # Totals row
    sum_rows.append([
        "TOTAL / OVERALL",
        str(len(items)),
        f"{sum(all_a_vals)/len(all_a_vals):.2f}",
        f"{min(all_a_vals):.2f}",
        f"{max(all_a_vals):.2f}",
        f"[{min(all_thresholds):.2f}, {max(all_thresholds):.2f}]",
    ])
    make_table(doc, sum_headers, sum_rows, col_widths=[2.0, 0.6, 0.7, 0.6, 0.6, 1.3])
    table_num += 1

    doc.add_page_break()

    # ===============================================================
    # 7. CAT ALGORITHM & DECISION TREE
    # ===============================================================
    add_heading(doc, "CAT Algorithm and Decision Logic", level=1)

    add_heading(doc, "Adaptive Test Flow", level=2)

    add_para(doc,
        "The SpineCAT adaptive test follows a six-step loop that mirrors the PROMIS "
        "CAT algorithm. Each administration proceeds as follows:"
    )

    steps = [
        ("Step 1 \u2014 Initialize: ",
         "Set the prior theta estimate to 0.0 (population mean) with SE = 1.0. "
         "Mark all 50 items as available."),
        ("Step 2 \u2014 Select Item: ",
         "Compute the Fisher Information of every unadministered item at the "
         "current theta estimate. Select the item with the highest information "
         "(Maximum Fisher Information criterion). For the first item, this selects "
         "the item most informative at \u03b8 = 0 (population mean)."),
        ("Step 3 \u2014 Administer & Respond: ",
         "Present the selected item to the patient. The patient responds on the "
         "1\u20135 scale (Unable to do \u2192 Without any difficulty)."),
        ("Step 4 \u2014 Score: ",
         "Update the theta estimate using Expected A Posteriori (EAP) estimation. "
         "Compute the posterior distribution over 81 quadrature points from "
         "\u03b8 = \u22124.0 to +4.0. The posterior mean is the new theta estimate; "
         "the posterior standard deviation is the new SE. A log-sum-exp trick "
         "ensures numerical stability."),
        ("Step 5 \u2014 Check Stopping Rules: ",
         "Evaluate three conditions in order: (a) If fewer than 4 items have been "
         "administered, continue regardless of SE. (b) If SE has fallen below 0.30 "
         "(reliability \u2248 0.91), stop \u2014 precision target reached. (c) If 12 items "
         "have been administered, stop \u2014 maximum item ceiling reached. Otherwise, "
         "return to Step 2."),
        ("Step 6 \u2014 Report: ",
         "Transform the final theta to a T-score (T = 10\u03b8 + 50). Compute the "
         "95% confidence interval and marginal reliability (r = 1 \u2212 SE\u00b2). "
         "Return the complete score report."),
    ]
    for label, desc in steps:
        add_rich_para(doc, [(label, True, False), (desc, False, False)])

    add_heading(doc, "Decision Tree Detail", level=2)

    add_para(doc,
        "The stopping rule implements a hierarchical decision tree with three "
        "branches:"
    )

    add_rich_para(doc, [
        ("Branch A \u2014 Minimum Not Reached: ", True, False),
        ("If the number of administered items is less than the minimum (4), "
         "the test always continues. This ensures a baseline amount of information "
         "is collected even if the first few items happen to be highly informative "
         "for this particular patient.", False, False),
    ])

    add_rich_para(doc, [
        ("Branch B \u2014 Precision Reached: ", True, False),
        ("If the minimum has been met and the current SE is below the threshold "
         "(0.30), the test terminates. This is the optimal stopping condition \u2014 "
         "the desired measurement precision has been achieved. On the T-score "
         "metric, an SE of 0.30 corresponds to \u00b13.0 T-score points, comparable "
         "to PROMIS-PF\u2019s target reliability of 0.91.", False, False),
    ])

    add_rich_para(doc, [
        ("Branch C \u2014 Maximum Reached: ", True, False),
        ("If 12 items have been administered without achieving the SE threshold, "
         "the test terminates to limit respondent burden. This is a safety ceiling; "
         "in well-calibrated banks, most respondents reach precision in 4\u20136 items.",
         False, False),
    ])

    add_heading(doc, "Content Balancing", level=2)

    add_para(doc,
        "SpineCAT supports optional content balancing across its 9 subdomains "
        "using a constrained item selection approach. When enabled, the algorithm "
        "identifies the subdomain with the fewest administered items and restricts "
        "the candidate pool to items from that subdomain (or subdomains tied for "
        "fewest), then applies MFI within that restricted pool. This ensures "
        "proportional representation of functional domains while maintaining "
        "adaptive precision."
    )

    add_para(doc,
        "Content balancing is disabled by default (pure MFI), as the primary goal "
        "is measurement precision. It may be enabled for clinical contexts where "
        "domain coverage is important for treatment planning."
    )

    doc.add_page_break()

    # ===============================================================
    # 8. SCORING SYSTEM
    # ===============================================================
    add_heading(doc, "Scoring System", level=1)

    add_heading(doc, "T-Score Transformation", level=2)

    add_para(doc,
        "SpineCAT scores are reported on the T-score metric, identical to PROMIS:"
    )

    add_rich_para(doc, [
        ("T = 10\u03b8 + 50", True, False),
    ])

    add_para(doc,
        "Where \u03b8 is the EAP theta estimate. On this metric, a score of 50 "
        "represents the population mean, and each 10-point increment equals one "
        "standard deviation. Higher scores indicate better physical function. "
        "A patient scoring 40 is one standard deviation below the mean; a patient "
        "scoring 60 is one standard deviation above."
    )

    add_heading(doc, "Confidence Intervals", level=2)

    add_para(doc,
        "Each score includes a 95% confidence interval computed from the posterior "
        "standard deviation:"
    )

    add_bullet(doc,
        "The SE is computed in theta space as the posterior standard deviation"
    )
    add_bullet(doc,
        "Theta bounds: \u03b8 \u00b1 1.96 \u00d7 SE"
    )
    add_bullet(doc,
        "Converted to T-score: CI = [10(\u03b8 \u2212 1.96\u00b7SE) + 50, "
        "10(\u03b8 + 1.96\u00b7SE) + 50]"
    )
    add_bullet(doc,
        "At the target SE of 0.30, the 95% CI spans approximately \u00b15.9 T-score points"
    )

    add_heading(doc, "Marginal Reliability", level=2)

    add_para(doc,
        "Reliability at each score point is estimated as:"
    )

    add_rich_para(doc, [
        ("r = 1 \u2212 SE\u00b2", True, False),
    ])

    add_para(doc,
        "This assumes a unit-variance prior (standard normal). At the default "
        "stopping threshold of SE = 0.30, reliability is 1 \u2212 0.09 = 0.91. "
        "Reliability is not a fixed property of the test but varies by individual "
        "\u2014 patients near the population mean (where item information is densest) "
        "typically achieve higher reliability than those at the extremes."
    )

    add_heading(doc, "Change Scores and MCID", level=2)

    add_para(doc,
        "For longitudinal assessment (e.g., pre- vs. post-operative), SpineCAT "
        "computes:"
    )

    add_bullet(doc,
        "Change score: \u0394T = T_post \u2212 T_pre (positive = improvement)"
    )
    add_bullet(doc,
        "SE of change: SE_\u0394 = 10 \u00d7 \u221a(SE\u00b2_pre + SE\u00b2_post) "
        "(in T-score units)"
    )
    add_bullet(doc,
        "Reliable Change Index: RCI = \u0394T / SE_\u0394"
    )
    add_bullet(doc,
        "Statistical significance: |RCI| > 1.96 indicates reliable change "
        "at \u03b1 = 0.05"
    )

    add_para(doc, "")

    add_rich_para(doc, [
        ("Provisional MCID: ", True, False),
        ("5 T-score points. This threshold is based on the PROMIS-PF literature, "
         "where MCID in spine surgery populations ranges from 3.5 to 8 T-score "
         "points, with approximately 5 points most commonly used (Khalifeh et al., "
         "2019). The SpineCAT MCID will be refined through anchor-based methods "
         "(using patient global impression of change as the primary anchor, "
         "requiring anchor-outcome correlation \u2265 0.30) and distribution-based "
         "methods (0.5 SD of baseline scores, 1 SEM) once validation data are "
         "available.", False, False),
    ])

    add_para(doc,
        "Change is classified as: Improved (\u0394T \u2265 +5), Stable "
        "(\u22125 < \u0394T < +5), or Declined (\u0394T \u2264 \u22125)."
    )

    doc.add_page_break()

    # ===============================================================
    # 9. VALIDATION PLAN
    # ===============================================================
    add_heading(doc, "Validation Plan", level=1)

    add_heading(doc, "Monte Carlo Simulation Design", level=2)

    add_para(doc,
        "Before proceeding to human data collection, a Monte Carlo simulation study "
        "will evaluate the CAT engine\u2019s performance using the current simulated "
        "parameters. The simulation will generate 1,000\u201310,000 simulated respondents "
        "at known theta values spanning the measurement range (\u03b8 = \u22124.0 to +4.0) "
        "and administer the full CAT to each. Target metrics include:"
    )

    add_bullet(doc, "Median test length: 4\u20136 items")
    add_bullet(doc, "Mean SE at termination: < 0.35")
    add_bullet(doc,
        "Correlation between true and estimated theta: r \u2265 0.95"
    )
    add_bullet(doc, "Bias: mean(\u03b8\u0302 \u2212 \u03b8_true) \u2248 0")
    add_bullet(doc,
        "RMSE: \u221a[mean(\u03b8\u0302 \u2212 \u03b8_true)\u00b2] < 0.35"
    )
    add_bullet(doc,
        "Item exposure rates: no single item administered to > 40% of respondents"
    )
    add_bullet(doc,
        "Coverage of 95% confidence intervals: actual coverage \u2265 93%"
    )

    add_heading(doc, "Planned Validation Phases", level=2)

    # Validation phases table
    add_para(doc,
        f"Table {table_num}. Planned Validation Phases",
        bold=True, space_after=4
    )

    val_headers = ["Phase", "Description", "Sample Size", "Timeline"]
    val_rows = [
        ["1. Pilot Testing",
         "Classical screening: item-total correlations (\u2265 0.30), "
         "Cronbach\u2019s \u03b1 (\u2265 0.90), floor/ceiling effects (< 15%), EFA",
         "n = 200\u2013300",
         "Months 1\u20136"],
        ["2. IRT Calibration",
         "GRM fitting via mirt (R); item fit (S-X\u00b2), dimensionality "
         "(bifactor), local independence (Q3 < 0.20)",
         "N = 750\u20131,000",
         "Months 6\u201318"],
        ["3. DIF Analysis",
         "Differential Item Functioning by sex, age, race, surgical status, "
         "diagnosis; lordif (R); \u0394R\u00b2 \u2265 0.02 flagged",
         "N \u2265 200/group",
         "Months 18\u201324"],
        ["4. CAT Simulation",
         "Monte Carlo with calibrated parameters; verify test length, SE, "
         "theta recovery, exposure rates, content balance",
         "1,000\u201310,000 simulated",
         "Months 24\u201326"],
        ["5. Criterion Validation",
         "Concurrent with PROMIS-PF (r \u2265 0.75), ODI/NDI (r = 0.65\u20130.80), "
         "SF-36 PF; known-groups validity (d = 0.5\u20131.0 pre vs. 3-mo post)",
         "N = 300\u2013500",
         "Months 26\u201336"],
        ["6. Test-Retest",
         "ICC \u2265 0.85 in stable patients at 2\u20134 week interval",
         "n \u2265 50",
         "Months 26\u201336"],
        ["7. MCID Determination",
         "Anchor-based (PGIC; anchor-outcome r \u2265 0.30) and "
         "distribution-based (0.5 SD, 1 SEM)",
         "From Phase 5 cohort",
         "Months 36\u201342"],
    ]
    make_table(doc, val_headers, val_rows, col_widths=[1.3, 2.8, 1.1, 1.0])
    table_num += 1

    add_para(doc, "")

    add_heading(doc, "Sample Size Rationale", level=2)

    add_para(doc,
        "The primary sample size requirement is N = 750\u20131,000 for IRT calibration "
        "(Phase 2). Simulation evidence consistently shows N = 500 as the minimum "
        "for adequate GRM parameter recovery, with N \u2265 1,000 providing excellent "
        "stability. For a 50-item bank with 5 response categories (250 total "
        "parameters), the theoretical 10:1 respondent-to-parameter ratio would "
        "suggest N = 2,500, but empirical simulations demonstrate this is "
        "unnecessarily conservative for the GRM."
    )

    add_para(doc,
        "DIF analysis requires a minimum of N = 200 per comparison group (500+ "
        "preferred). The total sample across all validation phases is estimated "
        "at approximately 2,000\u20133,000 patient encounters over 3\u20135 years."
    )

    doc.add_page_break()

    # ===============================================================
    # 10. REFERENCES
    # ===============================================================
    add_heading(doc, "References", level=1)

    references = [
        "Brodke, D. J., Saltzman, C. L., & Brodke, D. S. (2017). PROMIS for "
        "orthopaedic outcomes measurement. Journal of the American Academy of "
        "Orthopaedic Surgeons, 25(9), e191\u2013e199.",

        "Cella, D., Riley, W., Stone, A., Rothrock, N., Reeve, B., Yount, S., "
        "... & Hays, R. D. (2010). The Patient-Reported Outcomes Measurement "
        "Information System (PROMIS) developed and tested its first wave of adult "
        "self-reported health outcome item banks: 2005\u20132008. Journal of Clinical "
        "Epidemiology, 63(11), 1179\u20131194.",

        "Chalmers, R. P. (2012). mirt: A multidimensional item response theory "
        "package for the R environment. Journal of Statistical Software, 48(6), "
        "1\u201329.",

        "Hung, M., Hon, S. D., Franklin, J. D., Kendall, R. W., Lawrence, B. D., "
        "Neese, A., ... & Brodke, D. S. (2014). Psychometric properties of the "
        "PROMIS physical function item bank in patients with spinal disorders. "
        "Spine, 39(2), 158\u2013163.",

        "Khalifeh, J. M., Dibble, C. F., & Yarbrough, C. K. (2019). Patient-"
        "Reported Outcomes Measurement Information System Physical Function in "
        "spine surgery: a systematic review and meta-analysis. Journal of "
        "Neurosurgery: Spine, 32(3), 425\u2013435.",

        "Magis, D., & Raiche, G. (2012). Random generation of response patterns "
        "under computerized adaptive testing with the R package catR. Journal of "
        "Statistical Software, 48(8), 1\u201331.",

        "Samejima, F. (1969). Estimation of latent ability using a response "
        "pattern of graded scores. Psychometrika Monograph Supplement, 34(4, "
        "Pt. 2), 1\u2013100.",

        "Thissen, D., & Steinberg, L. (2009). Item response theory. In R. "
        "Millsap & A. Maydeu-Olivares (Eds.), The SAGE Handbook of Quantitative "
        "Methods in Psychology (pp. 148\u2013177). SAGE Publications.",

        "Vaishnav, A. S., McAnany, S. J., Iyer, S., Kontaxis, S., Chen, K., & "
        "Qureshi, S. A. (2020). PROMIS physical function as a valid and "
        "responsive outcome measure in lumbar spine surgery. Global Spine "
        "Journal, 10(7), 887\u2013894.",

        "World Health Organization. (2001). International Classification of "
        "Functioning, Disability and Health (ICF). Geneva: WHO.",
    ]

    for ref in references:
        p = doc.add_paragraph(style="List Number")
        p.clear()
        run = p.add_run(ref)
        run.font.name = "Calibri"
        run.font.size = Pt(10)
        run.font.color.rgb = BLACK
        p.paragraph_format.space_after = Pt(4)

    # ---------------------------------------------------------------
    # Save
    # ---------------------------------------------------------------
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUTPUT_PATH))
    print(f"Document saved to: {OUTPUT_PATH}")
    print(f"  Items loaded: {len(items)}")
    print(f"  Subdomains:   {len(subdomains)}")


if __name__ == "__main__":
    build_document()
