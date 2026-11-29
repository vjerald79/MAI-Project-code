# Member 5 — Speaking Notes (5 slides)

**File:** `Member5_Python_Verification_Slides.pptx`  
**Code:** `member5_verification.py`

---

## Slide 1 — Title
**Member 5 — Python Verification & Integration of Route Calculations**  
Tools: Python · NetworkX · NumPy · Matplotlib

*Say:* I independently recompute the group’s maths in Python and show the verified N1→N8 route on the apartment map.

---

## Slide 2 — My role & shared data
- Own: code the approved edges, reproduce M2–M4, plot routes, integrate results  
- Data: 12 nodes, 11 edges (Version 2), tree graph  
- Floor plan: `One_Sophia_Type1H1_Annotated_Node_Map_v2.png`

*Say:* Everyone uses the same edge list; my job is to code it once and check everyone’s answers.

---

## Slide 3 — Matrices & shortest path in Python
```python
G.add_weighted_edges_from(edges)
nx.shortest_path(G, "N1", "N8", weight="weight")
# → ['N1','N2','N3','N4','N7','N8'] , distance 10.5
```
- NumPy builds 12×12 adjacency A and weighted W (symmetric ✓)  
- Matches Member 3: 2.4+2.0+2.3+1.8+2.0 = **10.5 m**

---

## Slide 4 — Visualisation
- Abstract graph + overlay on annotated Type 1H1 plan  
- Red path = entrance → bedroom  
- Label all distances as **illustrative**

---

## Slide 5 — Integration checklist
| Member | Python check | Result |
|--------|--------------|--------|
| 1 | 12 nodes, 11 edges, tree | PASS |
| 2 | A & W matrices | PASS |
| 3 | N1→N8 = 10.5 m | PASS |
| 4 | J(P); block N4–N7 unreachable | PASS |
| 5 | plots + script | PASS |

*Closing:* Python confirms the hand maths; when N4–N7 is blocked the bedroom is unreachable on this tree — no invented shortcut.
