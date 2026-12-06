"""
Python Animated robot moving along N1 → N8 on the annotated floor plan.

Creates:
  outputs/robot_path_animation.gif   (for PowerPoint / report)
  outputs/robot_path_animation.html  (open in browser for live demo)

Run:
  source .venv/bin/activate
  python path_animation.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.animation as animation
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)
FLOOR_PLAN = ROOT / "One_Sophia_Type1H1_Annotated_Node_Map_v2.png"

# Pixel centres on the annotated map (same as verification.py)
PIXEL_POS = {
    "N1": (248.0, 828.0),
    "N2": (92.0, 628.0),
    "N3": (96.0, 464.0),
    "N4": (172.0, 300.0),
    "N5": (192.0, 172.0),
    "N6": (108.0, 72.0),
    "N7": (288.0, 328.0),
    "N8": (444.0, 264.0),
    "N9": (304.0, 512.0),
    "N10": (396.0, 580.0),
    "N11": (288.0, 732.0),
    "N12": (396.0, 760.0),
}

EDGES = [
    ("N1", "N2", 2.4),
    ("N2", "N3", 2.0),
    ("N3", "N4", 2.3),
    ("N4", "N5", 1.4),
    ("N5", "N6", 1.2),
    ("N4", "N7", 1.8),
    ("N7", "N8", 2.0),
    ("N7", "N9", 1.6),
    ("N9", "N10", 1.5),
    ("N2", "N11", 1.7),
    ("N11", "N12", 1.4),
]

def _round_trip(path, weights, label, color):
    """Go to target along unique tree path, then return to N1 on the same edges (reversed)."""
    out = path
    back = path[-2::-1]  # exclude last (already there), reverse home to N1
    full_path = out + back
    full_weights = weights + weights[::-1]
    one_way = round(sum(weights), 1)
    return {
        "path": full_path,
        "weights": full_weights,
        "label": label,
        "color": color,
        "one_way": one_way,
        "round_trip": round(2 * one_way, 1),
        "returns_home": True,
    }


# Particular area = go clean, then return to base on the SAME path (reversed).
# On a tree there is only one simple path, so return must retrace those edges.
# Whole place = Chinese-Postman cover (every edge twice) ending at N1.
ROUTES = {
    "N8": _round_trip(
        ["N1", "N2", "N3", "N4", "N7", "N8"],
        [2.4, 2.0, 2.3, 1.8, 2.0],
        "Bedroom (go + return)",
        "#C0392B",
    ),
    "N6": _round_trip(
        ["N1", "N2", "N3", "N4", "N5", "N6"],
        [2.4, 2.0, 2.3, 1.4, 1.2],
        "Balcony (go + return)",
        "#27AE60",
    ),
    "N10": _round_trip(
        ["N1", "N2", "N3", "N4", "N7", "N9", "N10"],
        [2.4, 2.0, 2.3, 1.8, 1.6, 1.5],
        "Bathroom (go + return)",
        "#E67E22",
    ),
    "N12": _round_trip(
        ["N1", "N2", "N11", "N12"],
        [2.4, 1.7, 1.4],
        "Shelter (go + return)",
        "#8E44AD",
    ),
    "ALL": {
        "path": [
            "N1", "N2", "N3", "N4", "N5", "N6", "N5", "N4",
            "N7", "N8", "N7", "N9", "N10", "N9", "N7", "N4",
            "N3", "N2", "N11", "N12", "N11", "N2", "N1",
        ],
        "weights": [
            2.4, 2.0, 2.3, 1.4, 1.2, 1.2, 1.4,
            1.8, 2.0, 2.0, 1.6, 1.5, 1.5, 1.6, 1.8,
            2.3, 2.0, 1.7, 1.4, 1.4, 1.7, 2.4,
        ],
        "label": "Whole apartment (returns to N1)",
        "color": "#1ABC9C",
        "one_way": None,
        "round_trip": 38.6,
        "returns_home": True,
    },
}

# Scan discovery order (approx. Dijkstra settlement from N1)
SCAN_ORDER = ["N1", "N2", "N11", "N3", "N12", "N4", "N5", "N7", "N6", "N9", "N8", "N10"]
# GIF: short one-way bedroom path only (small file for slides).
# HTML demo still supports whole place + round trips.
_GIF_PATH = ["N1", "N2", "N3", "N4", "N7", "N8"]
_GIF_WEIGHTS = [2.4, 2.0, 2.3, 1.8, 2.0]
PATH = _GIF_PATH
WEIGHTS = _GIF_WEIGHTS
FRAMES_PER_EDGE = 8   # fewer frames → smaller GIF
PAUSE_AT_NODE = 2


def interpolate_path(path: list[str], frames_per_edge: int, pause: int):
    """Return list of (x, y, label, dist_so_far) for animation frames."""
    frames = []
    dist = 0.0
    for i in range(len(path) - 1):
        a, b = path[i], path[i + 1]
        x0, y0 = PIXEL_POS[a]
        x1, y1 = PIXEL_POS[b]
        w = WEIGHTS[i]
        # pause at current node
        for _ in range(pause):
            frames.append((x0, y0, a, dist, i))
        for t in range(1, frames_per_edge + 1):
            s = t / frames_per_edge
            x = x0 + (x1 - x0) * s
            y = y0 + (y1 - y0) * s
            frames.append((x, y, b if t == frames_per_edge else a, dist + w * s, i))
        dist += w
    # final pause at N8
    x, y = PIXEL_POS[path[-1]]
    for _ in range(pause * 2):
        frames.append((x, y, path[-1], dist, len(path) - 2))
    return frames


def build_gif():
    floor = np.array(Image.open(FLOOR_PLAN).convert("RGB"))
    frames_data = interpolate_path(PATH, FRAMES_PER_EDGE, PAUSE_AT_NODE)

    fig, ax = plt.subplots(figsize=(3.2, 5.6))  # smaller canvas for PPT
    ax.imshow(floor)
    ax.axis("off")

    # Draw all edges faintly
    for u, v, w in EDGES:
        x0, y0 = PIXEL_POS[u]
        x1, y1 = PIXEL_POS[v]
        ax.plot([x0, x1], [y0, y1], color="#5DADE2", linewidth=1.5, alpha=0.45, zorder=2)

    # Full route in light red
    for i in range(len(PATH) - 1):
        x0, y0 = PIXEL_POS[PATH[i]]
        x1, y1 = PIXEL_POS[PATH[i + 1]]
        ax.plot([x0, x1], [y0, y1], color="#E74C3C", linewidth=2.5, alpha=0.35, zorder=3)

    # Nodes
    for n, (x, y) in PIXEL_POS.items():
        on = n in PATH
        ax.scatter(
            [x],
            [y],
            s=90 if on else 55,
            c="#E74C3C" if on else "#F4D03F",
            edgecolors="black",
            linewidths=0.8,
            zorder=4,
        )
        ax.text(x, y - 16, n, ha="center", fontsize=7, fontweight="bold", zorder=5)

    # Moving robot + trail + status text
    (trail,) = ax.plot([], [], color="#C0392B", linewidth=3.5, zorder=6)
    robot = ax.scatter([], [], s=220, c="#27AE60", edgecolors="white", linewidths=2, zorder=7)
    status = ax.text(
        0.5,
        0.02,
        "",
        transform=ax.transAxes,
        ha="center",
        va="bottom",
        fontsize=10,
        fontweight="bold",
        color="#1A1A1A",
        bbox=dict(boxstyle="round,pad=0.35", fc="white", ec="#CCCCCC", alpha=0.92),
        zorder=8,
    )
    ax.set_title("Cleaning robot: N1 → N8\n(illustrative path, 10.5 m)", fontsize=11)

    trail_x, trail_y = [], []

    def init():
        trail.set_data([], [])
        robot.set_offsets(np.empty((0, 2)))
        status.set_text("")
        return trail, robot, status

    def update(frame_idx):
        x, y, node, dist, _ = frames_data[frame_idx]
        trail_x.append(x)
        trail_y.append(y)
        # keep trail from growing forever across loops — reset when restarting
        if frame_idx == 0:
            trail_x.clear()
            trail_y.clear()
            trail_x.append(x)
            trail_y.append(y)
        trail.set_data(trail_x, trail_y)
        robot.set_offsets([[x, y]])
        status.set_text(f"At / heading {node}   |   distance ≈ {dist:.1f} m / 10.5 m")
        return trail, robot, status

    anim = animation.FuncAnimation(
        fig,
        update,
        init_func=init,
        frames=len(frames_data),
        interval=50,
        blit=True,
        repeat=True,
    )

    gif_path = OUT / "robot_path_animation.gif"
    anim.save(gif_path, writer=animation.PillowWriter(fps=10))
    plt.close(fig)
    size_mb = gif_path.stat().st_size / (1024 * 1024)
    print(f"Saved GIF: {gif_path} ({size_mb:.2f} MB)")
    print("Tip: for class, prefer the HTML demo (lighter, Pause/Resume/Restart).")
    return gif_path, frames_data


def build_html(frames_data):
    """Two-phase demo: 1) Scan & build graph  2) Clean whole place OR one area."""
    import base64
    import json

    all_nodes = {k: [v[0], v[1]] for k, v in PIXEL_POS.items()}
    edges = [[u, v, w] for u, v, w in EDGES]
    routes_js = {
        k: {
            "path": v["path"],
            "weights": v["weights"],
            "label": v["label"],
            "color": v["color"],
            "pts": [[PIXEL_POS[n][0], PIXEL_POS[n][1]] for n in v["path"]],
            "total": round(sum(v["weights"]), 1),
            "one_way": v.get("one_way"),
            "round_trip": v.get("round_trip", round(sum(v["weights"]), 1)),
            "returns_home": bool(v.get("returns_home", True)),
        }
        for k, v in ROUTES.items()
    }
    # Must use json.dumps — Python True/None break JavaScript
    routes_json = json.dumps(routes_js)
    nodes_json = json.dumps(all_nodes)
    edges_json = json.dumps(edges)
    scan_json = json.dumps(SCAN_ORDER)

    html_path = OUT / "robot_path_animation.html"
    # Embed floor plan as base64 so the demo works even if relative paths fail
    floor_bytes = FLOOR_PLAN.read_bytes()
    floor_data_uri = "data:image/png;base64," + base64.b64encode(floor_bytes).decode("ascii")
    (OUT / FLOOR_PLAN.name).write_bytes(floor_bytes)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Scan then Clean Demo</title>
<style>
  body {{
    margin: 0; font-family: system-ui, sans-serif; background: #f4f6f8;
    display: flex; flex-direction: column; align-items: center; padding: 16px;
  }}
  h1 {{ font-size: 1.2rem; color: #143c64; margin: 0 0 6px; }}
  .sub {{ color: #555; margin: 0 0 10px; font-size: 0.92rem; text-align: center; max-width: 720px; }}
  #phase {{
    font-weight: 700; color: #143c64; background: #e8f1f8; border: 1px solid #c5d8e8;
    padding: 8px 14px; border-radius: 8px; margin-bottom: 10px;
  }}
  #wrap {{ box-shadow: 0 4px 18px rgba(0,0,0,.15); background: #fff; }}
  canvas {{ display: block; max-height: 72vh; width: auto; }}
  .bar {{
    margin-top: 10px; display: flex; gap: 8px; align-items: center; flex-wrap: wrap;
    justify-content: center;
  }}
  button {{
    padding: 8px 12px; border: 0; border-radius: 6px; background: #2E86AB;
    color: #fff; font-weight: 600; cursor: pointer; font-size: 0.9rem;
  }}
  button:hover {{ filter: brightness(0.92); }}
  button:disabled {{ opacity: 0.45; cursor: not-allowed; }}
  button.route.active {{ outline: 2px solid #143c64; }}
  #btnALL {{ background: #1ABC9C; }}
  #btnN6 {{ background: #27AE60; }}
  #btnN8 {{ background: #C0392B; }}
  #btnN10 {{ background: #E67E22; }}
  #btnN12 {{ background: #8E44AD; }}
  #status {{
    font-weight: 600; background: #fff; padding: 6px 12px; border-radius: 6px;
    border: 1px solid #ddd; min-width: 300px; text-align: center;
  }}
  .hidden {{ display: none !important; }}
</style>
</head>
<body>
  <h1>Real robot workflow on our graph</h1>
  <p class="sub">
    Phase 1: robot <b>scans</b> and builds the navigation graph.<br/>
    Phase 2: choose <b>whole apartment</b> or a <b>particular area</b> to clean.
  </p>
  <div id="phase">Phase 1 of 2 — Scanning apartment / building graph…</div>
  <div id="wrap"><canvas id="c"></canvas></div>

  <div class="bar" id="scanBar">
    <button id="startScan">Start Scan</button>
    <button id="skipScan">Skip to Clean Mode</button>
  </div>

  <div class="bar hidden" id="modeBar">
    <button class="route" id="btnALL">Whole place · return N1 · 38.6 m</button>
    <button class="route active" id="btnN8">Bedroom go+back · 21.0 m</button>
    <button class="route" id="btnN6">Balcony go+back · 18.6 m</button>
    <button class="route" id="btnN10">Bathroom go+back · 23.2 m</button>
    <button class="route" id="btnN12">Shelter go+back · 11.0 m</button>
  </div>

  <div class="bar">
    <button id="pause">Pause</button>
    <button id="resume">Resume</button>
    <button id="restart">Restart</button>
    <button id="rescan">Re-scan Map</button>
    <span id="status">Ready</span>
  </div>

<script>
const ROUTES = {routes_json};
const NODES = {nodes_json};
const EDGES = {edges_json};
const SCAN_ORDER = {scan_json};

let phase = "idle"; // idle | scan | clean
let target = "N8";
let PATH = ROUTES[target].path;
let PATH_PTS = ROUTES[target].pts;
let WEIGHTS = ROUTES[target].weights;
let ROUTE_COLOR = ROUTES[target].color;
let TOTAL = ROUTES[target].total;

const img = new Image();
img.src = "{floor_data_uri}";
const canvas = document.getElementById("c");
const ctx = canvas.getContext("2d");
const status = document.getElementById("status");
const phaseEl = document.getElementById("phase");
const scanBar = document.getElementById("scanBar");
const modeBar = document.getElementById("modeBar");

let playing = false;
let routeChosen = false; // after scan, wait at N1 until user picks an option
let t = 0;
const SPEED = 0.0015;
const SCAN_SPEED = 0.018; // nodes revealed per frame-ish
let trail = [];
let scanProgress = 0; // 0 .. SCAN_ORDER.length
let knownNodes = new Set();
let knownEdges = new Set();

function edgeKey(u,v) {{ return [u,v].sort().join("-"); }}

function updateControlButtons() {{
  document.getElementById("pause").disabled = !playing;
  document.getElementById("resume").disabled = playing || phase === "idle" || (phase === "clean" && !routeChosen);
}}

function setPhase(p) {{
  phase = p;
  if (p === "idle") {{
    phaseEl.textContent = "Phase 1 of 2 — Press Start Scan to map the apartment";
    scanBar.classList.remove("hidden");
    modeBar.classList.add("hidden");
    knownNodes = new Set();
    knownEdges = new Set();
    scanProgress = 0;
    playing = false;
    routeChosen = false;
    t = 0; trail = [];
    document.querySelectorAll("button.route").forEach(b => b.classList.remove("active"));
  }} else if (p === "scan") {{
    phaseEl.textContent = "Phase 1 of 2 — Scanning surfaces / discovering nodes & edges…";
    scanBar.classList.remove("hidden");
    modeBar.classList.add("hidden");
    knownNodes = new Set();
    knownEdges = new Set();
    scanProgress = 0;
    playing = true;
    routeChosen = false;
    t = 0; trail = [];
  }} else if (p === "clean") {{
    // Map ready: stop at N1 and wait for user to choose a cleaning option
    phaseEl.textContent = "Phase 2 of 2 — Ready at N1. Choose whole place OR a particular area to start";
    scanBar.classList.add("hidden");
    modeBar.classList.remove("hidden");
    SCAN_ORDER.forEach(n => knownNodes.add(n));
    EDGES.forEach(([u,v]) => knownEdges.add(edgeKey(u,v)));
    t = 0; trail = [];
    playing = false;
    routeChosen = false;
    document.querySelectorAll("button.route").forEach(b => b.classList.remove("active"));
  }}
  updateControlButtons();
}}

function pause() {{ playing = false; updateControlButtons(); }}
function resume() {{
  if (phase === "idle") return;
  if (phase === "clean" && !routeChosen) return; // must choose option first
  playing = true; updateControlButtons();
}}
function restart() {{
  if (phase === "scan") {{
    scanProgress = 0; knownNodes = new Set(); knownEdges = new Set(); playing = true;
  }} else if (phase === "clean") {{
    t = 0; trail = [];
    // Restart only re-runs if a route was already chosen; otherwise stay at N1
    playing = routeChosen;
  }}
  updateControlButtons();
}}

function setRoute(name) {{
  if (phase !== "clean") return;
  target = name;
  PATH = ROUTES[name].path;
  PATH_PTS = ROUTES[name].pts;
  WEIGHTS = ROUTES[name].weights;
  ROUTE_COLOR = ROUTES[name].color;
  TOTAL = ROUTES[name].total;
  t = 0; trail = [];
  routeChosen = true;
  playing = true; // movement starts only after choosing an option
  updateControlButtons();
  document.querySelectorAll("button.route").forEach(b => b.classList.remove("active"));
  document.getElementById("btn" + name).classList.add("active");
}}

function totalWeight() {{ return WEIGHTS.reduce((a,b)=>a+b, 0); }}

function positionAt(s) {{
  const total = totalWeight();
  let d = s * total;
  for (let i = 0; i < WEIGHTS.length; i++) {{
    if (d <= WEIGHTS[i] || i === WEIGHTS.length - 1) {{
      const u = Math.min(d / WEIGHTS[i], 1);
      const a = PATH_PTS[i], b = PATH_PTS[i+1];
      return {{
        x: a[0] + (b[0]-a[0])*u,
        y: a[1] + (b[1]-a[1])*u,
        node: u >= 1 ? PATH[i+1] : PATH[i],
        dist: Math.min(s * total, total)
      }};
    }}
    d -= WEIGHTS[i];
  }}
}}

function advanceScan() {{
  scanProgress += SCAN_SPEED;
  const nReveal = Math.min(SCAN_ORDER.length, Math.floor(scanProgress));
  for (let i = 0; i < nReveal; i++) {{
    const n = SCAN_ORDER[i];
    knownNodes.add(n);
    // reveal edges between already-known nodes
    for (const [u,v] of EDGES) {{
      if (knownNodes.has(u) && knownNodes.has(v)) knownEdges.add(edgeKey(u,v));
    }}
  }}
  if (nReveal >= SCAN_ORDER.length) {{
    setPhase("clean");
  }}
}}

function draw() {{
  if (!img.complete) return;
  const scale = Math.min(1, (window.innerHeight * 0.72) / img.height);
  canvas.width = img.width * scale;
  canvas.height = img.height * scale;
  ctx.setTransform(scale, 0, 0, scale, 0, 0);
  ctx.drawImage(img, 0, 0);

  // known edges
  ctx.lineWidth = 2.5;
  for (const [u,v,w] of EDGES) {{
    if (!knownEdges.has(edgeKey(u,v))) continue;
    const a = NODES[u], b = NODES[v];
    ctx.strokeStyle = "rgba(46,134,171,0.75)";
    ctx.beginPath(); ctx.moveTo(a[0], a[1]); ctx.lineTo(b[0], b[1]); ctx.stroke();
  }}

  // clean-route preview only after user chooses an option
  if (phase === "clean" && routeChosen) {{
    ctx.strokeStyle = ROUTE_COLOR;
    ctx.globalAlpha = 0.4;
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.moveTo(PATH_PTS[0][0], PATH_PTS[0][1]);
    for (let i = 1; i < PATH_PTS.length; i++) ctx.lineTo(PATH_PTS[i][0], PATH_PTS[i][1]);
    ctx.stroke();
    ctx.globalAlpha = 1;
  }}

  // nodes
  for (const [name, p] of Object.entries(NODES)) {{
    if (!knownNodes.has(name)) continue;
    const on = phase === "clean" && routeChosen && PATH.includes(name);
    ctx.beginPath();
    ctx.arc(p[0], p[1], on ? 8 : 6, 0, Math.PI*2);
    ctx.fillStyle = on ? ROUTE_COLOR : "#F4D03F";
    ctx.fill();
    ctx.strokeStyle = "#000"; ctx.lineWidth = 1; ctx.stroke();
    ctx.fillStyle = "#111";
    ctx.font = "bold 11px system-ui";
    ctx.textAlign = "center";
    ctx.fillText(name, p[0], p[1] - 12);
  }}

  // robot
  let rx = NODES.N1[0], ry = NODES.N1[1], label = "Idle at N1";
  if (phase === "scan") {{
    const idx = Math.min(SCAN_ORDER.length - 1, Math.floor(scanProgress));
    const n = SCAN_ORDER[Math.max(0, idx)];
    rx = NODES[n][0]; ry = NODES[n][1];
    label = `Scanning… discovered ${{knownNodes.size}}/12 nodes`;
  }} else if (phase === "clean" && !routeChosen) {{
    // After scan: wait at entrance until an option is chosen
    rx = NODES.N1[0]; ry = NODES.N1[1];
    label = "Scan complete — waiting at N1. Choose whole place or a particular area";
  }} else if (phase === "clean" && routeChosen) {{
    const pos = positionAt(t);
    rx = pos.x; ry = pos.y;
    if (playing) {{
      trail.push([rx, ry]);
      if (trail.length > 500) trail.shift();
    }}
    if (trail.length > 1) {{
      ctx.strokeStyle = ROUTE_COLOR;
      ctx.lineWidth = 4;
      ctx.beginPath();
      ctx.moveTo(trail[0][0], trail[0][1]);
      for (const q of trail) ctx.lineTo(q[0], q[1]);
      ctx.stroke();
    }}
    const half = ROUTES[target].one_way;
    const going = half != null && pos.dist <= half + 1e-6;
    const leg = half == null ? "covering all edges" : (going ? `going (${{half}} m)` : `returning same path (${{half}} m)`);
    if (t >= 1 && !playing) {{
      label = `Finished · ${{ROUTES[target].label}} · back at N1 · ${{TOTAL}} m — press Restart to run again`;
    }} else {{
      const state = playing ? "Cleaning" : "Paused";
      label = `${{state}} · ${{ROUTES[target].label}} · ${{leg}} · ≈ ${{pos.dist.toFixed(1)}} / ${{TOTAL}} m · near ${{pos.node}}`;
    }}
  }}

  ctx.beginPath();
  ctx.arc(rx, ry, 11, 0, Math.PI*2);
  ctx.fillStyle = "#27AE60";
  ctx.fill();
  ctx.strokeStyle = "#fff";
  ctx.lineWidth = 3;
  ctx.stroke();

  status.textContent = label;
}}

function loop() {{
  if (playing && phase === "scan") advanceScan();
  if (playing && phase === "clean" && routeChosen) {{
    // whole-apartment is longer — use slightly slower progress for ALL
    const spd = target === "ALL" ? SPEED * 0.55 : SPEED;
    t += spd;
    // Run once only: stop at N1 after go+return (do not loop)
    if (t >= 1) {{
      t = 1;
      playing = false;
      updateControlButtons();
      status.textContent =
        `Finished · ${{ROUTES[target].label}} · back at N1 · ${{TOTAL}} m — press Restart to run again`;
    }}
  }}
  draw();
  requestAnimationFrame(loop);
}}

document.getElementById("startScan").onclick = () => setPhase("scan");
document.getElementById("skipScan").onclick = () => setPhase("clean");
document.getElementById("rescan").onclick = () => setPhase("idle");
document.getElementById("btnALL").onclick = () => setRoute("ALL");
document.getElementById("btnN6").onclick = () => setRoute("N6");
document.getElementById("btnN8").onclick = () => setRoute("N8");
document.getElementById("btnN10").onclick = () => setRoute("N10");
document.getElementById("btnN12").onclick = () => setRoute("N12");
document.getElementById("pause").onclick = pause;
document.getElementById("resume").onclick = resume;
document.getElementById("restart").onclick = restart;

setPhase("idle");
img.onload = () => {{
  status.textContent = "Map loaded — press Start Scan";
  requestAnimationFrame(loop);
}};
img.onerror = () => {{
  status.textContent = "ERROR: floor-plan image failed to load";
  phaseEl.textContent = "Could not load apartment map image";
}};
// If cached/already complete
if (img.complete && img.naturalWidth > 0) {{
  status.textContent = "Map loaded — press Start Scan";
  requestAnimationFrame(loop);
}}
</script>
</body>
</html>
"""
    html_path.write_text(html, encoding="utf-8")
    print(f"Saved HTML: {html_path} ({html_path.stat().st_size // 1024} KB, map embedded)")
    print("Demo flow: Start Scan → then Whole place OR particular area.")
    return html_path


def main():
    print("Building scan-then-clean demo…")
    gif_path, frames = build_gif()
    build_html(frames)
    print("\nDone.")
    print("  PowerPoint: insert outputs/robot_path_animation.gif")
    print("  Live demo:  open outputs/robot_path_animation.html")
    print("  Flow: Scan map → Whole place (38.6 m) OR N6/N8/N10/N12")


if __name__ == "__main__":
    main()
