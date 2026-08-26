"""
Sorting — Data Structures & Algorithms
======================================

Runnable companion to sorting.html. Part 08 (Algorithms 02), after search.py.

    python3 sorting.py

Sorting is the precondition binary search demanded in part 07, and the one
place in this series where a lower bound can be PROVEN rather than asserted:
no comparison sort can beat O(n log n), and section 5 shows the arithmetic.

Then section 6 breaks that bound -- by not comparing.
"""

import math
import random
import time
from typing import Any, Callable, List, Optional, Sequence, Tuple


# ---------------------------------------------------------------------------
# A counter, so every claim below is measured rather than asserted
# ---------------------------------------------------------------------------

class Counter:
    """Tracks comparisons and moves for one sort run."""

    def __init__(self) -> None:
        self.comparisons = 0
        self.moves = 0

    def __repr__(self) -> str:
        return f"{self.comparisons:>9,} comparisons  {self.moves:>9,} moves"


# ---------------------------------------------------------------------------
# 1. The quadratic three
# ---------------------------------------------------------------------------

def bubble_sort(items: List[Any], c: Optional[Counter] = None) -> List[Any]:
    """O(n^2). Repeatedly swap adjacent pairs that are out of order.

    Its one virtue is the early exit: a pass with no swaps means the list is
    sorted, so already-sorted input finishes in O(n). Its one vice is
    everything else -- it does the most moves of any sort here.
    """
    c = c or Counter()
    items = list(items)
    n = len(items)
    for i in range(n):
        swapped = False
        for j in range(n - i - 1):        # the last i items are already final
            c.comparisons += 1
            if items[j] > items[j + 1]:
                items[j], items[j + 1] = items[j + 1], items[j]
                c.moves += 2
                swapped = True
        if not swapped:                   # nothing moved -> done
            break
    return items


def selection_sort(items: List[Any], c: Optional[Counter] = None) -> List[Any]:
    """O(n^2) comparisons, but only O(n) MOVES -- the fewest of any sort here.

    Find the smallest remaining element, swap it into place, repeat. Worth
    knowing when a write is far more expensive than a read: flash memory,
    EEPROM, or anything where each move costs real wear.
    """
    c = c or Counter()
    items = list(items)
    n = len(items)
    for i in range(n):
        smallest = i
        for j in range(i + 1, n):
            c.comparisons += 1
            if items[j] < items[smallest]:
                smallest = j
        if smallest != i:
            items[i], items[smallest] = items[smallest], items[i]
            c.moves += 2
    return items


def insertion_sort(items: List[Any], c: Optional[Counter] = None) -> List[Any]:
    """O(n^2) worst case, O(n) on nearly-sorted data. The quadratic that survived.

    Take each element and slide it back into the sorted prefix -- exactly how
    people sort a hand of cards. It is ADAPTIVE (fast when the input is
    already close to sorted), STABLE, and in-place, which is why real library
    sorts fall back to it on small runs. Timsort does exactly that.
    """
    c = c or Counter()
    items = list(items)
    for i in range(1, len(items)):
        current = items[i]
        j = i - 1
        while j >= 0:
            c.comparisons += 1
            if items[j] <= current:
                break
            items[j + 1] = items[j]       # slide right to make room
            c.moves += 1
            j -= 1
        items[j + 1] = current
        c.moves += 1
    return items


# ---------------------------------------------------------------------------
# 2. Divide and conquer
# ---------------------------------------------------------------------------

def merge_sort(items: List[Any], c: Optional[Counter] = None) -> List[Any]:
    """O(n log n) ALWAYS -- best, average and worst. Stable. Needs O(n) space.

    Split in half, sort each half, then merge. The merge is the real work and
    it is only O(n) because both inputs are already sorted: you never look
    backwards, only ever at the two front elements.
    """
    c = c or Counter()
    if len(items) <= 1:
        return list(items)
    middle = len(items) // 2
    left = merge_sort(items[:middle], c)
    right = merge_sort(items[middle:], c)
    return _merge(left, right, c)


def _merge(left: List[Any], right: List[Any], c: Counter) -> List[Any]:
    """Interleave two sorted lists into one. O(len(left) + len(right))."""
    out: List[Any] = []
    i = j = 0
    while i < len(left) and j < len(right):
        c.comparisons += 1
        if left[i] <= right[j]:           # <= not < : this is what makes it STABLE
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
        c.moves += 1
    out.extend(left[i:])                  # whatever is left is already sorted
    out.extend(right[j:])
    c.moves += len(left) - i + len(right) - j
    return out


def quick_sort(items: List[Any], c: Optional[Counter] = None,
               pivot_choice: str = "random") -> List[Any]:
    """O(n log n) average, O(n^2) worst. In-place variants use O(log n) space.

    Pick a pivot, partition into smaller/equal/larger, recurse on the outer
    two. The opposite of merge sort: quicksort does the hard work BEFORE
    recursing, merge sort does it after.

    `pivot_choice="first"` is the naive version, kept here so the demo can
    show it collapsing on sorted input.
    """
    c = c or Counter()
    if len(items) <= 1:
        return list(items)

    if pivot_choice == "first":
        pivot = items[0]
    elif pivot_choice == "median3":
        candidates = [items[0], items[len(items) // 2], items[-1]]
        pivot = sorted(candidates)[1]
    else:
        pivot = random.choice(items)

    smaller, equal, larger = [], [], []
    for value in items:
        c.comparisons += 1
        c.moves += 1
        if value < pivot:
            smaller.append(value)
        elif value > pivot:
            larger.append(value)
        else:
            equal.append(value)

    return (quick_sort(smaller, c, pivot_choice) + equal
            + quick_sort(larger, c, pivot_choice))


def quick_sort_in_place(items: List[Any], c: Optional[Counter] = None) -> List[Any]:
    """Lomuto partition, sorting the array itself. O(log n) stack, no copies."""
    c = c or Counter()
    items = list(items)

    def partition(low: int, high: int) -> int:
        r = random.randint(low, high)             # random pivot, moved to the end
        items[r], items[high] = items[high], items[r]
        pivot = items[high]
        boundary = low                            # everything below is smaller
        for j in range(low, high):
            c.comparisons += 1
            if items[j] < pivot:
                items[boundary], items[j] = items[j], items[boundary]
                c.moves += 2
                boundary += 1
        items[boundary], items[high] = items[high], items[boundary]
        c.moves += 2
        return boundary

    def sort(low: int, high: int) -> None:
        while low < high:                         # tail-call removed by hand:
            split = partition(low, high)          # recurse on the SMALLER side,
            if split - low < high - split:        # loop on the larger — keeps
                sort(low, split - 1)              # the stack at O(log n)
                low = split + 1
            else:
                sort(split + 1, high)
                high = split - 1

    sort(0, len(items) - 1)
    return items


def heap_sort(items: List[Any], c: Optional[Counter] = None) -> List[Any]:
    """O(n log n) guaranteed, in-place, NOT stable.

    Build a max-heap in the array itself, then repeatedly swap the root to the
    end and sink the new root. Part 05's heap invariant (parent >= children),
    stored with part 01's arithmetic: node i has children at 2i+1 and 2i+2,
    so no pointers are needed at all.
    """
    c = c or Counter()
    items = list(items)
    n = len(items)

    def sift_down(root: int, size: int) -> None:
        while True:
            largest = root
            for child in (2 * root + 1, 2 * root + 2):
                if child < size:
                    c.comparisons += 1
                    if items[child] > items[largest]:
                        largest = child
            if largest == root:
                return
            items[root], items[largest] = items[largest], items[root]
            c.moves += 2
            root = largest

    for i in range(n // 2 - 1, -1, -1):   # heapify, bottom-up: O(n)
        sift_down(i, n)
    for end in range(n - 1, 0, -1):       # extract max, n times: O(n log n)
        items[0], items[end] = items[end], items[0]
        c.moves += 2
        sift_down(0, end)
    return items


# ---------------------------------------------------------------------------
# 3. Beating O(n log n) by not comparing
# ---------------------------------------------------------------------------

def counting_sort(items: List[int], c: Optional[Counter] = None) -> List[int]:
    """O(n + k) where k is the value range. NO comparisons at all.

    The lower bound in section 5 applies only to sorts that COMPARE. This one
    uses each value as an array index -- part 01's address arithmetic again --
    so the proof simply does not cover it.

    The catch is k: sorting three numbers between 0 and a billion would
    allocate a billion counters.
    """
    c = c or Counter()
    if not items:
        return []
    low, high = min(items), max(items)
    counts = [0] * (high - low + 1)
    for value in items:
        counts[value - low] += 1          # the value IS the index
        c.moves += 1

    out: List[int] = []
    for offset, count in enumerate(counts):
        out.extend([low + offset] * count)
        c.moves += count
    return out


def radix_sort(items: List[int], c: Optional[Counter] = None) -> List[int]:
    """O(d * (n + 10)) for d digits. Also comparison-free.

    Sort by the last digit, then the next, and so on. It only works because
    each pass is STABLE -- earlier digits' ordering survives later passes.
    Stability is not a nicety here, it is load-bearing.
    """
    c = c or Counter()
    if not items:
        return []
    if min(items) < 0:
        raise ValueError("this simple radix sort handles non-negative ints only")

    out = list(items)
    place = 1
    while max(out) // place > 0:
        buckets: List[List[int]] = [[] for _ in range(10)]
        for value in out:
            buckets[(value // place) % 10].append(value)
            c.moves += 1
        out = [value for bucket in buckets for value in bucket]
        place *= 10
    return out


# ---------------------------------------------------------------------------
# 4. Stability, demonstrated
# ---------------------------------------------------------------------------

class _ByGrade:
    """Compares on the grade ONLY, so ties are genuinely indistinguishable.

    Without this, comparing the raw tuples would fall back to the name and
    hide the instability behind an accidental tie-break.
    """

    __slots__ = ("record",)

    def __init__(self, record: Tuple[str, str]) -> None:
        self.record = record

    def __lt__(self, other: "_ByGrade") -> bool:
        return self.record[1] < other.record[1]

    def __gt__(self, other: "_ByGrade") -> bool:
        return self.record[1] > other.record[1]


def stability_demo() -> Tuple[List, List]:
    """Two real sorts, same input, same key. Only one keeps the original order."""
    records = [("Ada", "B"), ("Bo", "A"), ("Cy", "B"),
               ("Dee", "A"), ("Eli", "B"), ("Fay", "A")]

    stable = sorted(records, key=lambda r: r[1])          # Timsort — stable

    wrapped = heap_sort([_ByGrade(r) for r in records])   # heap sort — not stable
    unstable = [w.record for w in wrapped]

    return stable, unstable


# ---------------------------------------------------------------------------
# 5. The lower bound, in numbers
# ---------------------------------------------------------------------------

def lower_bound_table() -> List[Tuple[int, float, float]]:
    """log2(n!) is the minimum comparisons any comparison sort can need.

    n items have n! possible orderings. Each comparison yields one bit, so it
    can at best halve the remaining possibilities. To distinguish n! outcomes
    you need at least log2(n!) comparisons -- and by Stirling's approximation
    that is about n log2(n) - 1.44n.
    """
    rows = []
    for n in (10, 100, 1_000, 10_000, 100_000):
        rows.append((n, math.log2(math.factorial(n)), n * math.log2(n)))
    return rows


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def _check(name: str, result: List[Any], expected: List[Any]) -> str:
    return "ok" if result == expected else f"WRONG ({name})"


def _demo() -> None:
    line = "-" * 70
    random.seed(11)

    print(line)
    print("1. EVERY SORT, ON THE SAME LIST")
    print(line)
    sample = [38, 27, 43, 3, 9, 82, 10]
    expected = sorted(sample)
    print(f"  input     {sample}")
    print(f"  expected  {expected}\n")
    algorithms = [
        ("bubble_sort", bubble_sort), ("selection_sort", selection_sort),
        ("insertion_sort", insertion_sort), ("merge_sort", merge_sort),
        ("quick_sort", quick_sort), ("quick_sort_in_place", quick_sort_in_place),
        ("heap_sort", heap_sort), ("counting_sort", counting_sort),
        ("radix_sort", radix_sort),
    ]
    for name, fn in algorithms:
        result = fn(sample)
        print(f"  {name:<20} {result}   {_check(name, result, expected)}")

    print()
    print(line)
    print("2. COMPARISONS AND MOVES — 200 random values")
    print(line)
    data = [random.randint(0, 999) for _ in range(200)]
    print("  algorithm             comparisons        moves")
    print("  --------------------  -----------  -----------")
    for name, fn in algorithms[:7]:
        c = Counter()
        fn(data, c)
        print(f"  {name:<20}  {c.comparisons:>11,}  {c.moves:>11,}")
    print("\n  selection_sort does the FEWEST moves — useful when writes are")
    print("  expensive. bubble_sort does the most, and is never the answer.\n")

    print(line)
    print("3. ADAPTIVITY — the same sorts on data that is ALREADY SORTED")
    print(line)
    ordered = list(range(200))
    print("  algorithm             comparisons   vs random")
    print("  --------------------  -----------  ----------")
    for name, fn in [("bubble_sort", bubble_sort), ("selection_sort", selection_sort),
                     ("insertion_sort", insertion_sort), ("merge_sort", merge_sort)]:
        c1, c2 = Counter(), Counter()
        fn(ordered, c1)
        fn(data, c2)
        ratio = c1.comparisons / c2.comparisons
        print(f"  {name:<20}  {c1.comparisons:>11,}  {ratio:>9.2f}x")
    print("\n  bubble and insertion collapse to O(n) — they NOTICE the input is")
    print("  sorted. Selection and merge do exactly the same work regardless.")
    print("  That adaptivity is why Timsort is built on insertion sort.\n")

    print(line)
    print("4. QUICKSORT'S WORST CASE")
    print(line)
    ordered_2000 = list(range(2000))
    c = Counter()
    try:
        quick_sort(ordered_2000, c, pivot_choice="first")
        print(f"  naive pivot (first element) on sorted input: {c.comparisons:,} comparisons")
    except RecursionError:
        print("  naive pivot (first element) on SORTED input:  RecursionError")
        print("    Every partition splits into 0 and n-1 — the recursion is n deep,")
        print("    the work is O(n^2), and Python hits its recursion limit first.")
    c = Counter()
    quick_sort(ordered_2000, c, pivot_choice="random")
    print(f"  random pivot, same input:                    {c.comparisons:,} comparisons")
    c = Counter()
    quick_sort(ordered_2000, c, pivot_choice="median3")
    print(f"  median-of-three, same input:                 {c.comparisons:,} comparisons")
    print("  Randomising the pivot makes the worst case astronomically unlikely")
    print("  rather than merely rare — an adversary cannot predict it.\n")

    print(line)
    print("5. THE LOWER BOUND: log2(n!)")
    print(line)
    print("  n items have n! orderings. One comparison yields one bit, so it can")
    print("  at best halve the possibilities. Distinguishing n! outcomes therefore")
    print("  needs at least log2(n!) comparisons.\n")
    print("       n     log2(n!)      n·log2(n)   ratio")
    print("  ------  -----------  -------------  ------")
    for n, exact, loose in lower_bound_table():
        print(f"  {n:>6}  {exact:>11,.0f}  {loose:>13,.0f}  {exact/loose:>6.3f}")
    print("\n  log2(n!) approaches n·log2(n) — so O(n log n) is not just the best")
    print("  we have found. For comparison sorts it is the best that can exist.\n")

    print(line)
    print("6. BREAKING THE BOUND BY NOT COMPARING")
    print(line)
    small_range = [random.randint(0, 50) for _ in range(200)]
    c = Counter()
    counting_sort(small_range, c)
    print(f"  counting_sort, 200 values in [0,50]:  0 comparisons, {c.moves:,} moves")
    print(f"  merge_sort on the same data:          ", end="")
    c2 = Counter()
    merge_sort(small_range, c2)
    print(f"{c2.comparisons:,} comparisons")
    print("  The proof in section 5 only binds sorts that COMPARE. Counting sort")
    print("  uses each value as an index instead, so it is simply not covered.")
    print("  The price is k: the value RANGE becomes your memory bill.\n")

    print(line)
    print("7. STABILITY")
    print(line)
    stable, unstable = stability_demo()
    print("  records  [('Ada','B'), ('Bo','A'), ('Cy','B'),")
    print("            ('Dee','A'), ('Eli','B'), ('Fay','A')]")
    print("  sorted by grade only:\n")
    print(f"    stable    {[n for n, _ in stable]}")
    print(f"    unstable  {[n for n, _ in unstable]}")
    print("\n  Both are correctly sorted by grade. Only the stable one keeps Bo")
    print("  before Dee before Fay, and Ada before Cy before Eli — their original order.")
    print("  This is what lets you sort by grade, THEN by name, and keep both.\n")

    print(line)
    print("8. TIMSORT — what sorted() actually does")
    print(line)
    n = 1_000_000
    random_data = [random.random() for _ in range(n)]
    ascending = sorted(random_data)
    descending = ascending[::-1]
    nearly = ascending[:]
    for _ in range(100):                       # disturb 100 random positions
        i = random.randrange(n)
        nearly[i] = random.random()

    for label, dataset in [("random", random_data), ("already sorted", ascending),
                           ("reversed", descending), ("nearly sorted", nearly)]:
        start = time.perf_counter()
        sorted(dataset)
        ms = (time.perf_counter() - start) * 1000
        print(f"  sorted() on {label:<15} {ms:>8.1f} ms")
    print("\n  Same function, same size, wildly different times. Timsort finds")
    print("  existing sorted RUNS and merges them, so ordered input costs O(n).")
    print("  Real data is rarely random, and Timsort is built for that fact.\n")

    print(line)
    print("9. PURE PYTHON vs THE BUILT-IN")
    print(line)
    n = 2000
    bench = [random.randint(0, 10_000) for _ in range(n)]
    for name, fn in [("bubble_sort", bubble_sort), ("insertion_sort", insertion_sort),
                     ("merge_sort", merge_sort), ("quick_sort", quick_sort),
                     ("heap_sort", heap_sort), ("radix_sort", radix_sort)]:
        start = time.perf_counter()
        fn(bench)
        print(f"  {name:<16} {(time.perf_counter() - start) * 1000:>9.1f} ms")
    start = time.perf_counter()
    sorted(bench)
    builtin_ms = (time.perf_counter() - start) * 1000
    print(f"  {'sorted()':<16} {builtin_ms:>9.3f} ms   <- Timsort, written in C")
    print("\n  Not a fair algorithmic comparison — sorted() is compiled C and the")
    print("  rest is interpreted Python. It IS a fair practical one: never ship")
    print("  a hand-written sort. Write them to understand them, then call sorted().")


if __name__ == "__main__":
    _demo()
