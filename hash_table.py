"""
Hash Tables & Sets — Data Structures & Algorithms
=================================================

Runnable companion to hash_table.html. Part 04, after arrays.py,
linked_list.py and stack_queue.py.

    python3 hash_table.py

Part 01 made indexing O(1) by COMPUTING an address from a position.
A hash table makes lookup O(1) by computing an index from the KEY itself.
Same trick, one level up -- and it is the reason `x in some_set` is instant
while `x in some_list` is a walk.
"""

import subprocess
import sys
import time
from collections import Counter, defaultdict
from typing import Any, Iterator, List, Optional, Tuple


# ---------------------------------------------------------------------------
# 1. Separate chaining — each bucket holds a small list of entries
# ---------------------------------------------------------------------------

class HashTable:
    """A dict built from scratch, resolving collisions by chaining.

    Buckets are plain lists of (key, value) pairs. Two keys that land in the
    same bucket simply sit side by side, and lookup scans that one short list.
    Keeping the chains short is the entire performance story -- which is what
    the load factor and the resize are for.
    """

    def __init__(self, capacity: int = 8, max_load: float = 0.75) -> None:
        self._capacity = capacity
        self._max_load = max_load
        self._buckets: List[List[Tuple[Any, Any]]] = [[] for _ in range(capacity)]
        self._size = 0
        self.collisions = 0          # counted for the demo, not needed in real use
        self.resizes = 0

    # -- the one line that makes it work ------------------------------------

    def _index(self, key: Any) -> int:
        """Turn any hashable key into a bucket number.

        hash() gives a huge (possibly negative) integer; `% capacity` folds it
        down into a real index. This is the whole idea in one expression.
        """
        return hash(key) % self._capacity

    @property
    def load_factor(self) -> float:
        return self._size / self._capacity

    # -- core operations ----------------------------------------------------

    def put(self, key: Any, value: Any) -> None:
        """O(1) average. O(n) worst case, if every key lands in one bucket."""
        index = self._index(key)
        bucket = self._buckets[index]

        for i, (existing_key, _) in enumerate(bucket):
            if existing_key == key:
                bucket[i] = (key, value)       # update in place, size unchanged
                return

        if bucket:
            self.collisions += 1               # a different key was already here
        bucket.append((key, value))
        self._size += 1

        if self.load_factor > self._max_load:
            self._resize(self._capacity * 2)

    def get(self, key: Any, default: Any = None) -> Any:
        """O(1) average — compute the bucket, then scan a very short list."""
        for existing_key, value in self._buckets[self._index(key)]:
            if existing_key == key:
                return value
        return default

    def delete(self, key: Any) -> bool:
        bucket = self._buckets[self._index(key)]
        for i, (existing_key, _) in enumerate(bucket):
            if existing_key == key:
                del bucket[i]
                self._size -= 1
                return True
        return False

    def _resize(self, capacity: int) -> None:
        """Every key must be REHASHED — its bucket depends on the capacity.

        This is why a resize is O(n) and cannot be a simple copy, unlike the
        array's doubling in part 01.
        """
        old = self._buckets
        self._capacity = capacity
        self._buckets = [[] for _ in range(capacity)]
        self._size = 0
        self.resizes += 1
        for bucket in old:
            for key, value in bucket:
                self.put(key, value)

    # -- niceties -----------------------------------------------------------

    def __len__(self) -> int:
        return self._size

    def __contains__(self, key: Any) -> bool:
        return any(k == key for k, _ in self._buckets[self._index(key)])

    def __iter__(self) -> Iterator[Any]:
        for bucket in self._buckets:
            for key, _ in bucket:
                yield key

    def bucket_sizes(self) -> List[int]:
        return [len(bucket) for bucket in self._buckets]

    def longest_chain(self) -> int:
        return max(self.bucket_sizes())


class BadHashTable(HashTable):
    """Identical, but with a deliberately terrible hash function.

    Every key lands in bucket 0, so the table degenerates into one long list
    and every lookup becomes a linear scan. This is what "worst case O(n)"
    actually looks like.
    """

    def _index(self, key: Any) -> int:
        return 0


# ---------------------------------------------------------------------------
# 2. Open addressing — no chains, probe for the next free slot
# ---------------------------------------------------------------------------

_EMPTY = object()      # never occupied
_DELETED = object()    # a tombstone: was occupied, probes must pass through


class LinearProbeTable:
    """Everything lives in one flat array. Collisions step to the next slot.

    Better cache behaviour than chaining (no pointer chasing) but it needs
    tombstones: physically clearing a deleted slot would break the probe chain
    of any key that had to hop over it.
    """

    def __init__(self, capacity: int = 8, max_load: float = 0.6) -> None:
        self._capacity = capacity
        self._max_load = max_load
        self._keys: List[Any] = [_EMPTY] * capacity
        self._values: List[Any] = [None] * capacity
        self._size = 0
        self.probes = 0        # counted for the demo

    def _slot(self, key: Any) -> int:
        index = hash(key) % self._capacity
        first_tombstone = None
        while True:
            self.probes += 1
            current = self._keys[index]
            if current is _EMPTY:
                return first_tombstone if first_tombstone is not None else index
            if current is _DELETED:
                if first_tombstone is None:
                    first_tombstone = index
            elif current == key:
                return index
            index = (index + 1) % self._capacity      # step to the next slot

    def put(self, key: Any, value: Any) -> None:
        index = self._slot(key)
        if self._keys[index] is _EMPTY or self._keys[index] is _DELETED:
            self._size += 1
        self._keys[index] = key
        self._values[index] = value
        if self._size / self._capacity > self._max_load:
            self._resize(self._capacity * 2)

    def get(self, key: Any, default: Any = None) -> Any:
        index = self._slot(key)
        if self._keys[index] is _EMPTY or self._keys[index] is _DELETED:
            return default
        return self._values[index]

    def delete(self, key: Any) -> bool:
        index = self._slot(key)
        if self._keys[index] is _EMPTY or self._keys[index] is _DELETED:
            return False
        self._keys[index] = _DELETED          # tombstone, NOT _EMPTY
        self._values[index] = None
        self._size -= 1
        return True

    def _resize(self, capacity: int) -> None:
        pairs = [(k, v) for k, v in zip(self._keys, self._values)
                 if k is not _EMPTY and k is not _DELETED]
        self._capacity = capacity
        self._keys = [_EMPTY] * capacity
        self._values = [None] * capacity
        self._size = 0
        for key, value in pairs:
            self.put(key, value)

    def __len__(self) -> int:
        return self._size

    def layout(self) -> str:
        marks = []
        for key in self._keys:
            if key is _EMPTY:
                marks.append("·")
            elif key is _DELETED:
                marks.append("x")
            else:
                marks.append(str(key)[0])
        return " ".join(marks)


# ---------------------------------------------------------------------------
# 3. A set is a hash table that threw the values away
# ---------------------------------------------------------------------------

class HashSet:
    """Membership only. Same machinery, half the storage."""

    def __init__(self, items=None) -> None:
        self._table = HashTable()
        for item in (items or []):
            self.add(item)

    def add(self, item: Any) -> None:
        self._table.put(item, True)          # the value is a placeholder

    def discard(self, item: Any) -> None:
        self._table.delete(item)

    def __contains__(self, item: Any) -> bool:
        return item in self._table

    def __len__(self) -> int:
        return len(self._table)

    def __iter__(self) -> Iterator[Any]:
        return iter(self._table)

    def __repr__(self) -> str:
        return "HashSet({" + ", ".join(repr(x) for x in self) + "})"


# ---------------------------------------------------------------------------
# 4. What hashing unlocks: O(n^2) collapses to O(n)
# ---------------------------------------------------------------------------

def two_sum(nums: List[int], target: int) -> Optional[Tuple[int, int]]:
    """O(n) with a dict — one pass, no sorting required.

    The array version needed a sorted input and two pointers. Here the dict
    answers "have I already seen the number that completes this pair?" in O(1).
    """
    seen = {}                                  # value -> index
    for i, value in enumerate(nums):
        if target - value in seen:
            return (seen[target - value], i)
        seen[value] = i
    return None


def first_unique(text: str) -> Optional[str]:
    """Count once, then scan once. O(n) instead of O(n^2)."""
    counts = Counter(text)
    for char in text:
        if counts[char] == 1:
            return char
    return None


def group_anagrams(words: List[str]) -> List[List[str]]:
    """The key is the INSIGHT: sorted letters identify an anagram class."""
    groups = defaultdict(list)
    for word in words:
        groups["".join(sorted(word))].append(word)
    return list(groups.values())


def has_duplicates(items: List[Any]) -> bool:
    """Set membership makes this one line and O(n)."""
    return len(set(items)) != len(items)


def memoized_fib(n: int, cache: Optional[dict] = None) -> int:
    """A dict turns exponential recursion into linear. This is what
    functools.lru_cache does for you."""
    if cache is None:
        cache = {}
    if n in cache:
        return cache[n]
    cache[n] = n if n < 2 else memoized_fib(n - 1, cache) + memoized_fib(n - 2, cache)
    return cache[n]


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def _demo() -> None:
    line = "-" * 70

    print(line)
    print("1. THE HASH FUNCTION")
    print(line)
    for key in ["apple", "banana", 42, (1, 2)]:
        h = hash(key)
        print(f"  hash({key!r:9}) = {h:>22}   % 8 -> bucket {h % 8}")
    print("  Deterministic within a run: same key, same bucket, every time.\n")

    code = "print(hash('apple') % 8)"
    runs = [subprocess.run([sys.executable, "-c", code], capture_output=True,
                           text=True).stdout.strip() for _ in range(3)]
    print(f"  hash('apple') % 8 in three FRESH processes: {', '.join(runs)}")
    print("  String hashing is randomized per process (PYTHONHASHSEED) to")
    print("  defend against hash-flooding attacks. Never persist a hash().\n")

    print(line)
    print("2. BUCKETS, COLLISIONS AND RESIZING")
    print(line)
    table = HashTable(capacity=8)
    words = ["red", "green", "blue", "cyan", "gold", "grey", "pink"]
    for i, word in enumerate(words):
        table.put(word, i)
    print(f"  inserted {len(words)} keys — started at capacity 8, now {table._capacity}")
    print(f"  bucket sizes      {table.bucket_sizes()}")
    print(f"  load factor       {table.load_factor:.2f}")
    print(f"  collisions        {table.collisions}")
    print(f"  resizes           {table.resizes}")
    print(f"  longest chain     {table.longest_chain()}  <- this is the lookup cost")
    print(f"  get('blue')       {table.get('blue')}")
    print(f"  'gold' in table   {'gold' in table}")
    print(f"  delete('gold')    {table.delete('gold')} -> len {len(table)}\n")

    print(line)
    print("3. WORST CASE: WHEN EVERY KEY COLLIDES")
    print(line)
    bad = BadHashTable(capacity=8)
    for i, word in enumerate(words):
        bad.put(word, i)
    print(f"  BadHashTable bucket sizes  {bad.bucket_sizes()}")
    print(f"  longest chain              {bad.longest_chain()}  <- a linear scan")
    print("  Same code, same keys, one broken hash function. O(1) became O(n).\n")

    print(line)
    print("4. OPEN ADDRESSING — probing and tombstones")
    print(line)
    probe = LinearProbeTable(capacity=8)
    for i, word in enumerate(["red", "green", "blue", "cyan"]):
        probe.put(word, i)
    print(f"  slots            {probe.layout()}   (· empty, x tombstone)")
    probe.delete("green")
    print(f"  after delete     {probe.layout()}")
    print(f"  get('cyan')      {probe.get('cyan')}   <- still found, probes crossed the tombstone")
    print("  Clearing that slot instead would have orphaned every key past it.\n")

    print(line)
    print("5. SETS — a hash table with the values thrown away")
    print(line)
    hs = HashSet(["red", "green", "blue"])
    print(f"  built            {hs}")
    print(f"  'red' in hs      {'red' in hs}   O(1)")
    print(f"  'teal' in hs     {'teal' in hs}   O(1)")

    a, b = {1, 2, 3, 4}, {3, 4, 5}
    print(f"  a = {a}   b = {b}")
    print(f"  a | b  union         {a | b}")
    print(f"  a & b  intersection  {a & b}")
    print(f"  a - b  difference    {a - b}")
    print(f"  a ^ b  symmetric     {a ^ b}")
    print(f"  a <= b subset        {a <= b}\n")

    print(line)
    print("6. WHAT HASHING UNLOCKS")
    print(line)
    print(f"  two_sum([2,7,11,15], 9)          {two_sum([2, 7, 11, 15], 9)}")
    print(f"  first_unique('swiss')            {first_unique('swiss')!r}")
    print(f"  group_anagrams([eat,tea,tan,ate]) {group_anagrams(['eat', 'tea', 'tan', 'ate'])}")
    print(f"  has_duplicates([1,2,3,2])        {has_duplicates([1, 2, 3, 2])}")
    print(f"  memoized_fib(90)                 {memoized_fib(90)}")
    print("  Without the cache that last call would take longer than the")
    print("  age of the universe. With it, 90 additions.\n")

    print(line)
    print("7. MEMBERSHIP: list vs set, MEASURED")
    print(line)
    n = 20_000
    as_list = list(range(n))
    as_set = set(as_list)
    targets = range(0, n, n // 200)

    start = time.perf_counter()
    for t in targets:
        t in as_list
    list_seconds = time.perf_counter() - start

    start = time.perf_counter()
    for t in targets:
        t in as_set
    set_seconds = time.perf_counter() - start

    print(f"  200 membership tests against {n:,} items:")
    print(f"    x in list   {list_seconds * 1000:8.2f} ms   O(n) per test")
    print(f"    x in set    {set_seconds * 1000:8.2f} ms   O(1) per test")
    if set_seconds > 0:
        print(f"    set is ~{list_seconds / set_seconds:.0f}x faster, and the gap grows with n.\n")

    print(line)
    print("8. TRAPS")
    print(line)
    try:
        {[1, 2]: "nope"}
    except TypeError as error:
        print(f"  list as a key    TypeError: {error}")
    print("  Mutable objects are unhashable — a key that can change would")
    print("  drift away from its own bucket. Use a tuple.\n")

    collapsed = {1: "int", 1.0: "float", True: "bool"}
    print(f"  {{1: 'int', 1.0: 'float', True: 'bool'}}  ->  {collapsed}")
    print(f"  because hash(1) == hash(1.0) == hash(True) == {hash(1)} and they compare equal.")
    print("  Three writes, one entry: the FIRST key is kept, the LAST value wins.\n")

    nan = float("nan")
    print(f"  {{nan: 'x'}} lookup with a DIFFERENT nan: "
          f"{float('nan') in {nan: 'x'}}   (nan != nan)")
    print(f"  ...but with the SAME object:              {nan in {nan: 'x'}}   (identity shortcut)")


if __name__ == "__main__":
    _demo()
