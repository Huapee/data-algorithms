"""
Stacks & Queues — Data Structures & Algorithms
==============================================

Runnable companion to stack_queue.html. Part 03, after arrays.py and
linked_list.py.

    python3 stack_queue.py

Neither of these is new storage. Both are an array or a linked list with a
rule bolted on about WHICH END you are allowed to touch. The rule is the
whole data structure.
"""

import heapq
import time
from collections import deque
from typing import Any, Iterator, List, Optional


# ---------------------------------------------------------------------------
# 1. Stack — Last In, First Out
# ---------------------------------------------------------------------------

class Stack:
    """LIFO. Everything happens at one end, so everything is O(1).

    Backed by a Python list, because a list's fast end (append/pop) is exactly
    the end a stack needs. No shifting ever occurs.
    """

    def __init__(self, items=None) -> None:
        self._items: List[Any] = list(items or [])

    def push(self, value: Any) -> None:
        """O(1) amortized — same cost as list.append."""
        self._items.append(value)

    def pop(self) -> Any:
        """O(1) — nothing sits after the top, so nothing shifts."""
        if not self._items:
            raise IndexError("pop from empty stack")
        return self._items.pop()

    def peek(self) -> Any:
        """Look without removing. O(1)."""
        if not self._items:
            raise IndexError("peek at empty stack")
        return self._items[-1]

    def is_empty(self) -> bool:
        return not self._items

    def __len__(self) -> int:
        return len(self._items)

    def __repr__(self) -> str:
        return f"Stack(bottom {self._items} top)"


class LinkedStack:
    """The same rule on a linked list: push and pop are both `prepend`.

    Proof that a stack is a rule, not a layout -- swapping the backing store
    changes nothing about the interface or the complexity.
    """

    class _Node:
        __slots__ = ("value", "next")

        def __init__(self, value, next=None):
            self.value = value
            self.next = next

    def __init__(self) -> None:
        self._top = None
        self._size = 0

    def push(self, value: Any) -> None:
        self._top = LinkedStack._Node(value, self._top)
        self._size += 1

    def pop(self) -> Any:
        if self._top is None:
            raise IndexError("pop from empty stack")
        node = self._top
        self._top = node.next
        self._size -= 1
        return node.value

    def peek(self) -> Any:
        if self._top is None:
            raise IndexError("peek at empty stack")
        return self._top.value

    def __len__(self) -> int:
        return self._size


class MinStack:
    """A stack that also reports its minimum in O(1).

    The trick: push the running minimum alongside each value, so the answer is
    always sitting on top. Costs one extra number per entry, buys O(1) min.
    """

    def __init__(self) -> None:
        self._stack: List[tuple] = []      # (value, min so far)

    def push(self, value: Any) -> None:
        smallest = value if not self._stack else min(value, self._stack[-1][1])
        self._stack.append((value, smallest))

    def pop(self) -> Any:
        return self._stack.pop()[0]

    def minimum(self) -> Any:
        """O(1) — no scanning."""
        return self._stack[-1][1]


# ---------------------------------------------------------------------------
# 2. Queue — First In, First Out
# ---------------------------------------------------------------------------

class Queue:
    """FIFO. Add at the back, remove from the front.

    Backed by collections.deque, NOT a list. A list's front is its slow end:
    list.pop(0) shifts every remaining element left, making it O(n).
    A deque is a doubly linked list of blocks, so both ends are O(1).
    """

    def __init__(self, items=None) -> None:
        self._items = deque(items or [])

    def enqueue(self, value: Any) -> None:
        """O(1) — join the back of the line."""
        self._items.append(value)

    def dequeue(self) -> Any:
        """O(1) — serve the front of the line."""
        if not self._items:
            raise IndexError("dequeue from empty queue")
        return self._items.popleft()

    def peek(self) -> Any:
        if not self._items:
            raise IndexError("peek at empty queue")
        return self._items[0]

    def is_empty(self) -> bool:
        return not self._items

    def __len__(self) -> int:
        return len(self._items)

    def __repr__(self) -> str:
        return f"Queue(front {list(self._items)} back)"


class TwoStackQueue:
    """A FIFO queue built from two LIFO stacks. Amortized O(1) per operation.

    `_inbox` receives pushes. `_outbox` serves pops. When the outbox runs dry,
    tip the entire inbox into it -- the pour reverses the order, which turns
    LIFO into FIFO.

    A single transfer is O(n), but each element is moved between the stacks
    exactly once in its lifetime, so the cost averages out to O(1). Same
    amortization argument as the array's doubling growth.
    """

    def __init__(self) -> None:
        self._inbox: List[Any] = []
        self._outbox: List[Any] = []

    def enqueue(self, value: Any) -> None:
        """Always O(1)."""
        self._inbox.append(value)

    def dequeue(self) -> Any:
        """Amortized O(1); O(n) on the transfer."""
        if not self._outbox:
            if not self._inbox:
                raise IndexError("dequeue from empty queue")
            while self._inbox:                     # the pour reverses order
                self._outbox.append(self._inbox.pop())
        return self._outbox.pop()

    def __len__(self) -> int:
        return len(self._inbox) + len(self._outbox)


class RingBuffer:
    """A fixed-capacity queue on a plain array. No allocation after setup.

    Two indices chase each other around the array, wrapping with `% capacity`.
    Nothing shifts and nothing is allocated, which is why audio pipelines,
    network stacks and log collectors use this shape.
    """

    def __init__(self, capacity: int) -> None:
        self._slots: List[Any] = [None] * capacity
        self._capacity = capacity
        self._head = 0        # where the next dequeue reads
        self._size = 0

    def enqueue(self, value: Any) -> None:
        """O(1). Overwrites the oldest entry when full -- the usual policy."""
        tail = (self._head + self._size) % self._capacity
        self._slots[tail] = value
        if self._size == self._capacity:
            self._head = (self._head + 1) % self._capacity   # drop the oldest
        else:
            self._size += 1

    def dequeue(self) -> Any:
        """O(1)."""
        if self._size == 0:
            raise IndexError("dequeue from empty buffer")
        value = self._slots[self._head]
        self._slots[self._head] = None
        self._head = (self._head + 1) % self._capacity
        self._size -= 1
        return value

    def __len__(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[Any]:
        for i in range(self._size):
            yield self._slots[(self._head + i) % self._capacity]

    def __repr__(self) -> str:
        return f"RingBuffer({list(self)}) head={self._head} size={self._size}/{self._capacity}"


# ---------------------------------------------------------------------------
# 3. What stacks are actually for
# ---------------------------------------------------------------------------

def balanced_brackets(text: str) -> bool:
    """The canonical stack problem. O(n) time, O(n) space.

    Every opener is pushed; every closer must match the most recent opener --
    which is precisely what "top of the stack" means.
    """
    pairs = {")": "(", "]": "[", "}": "{"}
    stack: List[str] = []
    for char in text:
        if char in "([{":
            stack.append(char)
        elif char in pairs:
            if not stack or stack.pop() != pairs[char]:
                return False
    return not stack


def evaluate_rpn(tokens: List[str]) -> int:
    """Reverse Polish notation, e.g. ["3", "4", "+", "2", "*"] -> 14.

    Push numbers; on an operator, pop the two most recent. This is how stack
    machines and bytecode interpreters actually evaluate expressions.
    """
    stack: List[int] = []
    for token in tokens:
        if token in {"+", "-", "*", "/"}:
            right = stack.pop()
            left = stack.pop()
            if token == "+":
                stack.append(left + right)
            elif token == "-":
                stack.append(left - right)
            elif token == "*":
                stack.append(left * right)
            else:
                stack.append(int(left / right))     # truncate toward zero
        else:
            stack.append(int(token))
    return stack.pop()


def to_binary(n: int) -> str:
    """Digits come out backwards, so a stack puts them right again."""
    if n == 0:
        return "0"
    stack: List[str] = []
    while n > 0:
        stack.append(str(n % 2))
        n //= 2
    return "".join(reversed(stack))


def next_greater(nums: List[int]) -> List[int]:
    """Monotonic stack: for each item, the next larger value to its right.

    O(n), not O(n^2). The stack holds indices still waiting for an answer, and
    is kept decreasing -- so one new value can resolve several pending ones.
    """
    result = [-1] * len(nums)
    waiting: List[int] = []              # indices, values decreasing
    for i, value in enumerate(nums):
        while waiting and nums[waiting[-1]] < value:
            result[waiting.pop()] = value
        waiting.append(i)
    return result


# ---------------------------------------------------------------------------
# 4. Same traversal, different container
# ---------------------------------------------------------------------------

GRAPH = {
    "A": ["B", "C"],
    "B": ["D", "E"],
    "C": ["F"],
    "D": [],
    "E": ["F"],
    "F": [],
}


def dfs(graph: dict, start: str) -> List[str]:
    """Depth first: a STACK. Explore the newest lead before the older ones."""
    seen, order = {start}, []
    frontier = [start]                       # <- a stack
    while frontier:
        node = frontier.pop()                # <- newest out
        order.append(node)
        for neighbour in reversed(graph[node]):
            if neighbour not in seen:
                seen.add(neighbour)
                frontier.append(neighbour)
    return order


def bfs(graph: dict, start: str) -> List[str]:
    """Breadth first: a QUEUE. Same code -- one line differs."""
    seen, order = {start}, []
    frontier = deque([start])                # <- a queue
    while frontier:
        node = frontier.popleft()            # <- oldest out
        order.append(node)
        for neighbour in graph[node]:
            if neighbour not in seen:
                seen.add(neighbour)
                frontier.append(neighbour)
    return order


# ---------------------------------------------------------------------------
# 5. The performance claim, measured
# ---------------------------------------------------------------------------

def measure_queue_ends(n: int = 20_000) -> tuple:
    """list.pop(0) is O(n) per call; deque.popleft() is O(1). Prove it."""
    as_list = list(range(n))
    start = time.perf_counter()
    while as_list:
        as_list.pop(0)                       # shifts everything left, every time
    list_seconds = time.perf_counter() - start

    as_deque = deque(range(n))
    start = time.perf_counter()
    while as_deque:
        as_deque.popleft()                   # unlink one node
    deque_seconds = time.perf_counter() - start

    return list_seconds, deque_seconds


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def _demo() -> None:
    line = "-" * 70

    print(line)
    print("1. STACK — last in, first out")
    print(line)
    stack = Stack()
    for plate in ["A", "B", "C"]:
        stack.push(plate)
        print(f"  push({plate!r})   {stack}")
    print(f"  peek()      {stack.peek()!r}   <- top, not removed")
    print(f"  pop()       {stack.pop()!r} removed -> {stack}")
    print(f"  pop()       {stack.pop()!r} removed -> {stack}")

    linked = LinkedStack()
    for value in (1, 2, 3):
        linked.push(value)
    print(f"  LinkedStack same rule, different storage: pop() -> {linked.pop()}")

    ms = MinStack()
    for value in (5, 2, 8, 1):
        ms.push(value)
    print(f"  MinStack    minimum() -> {ms.minimum()} in O(1)")
    ms.pop()
    print(f"  after pop() minimum() -> {ms.minimum()}\n")

    print(line)
    print("2. QUEUE — first in, first out")
    print(line)
    queue = Queue()
    for person in ["Ada", "Bo", "Cy"]:
        queue.enqueue(person)
        print(f"  enqueue({person!r:7}) {queue}")
    print(f"  dequeue()       {queue.dequeue()!r} served -> {queue}")
    print(f"  peek()          {queue.peek()!r}   <- next to be served\n")

    print(line)
    print("3. A QUEUE FROM TWO STACKS")
    print(line)
    tsq = TwoStackQueue()
    for value in (1, 2, 3):
        tsq.enqueue(value)
    print(f"  enqueued 1, 2, 3     inbox={tsq._inbox} outbox={tsq._outbox}")
    first = tsq.dequeue()
    print(f"  dequeue() -> {first}         inbox={tsq._inbox} outbox={tsq._outbox}  <- the pour")
    print(f"  dequeue() -> {tsq.dequeue()}         outbox={tsq._outbox}  <- now free")
    print("  Each element moves between stacks once => amortized O(1).\n")

    print(line)
    print("4. RING BUFFER — a fixed-size queue on an array")
    print(line)
    ring = RingBuffer(4)
    for value in (10, 20, 30, 40):
        ring.enqueue(value)
    print(f"  filled          {ring}")
    print(f"  dequeue()       {ring.dequeue()} -> {ring}")
    ring.enqueue(50)
    print(f"  enqueue(50)     {ring}   <- wrapped into the freed slot")
    ring.enqueue(60)
    print(f"  enqueue(60)     {ring}   <- full: oldest dropped\n")

    print(line)
    print("5. WHAT STACKS ARE FOR")
    print(line)
    for text in ["{[()]}", "([)]", "(("]:
        print(f"  balanced_brackets({text!r:8}) -> {balanced_brackets(text)}")
    print(f"  evaluate_rpn(3 4 + 2 *)      -> {evaluate_rpn(['3', '4', '+', '2', '*'])}")
    print(f"  to_binary(37)                -> {to_binary(37)}")
    print(f"  next_greater([2,1,3,0,4])    -> {next_greater([2, 1, 3, 0, 4])}\n")

    print(line)
    print("6. SAME CODE, DIFFERENT CONTAINER")
    print(line)
    print("  graph  A -> B, C   B -> D, E   C -> F   E -> F")
    print(f"  dfs (stack, .pop())       {dfs(GRAPH, 'A')}")
    print(f"  bfs (queue, .popleft())   {bfs(GRAPH, 'A')}")
    print("  One line differs. The container IS the algorithm.\n")

    print(line)
    print("7. PRIORITY QUEUE — served by rank, not arrival")
    print(line)
    heap: List[tuple] = []
    for priority, task in [(3, "email"), (1, "page on-call"), (2, "deploy")]:
        heapq.heappush(heap, (priority, task))
    print("  pushed: (3, email), (1, page on-call), (2, deploy)")
    while heap:
        priority, task = heapq.heappop(heap)
        print(f"    pop -> priority {priority}: {task}")
    print("  heapq: push and pop are O(log n), peek at heap[0] is O(1).\n")

    print(line)
    print("8. THE pop(0) TRAP, MEASURED")
    print(line)
    n = 20_000
    list_seconds, deque_seconds = measure_queue_ends(n)
    print(f"  draining {n:,} items from the front:")
    print(f"    list.pop(0)      {list_seconds * 1000:8.1f} ms   O(n) per call")
    print(f"    deque.popleft()  {deque_seconds * 1000:8.1f} ms   O(1) per call")
    if deque_seconds > 0:
        print(f"    deque is ~{list_seconds / deque_seconds:.0f}x faster, and the gap grows with n.")


if __name__ == "__main__":
    _demo()
