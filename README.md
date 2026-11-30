# Mathematical Modelling for Floor-Cleaning Robot Navigation

**Course:** Mathematics for AI (SUTD) — Group-7 Project  
**Case study:** One Sophia Type 1H1 one-bedroom apartment (illustrative distances)

This repository models apartment navigation as a weighted graph \(G=(V,E)\), verifies shortest-path and matrix calculations in Python, and includes a graphic robot demo (scan → clean whole place / particular area → return to base).

---

## Project overview

| Item | Detail |
|------|--------|
| Nodes \|V\| | 12 (N1 entrance … N12 shelter) |
| Edges \|E\| | 11 undirected weighted edges (Version 2) |
| Graph type | Connected **tree** (one simple path between any pair) |
| Primary walking path | **N1 → N8 = 10.5 m** (bedroom) |
| Other walking routes | N6=9.3 m · N10=11.6 m · N12=5.5 m |
| Whole apartment | Cover every edge twice → **38.6 m** (returns to N1) |
| Straight-line (map coords) | Origin at N1, **132 px/m**; N1–N8 ≈ **4.52 m**, N1–N12 ≈ **1.23 m** |

> Edge lengths and map-scale distances are **illustrative assumptions**, not measured apartment dimensions. The floor-plan drawing is not to scale. Straight-line distance ≠ corridor travel distance.

---

## Group contributions (20% each)

| Role | Focus | % |
|------|--------|---|
| Floor plan & data model | Nodes, edges, annotated plan | 20% |
| Linear algebra & distance | Vectors, Euclidean norms, matrices | 20% |
| Graph theory & shortest paths | Dijkstra N1→N8 | 20% |
| Optimization & uncertainty | Priorities, blocked edge | 20% |
| Python verification & graphics | Code checks, plots, animation demo | 20% |

---

## Repository contents

| File / folder | Description |
|---------------|-------------|
| `verification.py` | Verifies graph maths (NetworkX + NumPy + plots) |
| `path_animation.py` | Builds interactive HTML / GIF path animation |
| `run_demo.py` | One-command live demo launcher |
| `One_Sophia_Type1H1_Annotated_Node_Map_v2.png` | Annotated floor-plan node map |
| `outputs/` | Generated plots, animation HTML/GIF |
| `requirements.txt` | Python dependencies |

Presentation guides, PPT files, and PPT-builder scripts are kept locally and listed in `.gitignore` (not pushed to GitHub).

---

## Setup

```bash
git clone https://github.com/vjerald79/MAI-Project-code.git
cd MAI-Project-code

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

---

## Run verification

```bash
source .venv/bin/activate
python verification.py
```

Expected key results:
- Walking: N1→N8 = **10.5 m** · N1→N6 = **9.3 m** · N1→N10 = **11.6 m** · N1→N12 = **5.5 m**
- Whole-apartment covering walk = **38.6 m**
- Straight-line (origin N1, 132 px/m): N1–N8 ≈ **4.52 m** · N1–N12 ≈ **1.23 m**

---

## Run graphic robot demo

```bash
source .venv/bin/activate
python run_demo.py
```

Or:

```bash
python path_animation.py
open outputs/robot_path_animation.html
```

Demo flow:
1. **Start Scan** — build the navigation graph  
2. Choose **Whole place** or a **particular area** (N6 / N8 / N10 / N12)  
3. Robot goes, then **returns to N1** on the same path (tree)  
4. Use **Pause / Resume / Restart** (runs once, then stops)

For class, prefer the **HTML live demo**. The GIF is a small one-way N1→N8 preview for slides.

---

## Core libraries

- **networkx** — graph construction and shortest paths  
- **numpy** — adjacency and weighted matrices  
- **matplotlib** — plots and overlays  
- **Pillow** — GIF animation  

---

## Notes

- Label all distances and probabilities as **illustrative**.  
- Hand calculation N1→N8 = 10.5 m is independently verified in Python.
