# Data Structures & Algorithms

A ten-part course. Each part is a standalone HTML page you read in a browser and a
Python file you run in a terminal — the page explains the idea, the file proves it.

Every performance claim here is **measured, not asserted**. When a page says binary
search is ~1,100× faster than a linear scan, that number came out of the companion
script on the machine that built the page.

---

## Quick start

```bash
git clone https://github.com/Huapee/data-algorithums.git
cd data-algorithums

open arrays.html          # macOS  (or: xdg-open / just double-click)
python3 arrays.py
```

No dependencies. Python 3.8+ for the companions; Node 18+ only for the one
JavaScript file. Nothing to install.

---

## Contents

### Part one — structures

| # | Topic | Page | Companion |
|---|-------|------|-----------|
| 01 | Arrays and contiguous memory | `arrays.html` | `arrays.py` |
| 02 | Linked lists — singly, doubly, circular | `linked_list.html` | `linked_list.py` |
| 03 | Stacks and queues | `stack_queue.html` | `stack_queue.py` |
| 04 | Hash tables and sets | `hash_table.html` | `hash_table.py` |
| 05 | Trees, BSTs and AVL | `tree.html` | `tree.py` |
| 06 | Graphs | `graph.html` | `graph.py` |

### Part two — algorithms

| # | Topic | Page | Companion |
|---|-------|------|-----------|
| 07 | Search and binary search | `search.html` | `search.py` |
| 08 | Sorting | `sorting.html` | `sorting.py` + `sort_compare.js` |
| 09 | Recursion | `recursion.html` | `recursion.py` |
| 10 | Graph algorithms | `graph_algorithms.html` | `graph_algorithms.py` |

Read them in order. Each part assumes the ones before it and says so explicitly —
part 10 even imports part 06's `Graph` class rather than redefining it.

---

## What each part covers

**01 · Arrays** — Why `base + i × size` makes indexing O(1). Address arithmetic,
cache lines, the cost of insertion, static vs dynamic arrays, and why doubling the
capacity gives amortized O(1) append. Ends with the `[[0]*3]*3` aliasing trap.

**02 · Linked lists** — Give up contiguity and every cost inverts. Singly and doubly
linked lists, circular lists, the dummy-head trick, reversal with three cursors, and
Floyd's fast/slow cycle detection.

**03 · Stacks and queues** — Not new storage, but rules about which end you may touch.
LIFO, FIFO, a queue built from two stacks, ring buffers — and the punchline that DFS
and BFS are the *same code* with one line different.

**04 · Hash tables** — The index computed from the key. Hash functions, collisions by
chaining and by probing, tombstones, load factors, and why Python randomizes string
hashes. Ends with the O(n²) → O(n) collapse that dicts enable.

**05 · Trees** — O(log n) search *with* order preserved. BST invariants, four
traversals, deletion's three cases, and AVL rotations that keep the tree short. Plus
heaps, tries and B-trees.

**06 · Graphs** — Drop the last two rules (no cycles, one parent) and you can model
anything. Adjacency lists vs matrices, traversal with a `visited` set, BFS shortest
paths, Dijkstra, topological sort, union-find.

**07 · Search** — Binary search, its correctness traps, and the disguise that matters:
it never needed an array, only a monotonic yes/no question. Answer-space search,
rotated arrays, and finding a peak in O(log n) on *unsorted* data.

**08 · Sorting** — From bubble to Timsort. The O(n log n) lower bound is actually
*proven* here (log₂(n!) computed exactly), then broken by counting and radix sort,
which don't compare. Includes a Python vs JavaScript `.sort()` comparison.

**09 · Recursion** — Write it by assuming it already works. The call stack, the
exponential trap and its one-dict fix, divide and conquer, and backtracking
(n-queens, subsets, permutations).

**10 · Graph algorithms** — What gets built on a traversal. DFS edge classification,
Tarjan's SCCs, Bellman–Ford where Dijkstra is wrong, Floyd–Warshall, A*, and minimum
spanning trees.

---

## The through-line

One idea repeats through all ten parts:

> **Every structure buys speed at one operation by selling something else.**

Arrays sell flexibility for address arithmetic. Linked lists sell locality for cheap
insertion. Stacks and queues sell access for guarantees. Hash tables sell order for
O(1) lookup. Trees buy that order back for a log factor. Graphs sell every remaining
guarantee in order to model anything at all.

When you meet a structure this course doesn't cover, ask what it sold and what it
bought. The answer is always in that trade.

---

## Running the companions

Each file runs standalone and prints a narrated demo:

```bash
python3 arrays.py           # watch capacity double: 1 → 2 → 4 → 8 → 16
python3 linked_list.py      # Floyd's cycle detection finding the loop entry
python3 stack_queue.py      # list.pop(0) vs deque.popleft(), timed
python3 hash_table.py       # hash randomization across three fresh processes
python3 tree.py             # sorted input: BST height 6, AVL height 2
python3 graph.py            # BFS says 3 hops / 15 cost; Dijkstra finds 13
python3 search.py           # answer-space search, boundary verified either side
python3 sorting.py          # nine sorts, all checked against sorted()
python3 recursion.py        # real call trees, n-queens solving 8×8
python3 graph_algorithms.py # A* expands 37% fewer cells than Dijkstra

node sort_compare.js        # why [10,9,80].sort() returns [10,80,9]
```

Two require being in this directory: `graph_algorithms.py` imports from `graph.py`,
and `sort_compare.js` is referenced by the sorting page.

---

## Notes on the code

- **Written to be read.** Docstrings explain *why*, not just what. Comments mark the
  lines where the bugs usually are.
- **Instrumented.** Several classes count comparisons, moves, collisions or rotations
  so the complexity claims are visible rather than trusted.
- **Deliberately naive in places.** `BadHashTable` always returns bucket 0;
  `quick_sort(pivot_choice="first")` degenerates on sorted input. The failures are
  part of the lesson.
- **Not production code.** Python already ships `dict`, `set`, `deque`, `heapq`,
  `bisect` and `sorted()`, all in C and all faster. Build these to understand them,
  then use the built-ins — each page says so explicitly.

---

## The pages

The `.html` files are self-contained: no build step, no CDN, no dependencies. Open
one in any browser. They respect your system light/dark theme and read fine on a
phone.

Each page has a sticky section rail, diagrams (CSS and inline SVG), syntax-highlighted
code, and a set of drills at the end.

---

## Licence

Do what you like with it.
