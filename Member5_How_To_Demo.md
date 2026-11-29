# Member 5 — How to show the demo with Python calculation

## What to say (40–50 seconds)
“Real cleaning robots first scan the home and build a map.  
Then the user chooses whole place or one area.  
My Python builds that graph and computes both options.”

## Steps in class

### 1. Open Terminal in the project folder
```bash
cd "/Users/jeraldvellaiswamy/SUTD/TERM1/Matehmatics for AI/MATH-Project"
source .venv/bin/activate
```

### 2. One-command demo (recommended)
```bash
python run_member5_demo.py
```
This will:
1. Print Python calculations (matrices + routes + whole-apartment 38.6 m)
2. Rebuild the animation
3. Open the HTML demo in your browser

### 3. Key numbers
| Mode | Distance |
|------|----------|
| Whole apartment (cover every edge twice) | **38.6 m** |
| N6 balcony only | **9.3 m** |
| N8 bedroom only | **10.5 m** |
| N10 bathroom only | **11.6 m** |
| N12 shelter only | **5.5 m** |

### 4. In the browser (important order)
1. Click **Start Scan** — robot discovers nodes (builds the graph)
2. When Phase 2 appears, choose:
   - **Whole place 38.6 m**, or
   - a particular area (**Bedroom / Balcony / Bathroom / Shelter**)
3. Use **Pause / Resume / Restart** · **Re-scan Map** to repeat Phase 1

## If you only have 1 minute
```bash
source .venv/bin/activate
python member5_verification.py
open outputs/robot_path_animation.html
```

## Link calculation → animation (important for marks)
Say clearly:
- Edge list in Python = same Version 2 data as Members 1–3  
- `nx.shortest_path_length(...)` gives **10.5 m**  
- Animation uses **that same path and distance**, not a separate guess  

## Backup if internet/browser fails
Insert into PowerPoint: `outputs/robot_path_animation.gif`  
Static figure: `outputs/routes_n6_n8_n10_n12.png`
