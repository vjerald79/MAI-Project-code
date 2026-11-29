"""Member 5 slides — Python verification of group mathematics (4–5 slides)."""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "Member5_Python_Verification_Slides.pptx"
FLOOR_PLAN = ROOT / "One_Sophia_Type1H1_Annotated_Node_Map_v2.png"
PLOT = ROOT / "outputs" / "graph_n1_to_n8.png"
OVERLAY = ROOT / "outputs" / "floorplan_path_overlay.png"


def set_run(run, text, size=18, bold=False, color=(30, 30, 30)):
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor(*color)
    run.font.name = "Calibri"


def add_title(slide, text, left=0.5, top=0.3, width=12.2):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(0.65))
    set_run(
        box.text_frame.paragraphs[0].add_run(),
        text,
        size=24,
        bold=True,
        color=(20, 60, 100),
    )


def add_body(slide, bullets, left=0.5, top=1.05, width=12.0, height=6.0):
    body = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = body.text_frame
    tf.word_wrap = True
    for i, item in enumerate(bullets):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        if isinstance(item, tuple):
            text, size, bold = item
        else:
            text, size, bold = item, 15, False
        set_run(para.add_run(), text, size=size, bold=bold)
        para.space_after = Pt(5)


def slide1_title(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    box = slide.shapes.add_textbox(Inches(0.6), Inches(1.8), Inches(12.0), Inches(1.8))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run(
        p.add_run(),
        "Member 5 — Python Verification &\nIntegration of Route Calculations",
        size=30,
        bold=True,
        color=(20, 60, 100),
    )

    box2 = slide.shapes.add_textbox(Inches(0.6), Inches(4.0), Inches(12.0), Inches(2.0))
    tf2 = box2.text_frame
    tf2.word_wrap = True
    lines = [
        "Mathematical Modelling for Floor-Cleaning Robot Navigation",
        "One Sophia Type 1H1 | Version 2 illustrative graph",
        "Tools: Python · NetworkX · NumPy · Matplotlib",
        "Script: member5_verification.py",
    ]
    for i, line in enumerate(lines):
        p = tf2.paragraphs[0] if i == 0 else tf2.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        set_run(p.add_run(), line, size=16, color=(70, 70, 70))


def slide2_role_and_setup(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "1. My Role (Member 5) & Shared Data in Python")
    add_body(
        slide,
        [
            ("What I own (20%)", 17, True),
            ("• Build shared Python verification from the approved edge list", 14, False),
            ("• Reproduce Members 2–4 maths and check mismatches", 14, False),
            ("• Graphic representation: moving robot on the floor-plan graph", 14, False),
            ("  (scan → clean whole place / particular area → return to N1)", 13, False),
            ("• Integrate report, presentation and live demo", 14, False),
            ("", 6, False),
            ("Shared Version 2 dataset coded in Python", 16, True),
            ("• 12 nodes · 11 undirected weighted edges (illustrative metres)", 14, False),
            ("• Tree → one simple path; return home uses the same path reversed", 14, False),
            ("", 6, False),
            ("Tools: networkx · numpy · matplotlib · interactive HTML demo", 13, True),
        ],
        width=7.2,
    )
    if FLOOR_PLAN.exists():
        slide.shapes.add_picture(str(FLOOR_PLAN), Inches(8.0), Inches(0.9), height=Inches(6.2))


def slide3_code_matrices_path(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "2. Python Calculates Matrices & Shortest Path")
    add_body(
        slide,
        [
            ("A. Build graph (NetworkX)", 16, True),
            ("G = nx.Graph();  G.add_weighted_edges_from(edges)", 14, False),
            ("", 6, False),
            ("B. Verify Member 2 matrices (NumPy)", 16, True),
            ("• Adjacency A: Aᵢⱼ = 1 if approved edge, else 0  → 12×12, symmetric", 14, False),
            ("• Weighted W: edge metres / ∞ if no direct link / 0 on diagonal", 14, False),
            ("• Python check: A == Aᵀ , W == Wᵀ , diag(A)=0  ✓", 14, False),
            ("", 6, False),
            ("C. Shortest paths from entrance N1 (NetworkX)", 16, True),
            ("Primary (Member 3):  N1→N2→N3→N4→N7→N8        = 10.5 m  (bedroom)", 14, True),
            ("Also verified:       N1→N2→N3→N4→N5→N6        =  9.3 m  (balcony)", 14, False),
            ("Also verified:       N1→N2→N3→N4→N7→N9→N10    = 11.6 m  (bathroom)", 14, False),
            ("Also verified:       N1→N2→N11→N12            =  5.5 m  (shelter)", 14, False),
            ("", 6, False),
            ("Matches hand sums (e.g. bedroom 10.5)  ✓", 14, True),
            ("Animation HTML can switch: N6 / N8 / N10 / N12", 13, False),
        ],
    )


def slide4_visualization(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "3. Python Visualisation — Path on Floor Plan")
    add_body(
        slide,
        [
            ("Demo matches a real cleaning robot workflow", 15, True),
            ("Phase 1 — Scan: discover nodes/edges → build graph G=(V,E)", 14, False),
            ("Phase 2 — Clean: whole apartment OR one particular area", 14, False),
            ("", 6, False),
            ("Python results used by the animation", 15, True),
            ("• One-way (Member 3): N8 = 10.5 m; round-trip home = 21.0 m", 13, False),
            ("• Tree → return uses the SAME path reversed", 13, False),
            ("• Whole place: every edge twice, back at N1 = 38.6 m", 13, False),
            ("", 6, False),
            ("Live demo: outputs/robot_path_animation.html", 14, True),
            ("Controls: Start Scan · Whole/Area · Pause · Resume · Restart", 13, False),
        ],
        width=6.5,
    )
    gif = ROOT / "outputs" / "robot_path_animation.gif"
    img = gif if gif.exists() else (OVERLAY if OVERLAY.exists() else PLOT)
    if img.exists():
        slide.shapes.add_picture(str(img), Inches(7.3), Inches(0.95), height=Inches(6.2))


def slide5_integration_results(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "4. Integration — All Member Maths Checked in Python")
    add_body(
        slide,
        [
            ("Verification checklist (all PASS in script)", 16, True),
            ("[✓] Member 1 data: 12 nodes + 11 edges loaded; connected tree", 14, False),
            ("[✓] Member 2: adjacency & weighted 12×12 matrices built & symmetry-checked", 14, False),
            ("[✓] Member 3: shortest path N1→N8 = 10.5 m (manual Dijkstra reproduced)", 14, False),
            ("[✓] Member 4: objective J(P)=αL+βD computed; block N4–N7 → N8 unreachable", 14, False),
            ("[✓] Member 5: plots + graphic robot demo + consolidated outputs", 14, False),
            ("", 8, False),
            ("Key Python numbers to present", 16, True),
            ("• Baseline route cost C_open = 10.5 m", 14, False),
            ("• J(P*) = 10.50  (α=1, β=0.5; high-priority rooms on path → D=0)", 14, False),
            ("• Blocked N4–N7: destination unreachable — do not invent a wall shortcut", 14, False),
            ("", 8, False),
            ("Deliverable: runnable member5_verification.py + graph/floor-plan plots", 14, True),
        ],
    )


def main():
    # Ensure plots exist
    if not OVERLAY.exists() and not PLOT.exists():
        print("Warning: run member5_verification.py first for plot images.")

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    slide1_title(prs)
    slide2_role_and_setup(prs)
    slide3_code_matrices_path(prs)
    slide4_visualization(prs)
    slide5_integration_results(prs)

    prs.save(OUT)
    print(f"Saved: {OUT}")


if __name__ == "__main__":
    main()
