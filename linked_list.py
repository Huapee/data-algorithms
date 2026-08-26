"""
Linked Lists — Data Structures & Algorithms
===========================================

Runnable companion to linked_list.html. The sequel to arrays.py.

    python3 linked_list.py

An array buys O(1) indexing with contiguity. A linked list gives contiguity up
and buys O(1) insertion in return. Every cost difference traces back to that.

Covers all three shapes: singly linked, doubly linked, and circular.
"""

from typing import Any, Iterator, Optional


# ---------------------------------------------------------------------------
# 1. The node — the entire idea in five lines
# ---------------------------------------------------------------------------

class Node:
    """One link: a value, and the address of whoever comes next.

    __slots__ tells Python not to give each node a __dict__. With millions of
    nodes that saves real memory -- worth knowing, since overhead per element
    is one of the linked list's genuine weaknesses.
    """

    __slots__ = ("value", "next")

    def __init__(self, value: Any, next: Optional["Node"] = None) -> None:
        self.value = value
        self.next = next

    def __repr__(self) -> str:
        return f"Node({self.value!r})"


# ---------------------------------------------------------------------------
# 2. Singly linked list
# ---------------------------------------------------------------------------

class SinglyLinkedList:
    """A chain of nodes, tracked by head and tail.

    Keeping a `tail` reference is what turns append from O(n) into O(1).
    Keeping `_size` is what turns len() from O(n) into O(1). Both are just
    bookkeeping -- but forgetting to update them is the classic bug.
    """

    def __init__(self, values=None) -> None:
        self.head: Optional[Node] = None
        self.tail: Optional[Node] = None
        self._size = 0
        for value in (values or []):
            self.append(value)

    # -- inspection ---------------------------------------------------------

    def __len__(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[Any]:
        """Traversal: the only way through a linked list. O(n)."""
        node = self.head
        while node is not None:
            yield node.value
            node = node.next

    def __repr__(self) -> str:
        return " -> ".join(repr(v) for v in self) + " -> None" if self.head else "None (empty)"

    def get(self, index: int) -> Any:
        """O(n). There is no address arithmetic here -- you must walk."""
        if not 0 <= index < self._size:
            raise IndexError("index out of range")
        node = self.head
        for _ in range(index):
            node = node.next
        return node.value

    def find(self, value: Any) -> Optional[Node]:
        """O(n) scan, same as an unsorted array."""
        node = self.head
        while node is not None:
            if node.value == value:
                return node
            node = node.next
        return None

    # -- insertion ----------------------------------------------------------

    def prepend(self, value: Any) -> None:
        """O(1) — the linked list's headline advantage over an array.

        Nothing shifts. One new node points at the old head, and it is done.
        """
        self.head = Node(value, self.head)
        if self.tail is None:
            self.tail = self.head
        self._size += 1

    def append(self, value: Any) -> None:
        """O(1) *because* we keep a tail pointer. Without one it is O(n)."""
        node = Node(value)
        if self.tail is None:
            self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self._size += 1

    def insert_after(self, node: Node, value: Any) -> None:
        """O(1) — given the node. Finding the node is the O(n) part."""
        node.next = Node(value, node.next)
        if node is self.tail:
            self.tail = node.next
        self._size += 1

    # -- removal ------------------------------------------------------------

    def pop_front(self) -> Any:
        """O(1) — move the head forward one link."""
        if self.head is None:
            raise IndexError("pop from empty list")
        node = self.head
        self.head = node.next
        if self.head is None:
            self.tail = None
        self._size -= 1
        return node.value

    def remove(self, value: Any) -> bool:
        """O(n). Uses a dummy node so deleting the head needs no special case.

        The dummy sits in front of the real head, so `prev` always exists and
        the loop body is identical for every position. This trick removes more
        linked-list bugs than any other single habit.
        """
        dummy = Node(None, self.head)
        prev = dummy
        while prev.next is not None:
            if prev.next.value == value:
                if prev.next is self.tail:
                    self.tail = prev if prev is not dummy else None
                prev.next = prev.next.next
                self.head = dummy.next
                self._size -= 1
                return True
            prev = prev.next
        return False

    # -- rearrangement ------------------------------------------------------

    def reverse(self) -> None:
        """O(n) time, O(1) space. Re-point every arrow backwards, in one pass.

        Three cursors: prev (done), curr (working on), nxt (saved so the chain
        is not lost the instant curr.next is overwritten).
        """
        prev, curr = None, self.head
        self.head, self.tail = self.tail, self.head
        while curr is not None:
            nxt = curr.next     # save it BEFORE cutting the link
            curr.next = prev    # flip the arrow
            prev = curr         # advance both cursors
            curr = nxt
        # prev now holds the old last node = the new head


# ---------------------------------------------------------------------------
# 3. Doubly linked list — pay one pointer, get O(1) removal
# ---------------------------------------------------------------------------

class DNode:
    __slots__ = ("value", "prev", "next")

    def __init__(self, value: Any) -> None:
        self.value = value
        self.prev: Optional["DNode"] = None
        self.next: Optional["DNode"] = None


class DoublyLinkedList:
    """Each node knows both neighbours, so a node can unlink itself in O(1).

    That is exactly what an LRU cache needs, and it is how collections.deque
    gets O(1) at both ends.
    """

    def __init__(self, values=None) -> None:
        self.head: Optional[DNode] = None
        self.tail: Optional[DNode] = None
        self._size = 0
        for value in (values or []):
            self.append(value)

    def __len__(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[Any]:
        node = self.head
        while node is not None:
            yield node.value
            node = node.next

    def __repr__(self) -> str:
        return " <-> ".join(repr(v) for v in self) if self.head else "empty"

    def append(self, value: Any) -> DNode:
        """O(1)."""
        node = DNode(value)
        if self.tail is None:
            self.head = self.tail = node
        else:
            node.prev = self.tail
            self.tail.next = node
            self.tail = node
        self._size += 1
        return node

    def appendleft(self, value: Any) -> DNode:
        """O(1)."""
        node = DNode(value)
        if self.head is None:
            self.head = self.tail = node
        else:
            node.next = self.head
            self.head.prev = node
            self.head = node
        self._size += 1
        return node

    def unlink(self, node: DNode) -> Any:
        """O(1) removal of a node you already hold — impossible when singly linked."""
        if node.prev is not None:
            node.prev.next = node.next
        else:
            self.head = node.next
        if node.next is not None:
            node.next.prev = node.prev
        else:
            self.tail = node.prev
        node.prev = node.next = None
        self._size -= 1
        return node.value

    def backwards(self) -> Iterator[Any]:
        node = self.tail
        while node is not None:
            yield node.value
            node = node.prev


# ---------------------------------------------------------------------------
# 4. Two-pointer patterns — where linked-list interview questions live
# ---------------------------------------------------------------------------

def find_middle(head: Optional[Node]) -> Optional[Node]:
    """Fast/slow pointers. One pass, O(1) space — no length needed first.

    Slow moves one step, fast moves two. When fast falls off the end, slow is
    standing on the middle. For even lengths this returns the second middle.
    """
    slow = fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
    return slow


def has_cycle(head: Optional[Node]) -> bool:
    """Floyd's tortoise and hare. O(n) time, O(1) space.

    If there is a loop, the fast pointer laps the slow one and they collide.
    If there is not, fast simply reaches the end.
    """
    slow = fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            return True
    return False


def cycle_start(head: Optional[Node]) -> Optional[Node]:
    """Floyd, part two: where the loop begins.

    After a collision, reset one pointer to the head and step both one at a
    time. They meet at the entry to the cycle.
    """
    slow = fast = head
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            slow = head
            while slow is not fast:
                slow = slow.next
                fast = fast.next
            return slow
    return None


def nth_from_end(head: Optional[Node], n: int) -> Optional[Node]:
    """Gap pointers: start `lead` n steps ahead, then move both together."""
    lead = head
    for _ in range(n):
        if lead is None:
            return None
        lead = lead.next
    trail = head
    while lead is not None:
        lead = lead.next
        trail = trail.next
    return trail


def reverse_nodes(head: Optional[Node]) -> Optional[Node]:
    """The bare-node version of the reversal above. Returns the new head."""
    prev, curr = None, head
    while curr is not None:
        curr.next, prev, curr = prev, curr, curr.next
    return prev


def merge_sorted(a: Optional[Node], b: Optional[Node]) -> Optional[Node]:
    """Merge two sorted chains by relinking — no new nodes, O(1) extra space.

    The dummy head means we never test "is this the first node?" inside the loop.
    """
    dummy = Node(None)
    tail = dummy
    while a is not None and b is not None:
        if a.value <= b.value:
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a if a is not None else b   # attach whatever is left
    return dummy.next


def to_list(head: Optional[Node]) -> list:
    out = []
    while head is not None:
        out.append(head.value)
        head = head.next
    return out


def from_list(values) -> Optional[Node]:
    head = None
    for value in reversed(values):
        head = Node(value, head)
    return head


# ---------------------------------------------------------------------------
# 5. Circular linked list — the chain bites its own tail
# ---------------------------------------------------------------------------

class CircularLinkedList:
    """Singly linked, but the last node points back at the first.

    There is no None terminator, so there is no "end" -- only a lap. The one
    design decision worth copying: store `tail`, not `head`. Because
    tail.next IS the head, a single pointer gives O(1) access to BOTH ends.
    A plain singly linked list needs two pointers to manage that.
    """

    def __init__(self, values=None) -> None:
        self.tail: Optional[Node] = None      # tail.next is the head
        self._size = 0
        for value in (values or []):
            self.append(value)

    # -- inspection ---------------------------------------------------------

    @property
    def head(self) -> Optional[Node]:
        return self.tail.next if self.tail is not None else None

    def __len__(self) -> int:
        return self._size

    def __iter__(self) -> Iterator[Any]:
        """Traversal needs a do-while shape: act first, THEN test.

        `while node is not None` never terminates here -- nothing is ever None.
        Instead, stop when you arrive back where you started.
        """
        if self.tail is None:
            return
        node = self.tail.next
        while True:
            yield node.value
            node = node.next
            if node is self.tail.next:        # completed one full lap
                break

    def __repr__(self) -> str:
        if self.tail is None:
            return "empty (circular)"
        return " -> ".join(repr(v) for v in self) + " -┐ (back to head)"

    # -- mutation -----------------------------------------------------------

    def append(self, value: Any) -> None:
        """O(1). Insert after the tail, then the new node becomes the tail."""
        node = Node(value)
        if self.tail is None:
            node.next = node                  # a one-node ring points at itself
            self.tail = node
        else:
            node.next = self.tail.next        # new node points at the head
            self.tail.next = node
            self.tail = node
        self._size += 1

    def appendleft(self, value: Any) -> None:
        """O(1). Identical to append -- except the tail does NOT move.

        That is the whole trick: in a ring, "front" and "back" are the same
        position seen from either side of the tail pointer.
        """
        node = Node(value)
        if self.tail is None:
            node.next = node
            self.tail = node
        else:
            node.next = self.tail.next
            self.tail.next = node
        self._size += 1

    def pop_front(self) -> Any:
        """O(1). Unlink the node the tail points at."""
        if self.tail is None:
            raise IndexError("pop from empty list")
        head = self.tail.next
        if head is self.tail:                 # last node standing
            self.tail = None
        else:
            self.tail.next = head.next
        self._size -= 1
        return head.value

    def rotate(self, steps: int = 1) -> None:
        """Advance the tail. O(steps) — and nothing is ever copied or moved.

        Rotating an array by one is O(n). Here it is one pointer assignment,
        which is exactly why round-robin schedulers like this structure.
        """
        if self.tail is None:
            return
        for _ in range(steps % self._size):
            self.tail = self.tail.next

    def remove(self, value: Any) -> bool:
        """O(n). Walk with prev, and stop after exactly one lap."""
        if self.tail is None:
            return False
        prev, node = self.tail, self.tail.next
        for _ in range(self._size):
            if node.value == value:
                if node is node.next:         # removing the only node
                    self.tail = None
                else:
                    prev.next = node.next
                    if node is self.tail:
                        self.tail = prev
                self._size -= 1
                return True
            prev, node = node, node.next
        return False


def josephus(n: int, k: int) -> int:
    """The classic circular-list problem, solved by actually building the ring.

    n people stand in a circle; every k-th is eliminated until one remains.
    Returns the survivor's original position (1-indexed).
    """
    ring = CircularLinkedList(range(1, n + 1))
    while len(ring) > 1:
        ring.rotate(k - 1)        # step to the node BEFORE the k-th
        ring.pop_front()          # eliminate the k-th
    return ring.head.value


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def _demo() -> None:
    line = "-" * 70

    print(line)
    print("1. SINGLY LINKED LIST")
    print(line)
    sll = SinglyLinkedList(["b", "c", "d"])
    print(f"  built                {sll}")
    sll.prepend("a")
    print(f"  prepend('a')  O(1)   {sll}          <- nothing shifted")
    sll.append("e")
    print(f"  append('e')   O(1)   {sll}   <- thanks to the tail pointer")
    print(f"  get(2)        O(n)   {sll.get(2)!r}                            <- had to walk there")
    sll.remove("c")
    print(f"  remove('c')   O(n)   {sll}")
    print(f"  pop_front()   O(1)   {sll.pop_front()!r} removed -> {sll}")
    sll.reverse()
    print(f"  reverse()     O(n)   {sll}")
    print(f"  len()         O(1)   {len(sll)}\n")

    print(line)
    print("2. DOUBLY LINKED LIST")
    print(line)
    dll = DoublyLinkedList([2, 3, 4])
    dll.appendleft(1)
    dll.append(5)
    print(f"  forwards             {dll}")
    print(f"  backwards            {list(dll.backwards())}")
    node = dll.head.next.next            # the node holding 3
    print(f"  unlink(node 3) O(1)  {dll.unlink(node)} removed -> {dll}")
    print("  A singly linked list cannot do that without first finding prev.\n")

    print(line)
    print("3. TWO-POINTER PATTERNS")
    print(line)
    chain = from_list([1, 2, 3, 4, 5, 6, 7])
    print(f"  chain                {to_list(chain)}")
    print(f"  find_middle          {find_middle(chain).value}       (fast/slow, one pass)")
    print(f"  nth_from_end(2)      {nth_from_end(chain, 2).value}       (gap pointers)")
    print(f"  has_cycle            {has_cycle(chain)}")

    looped = from_list([1, 2, 3, 4, 5])
    node = looped
    while node.next is not None:         # tie the tail back to the 3rd node
        node = node.next
    node.next = looped.next.next
    print(f"  has_cycle (looped)   {has_cycle(looped)}")
    print(f"  cycle_start          value {cycle_start(looped).value}  (Floyd, part two)")

    merged = merge_sorted(from_list([1, 4, 7]), from_list([2, 3, 9]))
    print(f"  merge_sorted         {to_list(merged)}")
    print(f"  reverse_nodes        {to_list(reverse_nodes(from_list([1, 2, 3, 4])))}\n")

    print(line)
    print("4. CIRCULAR LINKED LIST")
    print(line)
    ring = CircularLinkedList([1, 2, 3, 4, 5])
    print(f"  built                {ring}")
    print(f"  head  O(1)           {ring.head.value}      (tail.next IS the head)")
    print(f"  tail  O(1)           {ring.tail.value}      (one pointer, both ends)")
    ring.rotate()
    print(f"  rotate()  O(1)       {ring}   <- nothing moved, one assignment")
    ring.rotate(2)
    print(f"  rotate(2)            {ring}")
    ring.appendleft(0)
    print(f"  appendleft(0) O(1)   {ring}")
    ring.remove(4)
    print(f"  remove(4)     O(n)   {ring}")
    print(f"  has_cycle(ring)      {has_cycle(ring.head)}   <- True BY DESIGN, not a bug")
    print(f"  josephus(n=7, k=2)   survivor is person {josephus(7, 2)}\n")

    print(line)
    print("5. THE COST FLIP")
    print(line)
    print("  operation              array          linked list")
    print("  ---------------------  -------------  -------------")
    print("  read arr[i]            O(1)           O(n)")
    print("  insert at front        O(n)           O(1)")
    print("  insert after a node    O(n)           O(1)")
    print("  append at end          O(1) amort.    O(1) with tail")
    print("  memory per element     1 value        1 value + 1-2 pointers")
    print("  cache locality         excellent      poor")
    print()
    print("  A circular list adds: O(1) rotate, O(1) access to both ends")
    print("  from one pointer, and no terminator to check while traversing.")


if __name__ == "__main__":
    _demo()
