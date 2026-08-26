"""
Search — Data Structures & Algorithms
=====================================

Runnable companion to search.html. Part 07, and the first of the algorithms
arc after the six structure parts.

    python3 search.py

Search is where the structure you chose finally sends you the bill. The same
question -- "is it in here, and where?" -- costs O(n), O(log n) or O(1)
depending entirely on what you decided to store it in.

The section that matters most is number 5: binary search does not need an
array. It needs a monotonic yes/no question, and that idea solves problems
that look nothing like searching.
"""

import bisect
import math
import random
import time
from typing import Any, Callable, List, Optional, Sequence


# ---------------------------------------------------------------------------
# 1. Linear search — the baseline that is sometimes correct
# ---------------------------------------------------------------------------

def linear_search(items: Sequence[Any], target: Any) -> int:
    """O(n). Look at everything until you find it. Returns index or -1.

    Do not be embarrassed by this. It needs no ordering, no preprocessing and
    no extra memory, and on a short list it beats binary search outright --
    the comparisons are cheaper and the memory access is sequential.
    """
    for i, value in enumerate(items):
        if value == target:
            return i
    return -1


# ---------------------------------------------------------------------------
# 2. Binary search — halve the range, every time
# ---------------------------------------------------------------------------

def binary_search(items: Sequence[Any], target: Any) -> int:
    """O(log n) on a SORTED sequence. Returns index or -1.

    The loop invariant: if the target exists, it is inside items[low..high].
    Every line below must preserve that. Get the invariant right and the
    off-by-one errors stop happening.
    """
    low, high = 0, len(items) - 1
    while low <= high:                       # <= : a one-element range is valid
        mid = low + (high - low) // 2        # overflow-proof habit
        if items[mid] == target:
            return mid
        if items[mid] < target:
            low = mid + 1                    # mid is ruled out — skip past it
        else:
            high = mid - 1
    return -1


def binary_search_recursive(items: Sequence[Any], target: Any,
                            low: int = 0, high: Optional[int] = None) -> int:
    """The same thing, recursively. O(log n) stack depth, which is fine."""
    if high is None:
        high = len(items) - 1
    if low > high:
        return -1
    mid = low + (high - low) // 2
    if items[mid] == target:
        return mid
    if items[mid] < target:
        return binary_search_recursive(items, target, mid + 1, high)
    return binary_search_recursive(items, target, low, mid - 1)


# ---------------------------------------------------------------------------
# 3. The bisect family — boundaries, not values
# ---------------------------------------------------------------------------

def bisect_left(items: Sequence[Any], target: Any) -> int:
    """Index of the FIRST element >= target. The insertion point before equals.

    Note there is no `== target` check and no early return. This variant does
    not look for the value -- it looks for a BOUNDARY, and always runs the
    full log n steps. That is what makes it useful when duplicates exist.
    """
    low, high = 0, len(items)                # note: len, not len - 1
    while low < high:                        # note: <, not <=
        mid = low + (high - low) // 2
        if items[mid] < target:
            low = mid + 1
        else:
            high = mid                       # keep mid — it may be the answer
    return low


def bisect_right(items: Sequence[Any], target: Any) -> int:
    """Index of the FIRST element > target. The insertion point after equals."""
    low, high = 0, len(items)
    while low < high:
        mid = low + (high - low) // 2
        if items[mid] <= target:             # the ONLY difference: <= not <
            low = mid + 1
        else:
            high = mid
    return low


def first_occurrence(items: Sequence[Any], target: Any) -> int:
    """Leftmost index of target, or -1. Built from bisect_left."""
    i = bisect_left(items, target)
    return i if i < len(items) and items[i] == target else -1


def last_occurrence(items: Sequence[Any], target: Any) -> int:
    """Rightmost index of target, or -1."""
    i = bisect_right(items, target) - 1
    return i if i >= 0 and items[i] == target else -1


def count_occurrences(items: Sequence[Any], target: Any) -> int:
    """How many times target appears. O(log n), not O(n).

    Two boundaries, subtracted. Counting with a scan would be O(n).
    """
    return bisect_right(items, target) - bisect_left(items, target)


def search_range(items: Sequence[Any], low_value: Any, high_value: Any) -> List[Any]:
    """Every element in [low_value, high_value]. O(log n + k).

    This is the query a hash table cannot answer at all -- the payoff for
    keeping things in order.
    """
    start = bisect_left(items, low_value)
    end = bisect_right(items, high_value)
    return list(items[start:end])


# ---------------------------------------------------------------------------
# 4. Searching arrays that are sorted, but not simply
# ---------------------------------------------------------------------------

def search_rotated(items: Sequence[Any], target: Any) -> int:
    """A sorted array rotated at an unknown pivot: [4,5,6,7,0,1,2]. O(log n).

    Binary search still works because at every step at least ONE half is
    normally sorted. Identify which, decide whether the target lies inside it,
    and discard the other half as usual.
    """
    low, high = 0, len(items) - 1
    while low <= high:
        mid = low + (high - low) // 2
        if items[mid] == target:
            return mid

        if items[low] <= items[mid]:              # left half is sorted
            if items[low] <= target < items[mid]:
                high = mid - 1                    # target is inside it
            else:
                low = mid + 1
        else:                                     # right half is sorted
            if items[mid] < target <= items[high]:
                low = mid + 1
            else:
                high = mid - 1
    return -1


def find_rotation_point(items: Sequence[Any]) -> int:
    """Index of the smallest element — where the rotation happened. O(log n)."""
    low, high = 0, len(items) - 1
    while low < high:
        mid = low + (high - low) // 2
        if items[mid] > items[high]:
            low = mid + 1                         # the dip is to the right
        else:
            high = mid
    return low


def find_peak(items: Sequence[Any]) -> int:
    """A peak is any element bigger than both neighbours. O(log n).

    Surprising: the array is NOT sorted, and binary search still applies.
    All you need is a rule that tells you which half must contain an answer --
    here, "walk uphill" guarantees a peak lies that way.
    """
    low, high = 0, len(items) - 1
    while low < high:
        mid = low + (high - low) // 2
        if items[mid] < items[mid + 1]:
            low = mid + 1                         # uphill to the right
        else:
            high = mid                            # downhill — peak is left or here
    return low


# ---------------------------------------------------------------------------
# 5. Binary search on the ANSWER — the idea worth taking away
# ---------------------------------------------------------------------------

def binary_search_answer(low: int, high: int, feasible: Callable[[int], bool]) -> int:
    """Smallest x in [low, high] where feasible(x) is True.

    Binary search never actually needed an array. It needs a range of
    candidate answers and a MONOTONIC predicate -- false, false, ..., false,
    true, true, ..., true. Find the boundary and you have the answer.

        feasible:  F F F F T T T T
                           ^ this index is what we want
    """
    while low < high:
        mid = low + (high - low) // 2
        if feasible(mid):
            high = mid                            # mid works — but maybe smaller does
        else:
            low = mid + 1                         # mid fails — answer is bigger
    return low


def integer_sqrt(n: int) -> int:
    """Largest x with x*x <= n, without math.sqrt. O(log n).

    The "array" here is every integer from 0 to n. It is never built.
    """
    low, high = 0, n
    while low < high:
        mid = (low + high + 1) // 2               # bias UP to avoid an infinite loop
        if mid * mid <= n:
            low = mid
        else:
            high = mid - 1
    return low


def min_ship_capacity(weights: List[int], days: int) -> int:
    """Smallest ship that can carry all packages, in order, within `days`.

    Candidate answers run from max(weights) (must fit the biggest package)
    to sum(weights) (one giant trip). "Can capacity C finish in time?" is
    monotonic: if C works, C+1 works. So binary search the capacity.
    """
    def feasible(capacity: int) -> bool:
        needed, load = 1, 0
        for weight in weights:
            if load + weight > capacity:
                needed += 1                       # start a new day
                load = 0
            load += weight
        return needed <= days

    return binary_search_answer(max(weights), sum(weights), feasible)


def min_eating_speed(piles: List[int], hours: int) -> int:
    """Slowest speed (bananas/hour) that clears every pile within `hours`."""
    def feasible(speed: int) -> bool:
        return sum(-(-pile // speed) for pile in piles) <= hours   # ceil division

    return binary_search_answer(1, max(piles), feasible)


# ---------------------------------------------------------------------------
# 6. Two more shapes
# ---------------------------------------------------------------------------

def exponential_search(items: Sequence[Any], target: Any) -> int:
    """Find a bound by doubling, then binary search inside it. O(log i).

    Beats plain binary search when the target is near the FRONT of a huge (or
    unbounded) sequence, because the cost depends on the answer's position,
    not the total length.
    """
    if not items:
        return -1
    if items[0] == target:
        return 0
    bound = 1
    while bound < len(items) and items[bound] < target:
        bound *= 2                                # 1, 2, 4, 8, 16 ...
    low, high = bound // 2, min(bound, len(items) - 1)
    index = bisect_left(items[low:high + 1], target) + low
    return index if index <= high and items[index] == target else -1


def interpolation_search(items: Sequence[int], target: int) -> int:
    """Guess WHERE the target should be, rather than always taking the middle.

    O(log log n) on uniformly distributed data -- searching a phone book by
    opening near "S" rather than dead centre. Degrades to O(n) on skewed data,
    which is why it is a specialist tool, not a default.
    """
    low, high = 0, len(items) - 1
    while low <= high and items[low] <= target <= items[high]:
        if items[low] == items[high]:
            return low if items[low] == target else -1
        span = items[high] - items[low]
        guess = low + (high - low) * (target - items[low]) // span
        if items[guess] == target:
            return guess
        if items[guess] < target:
            low = guess + 1
        else:
            high = guess - 1
    return -1


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def _demo() -> None:
    line = "-" * 70

    print(line)
    print("1. THE TWO BASELINES")
    print(line)
    data = [2, 5, 8, 12, 16, 23, 38, 56, 72, 91]
    print(f"  sorted data      {data}")
    print(f"  linear_search(23)   index {linear_search(data, 23)}   after 6 comparisons")
    print(f"  binary_search(23)   index {binary_search(data, 23)}   after 3 comparisons")
    print(f"  binary_search(50)   {binary_search(data, 50)}  (absent)")
    print(f"  recursive version   index {binary_search_recursive(data, 23)}\n")

    print("  how binary_search(23) narrows the range:")
    low, high, step = 0, len(data) - 1, 1
    while low <= high:
        mid = low + (high - low) // 2
        window = data[low:high + 1]
        print(f"    step {step}: range {window!s:<44} mid={data[mid]:>2}", end="")
        if data[mid] == 23:
            print("  found")
            break
        print("  too small, go right" if data[mid] < 23 else "  too big, go left")
        if data[mid] < 23:
            low = mid + 1
        else:
            high = mid - 1
        step += 1
    print()

    print(line)
    print("2. HALVING, IN NUMBERS")
    print(line)
    print("  items          linear (worst)      binary (worst)")
    print("  -------------  ------------------  --------------")
    for n in (10, 1_000, 1_000_000, 1_000_000_000):
        print(f"  {n:>13,}  {n:>18,}  {math.ceil(math.log2(n)):>14}")
    print("  Doubling the data adds ONE comparison. That is what log n means.\n")

    print(line)
    print("3. BISECT — searching for boundaries, not values")
    print(line)
    dupes = [1, 2, 2, 2, 3, 5, 5, 8]
    print(f"  data              {dupes}")
    print(f"  bisect_left(2)    {bisect_left(dupes, 2)}   first index >= 2")
    print(f"  bisect_right(2)   {bisect_right(dupes, 2)}   first index >  2")
    print(f"  first_occurrence  {first_occurrence(dupes, 2)}")
    print(f"  last_occurrence   {last_occurrence(dupes, 2)}")
    print(f"  count_occurrences {count_occurrences(dupes, 2)}   in O(log n), not O(n)")
    print(f"  search_range(2,5) {search_range(dupes, 2, 5)}")
    print(f"  bisect_left(4)    {bisect_left(dupes, 4)}   where 4 WOULD go")

    ok = all(bisect_left(dupes, t) == bisect.bisect_left(dupes, t)
             and bisect_right(dupes, t) == bisect.bisect_right(dupes, t)
             for t in range(0, 10))
    print(f"  matches the stdlib `bisect` module for every target: {ok}\n")

    print(line)
    print("4. SORTED, BUT NOT SIMPLY")
    print(line)
    rotated = [4, 5, 6, 7, 0, 1, 2]
    print(f"  rotated array        {rotated}")
    print(f"  search_rotated(0)    index {search_rotated(rotated, 0)}   still O(log n)")
    print(f"  search_rotated(6)    index {search_rotated(rotated, 6)}")
    print(f"  search_rotated(3)    {search_rotated(rotated, 3)}  (absent)")
    print(f"  find_rotation_point  index {find_rotation_point(rotated)} (value {rotated[find_rotation_point(rotated)]})")

    bumpy = [1, 3, 7, 4, 2, 8, 6]
    peak = find_peak(bumpy)
    print(f"  unsorted             {bumpy}")
    print(f"  find_peak            index {peak} (value {bumpy[peak]})  <- O(log n) on UNSORTED data\n")

    print(line)
    print("5. BINARY SEARCH ON THE ANSWER")
    print(line)
    print(f"  integer_sqrt(1000)          {integer_sqrt(1000)}   (31*31=961, 32*32=1024)")
    print(f"  integer_sqrt(1_000_000)     {integer_sqrt(1_000_000)}")

    weights = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
    print(f"\n  packages {weights}, must ship in 5 days")
    capacity = min_ship_capacity(weights, 5)
    print(f"  min_ship_capacity  ->  {capacity}")
    print(f"    candidates ran from {max(weights)} to {sum(weights)}; the predicate")
    print("    \"can capacity C finish in 5 days?\" is F F F ... T T T.")
    for c in (capacity - 1, capacity):
        needed, load = 1, 0
        for w in weights:
            if load + w > c:
                needed, load = needed + 1, 0
            load += w
        print(f"    capacity {c:>2} needs {needed} days  ->  {'OK' if needed <= 5 else 'too slow'}")

    piles = [30, 11, 23, 4, 20]
    print(f"\n  piles {piles}, must finish in 6 hours")
    print(f"  min_eating_speed   ->  {min_eating_speed(piles, 6)} per hour")
    print("  No array was searched. The RANGE OF ANSWERS was.\n")

    print(line)
    print("6. OTHER SHAPES")
    print(line)
    big = list(range(0, 2_000_000, 2))
    print(f"  a sorted list of {len(big):,} even numbers")
    print(f"  exponential_search(40)    index {exponential_search(big, 40)}   bounds by doubling")
    print(f"  interpolation_search(40)  index {interpolation_search(big, 40)}   guesses the position")
    print(f"  binary_search(40)         index {binary_search(big, 40)}   always starts dead centre")
    print("  For a target near the front, the first two get there in far fewer steps.\n")

    print(line)
    print("7. MEASURED: THE SAME QUESTION, THREE STRUCTURES")
    print(line)
    n = 200_000
    values = list(range(n))
    as_set = set(values)
    targets = [random.randrange(n) for _ in range(300)]

    start = time.perf_counter()
    for t in targets:
        linear_search(values, t)
    linear_ms = (time.perf_counter() - start) * 1000

    start = time.perf_counter()
    for t in targets:
        binary_search(values, t)
    binary_ms = (time.perf_counter() - start) * 1000

    start = time.perf_counter()
    for t in targets:
        t in as_set
    set_ms = (time.perf_counter() - start) * 1000

    print(f"  300 searches over {n:,} items:")
    print(f"    linear_search   {linear_ms:9.2f} ms   O(n)")
    print(f"    binary_search   {binary_ms:9.2f} ms   O(log n)")
    print(f"    x in set        {set_ms:9.3f} ms   O(1)")
    print(f"    binary is ~{linear_ms / binary_ms:.0f}x faster than linear here.")
    print("\n  But sorting first costs O(n log n). Searching ONCE, linear wins —")
    print("  the sort would cost more than the scan it saves. Sorting pays off")
    print("  only when you search many times.")


if __name__ == "__main__":
    _demo()
