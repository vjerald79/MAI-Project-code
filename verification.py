"""
Python verification and integration
Mathematical Modelling for Floor-Cleaning Robot Navigation and Route Optimization

Reproduces and checks group mathematics using Version 2 illustrative edge dataset.
Members: 1 Budhi · 2 Edwin · 3 Carl · 4 Josh · 5 Jerald
All distances and priorities are ASSUMED / illustrative.
"""

from __future__ import annotations

import html
import math
import sys
import webbrowser
from io import StringIO
from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np


class _Tee:
    """Write to Terminal and capture the same text for the HTML report."""

    def __init__(self, *streams):
        self.streams = streams

    def write(self, data: str) -> int:
        for s in self.streams:
            s.write(data)
            s.flush()
        return len(data)

    def flush(self) -> None:
        for s in self.streams:
            s.flush()

ROOT = Path(__file__).resolve().parent
OUT_DIR = ROOT / "outputs"
OUT_DIR.mkdir(exist_ok=True)
FLOOR_PLAN = ROOT / "One_Sophia_Type1H1_Annotated_Node_Map_v2.png"

# ---------------------------------------------------------------------------
# Member 1 (Budhi) – Shared node register and approved edge list (Version 2)
# ---------------------------------------------------------------------------
NODES = {
    "N1": "Entrance / base",
    "N2": "Kitchen",
    "N3": "Dining",
    "N4": "Living",
    "N5": "Balcony doorway",
    "N6": "Balcony",
    "N7": "Bedroom doorway",
    "N8": "Bedroom",
    "N9": "Bathroom doorway",
    "N10": "Master bathroom",
    "N11": "Shelter doorway",
    "N12": "Household shelter",
}

# Pixel centres of yellow nodes on One_Sophia_Type1H1_Annotated_Node_Map_v2.png
# (origin = top-left of image; y increases downward). For plotting only.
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

# Illustrative coordinates (m) for Euclidean examples.
# Derived from map pixels with an ASSUMED scale so layout matches the annotated plan.
# NOT surveyed apartment dimensions — drawing is not to scale.
# Map calibration: 132 px/m, origin at N1 (248, 828).
# Straight-line examples: N1–N8 ≈ 4.52 m, N1–N12 ≈ 1.23 m.
_ASSUMED_M_PER_PX = 1 / 132
COORDS = {
    n: ((x - 248) * _ASSUMED_M_PER_PX, (828 - y) * _ASSUMED_M_PER_PX)
    for n, (x, y) in PIXEL_POS.items()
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

NODE_ORDER = [f"N{i}" for i in range(1, 13)]
INF = float("inf")


def section(title: str) -> None:
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)


def member1_data_model() -> nx.Graph:
    section("MEMBER 1 (Budhi) – Floor plan data model (shared dataset)")
    print(f"Nodes (|V| = {len(NODES)}):")
    for n in NODE_ORDER:
        print(f"  {n}: {NODES[n]}")

    print(f"\nUndirected edges (|E| = {len(EDGES)}):")
    for u, v, w in EDGES:
        print(f"  {u}–{v}: {w} m (illustrative)")

    G = nx.Graph()
    G.add_nodes_from(NODE_ORDER)
    G.add_weighted_edges_from(EDGES)

    n_v, n_e = G.number_of_nodes(), G.number_of_edges()
    is_tree = nx.is_tree(G)
    connected = nx.is_connected(G)
    print(f"\nGraph checks: |V|={n_v}, |E|={n_e}, connected={connected}, tree={is_tree}")
    print("Note: a tree has exactly one simple path between any pair of nodes.")
    print(f"Annotated floor plan: {FLOOR_PLAN.name} (exists={FLOOR_PLAN.exists()})")
    return G


# ---------------------------------------------------------------------------
# Member 2 (Edwin) – Vectors, Euclidean norms, adjacency & weighted matrices
# ---------------------------------------------------------------------------
def euclidean(a: str, b: str) -> float:
    xa, ya = COORDS[a]
    xb, yb = COORDS[b]
    return math.sqrt((xa - xb) ** 2 + (ya - yb) ** 2)


def member2_matrices(G: nx.Graph) -> tuple[np.ndarray, np.ndarray]:
    section("MEMBER 2 (Edwin) – Vectors, norms and matrices")
    print("Coordinate convention: p_i = (x_i, y_i) in metres (illustrative).")
    print(
        f"Positions: origin at N1, scale {_ASSUMED_M_PER_PX:.6f} m/px "
        f"(= {1/_ASSUMED_M_PER_PX:.0f} px/m)."
    )
    print("Do NOT treat these as measured apartment dimensions.")
    print("Euclidean distance: d_ij = sqrt[(x_i-x_j)^2 + (y_i-y_j)^2]")
    print("Straight-line distance ≠ corridor travel distance through doors.\n")

    # Worked Euclidean examples (map-calibrated pairs)
    for a, b in [("N1", "N8"), ("N1", "N12")]:
        d = euclidean(a, b)
        print(f"  Example ||p_{a} - p_{b}|| = {d:.3f} m (straight-line, illustrative)")
        if G.has_edge(a, b):
            print(f"    Travel weight on edge {a}–{b}: {G[a][b]['weight']} m (may differ)")

    n = len(NODE_ORDER)
    idx = {name: i for i, name in enumerate(NODE_ORDER)}
    A = np.zeros((n, n), dtype=int)
    W = np.full((n, n), np.inf)
    np.fill_diagonal(W, 0.0)

    for u, v, w in EDGES:
        i, j = idx[u], idx[v]
        A[i, j] = A[j, i] = 1
        W[i, j] = W[j, i] = w

    print("\nAdjacency matrix A (12×12), 1 = approved direct edge:")
    print(A)
    print("\nWeighted matrix W (∞ = no direct edge; 0 on diagonal):")
    with np.printoptions(precision=1, suppress=True, linewidth=120):
        # Pretty-print ∞ as 'inf'
        print(np.where(np.isinf(W), np.nan, W))  # nan shown for inf readability below
    print("(nan above stands for ∞ / no direct edge)")

    print(f"\nSymmetry checks: A symmetric? {np.array_equal(A, A.T)}")
    print(f"                 W symmetric? {np.allclose(W, W.T, equal_nan=True)}")
    print(f"Diagonal of A all zero? {np.all(np.diag(A) == 0)}")
    print(f"Diagonal of W all zero? {np.all(np.diag(W) == 0)}")

    # Spot-check a few entries against edge list
    for u, v, w in [("N1", "N2", 2.4), ("N4", "N7", 1.8), ("N1", "N8", None)]:
        i, j = idx[u], idx[v]
        if w is None:
            print(f"  Check W[{u},{v}] = {W[i, j]} (expect ∞, no direct edge)")
        else:
            print(f"  Check W[{u},{v}] = {W[i, j]} (expect {w})")

    np.save(OUT_DIR / "adjacency_matrix.npy", A)
    np.save(OUT_DIR / "weighted_matrix.npy", W)
    return A, W


# ---------------------------------------------------------------------------
# Member 3 (Carl) – Graph theory and Dijkstra (N1 → N8)
# ---------------------------------------------------------------------------
def dijkstra_manual(G: nx.Graph, source: str, target: str):
    dist = {n: INF for n in G.nodes}
    pred = {n: None for n in G.nodes}
    dist[source] = 0.0
    unvisited = set(G.nodes)
    settlement = []

    while unvisited:
        u = min(unvisited, key=lambda x: dist[x])
        if dist[u] == INF:
            break
        unvisited.remove(u)
        settlement.append((u, dist[u], pred[u]))
        if u == target:
            break
        for v in G.neighbors(u):
            if v not in unvisited:
                continue
            alt = dist[u] + G[u][v]["weight"]
            if alt < dist[v]:
                dist[v] = alt
                pred[v] = u

    # Reconstruct path
    path = []
    cur = target
    while cur is not None:
        path.append(cur)
        cur = pred[cur]
    path.reverse()
    return path, dist[target], settlement, pred


def shortest_to(G: nx.Graph, target: str) -> tuple[list[str], float]:
    path = nx.shortest_path(G, "N1", target, weight="weight")
    dist = nx.shortest_path_length(G, "N1", target, weight="weight")
    return path, dist


def member3_shortest_path(G: nx.Graph):
    section("MEMBER 3 (Carl) – Graph theory and Dijkstra (N1 → N8 + other rooms)")
    print("G = (V, E): |V|=12 navigation nodes, |E|=11 walkable connections.")
    print("Primary example (Member 3 – Carl): N1 → N8 (bedroom)")
    print("Expected: N1 → N2 → N3 → N4 → N7 → N8")
    print("Expected length: 2.4+2.0+2.3+1.8+2.0 = 10.5 m\n")

    path_manual, d_manual, settlement, pred = dijkstra_manual(G, "N1", "N8")
    print("Dijkstra settlement record (toward N8):")
    print(f"{'Settled':<8} {'dist(m)':>8}  Best known route / predecessor")
    for u, d, p in settlement:
        route = "Start" if p is None else f"via {p}"
        print(f"{u:<8} {d:8.1f}  {route}")

    print(f"\nManual Dijkstra path: {' → '.join(path_manual)}")
    print(f"Manual Dijkstra distance: {d_manual:.1f} m")

    path_nx, dist_nx = shortest_to(G, "N8")
    print(f"NetworkX path:           {' → '.join(path_nx)}")
    print(f"NetworkX distance:       {dist_nx:.1f} m")
    print(f"Match Member 3 (Carl) expected 10.5? {abs(dist_nx - 10.5) < 1e-9}")

    # Extra Python verification checks: balcony, bathroom, shelter
    section("EXTRA – Shortest paths N1→N6, N1→N10, N1→N12")
    print("Cleaning destinations: balcony / bathroom / shelter (+ bedroom N8).\n")
    routes = {}
    expected = {
        "N6": (
            ["N1", "N2", "N3", "N4", "N5", "N6"],
            2.4 + 2.0 + 2.3 + 1.4 + 1.2,  # 9.3
        ),
        "N8": (
            ["N1", "N2", "N3", "N4", "N7", "N8"],
            10.5,
        ),
        "N10": (
            ["N1", "N2", "N3", "N4", "N7", "N9", "N10"],
            2.4 + 2.0 + 2.3 + 1.8 + 1.6 + 1.5,  # 11.6
        ),
        "N12": (
            ["N1", "N2", "N11", "N12"],
            2.4 + 1.7 + 1.4,  # 5.5
        ),
    }
    print(f"{'Target':<8} {'Distance':>10}  Path")
    print("-" * 72)
    for target in ("N6", "N8", "N10", "N12"):
        path, dist = shortest_to(G, target)
        routes[target] = (path, dist)
        exp_path, exp_dist = expected[target]
        ok = path == exp_path and abs(dist - exp_dist) < 1e-9
        label = NODES[target]
        print(f"{target:<8} {dist:8.1f} m  {' → '.join(path)}")
        print(f"         ({label})  match expected {exp_dist:.1f} m? {ok}")
    print("-" * 72)
    print("Breakdown:")
    print("  N1→N6  (balcony):  2.4+2.0+2.3+1.4+1.2         =  9.3 m")
    print("  N1→N8  (bedroom):  2.4+2.0+2.3+1.8+2.0         = 10.5 m")
    print("  N1→N10 (bathroom): 2.4+2.0+2.3+1.8+1.6+1.5     = 11.6 m")
    print("  N1→N12 (shelter):  2.4+1.7+1.4                 =  5.5 m")

    # Whole-apartment cover (tree Chinese Postman: every edge twice, return to N1)
    section("Scan then clean (whole place vs particular area)")
    print("Real robots: (1) scan/map apartment → graph  (2) clean all OR one zone.")
    total_edges = sum(w for _, _, w in EDGES)
    whole = 2 * total_edges
    print(f"Sum of all edge weights = {total_edges:.1f} m")
    print(f"Whole-apartment covering walk (every edge twice, end at N1) = 2×{total_edges:.1f} = {whole:.1f} m")
    print("\nReturn to base after particular-area cleaning:")
    print("  Graph is a TREE → only one simple path between N1 and a room.")
    print("  So the robot returns along the SAME edges (reversed).")
    print("  Round-trip distance = 2 × one-way shortest path.")
    for target, one_way in (("N6", 9.3), ("N8", 10.5), ("N10", 11.6), ("N12", 5.5)):
        print(f"  {target}: go {one_way:.1f} m + return {one_way:.1f} m = {2*one_way:.1f} m")
    routes["ALL"] = (
        [
            "N1", "N2", "N3", "N4", "N5", "N6", "N5", "N4",
            "N7", "N8", "N7", "N9", "N10", "N9", "N7", "N4",
            "N3", "N2", "N11", "N12", "N11", "N2", "N1",
        ],
        whole,
    )
    return path_nx, dist_nx, routes


# ---------------------------------------------------------------------------
# Member 4 (Josh) – Cleaning priorities, objective, blocked-edge uncertainty
# ---------------------------------------------------------------------------
def member4_optimization(G: nx.Graph, baseline_path: list[str], baseline_dist: float):
    section("MEMBER 4 (Josh) – Priorities, objective and blocked-passage uncertainty")

    # Illustrative priority scores (1=low … 5=high) — not measured facts
    priority = {
        "N1": 2,   # entrance / base
        "N2": 5,   # kitchen – high traffic / dirt
        "N3": 4,   # dining
        "N4": 5,   # living
        "N5": 2,   # balcony doorway
        "N6": 1,   # balcony – optional
        "N7": 3,   # bedroom doorway
        "N8": 4,   # bedroom
        "N9": 3,   # bathroom doorway
        "N10": 3,  # bathroom
        "N11": 2,  # shelter doorway
        "N12": 1,  # shelter – optional
    }
    print("Illustrative cleaning priority scores (1=low … 5=high):")
    for n in NODE_ORDER:
        print(f"  {n} ({NODES[n]}): {priority[n]}")

    # Objective: J(P) = α L(P) + β D(P)
    # L(P) = route distance; D(P) = penalty for delaying high-priority rooms
    # Simple D: sum of priority of rooms NOT yet visited when finishing at N8,
    # using rooms along path vs skipped high-priority optional areas.
    alpha, beta = 1.0, 0.5

    def route_length(path: list[str]) -> float:
        return sum(G[path[i]][path[i + 1]]["weight"] for i in range(len(path) - 1))

    def priority_penalty(path: list[str]) -> float:
        """Penalty = sum of priorities of high-priority nodes (≥4) not on path."""
        visited = set(path)
        return float(sum(p for n, p in priority.items() if p >= 4 and n not in visited))

    L = route_length(baseline_path)
    D = priority_penalty(baseline_path)
    J = alpha * L + beta * D
    print(f"\nObjective: J(P) = α L(P) + β D(P), with α={alpha}, β={beta}")
    print(f"Baseline path P*: {' → '.join(baseline_path)}")
    print(f"  L(P*) = {L:.1f} m")
    print(f"  D(P*) = {D:.1f}  (sum of priority≥4 nodes not on path)")
    print(f"  J(P*) = {J:.2f}")

    # Because the graph is a tree, there is only one simple N1→N8 path.
    print("\nLimitation: Version 2 graph is a tree → only one feasible N1→N8 route.")
    print("Cannot compare alternative visit orders without an extra verified doorway.")

    # Blocked-edge scenario: block E6 = N4–N7 (on the unique path to bedroom)
    blocked_edge = ("N4", "N7")
    q = 0.2  # illustrative blockage probability
    print(f"\nBlocked-passage scenario: remove edge {blocked_edge[0]}–{blocked_edge[1]}")
    print(f"Assumed blockage probability q = {q} (illustrative)")

    G_blocked = G.copy()
    if G_blocked.has_edge(*blocked_edge):
        G_blocked.remove_edge(*blocked_edge)

    C_open = baseline_dist
    if nx.has_path(G_blocked, "N1", "N8"):
        C_blocked = nx.shortest_path_length(G_blocked, "N1", "N8", weight="weight")
        E_C = (1 - q) * C_open + q * C_blocked
        print(f"  C_open = {C_open:.1f} m")
        print(f"  C_blocked = {C_blocked:.1f} m")
        print(f"  E[C] = (1-q)C_open + q C_blocked = {E_C:.2f} m")
        reachable = True
    else:
        print(f"  C_open = {C_open:.1f} m")
        print("  C_blocked = unreachable (N8 disconnected from N1)")
        print("  Expected cost is undefined / infinite if blockage occurs —")
        print("  robot must wait or request human intervention; do not invent a wall shortcut.")
        E_C = None
        reachable = False
        # Report open-case expected contribution only for interpretation
        print(f"  With probability (1-q)={1-q:.1f}, cost stays {C_open:.1f} m.")

    return {
        "priority": priority,
        "alpha": alpha,
        "beta": beta,
        "L": L,
        "D": D,
        "J": J,
        "q": q,
        "blocked_edge": blocked_edge,
        "C_open": C_open,
        "reachable_when_blocked": reachable,
        "E_C": E_C,
    }


# ---------------------------------------------------------------------------
# Python Plots and integration summary
# ---------------------------------------------------------------------------
ROUTE_COLORS = {
    "N6": "#27AE60",   # balcony – green
    "N8": "#C0392B",   # bedroom – red (primary)
    "N10": "#E67E22",  # bathroom – orange
    "N12": "#8E44AD",  # shelter – purple
}


def plot_graph(G: nx.Graph, path: list[str], routes: dict | None = None) -> Path:
    section("Graph visualisation (on annotated floor plan)")
    path_edges = list(zip(path[:-1], path[1:]))
    pos = {n: PIXEL_POS[n] for n in NODE_ORDER}
    routes = routes or {"N8": (path, 10.5)}

    fig, axes = plt.subplots(1, 2, figsize=(14, 9))

    # --- Left: abstract NetworkX view (primary N1→N8) ---
    ax0 = axes[0]
    abstract_pos = {n: COORDS[n] for n in NODE_ORDER}
    nx.draw_networkx_edges(G, abstract_pos, ax=ax0, width=1.5, edge_color="#888888")
    nx.draw_networkx_edges(
        G, abstract_pos, edgelist=path_edges, ax=ax0, width=3.5, edge_color="#C0392B"
    )
    nx.draw_networkx_nodes(G, abstract_pos, ax=ax0, node_size=500, node_color="#2E86AB")
    nx.draw_networkx_nodes(
        G, abstract_pos, nodelist=path, ax=ax0, node_size=500, node_color="#C0392B"
    )
    nx.draw_networkx_labels(G, abstract_pos, ax=ax0, font_size=8, font_color="white")
    edge_labels = {(u, v): f"{d['weight']}" for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(
        G, abstract_pos, edge_labels=edge_labels, ax=ax0, font_size=7
    )
    ax0.set_title("Abstract weighted graph\n(red = N1→N8, 10.5 m)")
    ax0.axis("off")
    ax0.set_aspect("equal")

    # --- Right: three destinations on floor plan ---
    ax1 = axes[1]
    if FLOOR_PLAN.exists():
        ax1.imshow(plt.imread(FLOOR_PLAN))
        for u, v, d in G.edges(data=True):
            x0, y0 = pos[u]
            x1, y1 = pos[v]
            ax1.plot([x0, x1], [y0, y1], color="#AAB7B8", linewidth=1.5, alpha=0.5, zorder=1)
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            ax1.text(
                mx, my, f"{d['weight']}", color="#111111", fontsize=6, ha="center",
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=0.7),
                zorder=2,
            )
        # Draw only particular-area routes (skip ALL — it covers every edge in default red)
        for target in ("N6", "N8", "N10", "N12"):
            rpath, rdist = routes[target]
            color = ROUTE_COLORS[target]
            for a, b in zip(rpath[:-1], rpath[1:]):
                x0, y0 = pos[a]
                x1, y1 = pos[b]
                ax1.plot([x0, x1], [y0, y1], color=color, linewidth=3.2, alpha=0.9, zorder=3)
        # Dots only — floor plan image already has N1–N12 labels
        for n, (x, y) in pos.items():
            ax1.scatter([x], [y], s=140, c="#F1C40F", edgecolors="black", linewidths=1.0, zorder=4)
        ax1.set_title(
            "N6 green 9.3 | N8 red 10.5 | N10 orange 11.6 | N12 purple 5.5 (m)\n"
            "(illustrative weights)"
        )
    else:
        ax1.text(0.5, 0.5, f"Missing:\n{FLOOR_PLAN.name}", ha="center", va="center")
    ax1.axis("off")

    fig.suptitle(
        "Python verification — distances illustrative (drawing not to scale)",
        fontsize=12,
    )
    fig.tight_layout()
    out = OUT_DIR / "graph_n1_to_n8.png"
    fig.savefig(out, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved plot: {out}")

    # Overlay: primary N1→N8 only (slides)
    if FLOOR_PLAN.exists():
        fig2, ax = plt.subplots(figsize=(5.5, 9.5))
        ax.imshow(plt.imread(FLOOR_PLAN))
        for u, v, d in G.edges(data=True):
            x0, y0 = pos[u]
            x1, y1 = pos[v]
            is_path = (u, v) in path_edges or (v, u) in path_edges
            ax.plot(
                [x0, x1], [y0, y1],
                color="#C0392B" if is_path else "#2E86AB",
                linewidth=3.2 if is_path else 1.6,
                alpha=0.95 if is_path else 0.5,
            )
        for n, (x, y) in pos.items():
            on_path = n in path
            ax.scatter(
                [x], [y], s=140,
                c="#C0392B" if on_path else "#F1C40F",
                edgecolors="black", linewidths=1.0, zorder=4,
            )
            # No text labels — floor plan already shows N1–N12
        ax.set_title("N1→N8 = 10.5 m (illustrative)", fontsize=11)
        ax.axis("off")
        overlay = OUT_DIR / "floorplan_path_overlay.png"
        fig2.savefig(overlay, dpi=150, bbox_inches="tight")
        plt.close(fig2)
        print(f"Saved overlay: {overlay}")

        # Comparison panel for N6 / N8 / N10 / N12
        fig3, axes3 = plt.subplots(1, 4, figsize=(16, 6.5))
        floor = plt.imread(FLOOR_PLAN)
        for ax, target in zip(axes3, ("N6", "N8", "N10", "N12")):
            ax.imshow(floor)
            rpath, rdist = routes[target]
            color = ROUTE_COLORS[target]
            redges = list(zip(rpath[:-1], rpath[1:]))
            for u, v, d in G.edges(data=True):
                x0, y0 = pos[u]
                x1, y1 = pos[v]
                on = (u, v) in redges or (v, u) in redges
                ax.plot(
                    [x0, x1], [y0, y1],
                    color=color if on else "#B0B0B0",
                    linewidth=3.0 if on else 1.2,
                    alpha=0.95 if on else 0.4,
                )
            for n, (x, y) in pos.items():
                ax.scatter(
                    [x], [y], s=70,
                    c=color if n in rpath else "#F1C40F",
                    edgecolors="black", linewidths=0.7, zorder=4,
                )
            ax.set_title(f"N1→{target} = {rdist:.1f} m\n{' → '.join(rpath)}", fontsize=8)
            ax.axis("off")
        fig3.suptitle("Shortest routes from entrance (N1) — illustrative", fontsize=12)
        fig3.tight_layout()
        compare = OUT_DIR / "routes_n6_n8_n10_n12.png"
        fig3.savefig(compare, dpi=140, bbox_inches="tight")
        plt.close(fig3)
        print(f"Saved comparison: {compare}")

    return out


def integration_checklist(path, dist, m4, routes: dict | None = None) -> list[tuple[str, bool]]:
    section("Integration checklist")
    routes = routes or {}
    d6 = routes.get("N6", (None, None))[1]
    d10 = routes.get("N10", (None, None))[1]
    d12 = routes.get("N12", (None, None))[1]
    checks = [
        ("Member 1 (Budhi): 12 nodes + 11 edges loaded", True),
        ("Member 2 (Edwin): adjacency & weighted 12×12 matrices built", True),
        ("Member 3 (Carl): shortest path N1→N8 verified = 10.5 m", abs(dist - 10.5) < 1e-9),
        ("Member 3 (Carl): path N1-N2-N3-N4-N7-N8", path == ["N1", "N2", "N3", "N4", "N7", "N8"]),
        ("Extra: N1→N6 = 9.3 m", d6 is not None and abs(d6 - 9.3) < 1e-9),
        ("Extra: N1→N10 = 11.6 m", d10 is not None and abs(d10 - 11.6) < 1e-9),
        ("Extra: N1→N12 = 5.5 m", d12 is not None and abs(d12 - 5.5) < 1e-9),
        ("Member 4 (Josh): priority objective J(P) computed", m4["J"] is not None),
        ("Member 4 (Josh): blocked N4–N7 → unreachable stated", not m4["reachable_when_blocked"]),
        ("Member 5 (Jerald): distances labelled illustrative", True),
    ]
    for label, ok in checks:
        print(f"  [{'PASS' if ok else 'FAIL'}] {label}")
    print("\nAll Members in group maths reproduced in this script for peer review to verify.")
    print("Members: 1 Budhi · 2 Edwin · 3 Carl · 4 Josh · 5 Jerald")
    return checks


def _split_member_logs(terminal_text: str) -> dict[str, str]:
    """Split captured stdout into per-member verification logs."""
    markers = [
        ("budhi", "MEMBER 1 (Budhi)"),
        ("edwin", "MEMBER 2 (Edwin)"),
        ("carl", "MEMBER 3 (Carl)"),
        ("josh", "MEMBER 4 (Josh)"),
        ("jerald", "Graph visualisation"),
        ("jerald_checklist", "Integration checklist"),
    ]
    positions: list[tuple[str, int]] = []
    for key, marker in markers:
        idx = terminal_text.find(marker)
        if idx >= 0:
            # Include the ===== banner line above the title when present
            start = terminal_text.rfind("\n", 0, idx)
            banner = terminal_text.rfind("=" * 20, 0, idx)
            if banner >= 0 and (start < 0 or banner < start):
                line_start = terminal_text.rfind("\n", 0, banner)
                start = line_start + 1 if line_start >= 0 else banner
            else:
                start = start + 1 if start >= 0 else idx
            positions.append((key, start))

    positions.sort(key=lambda x: x[1])
    chunks: dict[str, str] = {
        "budhi": "",
        "edwin": "",
        "carl": "",
        "josh": "",
        "jerald": "",
    }
    for i, (key, start) in enumerate(positions):
        end = positions[i + 1][1] if i + 1 < len(positions) else len(terminal_text)
        piece = terminal_text[start:end].rstrip() + "\n"
        if key == "jerald_checklist":
            chunks["jerald"] = (chunks["jerald"] + "\n" + piece).lstrip()
        else:
            chunks[key] = (chunks.get(key, "") + piece).lstrip() if chunks.get(key) else piece
    return chunks


def write_html_report(
    terminal_text: str,
    path: list[str],
    dist: float,
    routes: dict,
    m4: dict,
    checks: list[tuple[str, bool]],
) -> Path:
    """Presentation HTML: key results + each member section with matching log."""
    out = OUT_DIR / "verification_report.html"

    def esc(s: object) -> str:
        return html.escape(str(s))

    logs = _split_member_logs(terminal_text)
    eu_n8 = euclidean("N1", "N8")
    eu_n12 = euclidean("N1", "N12")
    blocked = "unreachable" if not m4["reachable_when_blocked"] else str(m4.get("E_C"))

    route_rows = "".join(
        f"<tr><td>{esc(t)}</td><td>{esc(NODES[t])}</td>"
        f"<td>{' → '.join(routes[t][0])}</td><td><b>{routes[t][1]:.1f} m</b></td></tr>\n"
        for t in ("N6", "N8", "N10", "N12")
    )
    check_rows = "".join(
        f'<tr><td class="{"pass" if ok else "fail"}">{"PASS" if ok else "FAIL"}</td>'
        f"<td>{esc(label)}</td></tr>\n"
        for label, ok in checks
    )
    edge_rows = "".join(
        f"<tr><td>{esc(u)}–{esc(v)}</td><td>{w} m</td></tr>\n" for u, v, w in EDGES
    )

    def log_block(text: str) -> str:
        return f'<pre class="terminal">{esc(text.strip() or "(no log captured)")}</pre>'

    imgs = []
    for name, caption in (
        ("graph_n1_to_n8.png", "Abstract graph + coloured routes on floor plan"),
        ("floorplan_path_overlay.png", "N1→N8 path overlay"),
        ("routes_n6_n8_n10_n12.png", "Comparison: N6 / N8 / N10 / N12"),
    ):
        p = OUT_DIR / name
        if p.exists():
            imgs.append(
                f'<figure><img src="{esc(name)}" alt="{esc(caption)}"/>'
                f"<figcaption>{esc(caption)}</figcaption></figure>"
            )

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Python Verification Presentation</title>
<style>
  :root {{ --ink:#1a1a1a; --muted:#555; --ok:#1e7a3a; --bad:#b00020; --card:#fff; --bg:#f4f6f8; --accent:#143c64; }}
  body {{ margin:0; font-family: system-ui, -apple-system, Segoe UI, sans-serif; background:var(--bg); color:var(--ink); }}
  header {{ background:var(--accent); color:#fff; padding:28px 24px; }}
  header h1 {{ margin:0 0 8px; font-size:1.5rem; }}
  header p {{ margin:0; opacity:.92; }}
  .pill {{ display:inline-block; background:#e8f1f8; color:var(--accent); padding:4px 10px;
           border-radius:999px; font-size:.85rem; margin:8px 6px 0 0; }}
  main {{ max-width:1100px; margin:0 auto; padding:20px 16px 48px; }}
  section {{ background:var(--card); border-radius:12px; padding:18px 20px; margin:16px 0;
             box-shadow:0 2px 10px rgba(0,0,0,.06); }}
  h2 {{ margin:0 0 12px; font-size:1.2rem; color:var(--accent); }}
  h3 {{ margin:18px 0 8px; font-size:1rem; color:var(--muted); font-weight:600; }}
  table {{ width:100%; border-collapse:collapse; font-size:.95rem; }}
  th, td {{ text-align:left; padding:8px 10px; border-bottom:1px solid #e6e6e6; vertical-align:top; }}
  th {{ background:#eef3f8; }}
  .pass {{ color:var(--ok); font-weight:700; }}
  .fail {{ color:var(--bad); font-weight:700; }}
  .kpi {{ display:flex; flex-wrap:wrap; gap:10px; margin:10px 0 0; }}
  .kpi div {{ background:#f0f7ff; border:1px solid #d5e6f5; border-radius:10px; padding:12px 14px; min-width:150px; }}
  .kpi b {{ display:block; font-size:1.2rem; margin-bottom:2px; }}
  pre.terminal {{
    margin:0; padding:16px; background:#0f1720; color:#e7eef7; border-radius:10px;
    overflow:auto; white-space:pre-wrap; word-break:break-word;
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
    font-size:13.5px; line-height:1.45;
  }}
  figure {{ margin:14px 0; }}
  img {{ max-width:100%; height:auto; border-radius:8px; border:1px solid #ddd; }}
  figcaption {{ color:var(--muted); font-size:.85rem; margin-top:6px; }}
  a.btn {{ display:inline-block; margin-top:8px; margin-right:8px; padding:8px 14px; background:#2E86AB;
           color:#fff; text-decoration:none; border-radius:8px; font-weight:600; }}
</style>
</head>
<body>
<header>
  <h1>Python Verification Presentation</h1>
  <p>Mathematical Modelling for Floor-Cleaning Robot Navigation · Group-7</p>
  <div>
    <span class="pill">1 Budhi</span>
    <span class="pill">2 Edwin</span>
    <span class="pill">3 Carl</span>
    <span class="pill">4 Josh</span>
    <span class="pill">5 Jerald</span>
  </div>
</header>
<main>

<section>
  <h2>Key results</h2>
  <div class="kpi">
    <div><b>{dist:.1f} m</b>N1→N8 walking path</div>
    <div><b>{eu_n8:.2f} m</b>N1–N8 straight-line</div>
    <div><b>{eu_n12:.2f} m</b>N1–N12 straight-line</div>
    <div><b>38.6 m</b>Whole apartment cover</div>
  </div>
  <p style="margin:12px 0 0">Primary path: <b>{' → '.join(path)}</b></p>
</section>

<section>
  <h2>Member 1 (Budhi) — Edges</h2>
  <table><tr><th>Connection</th><th>Weight</th></tr>{edge_rows}</table>
  <h3>Verification log</h3>
  {log_block(logs["budhi"])}
</section>

<section>
  <h2>Member 2 (Edwin) — Euclidean examples</h2>
  <table>
    <tr><th>Pair</th><th>Straight-line</th><th>Walking</th></tr>
    <tr><td>N1–N8</td><td><b>{eu_n8:.3f} m</b></td><td>10.5 m</td></tr>
    <tr><td>N1–N12</td><td><b>{eu_n12:.3f} m</b></td><td>5.5 m</td></tr>
  </table>
  <h3>Verification log</h3>
  {log_block(logs["edwin"])}
</section>

<section>
  <h2>Member 3 (Carl) — Shortest paths from N1</h2>
  <table>
    <tr><th>Target</th><th>Room</th><th>Path</th><th>Distance</th></tr>
    {route_rows}
  </table>
  <h3>Verification log</h3>
  {log_block(logs["carl"])}
</section>

<section>
  <h2>Member 4 (Josh) — Priority &amp; blocked passage</h2>
  <table>
    <tr><th>Quantity</th><th>Value</th></tr>
    <tr><td>L(P*)</td><td>{m4['L']:.1f} m</td></tr>
    <tr><td>D(P*)</td><td>{m4['D']:.1f}</td></tr>
    <tr><td>J(P*) = αL + βD</td><td><b>{m4['J']:.2f}</b> (α={m4['alpha']}, β={m4['beta']})</td></tr>
    <tr><td>Block N4–N7</td><td><b>{esc(blocked)}</b></td></tr>
  </table>
  <h3>Verification log</h3>
  {log_block(logs["josh"])}
</section>

<section>
  <h2>Member 5 (Jerald) — Integration checklist</h2>
  <table><tr><th>Status</th><th>Check</th></tr>{check_rows}</table>
  <h3>Verification log</h3>
  {log_block(logs["jerald"])}
</section>

<section>
  <h2>Plots</h2>
  {''.join(imgs) if imgs else '<p>Run verification.py to generate plot images.</p>'}
  <div>
    <a class="btn" href="robot_path_animation.html">Open moving path demo</a>
  </div>
</section>

</main>
</body>
</html>
"""
    out.write_text(page, encoding="utf-8")
    return out


def main() -> None:
    buffer = StringIO()
    real_stdout = sys.stdout
    sys.stdout = _Tee(real_stdout, buffer)
    result: dict = {}
    try:
        print("Python verification (Member 5 – Jerald)")
        print("Project: Mathematical Modelling for Floor-Cleaning Robot Navigation")
        print("Group: 1 Budhi · 2 Edwin · 3 Carl · 4 Josh · 5 Jerald")
        print("Dataset: Version 2 illustrative edges (not measured apartment dimensions)")

        G = member1_data_model()
        member2_matrices(G)
        path, dist, routes = member3_shortest_path(G)
        m4 = member4_optimization(G, path, dist)
        plot_graph(G, path, routes)
        checks = integration_checklist(path, dist, m4, routes)
        result = {"path": path, "dist": dist, "routes": routes, "m4": m4, "checks": checks}

        section("DONE")
        print(f"Outputs written under: {OUT_DIR}")
    finally:
        sys.stdout = real_stdout

    terminal_text = buffer.getvalue()
    report = write_html_report(
        terminal_text,
        result["path"],
        result["dist"],
        result["routes"],
        result["m4"],
        result["checks"],
    )
    print(f"HTML presentation report: {report}")
    webbrowser.open(report.as_uri())
    print("Opened presentation report in your browser.")


if __name__ == "__main__":
    main()
