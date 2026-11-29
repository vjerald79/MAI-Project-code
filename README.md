# Mathematical Modelling for Floor-Cleaning Robot Navigation

**Course:** Mathematics for AI (SUTD) — Group Project (Week 12)  
**Case study:** One Sophia Type 1H1 one-bedroom apartment (illustrative distances)

This repository models apartment navigation as a weighted graph \(G=(V,E)\), verifies shortest-path and matrix calculations in Python, and includes Member 5’s graphic robot demo (scan → clean whole place / particular area → return to base).

---

## Project overview

| Item | Detail |
|------|--------|
| Nodes \|V\| | 12 (N1 entrance … N12 shelter) |
| Edges \|E\| | 11 undirected weighted edges (Version 2) |
| Graph type | Connected **tree** (one simple path between any pair) |
| Primary example | **N1 → N8 = 10.5 m** (bedroom) |
| Other routes | N6=9.3 m · N10=11.6 m · N12=5.5 m |
| Whole apartment | Cover every edge twice → **38.6 m** (returns to N1) |

> Edge lengths are **illustrative assumptions**, not measured apartment dimensions. The floor-plan drawing is not to scale.

---

## Member contributions (20% each)

| Member | Role | % |
|--------|------|---|
| 1 | Floor plan, nodes, edge validation | 20% |
| 2 | Vectors, Euclidean distance, adjacency & weighted matrices | 20% |
| 3 | Graph theory & Dijkstra (N1→N8) | 20% |
| 4 | Cleaning priorities, objective, blocked-passage uncertainty | 20% |
| 5 | Python verification, **graphic representation**, integration | 20% |

---

## Repository contents

| File / folder | Description |
|---------------|-------------|
| `member5_verification.py` | Verifies Members 1–4 maths (NetworkX + NumPy + plots) |
| `member5_path_animation.py` | Builds interactive HTML / GIF path animation |
| `run_member5_demo.py` | One-command live demo launcher |
| `create_presentation.py` | Builds Member 5 PowerPoint slides |
| `create_one_page_summary.py` | Builds Week 12 one-page Word summary |
| `One_Sophia_Type1H1_Annotated_Node_Map_v2.png` | Annotated floor-plan node map |
| `outputs/` | Generated plots, animation HTML/GIF |
| `Week12_One_Page_Written_Summary.docx` | One-page written summary |
| `Member5_Python_Verification_Slides.pptx` | Member 5 slides |
| `requirements.txt` | Python dependencies |

---

## Setup

```bash
# Clone (replace with your repo URL)
git clone https://github.com/<YOUR_USERNAME>/<YOUR_REPO>.git
cd <YOUR_REPO>

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

---

## Run Member 5 verification

```bash
source .venv/bin/activate
python member5_verification.py
```

Expected key results:
- N1→N8 = **10.5 m**
- N1→N6 = **9.3 m**
- N1→N10 = **11.6 m**
- N1→N12 = **5.5 m**
- Whole-apartment covering walk = **38.6 m**

---

## Run graphic robot demo

```bash
source .venv/bin/activate
python run_member5_demo.py
```

Or open directly:

```bash
python member5_path_animation.py
open outputs/robot_path_animation.html
```

Demo flow:
1. **Start Scan** — build the navigation graph  
2. Choose **Whole place** or a **particular area** (N6 / N8 / N10 / N12)  
3. Robot goes, then **returns to N1** on the same path (tree)  
4. Use **Pause / Resume / Restart**

---

## Core libraries

- **networkx** — graph construction and shortest paths  
- **numpy** — adjacency and weighted matrices  
- **matplotlib** — plots and overlays  
- **Pillow** — GIF animation  
- **python-pptx / python-docx** — slides and one-page summary generation  

---

## Notes for submission

- Label all distances and probabilities as **illustrative**.  
- Member 3’s hand calculation (N1→N8 = 10.5 m) is independently verified in Python.  
- Add group member names to `Week12_One_Page_Written_Summary.docx` before submission.
