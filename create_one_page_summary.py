"""Create Week 12 one-page written summary (Word) with contribution % and Member 5 graphics."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Cm, Pt, RGBColor

OUT = Path(__file__).resolve().parent / "Week12_One_Page_Written_Summary.docx"


def set_run_font(run, size=10, bold=False, color=None):
    run.font.name = "Calibri"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)


def add_para(doc, text, size=10, bold=False, space_after=4, space_before=0, center=False):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.line_spacing = 1.05
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold)
    return p


def set_cell_shading(cell, hex_color):
    tc = cell._tePr if hasattr(cell, "_tePr") else cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_color)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)


def main():
    doc = Document()

    # Narrow margins so content fits one page
    for section in doc.sections:
        section.top_margin = Cm(1.2)
        section.bottom_margin = Cm(1.2)
        section.left_margin = Cm(1.5)
        section.right_margin = Cm(1.5)
        section.page_width = Cm(21.0)
        section.page_height = Cm(29.7)

    add_para(
        doc,
        "MATHEMATICS FOR AI – GROUP PROJECT",
        size=14,
        bold=True,
        space_after=2,
        center=True,
    )
    add_para(
        doc,
        "Week 12 One-Page Written Summary | Presentation Topic and Individual Contributions",
        size=10,
        bold=True,
        space_after=6,
        center=True,
    )

    add_para(doc, "Presentation topic", size=11, bold=True, space_after=1, space_before=2)
    add_para(
        doc,
        "Mathematical Modelling for Floor-Cleaning Robot Navigation and Route Optimization",
        size=10,
        space_after=4,
    )

    add_para(doc, "Brief introduction", size=11, bold=True, space_after=1)
    add_para(
        doc,
        "This project investigates how mathematical methods can help a floor-cleaning robot "
        "navigate a single-floor apartment. Using the One Sophia Type 1H1 one-bedroom floor plan "
        "as a visual reference, the group models the layout as navigation nodes and walkable "
        "connections. The weighted graph supports distance analysis, matrices, shortest paths, "
        "cleaning priorities and a blocked-passage scenario. Python verifies the calculations "
        "and provides graphic route visualisation; mathematical reasoning remains the main focus.",
        size=9.5,
        space_after=4,
    )

    add_para(doc, "Model and scope", size=11, bold=True, space_after=1)
    add_para(
        doc,
        "Version 2 model: 12 navigation nodes and 11 undirected edges (a connected tree). "
        "Edge weights are illustrative assumptions, not measured apartment dimensions. "
        "The drawing is not to scale. Primary worked example: N1 (entrance) → N8 (bedroom) = 10.5 m. "
        "Additional verified destinations: N6 balcony 9.3 m, N10 bathroom 11.6 m, N12 shelter 5.5 m. "
        "Return to base uses the same path reversed (tree property).",
        size=9.5,
        space_after=6,
    )

    add_para(
        doc,
        "Group member contributions (shared workload target: 20% per member)",
        size=11,
        bold=True,
        space_after=3,
    )

    table = doc.add_table(rows=6, cols=3)
    table.style = "Table Grid"
    headers = ["Member", "Contribution %", "Detailed contribution and deliverables"]
    widths = [Cm(4.2), Cm(2.4), Cm(11.4)]

    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(h)
        set_run_font(run, size=9, bold=True)
        set_cell_shading(cell, "D6EAF8")

    rows = [
        (
            "Member 1 – Floor plan and data model",
            "20%",
            "Annotates the apartment plan; identifies navigation points and door connections; "
            "checks walkable passages; maintains the node/edge register and assumptions log. "
            "Deliverables: annotated plan, node table, verified edge list, assumptions log.",
        ),
        (
            "Member 2 – Linear algebra and distance",
            "20%",
            "Defines coordinate convention; explains vectors and Euclidean norms; calculates "
            "selected distances; constructs and checks the 12×12 adjacency and weighted matrices. "
            "Deliverables: worked distance calculations and both matrices.",
        ),
        (
            "Member 3 – Graph theory and shortest paths",
            "20%",
            "Defines G=(V,E); explains vertices, edges, connectivity and path length; performs a "
            "manual Dijkstra example from N1 to N8 and records distance updates. "
            "Deliverables: graph explanation, Dijkstra table and shortest-path result (10.5 m).",
        ),
        (
            "Member 4 – Optimization and uncertainty",
            "20%",
            "Proposes cleaning-priority scores; defines distance-plus-priority objective J(P)=αL+βD; "
            "tests a blocked-edge scenario and expected route cost with labelled probabilities. "
            "Deliverables: priority table, objective function and uncertainty comparison.",
        ),
        (
            "Member 5 – Python verification, graphic representation and integration",
            "20%",
            "Builds shared Python verification from the approved edge list; reproduces matrix and "
            "shortest-path calculations (NetworkX/NumPy); generates floor-plan overlays and plots; "
            "creates interactive graphic representation of the robot (scan → clean whole place or "
            "particular area → return to N1); integrates report and presentation. "
            "Deliverables: runnable scripts, plots/animation demo and consolidated results.",
        ),
    ]

    for r_i, (member, pct, detail) in enumerate(rows, start=1):
        vals = [member, pct, detail]
        for c_i, val in enumerate(vals):
            cell = table.rows[r_i].cells[c_i]
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            run = p.add_run(val)
            set_run_font(run, size=8.5, bold=(c_i == 1))
            if c_i == 1:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER

    for row in table.rows:
        for i, cell in enumerate(row.cells):
            cell.width = widths[i]

    add_para(doc, "", size=6, space_after=2)
    add_para(doc, "Expected outcome", size=11, bold=True, space_after=1)
    add_para(
        doc,
        "The group will present a clearly defined apartment graph, mathematical distance and matrix "
        "representations, a hand-worked shortest-path example verified in Python, a comparison of "
        "baseline routing with a priority-aware or blocked-passage scenario, and Member 5’s graphic "
        "demonstration of route choice (whole apartment vs particular area, with return to base). "
        "Every member owns their workstream (20% each), reviews another member’s work, and "
        "contributes to the presentation.",
        size=9.5,
        space_after=4,
    )

    add_para(doc, "Reference basis", size=11, bold=True, space_after=1)
    add_para(
        doc,
        "Group project proposal, “Mathematical Modeling for Floor-Cleaning Robot Navigation and "
        "Route Optimization”; One Sophia Type 1H1 annotated node map (v2). Assumed distances and "
        "probabilities are illustrative.",
        size=9,
        space_after=2,
    )

    # Placeholder for names — user should fill
    add_para(
        doc,
        "Group members (add names before submission): Member 1 ________  Member 2 ________  "
        "Member 3 ________  Member 4 ________  Member 5 ________",
        size=8.5,
        space_after=0,
        space_before=4,
    )

    doc.save(OUT)
    print(f"Saved: {OUT}")


if __name__ == "__main__":
    main()
