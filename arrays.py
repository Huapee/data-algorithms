"""
Arrays — Data Structures & Algorithms
=====================================

Runnable companion to arrays.html.

    python3 arrays.py

Every section prints what it does, so you can read the output next to the code.
"""

import ctypes
from typing import List, Optional


# ---------------------------------------------------------------------------
# 1. Address arithmetic — why indexing is O(1)
# ---------------------------------------------------------------------------

def address_of(base: int, index: int, item_size: int) -> int:
    """The one formula that makes arrays fast.

    An array is one unbroken block of memory. Element i does not have to be
    searched for -- its location is computed with a multiply and an add,
    which costs the same whether i is 0 or 1,000,000. That is O(1).
    """
    return base + index * item_size


# ---------------------------------------------------------------------------
# 2. A dynamic array built from scratch
# ---------------------------------------------------------------------------

class DynamicArray:
    """A minimal re-implementation of Python's list.

    Backed by a fixed-size raw block. When the block fills up we allocate a
    bigger one and copy everything across. Doubling the capacity is what makes
    append O(1) *amortized* rather than O(n).
    """

    def __init__(self) -> None:
        self._n = 0                      # number of elements actually stored
        self._capacity = 1               # slots available in the block
        self._block = self._make_block(self._capacity)

    # -- internals ----------------------------------------------------------

    @staticmethod
    def _make_block(capacity: int):
        """Allocate a raw block of `capacity` slots (an actual C array)."""
        return (capacity * ctypes.py_object)()

    def _resize(self, capacity: int) -> None:
        bigger = self._make_block(capacity)
        for i in range(self._n):         # O(n) copy -- this is the expensive step
            bigger[i] = self._block[i]
        self._block = bigger
        self._capacity = capacity

    def _check_index(self, index: int) -> int:
        if index < 0:                    # support negative indexing like list
            index += self._n
        if not 0 <= index < self._n:
            raise IndexError("index out of range")
        return index

    # -- public API ---------------------------------------------------------

    def __len__(self) -> int:
        return self._n

    def __getitem__(self, index: int):
        """O(1) — jump straight to the slot."""
        return self._block[self._check_index(index)]

    def __setitem__(self, index: int, value) -> None:
        """O(1) — overwrite in place."""
        self._block[self._check_index(index)] = value

    def append(self, value) -> None:
        """O(1) amortized — O(n) only on the rare resize."""
        if self._n == self._capacity:
            self._resize(2 * self._capacity)
        self._block[self._n] = value
        self._n += 1

    def insert(self, index: int, value) -> None:
        """O(n) — every element to the right shifts up one slot."""
        if self._n == self._capacity:
            self._resize(2 * self._capacity)
        for i in range(self._n, index, -1):
            self._block[i] = self._block[i - 1]
        self._block[index] = value
        self._n += 1

    def pop(self, index: int = -1):
        """O(1) at the end, O(n) anywhere else — the gap has to be closed."""
        index = self._check_index(index)
        value = self._block[index]
        for i in range(index, self._n - 1):
            self._block[i] = self._block[i + 1]
        self._n -= 1
        return value

    def __repr__(self) -> str:
        items = ", ".join(repr(self._block[i]) for i in range(self._n))
        return f"DynamicArray([{items}]) len={self._n} capacity={self._capacity}"


# ---------------------------------------------------------------------------
# 3. Core array patterns — the ones interview questions are built from
# ---------------------------------------------------------------------------

def reverse_in_place(arr: List[int]) -> List[int]:
    """Two pointers walking toward each other. O(n) time, O(1) extra space."""
    left, right = 0, len(arr) - 1
    while left < right:
        arr[left], arr[right] = arr[right], arr[left]
        left += 1
        right -= 1
    return arr


def binary_search(arr: List[int], target: int) -> int:
    """O(log n) — only valid on a SORTED array. Returns index or -1.

    `left + (right - left) // 2` avoids overflow in languages with fixed-width
    ints. Python has big integers so `(left + right) // 2` is equally safe here,
    but the habit is worth keeping.
    """
    left, right = 0, len(arr) - 1
    while left <= right:
        mid = left + (right - left) // 2
        if arr[mid] == target:
            return mid
        if arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    return -1


def prefix_sums(arr: List[int]) -> List[int]:
    """Precompute once in O(n), then answer any range sum in O(1)."""
    out = [0] * (len(arr) + 1)
    for i, value in enumerate(arr):
        out[i + 1] = out[i] + value
    return out


def range_sum(prefix: List[int], start: int, end: int) -> int:
    """Sum of arr[start:end] using the prefix table. O(1)."""
    return prefix[end] - prefix[start]


def max_subarray_sum(arr: List[int]) -> int:
    """Kadane's algorithm. Largest sum of any contiguous slice. O(n)."""
    best = current = arr[0]
    for value in arr[1:]:
        current = max(value, current + value)   # extend, or start fresh here
        best = max(best, current)
    return best


def max_window_sum(arr: List[int], k: int) -> Optional[int]:
    """Sliding window: the largest sum of k consecutive items. O(n), not O(n*k).

    Slide the window one step at a time -- add the entering element, subtract
    the leaving one. No re-summing.
    """
    if k <= 0 or k > len(arr):
        return None
    window = sum(arr[:k])
    best = window
    for i in range(k, len(arr)):
        window += arr[i] - arr[i - k]
        best = max(best, window)
    return best


def rotate_left(arr: List[int], k: int) -> List[int]:
    """Rotate by k using the reversal trick. O(n) time, O(1) extra space."""
    n = len(arr)
    if n == 0:
        return arr
    k %= n

    def rev(lo: int, hi: int) -> None:
        while lo < hi:
            arr[lo], arr[hi] = arr[hi], arr[lo]
            lo += 1
            hi -= 1

    rev(0, k - 1)          # reverse the part that moves to the back
    rev(k, n - 1)          # reverse the rest
    rev(0, n - 1)          # reverse the whole thing
    return arr


def dedupe_sorted(arr: List[int]) -> int:
    """Remove duplicates from a sorted array in place. Returns the new length.

    A slow pointer marks the end of the unique region; a fast pointer scans.
    """
    if not arr:
        return 0
    slow = 0
    for fast in range(1, len(arr)):
        if arr[fast] != arr[slow]:
            slow += 1
            arr[slow] = arr[fast]
    return slow + 1


def two_sum_sorted(arr: List[int], target: int) -> Optional[tuple]:
    """Two pointers from both ends. O(n) on a sorted array, no hash map needed."""
    left, right = 0, len(arr) - 1
    while left < right:
        total = arr[left] + arr[right]
        if total == target:
            return (left, right)
        if total < target:
            left += 1
        else:
            right -= 1
    return None


# ---------------------------------------------------------------------------
# 4. The trap everyone hits once
# ---------------------------------------------------------------------------

def grid_wrong(rows: int, cols: int) -> List[List[int]]:
    """BROKEN. `* rows` copies the *reference*, so all rows are one same list."""
    return [[0] * cols] * rows


def grid_right(rows: int, cols: int) -> List[List[int]]:
    """Correct. The comprehension builds a fresh inner list every iteration."""
    return [[0] * cols for _ in range(rows)]


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def _demo() -> None:
    line = "-" * 66

    print(line)
    print("1. ADDRESS ARITHMETIC")
    print(line)
    base, size = 0x1000, 8
    for i in (0, 1, 5, 1_000_000):
        print(f"  arr[{i:>9,}] lives at {address_of(base, i, size):#x}  (base + i * 8)")
    print("  Same two operations every time -> O(1).\n")

    print(line)
    print("2. DYNAMIC ARRAY — watch the capacity double")
    print(line)
    da = DynamicArray()
    for i in range(1, 10):
        previous = da._capacity
        da.append(i * 10)
        flag = "  <-- resized, O(n) copy" if da._capacity != previous else ""
        print(f"  append({i * 10:>2})  len={len(da):>2}  capacity={da._capacity:>2}{flag}")
    print(f"  {da}")
    da.insert(0, 5)
    print(f"  insert(0, 5)  -> {da}   (every element shifted: O(n))")
    print(f"  pop()         -> {da.pop()} popped, now len={len(da)}\n")

    print(line)
    print("3. CORE PATTERNS")
    print(line)
    nums = [3, 1, 4, 1, 5, 9, 2, 6]
    print(f"  source                 {nums}")
    print(f"  reverse_in_place       {reverse_in_place(nums[:])}")

    sorted_nums = [1, 3, 5, 7, 9, 11, 13]
    print(f"  sorted                 {sorted_nums}")
    print(f"  binary_search(9)       index {binary_search(sorted_nums, 9)}")
    print(f"  binary_search(8)       index {binary_search(sorted_nums, 8)}  (not found)")
    print(f"  two_sum_sorted(16)     {two_sum_sorted(sorted_nums, 16)}")

    prefix = prefix_sums([2, 4, 6, 8, 10])
    print(f"  prefix_sums            {prefix}")
    print(f"  range_sum(1, 4)        {range_sum(prefix, 1, 4)}  (= 4 + 6 + 8)")

    print(f"  max_subarray_sum       {max_subarray_sum([-2, 1, -3, 4, -1, 2, 1, -5, 4])}  (slice [4,-1,2,1])")
    print(f"  max_window_sum(k=3)    {max_window_sum([1, 9, 2, 8, 3, 7], 3)}")
    print(f"  rotate_left(k=2)       {rotate_left([1, 2, 3, 4, 5], 2)}")

    dupes = [1, 1, 2, 2, 2, 3, 4, 4]
    length = dedupe_sorted(dupes)
    print(f"  dedupe_sorted          {dupes[:length]}  (new length {length})\n")

    print(line)
    print("4. THE ALIASING TRAP")
    print(line)
    bad = grid_wrong(3, 3)
    bad[0][0] = 99
    print(f"  grid_wrong  after bad[0][0] = 99  ->  {bad}   all three rows changed")
    good = grid_right(3, 3)
    good[0][0] = 99
    print(f"  grid_right  after good[0][0] = 99 ->  {good}   only row 0 changed")


if __name__ == "__main__":
    _demo()
