"""
Graphs — Data Structures & Algorithms
=====================================

Runnable companion to graph.html. Part 06, and the last of the core
structures: arrays.py, linked_list.py, stack_queue.py, hash_table.py,
tree.py, graph.py.

    python3 graph.py

A tree forbids cycles and gives every node exactly one parent. Drop both
rules and you have a graph -- able to model anything with relationships,
at one price: a path can loop, so every algorithm here needs a `visited`
set or it runs forever.
"""

import heapq
from collections import defaultdict, deque
from typing import Any, Dict, Iterator, List, Optional, Set, Tuple


# ---------------------------------------------------------------------------
# 1. Representation — an adjacency list is a dict of lists
# ---------------------------------------------------------------------------

class Graph:
    """Adjacency list: vertex -> its neighbours.

    Part 04's hash table doing the heavy lifting. Looking up a vertex's
    neighbours is O(1); the list itself is only as long as that vertex's
    degree. For the sparse graphs that occur in real life -- road networks,
    social graphs, dependency trees -- this is the right shape.
    """

    def __init__(self, directed: bool = False) -> None:
        self.directed = directed
        self._adj: Dict[Any, List[Tuple[Any, float]]] = defaultdict(list)

    # -- building -----------------------------------------------------------

    def add_vertex(self, v: Any) -> None:
        self._adj[v]                                  # defaultdict creates it

    def add_edge(self, u: Any, v: Any, weight: float = 1) -> None:
        """O(1). In an UNDIRECTED graph the edge is stored twice, once each way.

        Forgetting the second line is the most common graph bug there is:
        the graph looks right and half the paths silently vanish.
        """
        self._adj[u].append((v, weight))
        if not self.directed:
            self._adj[v].append((u, weight))
        else:
            self._adj[v]                              # ensure v exists

    # -- inspection ---------------------------------------------------------

    @property
    def vertices(self) -> List[Any]:
        return sorted(self._adj)

    def neighbours(self, v: Any) -> List[Tuple[Any, float]]:
        """O(1) lookup, then you iterate however many there are."""
        return self._adj[v]

    def degree(self, v: Any) -> int:
        return len(self._adj[v])

    def edge_count(self) -> int:
        total = sum(len(n) for n in self._adj.values())
        return total if self.directed else total // 2

    def to_matrix(self) -> Tuple[List[Any], List[List[float]]]:
        """The other representation: V x V grid, 0 where there is no edge.

        O(1) to ask "is there an edge u->v", but O(V^2) memory whether the
        graph is dense or nearly empty. Good for dense graphs, wasteful
        otherwise -- and most real graphs are sparse.
        """
        order = self.vertices
        index = {v: i for i, v in enumerate(order)}
        size = len(order)
        matrix = [[0] * size for _ in range(size)]
        for u in order:
            for v, weight in self._adj[u]:
                matrix[index[u]][index[v]] = weight
        return order, matrix

    def __repr__(self) -> str:
        kind = "directed" if self.directed else "undirected"
        return f"Graph({kind}, {len(self._adj)} vertices, {self.edge_count()} edges)"


# ---------------------------------------------------------------------------
# 2. Traversal — the same two algorithms, now needing `visited`
# ---------------------------------------------------------------------------

def dfs(graph: Graph, start: Any) -> List[Any]:
    """Depth first with an explicit STACK. O(V + E).

    Identical to part 03's tree DFS except for one addition: `visited`.
    A tree cannot loop back on itself, so it never needed one. A graph can,
    so without this set the function never terminates.
    """
    visited: Set[Any] = {start}
    order, frontier = [], [start]
    while frontier:
        vertex = frontier.pop()                       # newest out -> depth first
        order.append(vertex)
        for neighbour, _ in sorted(graph.neighbours(vertex), reverse=True):
            if neighbour not in visited:
                visited.add(neighbour)                # mark on PUSH, not on pop
                frontier.append(neighbour)
    return order


def dfs_recursive(graph: Graph, start: Any,
                  visited: Optional[Set[Any]] = None) -> List[Any]:
    """The same walk, letting the call stack do the remembering."""
    if visited is None:
        visited = set()
    visited.add(start)
    order = [start]
    for neighbour, _ in sorted(graph.neighbours(start)):
        if neighbour not in visited:
            order += dfs_recursive(graph, neighbour, visited)
    return order


def bfs(graph: Graph, start: Any) -> List[Any]:
    """Breadth first with a QUEUE. O(V + E). One line differs from dfs()."""
    visited: Set[Any] = {start}
    order, frontier = [], deque([start])
    while frontier:
        vertex = frontier.popleft()                   # oldest out -> breadth first
        order.append(vertex)
        for neighbour, _ in sorted(graph.neighbours(vertex)):
            if neighbour not in visited:
                visited.add(neighbour)
                frontier.append(neighbour)
    return order


def shortest_path_unweighted(graph: Graph, start: Any,
                             goal: Any) -> Optional[List[Any]]:
    """BFS finds the path with the FEWEST EDGES. O(V + E).

    This works only because BFS reaches every vertex at distance k before any
    vertex at distance k+1 -- so the first time it arrives anywhere, it has
    arrived by a shortest route. Remember the parent it came from, then walk
    those parents backwards to rebuild the path.
    """
    if start == goal:
        return [start]
    parent: Dict[Any, Any] = {start: None}
    frontier = deque([start])
    while frontier:
        vertex = frontier.popleft()
        for neighbour, _ in sorted(graph.neighbours(vertex)):
            if neighbour in parent:
                continue
            parent[neighbour] = vertex
            if neighbour == goal:
                path = [goal]
                while parent[path[-1]] is not None:
                    path.append(parent[path[-1]])
                return path[::-1]
            frontier.append(neighbour)
    return None


# ---------------------------------------------------------------------------
# 3. Dijkstra — weights break BFS
# ---------------------------------------------------------------------------

def dijkstra(graph: Graph, start: Any) -> Tuple[Dict[Any, float], Dict[Any, Any]]:
    """Cheapest path from start to every vertex. O((V + E) log V).

    BFS assumes every edge costs the same, so it counts hops. Add weights and
    the fewest-hops route may cost more than a longer one. The fix: instead of
    a plain queue, use a PRIORITY queue (part 03's heap) and always expand the
    cheapest-known vertex next.

    Requires non-negative weights. See the note in the demo.
    """
    distance: Dict[Any, float] = {v: float("inf") for v in graph.vertices}
    parent: Dict[Any, Any] = {start: None}
    distance[start] = 0
    heap: List[Tuple[float, Any]] = [(0, start)]
    settled: Set[Any] = set()

    while heap:
        cost, vertex = heapq.heappop(heap)
        if vertex in settled:
            continue                                  # a stale, longer entry
        settled.add(vertex)                           # this distance is now final

        for neighbour, weight in graph.neighbours(vertex):
            if neighbour in settled:
                continue
            candidate = cost + weight
            if candidate < distance[neighbour]:       # found a cheaper route
                distance[neighbour] = candidate
                parent[neighbour] = vertex
                heapq.heappush(heap, (candidate, neighbour))

    return distance, parent


def rebuild_path(parent: Dict[Any, Any], goal: Any) -> List[Any]:
    """Walk the parent pointers back to the start, then reverse."""
    if goal not in parent:
        return []
    path = [goal]
    while parent[path[-1]] is not None:
        path.append(parent[path[-1]])
    return path[::-1]


# ---------------------------------------------------------------------------
# 4. Cycles and topological order
# ---------------------------------------------------------------------------

def has_cycle_undirected(graph: Graph) -> bool:
    """A cycle exists if DFS meets a visited vertex that is not its parent."""
    visited: Set[Any] = set()

    def walk(vertex: Any, came_from: Any) -> bool:
        visited.add(vertex)
        for neighbour, _ in graph.neighbours(vertex):
            if neighbour not in visited:
                if walk(neighbour, vertex):
                    return True
            elif neighbour != came_from:              # a way back that isn't the way in
                return True
        return False

    return any(walk(v, None) for v in graph.vertices if v not in visited)


def has_cycle_directed(graph: Graph) -> bool:
    """Three colours: unvisited / in-progress / finished.

    A back edge to a vertex still IN PROGRESS means it is an ancestor on the
    current path -- a genuine cycle. An edge to a FINISHED vertex is merely a
    second route to somewhere already explored, which is fine.
    """
    WHITE, GREY, BLACK = 0, 1, 2
    colour: Dict[Any, int] = {v: WHITE for v in graph.vertices}

    def walk(vertex: Any) -> bool:
        colour[vertex] = GREY
        for neighbour, _ in graph.neighbours(vertex):
            if colour[neighbour] == GREY:
                return True
            if colour[neighbour] == WHITE and walk(neighbour):
                return True
        colour[vertex] = BLACK
        return False

    return any(walk(v) for v in graph.vertices if colour[v] == WHITE)


def topological_sort(graph: Graph) -> Optional[List[Any]]:
    """Kahn's algorithm. An order where every vertex precedes its dependents.

    Only possible on a DAG -- a directed graph with no cycles. Returns None if
    a cycle exists, which is exactly how a package manager reports a circular
    dependency.

    Repeatedly take a vertex with no remaining prerequisites, emit it, and
    remove its outgoing edges.
    """
    in_degree: Dict[Any, int] = {v: 0 for v in graph.vertices}
    for u in graph.vertices:
        for v, _ in graph.neighbours(u):
            in_degree[v] += 1

    ready = deque(sorted(v for v in graph.vertices if in_degree[v] == 0))
    order: List[Any] = []

    while ready:
        vertex = ready.popleft()
        order.append(vertex)
        for neighbour, _ in sorted(graph.neighbours(vertex)):
            in_degree[neighbour] -= 1                 # one prerequisite satisfied
            if in_degree[neighbour] == 0:
                ready.append(neighbour)

    if len(order) != len(graph.vertices):
        return None                                   # leftovers => a cycle
    return order


# ---------------------------------------------------------------------------
# 5. Connected components, two ways
# ---------------------------------------------------------------------------

def connected_components(graph: Graph) -> List[List[Any]]:
    """Run BFS from each unvisited vertex. Each run finds one island. O(V + E)."""
    seen: Set[Any] = set()
    components: List[List[Any]] = []
    for vertex in graph.vertices:
        if vertex in seen:
            continue
        component = bfs(graph, vertex)
        seen.update(component)
        components.append(sorted(component))
    return components


class UnionFind:
    """Disjoint sets. Answers "are these connected?" without any traversal.

    Two optimisations make it near-constant time:
      - path compression: every find() flattens the chain it walked
      - union by rank:    always hang the shorter tree under the taller

    Together they give O(alpha(n)) per operation -- the inverse Ackermann
    function, which is under 5 for any n you will ever have. Effectively O(1).
    """

    def __init__(self, items=None) -> None:
        self._parent: Dict[Any, Any] = {}
        self._rank: Dict[Any, int] = {}
        for item in (items or []):
            self.add(item)

    def add(self, item: Any) -> None:
        if item not in self._parent:
            self._parent[item] = item                 # its own representative
            self._rank[item] = 0

    def find(self, item: Any) -> Any:
        """Find the representative, flattening the path on the way back."""
        root = item
        while self._parent[root] != root:
            root = self._parent[root]
        while self._parent[item] != root:             # path compression
            self._parent[item], item = root, self._parent[item]
        return root

    def union(self, a: Any, b: Any) -> bool:
        """Merge two sets. Returns False if they were already joined."""
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self._rank[ra] < self._rank[rb]:           # union by rank
            ra, rb = rb, ra
        self._parent[rb] = ra
        if self._rank[ra] == self._rank[rb]:
            self._rank[ra] += 1
        return True

    def connected(self, a: Any, b: Any) -> bool:
        return self.find(a) == self.find(b)

    def groups(self) -> List[List[Any]]:
        buckets: Dict[Any, List[Any]] = defaultdict(list)
        for item in self._parent:
            buckets[self.find(item)].append(item)
        return sorted(sorted(g) for g in buckets.values())


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def _road_map() -> Graph:
    """A small weighted road network, used for BFS vs Dijkstra."""
    g = Graph(directed=False)
    for u, v, w in [("A", "B", 4), ("A", "C", 2), ("B", "C", 1), ("B", "D", 5),
                    ("C", "D", 8), ("C", "E", 10), ("D", "E", 2), ("D", "F", 6),
                    ("E", "F", 3)]:
        g.add_edge(u, v, w)
    return g


def _build_plan() -> Graph:
    """A package dependency DAG. Edge u -> v means "u must be built before v"."""
    g = Graph(directed=True)
    for u, v in [("socket", "http"), ("socket", "driver"), ("http", "web"),
                 ("json", "web"), ("driver", "db"), ("web", "app"), ("db", "app")]:
        g.add_edge(u, v)
    return g


def _demo() -> None:
    line = "-" * 70

    roads = _road_map()
    print(line)
    print("1. THE GRAPH")
    print(line)
    print(f"  {roads}")
    print("  A-B 4   A-C 2   B-C 1   B-D 5   C-D 8")
    print("  C-E 10  D-E 2   D-F 6   E-F 3")
    print("\n  adjacency list — a dict of neighbour lists:")
    for v in roads.vertices:
        pairs = ", ".join(f"{n}:{w}" for n, w in sorted(roads.neighbours(v)))
        print(f"    {v} -> {pairs}")

    order, matrix = roads.to_matrix()
    print(f"\n  adjacency matrix — {len(order)}x{len(order)} grid, 0 means no edge:")
    print("       " + "  ".join(f"{v:>2}" for v in order))
    for name, row in zip(order, matrix):
        print(f"    {name}  " + "  ".join(f"{c:>2}" for c in row))
    print(f"  {len(order)**2} cells for {roads.edge_count()} edges — sparse graphs waste space here.\n")

    print(line)
    print("2. TRAVERSAL — and why `visited` is now mandatory")
    print(line)
    print(f"  dfs  (stack, .pop())      {dfs(roads, 'A')}")
    print(f"  dfs  (recursive)          {dfs_recursive(roads, 'A')}")
    print(f"  bfs  (queue, .popleft())  {bfs(roads, 'A')}")
    print("  Same two algorithms as part 03. The ONLY addition is `visited` —")
    print("  a tree cannot loop back, a graph can, and A-B-C-A would spin forever.\n")

    print(line)
    print("3. BFS FINDS FEWEST EDGES")
    print(line)
    path = shortest_path_unweighted(roads, "A", "F")
    hops = len(path) - 1
    cost = 0
    for a, b in zip(path, path[1:]):
        cost += next(w for n, w in roads.neighbours(a) if n == b)
    print(f"  BFS path A -> F   {' -> '.join(path)}")
    print(f"  {hops} edges, total weight {cost}")
    print("  Fewest edges. NOT cheapest — BFS never looked at the weights.\n")

    print(line)
    print("4. DIJKSTRA — cheapest, not shortest")
    print(line)
    distance, parent = dijkstra(roads, "A")
    print("  cheapest cost from A to every vertex:")
    for v in roads.vertices:
        route = " -> ".join(rebuild_path(parent, v))
        print(f"    {v}  cost {distance[v]:>3}   via {route}")
    print(f"\n  Note A -> B costs {distance['B']}, not 4: going A -> C -> B (2+1) beats")
    print("  the direct edge. A greedy first guess would have missed that.")
    best = rebuild_path(parent, "F")
    print(f"  A -> F  {' -> '.join(best)}  = {distance['F']}")
    print(f"  BFS said {hops} edges costing {cost}. Dijkstra found {len(best)-1} edges costing {distance['F']}.\n")

    print(line)
    print("5. CYCLES")
    print(line)
    print(f"  road map has a cycle?      {has_cycle_undirected(roads)}   (A-B-C-A)")
    plan = _build_plan()
    print(f"  build plan has a cycle?    {has_cycle_directed(plan)}   (it is a DAG)")
    broken = _build_plan()
    broken.add_edge("app", "socket")               # app now needs socket needs ... app
    print(f"  after adding app -> socket {has_cycle_directed(broken)}   (circular dependency)\n")

    print(line)
    print("6. TOPOLOGICAL SORT — the build order")
    print(line)
    print("  socket -> http, driver    http -> web    json -> web")
    print("  driver -> db              web  -> app    db   -> app")
    order = topological_sort(plan)
    print(f"\n  valid build order: {' -> '.join(order)}")
    print("  Every package appears after everything it depends on.")
    print(f"  on the broken graph: {topological_sort(broken)}")
    print("  None — which is exactly how a package manager reports a cycle.\n")

    print(line)
    print("7. CONNECTED COMPONENTS")
    print(line)
    islands = Graph()
    for u, v in [("a", "b"), ("b", "c"), ("d", "e"), ("f", "f")]:
        islands.add_edge(u, v)
    print(f"  edges: a-b, b-c, d-e, f-f")
    print(f"  components (BFS)   {connected_components(islands)}")

    uf = UnionFind(["a", "b", "c", "d", "e", "f"])
    for u, v in [("a", "b"), ("b", "c"), ("d", "e")]:
        uf.union(u, v)
    print(f"  components (union-find) {uf.groups()}")
    print(f"  connected('a','c')      {uf.connected('a', 'c')}   no traversal at all")
    print(f"  connected('a','d')      {uf.connected('a', 'd')}")
    uf.union("c", "d")
    print(f"  after union('c','d')    {uf.groups()}")
    print(f"  connected('a','e')      {uf.connected('a', 'e')}   two islands merged in O(1)")


if __name__ == "__main__":
    _demo()
