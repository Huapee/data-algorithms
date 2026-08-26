"""
Graph Algorithms — Data Structures & Algorithms
===============================================

Runnable companion to graph_algorithms.html. Part 10 (Algorithms 04).

    python3 graph_algorithms.py

Part 06 built the graph and walked it: DFS, BFS, Dijkstra, topological sort,
union-find. This is what gets built ON those walks -- the algorithms part 06
named in passing and then moved past.

Reuses the Graph and UnionFind classes from graph.py, so run it from the
same directory.
"""

import heapq
import math
from collections import defaultdict, deque
from typing import Any, Dict, List, Optional, Set, Tuple

from graph import Graph, UnionFind, dijkstra


# ---------------------------------------------------------------------------
# 1. DFS has structure: discovery/finish times and edge types
# ---------------------------------------------------------------------------

def dfs_times(graph: Graph) -> Tuple[Dict[Any, int], Dict[Any, int], Dict[Tuple, str]]:
    """Timestamp every vertex on the way IN and on the way OUT.

    Those two numbers turn DFS from "a way to visit everything" into a
    structural analysis. Every edge falls into exactly one of four classes,
    and each class means something:

        tree     -- first time we reached that vertex
        back     -- points to an ancestor still on the stack => A CYCLE
        forward  -- points to an already-finished descendant
        cross    -- points into a different, already-finished branch

    Cycle detection, topological sort and strongly connected components are
    all just readings of this classification.
    """
    clock = [0]
    discovered: Dict[Any, int] = {}
    finished: Dict[Any, int] = {}
    edge_type: Dict[Tuple, str] = {}

    def visit(u: Any) -> None:
        clock[0] += 1
        discovered[u] = clock[0]
        for v, _ in sorted(graph.neighbours(u)):
            if v not in discovered:
                edge_type[(u, v)] = "tree"
                visit(v)
            elif v not in finished:
                edge_type[(u, v)] = "back"        # ancestor still open -> cycle
            elif discovered[u] < discovered[v]:
                edge_type[(u, v)] = "forward"
            else:
                edge_type[(u, v)] = "cross"
        clock[0] += 1
        finished[u] = clock[0]

    for vertex in graph.vertices:
        if vertex not in discovered:
            visit(vertex)
    return discovered, finished, edge_type


def topological_sort_dfs(graph: Graph) -> Optional[List[Any]]:
    """Topological order by DFS finish times, reversed.

    Part 06 used Kahn's algorithm (repeatedly take a vertex with no remaining
    prerequisites). This is the other standard method: a vertex finishes only
    after everything reachable from it has finished, so reverse finish order
    IS a valid topological order. Returns None if a back edge exists.
    """
    _, finished, edge_type = dfs_times(graph)
    if "back" in edge_type.values():
        return None                               # a cycle: no order exists
    return sorted(graph.vertices, key=lambda v: -finished[v])


# ---------------------------------------------------------------------------
# 2. Strongly connected components — Tarjan
# ---------------------------------------------------------------------------

def tarjan_scc(graph: Graph) -> List[List[Any]]:
    """Maximal groups where every vertex can reach every other. O(V + E).

    In a DIRECTED graph, "connected" splits in two: weakly connected (ignore
    direction) and strongly connected (respect it). An SCC is a set of
    vertices that can all reach each other -- a cycle, or several cycles
    fused together.

    Tarjan tracks, for each vertex, the OLDEST vertex reachable from its
    subtree via at most one back edge (`low`). When a vertex's low equals its
    own index, it is the root of an SCC and everything above it on the stack
    belongs to that component. One DFS pass, no second graph needed.
    """
    index_of: Dict[Any, int] = {}
    low: Dict[Any, int] = {}
    on_stack: Set[Any] = set()
    stack: List[Any] = []
    counter = [0]
    components: List[List[Any]] = []

    def visit(u: Any) -> None:
        index_of[u] = low[u] = counter[0]
        counter[0] += 1
        stack.append(u)
        on_stack.add(u)

        for v, _ in sorted(graph.neighbours(u)):
            if v not in index_of:
                visit(v)
                low[u] = min(low[u], low[v])          # inherit from the subtree
            elif v in on_stack:
                low[u] = min(low[u], index_of[v])     # a back edge into our SCC

        if low[u] == index_of[u]:                     # u is an SCC root
            component = []
            while True:
                w = stack.pop()
                on_stack.discard(w)
                component.append(w)
                if w == u:
                    break
            components.append(sorted(component))

    for vertex in graph.vertices:
        if vertex not in index_of:
            visit(vertex)
    return sorted(components)


def condensation(graph: Graph, components: List[List[Any]]) -> List[Tuple[int, int]]:
    """Collapse each SCC to a single node. The result is ALWAYS a DAG.

    That is the point of finding SCCs: any directed graph becomes acyclic
    once its cycles are contracted, so everything that needs a DAG
    (topological sort, DP over the graph) becomes available.
    """
    owner = {v: i for i, comp in enumerate(components) for v in comp}
    edges = set()
    for u in graph.vertices:
        for v, _ in graph.neighbours(u):
            if owner[u] != owner[v]:
                edges.add((owner[u], owner[v]))
    return sorted(edges)


# ---------------------------------------------------------------------------
# 3. Bellman-Ford — where Dijkstra gives up
# ---------------------------------------------------------------------------

def bellman_ford(graph: Graph, start: Any) -> Tuple[Optional[Dict[Any, float]],
                                                    Dict[Any, Any], bool]:
    """Shortest paths WITH negative weights. O(V * E).

    Dijkstra assumes an edge can only make a path more expensive, so once a
    vertex is settled its distance is final. A negative edge breaks that.

    Bellman-Ford makes no such assumption: it just relaxes EVERY edge, V-1
    times. Any shortest path has at most V-1 edges, and after pass k every
    path of k edges is correct -- so V-1 passes settles everything.

    One extra pass then detects negative cycles: if anything still improves,
    a cycle exists that gets cheaper the more you go round it, and "shortest
    path" has no meaning.
    """
    distance = {v: math.inf for v in graph.vertices}
    parent: Dict[Any, Any] = {start: None}
    distance[start] = 0

    edges = [(u, v, w) for u in graph.vertices for v, w in graph.neighbours(u)]

    for _ in range(len(graph.vertices) - 1):
        changed = False
        for u, v, w in edges:
            if distance[u] + w < distance[v]:
                distance[v] = distance[u] + w
                parent[v] = u
                changed = True
        if not changed:
            break                                     # early exit: settled

    for u, v, w in edges:                             # the detection pass
        if distance[u] + w < distance[v]:
            return None, parent, True                 # negative cycle

    return distance, parent, False


# ---------------------------------------------------------------------------
# 4. Floyd-Warshall — every pair at once
# ---------------------------------------------------------------------------

def floyd_warshall(graph: Graph) -> Tuple[List[Any], List[List[float]]]:
    """Shortest path between EVERY pair of vertices. O(V^3), O(V^2) memory.

    Three nested loops, and the outer one is the clever part: after
    considering k as an intermediate, dist[i][j] is the best route using only
    {0..k} as waypoints. Grow k to V and you have considered every route.

    Beats running Dijkstra V times when the graph is dense, and it handles
    negative edges (though not negative cycles).
    """
    order = graph.vertices
    index = {v: i for i, v in enumerate(order)}
    n = len(order)

    dist = [[math.inf] * n for _ in range(n)]
    for i in range(n):
        dist[i][i] = 0
    for u in order:
        for v, w in graph.neighbours(u):
            dist[index[u]][index[v]] = min(dist[index[u]][index[v]], w)

    for k in range(n):                                # allowed waypoint
        for i in range(n):
            for j in range(n):
                if dist[i][k] + dist[k][j] < dist[i][j]:
                    dist[i][j] = dist[i][k] + dist[k][j]
    return order, dist


# ---------------------------------------------------------------------------
# 5. A* — Dijkstra, aimed
# ---------------------------------------------------------------------------

Cell = Tuple[int, int]


def neighbours_4(cell: Cell, grid: List[str]) -> List[Cell]:
    r, c = cell
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and grid[nr][nc] != "#":
            yield (nr, nc)


def manhattan(a: Cell, b: Cell) -> int:
    """The heuristic: straight-line distance ignoring walls.

    It must never OVERESTIMATE (be "admissible"). Ignoring walls can only
    make the estimate too small, never too large, so this is safe -- and an
    admissible heuristic is exactly what guarantees A* finds the true optimum.
    """
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def dijkstra_grid(grid: List[str], start: Cell, goal: Cell) -> Tuple[int, int, List[Cell]]:
    """Plain Dijkstra on a grid. Expands outward evenly in all directions."""
    dist = {start: 0}
    parent: Dict[Cell, Optional[Cell]] = {start: None}
    heap = [(0, start)]
    settled: Set[Cell] = set()
    expanded = 0

    while heap:
        cost, cell = heapq.heappop(heap)
        if cell in settled:
            continue
        settled.add(cell)
        expanded += 1
        if cell == goal:
            break
        for nxt in neighbours_4(cell, grid):
            if nxt in settled:
                continue
            if cost + 1 < dist.get(nxt, math.inf):
                dist[nxt] = cost + 1
                parent[nxt] = cell
                heapq.heappush(heap, (cost + 1, nxt))

    return dist.get(goal, -1), expanded, _rebuild(parent, goal)


def a_star(grid: List[str], start: Cell, goal: Cell) -> Tuple[int, int, List[Cell]]:
    """Dijkstra with the priority changed from `cost` to `cost + estimate`.

    That single change makes the search LEAN toward the goal instead of
    spreading evenly. Identical answer, far fewer vertices examined.
    """
    g = {start: 0}
    parent: Dict[Cell, Optional[Cell]] = {start: None}
    heap = [(manhattan(start, goal), 0, start)]
    settled: Set[Cell] = set()
    expanded = 0

    while heap:
        _, cost, cell = heapq.heappop(heap)
        if cell in settled:
            continue
        settled.add(cell)
        expanded += 1
        if cell == goal:
            break
        for nxt in neighbours_4(cell, grid):
            if nxt in settled:
                continue
            if cost + 1 < g.get(nxt, math.inf):
                g[nxt] = cost + 1
                parent[nxt] = cell
                heapq.heappush(heap, (cost + 1 + manhattan(nxt, goal), cost + 1, nxt))

    return g.get(goal, -1), expanded, _rebuild(parent, goal)


def _rebuild(parent: Dict[Cell, Optional[Cell]], goal: Cell) -> List[Cell]:
    if goal not in parent:
        return []
    path = [goal]
    while parent[path[-1]] is not None:
        path.append(parent[path[-1]])
    return path[::-1]


# ---------------------------------------------------------------------------
# 6. Minimum spanning trees
# ---------------------------------------------------------------------------

def kruskal(graph: Graph) -> Tuple[List[Tuple[Any, Any, float]], float]:
    """Cheapest set of edges connecting everything, with no cycles. O(E log E).

    Sort all edges by weight, then take each one whose endpoints are not
    already connected. Union-find (part 06) answers "already connected?" in
    effectively O(1) -- and union() returning False IS the cycle test.

    Greedy, and provably optimal: at every step the cheapest edge crossing
    some cut must belong to the MST.
    """
    edges = sorted({(w, min(u, v), max(u, v))
                    for u in graph.vertices
                    for v, w in graph.neighbours(u)})
    uf = UnionFind(graph.vertices)
    chosen: List[Tuple[Any, Any, float]] = []
    total = 0.0

    for weight, u, v in edges:
        if uf.union(u, v):                            # False => would make a cycle
            chosen.append((u, v, weight))
            total += weight
    return chosen, total


def prim(graph: Graph, start: Optional[Any] = None) -> Tuple[List[Tuple[Any, Any, float]], float]:
    """The same MST, grown from one vertex outward. O(E log V).

    Kruskal sorts globally and joins forests. Prim keeps ONE growing tree and
    repeatedly takes the cheapest edge leaving it -- which is a priority
    queue, so this is Dijkstra's shape with `weight` instead of `cost + weight`.
    """
    start = start or graph.vertices[0]
    inside = {start}
    heap = [(w, start, v) for v, w in graph.neighbours(start)]
    heapq.heapify(heap)
    chosen: List[Tuple[Any, Any, float]] = []
    total = 0.0

    while heap and len(inside) < len(graph.vertices):
        weight, u, v = heapq.heappop(heap)
        if v in inside:
            continue                                  # stale entry
        inside.add(v)
        chosen.append((u, v, weight))
        total += weight
        for nxt, w in graph.neighbours(v):
            if nxt not in inside:
                heapq.heappush(heap, (w, v, nxt))
    return chosen, total


# ---------------------------------------------------------------------------
# 7. Colouring, and grids as graphs
# ---------------------------------------------------------------------------

def is_bipartite(graph: Graph) -> Tuple[bool, Optional[Dict[Any, int]]]:
    """Can the vertices be 2-coloured so no edge joins same-coloured ends?

    BFS, colouring each neighbour the opposite of the current vertex. A
    conflict means an ODD-length cycle exists, which is exactly the condition
    for non-bipartiteness.

    Used for: matching problems, conflict scheduling, and testing whether a
    'these two can't be together' constraint set is satisfiable with 2 groups.
    """
    colour: Dict[Any, int] = {}
    for start in graph.vertices:
        if start in colour:
            continue
        colour[start] = 0
        frontier = deque([start])
        while frontier:
            u = frontier.popleft()
            for v, _ in graph.neighbours(u):
                if v not in colour:
                    colour[v] = 1 - colour[u]
                    frontier.append(v)
                elif colour[v] == colour[u]:
                    return False, None
    return True, colour


def flood_fill(grid: List[List[str]], start: Cell, fill: str) -> int:
    """The paint-bucket tool. BFS on an implicit graph.

    Nothing is ever built: cells are vertices, adjacency is the edge rule,
    and it is computed on demand. Most grid problems work this way -- the
    graph exists conceptually and is never materialised.
    """
    rows, cols = len(grid), len(grid[0])
    original = grid[start[0]][start[1]]
    if original == fill:
        return 0
    filled = 0
    frontier = deque([start])
    grid[start[0]][start[1]] = fill
    while frontier:
        r, c = frontier.popleft()
        filled += 1
        for nr, nc in ((r-1, c), (r+1, c), (r, c-1), (r, c+1)):
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == original:
                grid[nr][nc] = fill
                frontier.append((nr, nc))
    return filled


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

MAZE = [
    "S...........",
    "...####.....",
    "...#........",
    "...#...####.",
    "...#...#....",
    ".......#....",
    "####...#....",
    "....##.#....",
    "....#..#....",
    "....#..#....",
    "....#.......",
    "...........G",
]


def _demo() -> None:
    line = "-" * 70

    # ---- a small directed graph reused across several sections -------------
    dag = Graph(directed=True)
    for u, v in [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d"), ("d", "e")]:
        dag.add_edge(u, v)

    cyclic = Graph(directed=True)
    for u, v in [("a", "b"), ("b", "c"), ("c", "a"),      # SCC 1
                 ("b", "d"), ("d", "e"), ("e", "f"), ("f", "d"),  # SCC 2
                 ("c", "g")]:
        cyclic.add_edge(u, v)

    print(line)
    print("1. DFS HAS STRUCTURE — times and edge types")
    print(line)
    discovered, finished, edges = dfs_times(cyclic)
    print("  vertex  discovered  finished")
    for v in cyclic.vertices:
        print(f"    {v}     {discovered[v]:>6}    {finished[v]:>6}")
    print("\n  edge classification:")
    for (u, v), kind in sorted(edges.items()):
        mark = "   <- A CYCLE" if kind == "back" else ""
        print(f"    {u} -> {v}   {kind}{mark}")
    print("\n  A BACK edge points to a vertex still open on the stack — an")
    print("  ancestor. That is the definition of a cycle, detected for free.\n")

    print(line)
    print("2. TOPOLOGICAL SORT, THE DFS WAY")
    print(line)
    print("  DAG:  a->b  a->c  b->d  c->d  d->e")
    print(f"  by reversed finish times: {topological_sort_dfs(dag)}")
    print(f"  on the cyclic graph:      {topological_sort_dfs(cyclic)}")
    print("  None — a back edge exists, so no ordering can exist.")
    print("  Part 06 used Kahn's algorithm; both are O(V+E) and both are")
    print("  standard. Kahn's is easier to reason about; this one is a")
    print("  by-product of a DFS you may already be doing.\n")

    print(line)
    print("3. STRONGLY CONNECTED COMPONENTS")
    print(line)
    print("  edges: a->b b->c c->a   b->d d->e e->f f->d   c->g")
    comps = tarjan_scc(cyclic)
    for i, comp in enumerate(comps):
        note = "  <- mutually reachable" if len(comp) > 1 else ""
        print(f"    component {i}: {comp}{note}")
    print(f"\n  condensation (SCCs collapsed to single nodes): {condensation(cyclic, comps)}")
    print("  Contracting every SCC ALWAYS yields a DAG — which is the point.")
    print("  Any directed graph becomes acyclic once its cycles are collapsed,")
    print("  so topological sort and DAG dynamic programming become available.\n")

    print(line)
    print("4. NEGATIVE WEIGHTS: WHERE DIJKSTRA IS WRONG")
    print(line)
    neg = Graph(directed=True)
    neg.add_edge("A", "B", 1)
    neg.add_edge("A", "C", 2)
    neg.add_edge("C", "B", -2)
    print("  A->B = 1    A->C = 2    C->B = -2")
    d_dist, _ = dijkstra(neg, "A")
    b_dist, _, neg_cycle = bellman_ford(neg, "A")
    print(f"  Dijkstra says     dist(B) = {d_dist['B']}")
    print(f"  Bellman-Ford says dist(B) = {b_dist['B']}   <- correct: A->C->B = 2-2 = 0")
    print("\n  Dijkstra SETTLED B at 1 before ever looking at C, and never")
    print("  revisits a settled vertex. It does not error — it returns a")
    print("  confident wrong answer, which is the dangerous failure mode.\n")

    loop = Graph(directed=True)
    loop.add_edge("A", "B", 1)
    loop.add_edge("B", "C", -3)
    loop.add_edge("C", "A", 1)
    _, _, has_neg = bellman_ford(loop, "A")
    print("  A->B = 1   B->C = -3   C->A = 1   (loop weight = -1)")
    print(f"  negative cycle detected: {has_neg}")
    print("  Going round again always costs less, so no shortest path exists.")
    print("  The V-th relaxation pass still improving is the proof.\n")

    print(line)
    print("5. ALL PAIRS: FLOYD-WARSHALL")
    print(line)
    small = Graph(directed=True)
    for u, v, w in [("A", "B", 3), ("A", "C", 8), ("B", "C", 2),
                    ("B", "D", 5), ("C", "D", 1), ("D", "A", 2)]:
        small.add_edge(u, v, w)
    order, dist = floyd_warshall(small)
    print("  A->B 3   A->C 8   B->C 2   B->D 5   C->D 1   D->A 2\n")
    print("       " + "  ".join(f"{v:>3}" for v in order))
    for name, row in zip(order, dist):
        cells = "  ".join(f"{'inf' if c == math.inf else int(c):>3}" for c in row)
        print(f"    {name}  {cells}")
    print(f"\n  A->D is {int(dist[0][3])}, not 8+1=9: the route A->B->C->D costs 3+2+1.")
    print("  Three nested loops fill in every pair. O(V^3) — worth it when the")
    print("  graph is dense or you need all pairs anyway.\n")

    print(line)
    print("6. A* — DIJKSTRA, AIMED")
    print(line)
    start, goal = (0, 0), (11, 11)
    d_cost, d_expanded, d_path = dijkstra_grid(MAZE, start, goal)
    a_cost, a_expanded, a_path = a_star(MAZE, start, goal)
    for row in MAZE:
        print("    " + row)
    print(f"\n  Dijkstra   cost {d_cost:>3}   expanded {d_expanded:>4} cells")
    print(f"  A*         cost {a_cost:>3}   expanded {a_expanded:>4} cells")
    print(f"  Same optimal cost, {(1 - a_expanded/d_expanded)*100:.0f}% fewer cells examined.")
    print("\n  The only change: the heap is keyed on cost + estimated_remaining")
    print("  instead of cost alone. Dijkstra spreads evenly in all directions;")
    print("  A* leans toward the goal. With a heuristic of 0, A* IS Dijkstra.\n")

    print(line)
    print("7. MINIMUM SPANNING TREE")
    print(line)
    net = Graph(directed=False)
    for u, v, w in [("A", "B", 4), ("A", "C", 2), ("B", "C", 1), ("B", "D", 5),
                    ("C", "D", 8), ("C", "E", 10), ("D", "E", 2), ("D", "F", 6),
                    ("E", "F", 3)]:
        net.add_edge(u, v, w)
    k_edges, k_total = kruskal(net)
    p_edges, p_total = prim(net, "A")
    print("  part 06's road map, now asking: cheapest wiring that connects all 6?\n")
    print(f"  Kruskal  {[(u, v, int(w)) for u, v, w in k_edges]}")
    print(f"           total {int(k_total)}")
    print(f"  Prim     {[(u, v, int(w)) for u, v, w in p_edges]}")
    print(f"           total {int(p_total)}")
    print(f"  same total: {k_total == p_total}   (different edge order, same cost)")
    print(f"  {len(k_edges)} edges for {len(net.vertices)} vertices — always V-1, never a cycle.\n")

    print(line)
    print("8. 2-COLOURING AND GRIDS")
    print(line)
    even = Graph()
    for u, v in [("a", "b"), ("b", "c"), ("c", "d"), ("d", "a")]:
        even.add_edge(u, v)
    odd = Graph()
    for u, v in [("a", "b"), ("b", "c"), ("c", "a")]:
        odd.add_edge(u, v)
    ok, colours = is_bipartite(even)
    print(f"  4-cycle a-b-c-d-a  bipartite: {ok}   {colours}")
    ok2, _ = is_bipartite(odd)
    print(f"  3-cycle a-b-c-a    bipartite: {ok2}   <- odd cycle, impossible\n")

    canvas = [list(row) for row in ["..##...", "..##...", "....##.", ".##..#.", ".##..#."]]
    print("  flood fill from (0,0):")
    for row in canvas:
        print("    " + "".join(row))
    filled = flood_fill(canvas, (0, 0), "*")
    print(f"\n  filled {filled} cells:")
    for row in canvas:
        print("    " + "".join(row))
    print("\n  No graph object was ever built. Cells are vertices and adjacency")
    print("  is a rule computed on demand — how most grid problems work.")


if __name__ == "__main__":
    _demo()
