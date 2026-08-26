"""
Recursion — Data Structures & Algorithms
========================================

Runnable companion to recursion.html. Part 09 (Algorithms 03), after
search.py and sorting.py.

    python3 recursion.py

Recursion is not a trick for making loops look clever. It is the natural
shape of any problem that CONTAINS A SMALLER COPY OF ITSELF -- trees,
nested structures, divide and conquer, backtracking.

Two things run underneath it, both from earlier parts: the call stack
(part 03) is what remembers where to return, and a dict (part 04) is what
rescues it when the recursion recomputes the same answer over and over.
"""

import sys
import time
from functools import lru_cache
from typing import Any, Callable, Dict, List, Optional, Set, Tuple


# ---------------------------------------------------------------------------
# A tracer, so the call tree is visible rather than imagined
# ---------------------------------------------------------------------------

_depth = 0
_calls = 0


def traced(fn: Callable) -> Callable:
    """Print each call and return, indented by depth. Shows the shape."""
    def wrapper(*args):
        global _depth, _calls
        _calls += 1
        pad = "  " + "│  " * _depth
        arglist = ", ".join(repr(a) for a in args)
        print(f"{pad}{fn.__name__}({arglist})")
        _depth += 1
        result = fn(*args)
        _depth -= 1
        print(f"{pad}└─ returns {result!r}")
        return result
    wrapper.__name__ = fn.__name__
    return wrapper


def reset_trace() -> None:
    global _depth, _calls
    _depth, _calls = 0, 0


# ---------------------------------------------------------------------------
# 1. The anatomy: a base case and a step that shrinks the problem
# ---------------------------------------------------------------------------

def factorial(n: int) -> int:
    """The two-part shape every recursive function has.

    BASE CASE      -- an input small enough to answer outright.
    RECURSIVE CASE -- reduce the problem, call yourself, combine.

    Miss the base case and it never stops. Fail to shrink toward it and it
    also never stops. Those are the only two ways recursion goes wrong.
    """
    if n <= 1:                       # base case
        return 1
    return n * factorial(n - 1)      # recursive case: strictly smaller


def sum_list(items: List[int]) -> int:
    """A list is its first element plus a SMALLER LIST. That is the insight."""
    if not items:
        return 0
    return items[0] + sum_list(items[1:])


def reverse_string(text: str) -> str:
    """Same shape, different data."""
    if len(text) <= 1:
        return text
    return reverse_string(text[1:]) + text[0]


def flatten(nested: Any) -> List[Any]:
    """Where recursion stops being optional.

    A list may contain lists, to any depth, not known in advance. There is no
    fixed number of nested for-loops that handles it -- but the recursive
    definition is three lines.
    """
    out: List[Any] = []
    for item in nested:
        if isinstance(item, list):
            out.extend(flatten(item))    # a sublist is the same problem
        else:
            out.append(item)
    return out


# ---------------------------------------------------------------------------
# 2. Linear vs tree recursion — one call per level, or two
# ---------------------------------------------------------------------------

def fib_naive(n: int) -> int:
    """O(2^n). Each call spawns TWO more, and they recompute each other's work.

    fib(5) computes fib(3) twice, fib(2) three times, fib(1) five times.
    The waste compounds: this is exponential, not merely slow.
    """
    if n < 2:
        return n
    return fib_naive(n - 1) + fib_naive(n - 2)


def fib_counted(n: int, counter: List[int]) -> int:
    counter[0] += 1
    if n < 2:
        return n
    return fib_counted(n - 1, counter) + fib_counted(n - 2, counter)


def fib_memo(n: int, cache: Optional[Dict[int, int]] = None) -> int:
    """O(n). One dict turns exponential into linear.

    Nothing about the recursion changed -- the same calls are written. They
    just stop being RECOMPUTED. Part 04's hash table doing the rescuing.
    """
    if cache is None:
        cache = {}
    if n in cache:
        return cache[n]
    cache[n] = n if n < 2 else fib_memo(n - 1, cache) + fib_memo(n - 2, cache)
    return cache[n]


@lru_cache(maxsize=None)
def fib_lru(n: int) -> int:
    """The same memoisation, written by the standard library."""
    return n if n < 2 else fib_lru(n - 1) + fib_lru(n - 2)


def fib_iterative(n: int) -> int:
    """O(n) time, O(1) space, no stack at all. Usually the right answer."""
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


# ---------------------------------------------------------------------------
# 3. The stack is finite, and Python will not optimise it away
# ---------------------------------------------------------------------------

def countdown_recursive(n: int) -> int:
    """Tail recursive -- the call is the LAST thing that happens.

    Many languages compile this into a loop (tail call optimisation) so it
    uses constant stack. CPython deliberately does not: Guido has said the
    tracebacks are worth more than the optimisation. So this still crashes.
    """
    if n == 0:
        return 0
    return countdown_recursive(n - 1)


def max_safe_depth() -> int:
    """Find the actual recursion depth available right now."""
    return sys.getrecursionlimit()


def deepest_reached() -> int:
    """Recurse until it breaks, and report how far we got."""
    def go(depth: int) -> int:
        try:
            return go(depth + 1)
        except RecursionError:
            return depth
    return go(0)


# ---------------------------------------------------------------------------
# 4. Divide and conquer — recursion on two independent halves
# ---------------------------------------------------------------------------

def binary_search(items: List[int], target: int,
                  low: int = 0, high: Optional[int] = None) -> int:
    """Part 07, written recursively. One branch, so depth is O(log n)."""
    if high is None:
        high = len(items) - 1
    if low > high:
        return -1
    mid = low + (high - low) // 2
    if items[mid] == target:
        return mid
    if items[mid] < target:
        return binary_search(items, target, mid + 1, high)
    return binary_search(items, target, low, mid - 1)


def merge_sort(items: List[int]) -> List[int]:
    """Part 08, and the canonical divide and conquer: split, solve both, combine."""
    if len(items) <= 1:
        return list(items)
    middle = len(items) // 2
    left, right = merge_sort(items[:middle]), merge_sort(items[middle:])

    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    return out + left[i:] + right[j:]


def hanoi(n: int, source: str, target: str, spare: str,
          moves: Optional[List[str]] = None) -> List[str]:
    """Towers of Hanoi. The clearest example of trusting the recursion.

    To move n discs: move the top n-1 out of the way, move the big one, then
    move the n-1 back on top. You never work out how the n-1 move happens --
    you assume it works, and that assumption is what makes it work.

    Takes 2^n - 1 moves, and that is provably optimal.
    """
    moves = [] if moves is None else moves
    if n == 0:
        return moves
    hanoi(n - 1, source, spare, target, moves)      # get them out of the way
    moves.append(f"{source}->{target}")             # the one real move
    hanoi(n - 1, spare, target, source, moves)      # put them back
    return moves


# ---------------------------------------------------------------------------
# 5. Backtracking — try, recurse, UNDO
# ---------------------------------------------------------------------------

def subsets(items: List[Any]) -> List[List[Any]]:
    """Every subset. For each element: include it, or don't. 2^n results.

    The shape of all backtracking: make a choice, recurse, then take the
    choice back so the next branch starts clean.
    """
    out: List[List[Any]] = []
    chosen: List[Any] = []

    def explore(i: int) -> None:
        if i == len(items):
            out.append(list(chosen))       # a COPY — chosen keeps mutating
            return
        explore(i + 1)                     # branch 1: skip items[i]
        chosen.append(items[i])            # choose
        explore(i + 1)                     # branch 2: take items[i]
        chosen.pop()                       # UNDO — this line is backtracking

    explore(0)
    return out


def permutations(items: List[Any]) -> List[List[Any]]:
    """Every ordering. n! results."""
    out: List[List[Any]] = []
    used = [False] * len(items)
    current: List[Any] = []

    def explore() -> None:
        if len(current) == len(items):
            out.append(list(current))
            return
        for i, item in enumerate(items):
            if used[i]:
                continue
            used[i] = True
            current.append(item)
            explore()
            current.pop()                  # undo
            used[i] = False                # undo

    explore()
    return out


def n_queens(n: int) -> Tuple[int, Optional[List[int]]]:
    """Place n queens on an n x n board with no two attacking.

    Returns (solution count, the first solution as column-per-row).

    The point is PRUNING: the moment a placement conflicts, that entire
    branch is abandoned. Checking all 8^8 = 16.7 million arrangements would
    be hopeless; pruning cuts it to a few thousand real attempts.
    """
    solutions = 0
    first: Optional[List[int]] = None
    columns: Set[int] = set()
    diagonal: Set[int] = set()             # row - col
    anti_diagonal: Set[int] = set()        # row + col
    placement: List[int] = []

    def explore(row: int) -> None:
        nonlocal solutions, first
        if row == n:
            solutions += 1
            if first is None:
                first = list(placement)
            return
        for col in range(n):
            if col in columns or (row - col) in diagonal or (row + col) in anti_diagonal:
                continue                   # pruned — do not even recurse
            columns.add(col)
            diagonal.add(row - col)
            anti_diagonal.add(row + col)
            placement.append(col)

            explore(row + 1)

            placement.pop()                # undo all four
            anti_diagonal.discard(row + col)
            diagonal.discard(row - col)
            columns.discard(col)

    explore(0)
    return solutions, first


def board_string(placement: List[int]) -> str:
    n = len(placement)
    rows = []
    for col in placement:
        rows.append(" ".join("Q" if i == col else "." for i in range(n)))
    return "\n".join("    " + r for r in rows)


# ---------------------------------------------------------------------------
# 6. Mutual recursion, and recursion over structures
# ---------------------------------------------------------------------------

def is_even(n: int) -> bool:
    """Two functions defined in terms of each other. Legal, occasionally useful."""
    return True if n == 0 else is_odd(n - 1)


def is_odd(n: int) -> bool:
    return False if n == 0 else is_even(n - 1)


class TreeNode:
    __slots__ = ("value", "left", "right")

    def __init__(self, value, left=None, right=None):
        self.value = value
        self.left = left
        self.right = right


def tree_depth(node: Optional[TreeNode]) -> int:
    """The template every tree recursion follows: empty case, recurse, combine.

    A tree is DEFINED recursively -- a node plus two subtrees -- so recursion
    is not a technique here, it is just restating the definition.
    """
    if node is None:
        return 0
    return 1 + max(tree_depth(node.left), tree_depth(node.right))


def tree_sum(node: Optional[TreeNode]) -> int:
    if node is None:
        return 0
    return node.value + tree_sum(node.left) + tree_sum(node.right)


# ---------------------------------------------------------------------------
# 7. Turning recursion into iteration
# ---------------------------------------------------------------------------

def tree_depth_iterative(root: Optional[TreeNode]) -> int:
    """The same result with an explicit stack. No recursion limit to hit.

    Part 03 said the call stack was always a stack. Here is the payoff: when
    the depth might exceed the limit, make it your own stack instead.
    """
    if root is None:
        return 0
    best = 0
    stack: List[Tuple[TreeNode, int]] = [(root, 1)]
    while stack:
        node, depth = stack.pop()
        best = max(best, depth)
        if node.left:
            stack.append((node.left, depth + 1))
        if node.right:
            stack.append((node.right, depth + 1))
    return best


def flatten_iterative(nested: Any) -> List[Any]:
    """Flatten without recursion — same explicit-stack trick."""
    out: List[Any] = []
    stack = [iter(nested)]
    while stack:
        try:
            item = next(stack[-1])
        except StopIteration:
            stack.pop()
            continue
        if isinstance(item, list):
            stack.append(iter(item))
        else:
            out.append(item)
    return out


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def _demo() -> None:
    line = "-" * 70

    print(line)
    print("1. THE SHAPE OF A RECURSIVE CALL")
    print(line)
    print("  factorial(4), every call and return:\n")
    reset_trace()

    def fact(n):
        if n <= 1:
            return 1
        return n * fact(n - 1)
    fact = traced(fact)
    fact(4)
    print(f"\n  {_calls} calls. Note the returns come back in REVERSE order —")
    print("  the deepest call finishes first. That is the stack unwinding.\n")

    print(f"  sum_list([1,2,3,4,5])   {sum_list([1, 2, 3, 4, 5])}")
    print(f"  reverse_string('recurse') {reverse_string('recurse')!r}")
    deep = [1, [2, [3, [4, [5, [6]]]]], 7]
    print(f"  flatten({deep})")
    print(f"    -> {flatten(deep)}")
    print("  No fixed number of nested for-loops handles unknown depth.")
    print("  This is where recursion stops being a style choice.\n")

    print(line)
    print("2. TREE RECURSION AND THE EXPONENTIAL TRAP")
    print(line)
    print("  fib(5) — watch how many times the same value is recomputed:\n")
    reset_trace()

    def f(n):
        if n < 2:
            return n
        return f(n - 1) + f(n - 2)
    f = traced(f)
    f(5)
    print(f"\n  {_calls} calls to compute fib(5). Only 6 distinct inputs exist.\n")

    print("  n      naive calls        naive       memoised")
    print("  ---  -------------  -----------  -------------")
    for n in (10, 20, 25, 30):
        counter = [0]
        start = time.perf_counter()
        fib_counted(n, counter)
        naive_ms = (time.perf_counter() - start) * 1000
        start = time.perf_counter()
        fib_memo(n)
        memo_ms = (time.perf_counter() - start) * 1000
        print(f"  {n:>3}  {counter[0]:>13,}  {naive_ms:>9.1f} ms  {memo_ms:>10.3f} ms")
    print("\n  Adding 5 to n multiplies the work by ~11. The memoised version")
    print("  barely notices. Same recursion — the dict just stops it repeating.")
    print(f"  fib_iterative(90)  {fib_iterative(90):,}   O(n) time, O(1) space, no stack\n")

    print(line)
    print("3. THE STACK IS FINITE")
    print(line)
    print(f"  sys.getrecursionlimit()   {max_safe_depth():,}")
    print(f"  actual depth reached      {deepest_reached():,}")
    try:
        countdown_recursive(50_000)
    except RecursionError:
        print("  countdown_recursive(50_000)   RecursionError")
    print("\n  That function is TAIL RECURSIVE — the recursive call is the last")
    print("  thing it does, so it needs nothing from the frame afterwards.")
    print("  Many languages compile that into a loop. CPython deliberately")
    print("  does not: readable tracebacks were judged worth more.")
    print("  So in Python, deep recursion means: rewrite it as a loop.\n")

    print(line)
    print("4. DIVIDE AND CONQUER")
    print(line)
    data = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91]
    print(f"  binary_search(23)  index {binary_search(data, 23)}   depth O(log n) = ~4")
    print(f"  merge_sort         {merge_sort([38, 27, 43, 3, 9, 82, 10])}")
    moves = hanoi(3, "A", "C", "B")
    print(f"  hanoi(3)  {len(moves)} moves: {' '.join(moves)}")
    for n in (10, 20, 64):
        print(f"    hanoi({n:>2}) needs {2**n - 1:,} moves")
    print("  2^n - 1, and provably optimal. The legend's 64 discs at one move")
    print("  per second would take about 585 billion years.\n")

    print(line)
    print("5. BACKTRACKING — try, recurse, UNDO")
    print(line)
    print(f"  subsets([1,2,3])       {subsets([1, 2, 3])}")
    print(f"    2^3 = {len(subsets([1, 2, 3]))} subsets")
    perms = permutations(["a", "b", "c"])
    print(f"  permutations('abc')    {[''.join(p) for p in perms]}")
    print(f"    3! = {len(perms)} orderings\n")

    for n in (4, 6, 8):
        count, first = n_queens(n)
        print(f"  n_queens({n})  {count:>3} solutions")
    count, first = n_queens(8)
    print(f"\n  the first 8-queens solution (column per row): {first}")
    print(board_string(first))
    print("\n  Brute force would test 8^8 = 16,777,216 arrangements. Backtracking")
    print("  abandons a branch the instant it conflicts, so most are never built.\n")

    print(line)
    print("6. RECURSION OVER STRUCTURES")
    print(line)
    tree = TreeNode(1, TreeNode(2, TreeNode(4), TreeNode(5)), TreeNode(3, None, TreeNode(6)))
    print(f"  tree_depth            {tree_depth(tree)}")
    print(f"  tree_depth_iterative  {tree_depth_iterative(tree)}   same answer, own stack")
    print(f"  tree_sum              {tree_sum(tree)}")
    print("  A tree IS defined recursively — a node plus two subtrees — so the")
    print("  code is just the definition restated.")
    print(f"  is_even(10) {is_even(10)}   is_odd(7) {is_odd(7)}   <- mutual recursion\n")

    print(line)
    print("7. RECURSION vs ITERATION, MEASURED")
    print(line)
    n = 500
    start = time.perf_counter()
    for _ in range(2000):
        sum_list(list(range(n)))
    rec_ms = (time.perf_counter() - start) * 1000
    start = time.perf_counter()
    for _ in range(2000):
        sum(range(n))
    it_ms = (time.perf_counter() - start) * 1000
    print(f"  summing {n} items, 2,000 times:")
    print(f"    recursive sum_list   {rec_ms:>9.1f} ms")
    print(f"    built-in sum()       {it_ms:>9.2f} ms")
    print("\n  sum_list also SLICES on every call — items[1:] copies the rest of")
    print("  the list, turning an O(n) job into O(n^2). A hidden cost that the")
    print("  recursion makes easy to miss.")
    print(f"\n  flatten_iterative({deep})")
    print(f"    -> {flatten_iterative(deep)}   no recursion limit to hit")


if __name__ == "__main__":
    _demo()
