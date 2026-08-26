"""
Trees — Data Structures & Algorithms
====================================

Runnable companion to tree.html. Part 05, after arrays.py, linked_list.py,
stack_queue.py and hash_table.py.

    python3 tree.py

A hash table bought O(1) lookup by throwing away order. A sorted array keeps
order but costs O(n) to insert into. A balanced tree is the compromise that
refuses to choose: O(log n) for search, insert AND delete, with the keys still
in sorted order whenever you ask for them.

The catch is the word "balanced". Everything here is about earning it.
"""

import math
from collections import deque
from typing import Any, Iterator, List, Optional


# ---------------------------------------------------------------------------
# 1. The node, and how to look at a tree
# ---------------------------------------------------------------------------

class Node:
    """A value and two children. That is the entire definition of a tree.

    Compare part 02's linked-list node: one `next` pointer gave a line, two
    child pointers give a hierarchy. One extra pointer, a whole new shape.
    """

    __slots__ = ("key", "left", "right")

    def __init__(self, key: Any) -> None:
        self.key = key
        self.left: Optional["Node"] = None
        self.right: Optional["Node"] = None

    def __repr__(self) -> str:
        return f"Node({self.key!r})"


def render(node: Optional[Node], depth: int = 0) -> List[str]:
    """Draw the tree sideways: root at the left, right subtree on top.

    Tilt your head 90 degrees anticlockwise and it is the usual picture.
    """
    if node is None:
        return []
    lines = render(node.right, depth + 1)
    lines.append("    " * depth + str(node.key))
    lines += render(node.left, depth + 1)
    return lines


def show(node: Optional[Node], indent: str = "    ") -> None:
    for line in render(node):
        print(indent + line)


def height(node: Optional[Node]) -> int:
    """Edges on the longest root-to-leaf path. An empty tree is -1.

    Height is the ONLY number that matters for performance: every operation
    below walks one root-to-leaf path, so every cost is O(height).
    """
    if node is None:
        return -1
    return 1 + max(height(node.left), height(node.right))


# ---------------------------------------------------------------------------
# 2. Binary search tree — the invariant is the whole idea
# ---------------------------------------------------------------------------

class BST:
    """Everything in the left subtree is smaller. Everything right is bigger.

    That single rule, holding at EVERY node, is what lets search discard half
    the remaining tree at each step -- binary search from part 01, made into
    a structure you can also insert into cheaply.
    """

    def __init__(self, keys=None) -> None:
        self.root: Optional[Node] = None
        self._size = 0
        for key in (keys or []):
            self.insert(key)

    def __len__(self) -> int:
        return self._size

    def __contains__(self, key: Any) -> bool:
        return self.search(key) is not None

    def __iter__(self) -> Iterator[Any]:
        """In-order traversal, so iteration yields SORTED keys for free."""
        return iter(self.in_order())

    # -- search -------------------------------------------------------------

    def search(self, key: Any) -> Optional[Node]:
        """O(height). Compare, then discard half the tree. No backtracking."""
        node = self.root
        while node is not None:
            if key == node.key:
                return node
            node = node.left if key < node.key else node.right
        return None

    def minimum(self, node: Optional[Node] = None) -> Optional[Node]:
        """Walk left until you cannot. O(height)."""
        node = node or self.root
        if node is None:
            return None
        while node.left is not None:
            node = node.left
        return node

    def maximum(self, node: Optional[Node] = None) -> Optional[Node]:
        node = node or self.root
        if node is None:
            return None
        while node.right is not None:
            node = node.right
        return node

    # -- insert -------------------------------------------------------------

    def insert(self, key: Any) -> None:
        """O(height). Search for where the key WOULD be, then put it there."""
        if self.root is None:
            self.root = Node(key)
            self._size += 1
            return
        node = self.root
        while True:
            if key == node.key:
                return                          # duplicates ignored
            if key < node.key:
                if node.left is None:
                    node.left = Node(key)
                    self._size += 1
                    return
                node = node.left
            else:
                if node.right is None:
                    node.right = Node(key)
                    self._size += 1
                    return
                node = node.right

    # -- delete: the only operation with real cases -------------------------

    def delete(self, key: Any) -> None:
        """O(height). Three cases, and the third is the interesting one."""
        self.root, removed = self._delete(self.root, key)
        if removed:
            self._size -= 1

    def _delete(self, node: Optional[Node], key: Any):
        if node is None:
            return None, False

        if key < node.key:
            node.left, removed = self._delete(node.left, key)
            return node, removed
        if key > node.key:
            node.right, removed = self._delete(node.right, key)
            return node, removed

        # found it -- now which case?
        if node.left is None:
            return node.right, True             # case 1 & 2: 0 or 1 child
        if node.right is None:
            return node.left, True

        # case 3: two children. Replace this key with its in-order SUCCESSOR
        # (the smallest key in the right subtree) -- the only value that can
        # sit here without breaking the invariant. Then delete the successor,
        # which by definition has no left child, so it is an easy case.
        successor = self.minimum(node.right)
        node.key = successor.key
        node.right, _ = self._delete(node.right, successor.key)
        return node, True

    # -- traversals ---------------------------------------------------------

    def in_order(self) -> List[Any]:
        """Left, self, right -> SORTED. The BST's signature property."""
        out: List[Any] = []

        def walk(node):
            if node is None:
                return
            walk(node.left)
            out.append(node.key)
            walk(node.right)

        walk(self.root)
        return out

    def pre_order(self) -> List[Any]:
        """Self, left, right -> the shape. Use it to copy or serialize a tree."""
        out: List[Any] = []

        def walk(node):
            if node is None:
                return
            out.append(node.key)
            walk(node.left)
            walk(node.right)

        walk(self.root)
        return out

    def post_order(self) -> List[Any]:
        """Left, right, self -> children before parents. Use it to free/delete."""
        out: List[Any] = []

        def walk(node):
            if node is None:
                return
            walk(node.left)
            walk(node.right)
            out.append(node.key)

        walk(self.root)
        return out

    def level_order(self) -> List[Any]:
        """Breadth first, using a QUEUE -- exactly part 03's BFS."""
        if self.root is None:
            return []
        out, frontier = [], deque([self.root])
        while frontier:
            node = frontier.popleft()
            out.append(node.key)
            if node.left:
                frontier.append(node.left)
            if node.right:
                frontier.append(node.right)
        return out

    def in_order_iterative(self) -> List[Any]:
        """The same traversal with an explicit STACK instead of recursion.

        This is the fix for RecursionError on a deep tree -- and proof that
        the recursion was always a stack in disguise (part 03, section 08).
        """
        out, stack, node = [], [], self.root
        while stack or node is not None:
            while node is not None:             # dive left, remembering the way
                stack.append(node)
                node = node.left
            node = stack.pop()
            out.append(node.key)
            node = node.right
        return out

    # -- health checks ------------------------------------------------------

    def height(self) -> int:
        return height(self.root)

    def is_balanced(self) -> bool:
        def check(node) -> int:
            if node is None:
                return -1
            left = check(node.left)
            if left == -2:
                return -2
            right = check(node.right)
            if right == -2 or abs(left - right) > 1:
                return -2
            return 1 + max(left, right)

        return check(self.root) != -2


def is_valid_bst(node: Optional[Node],
                 low: Any = float("-inf"),
                 high: Any = float("inf")) -> bool:
    """Check the invariant properly: compare against a RANGE, not the parent.

    The classic wrong answer only checks node.left.key < node.key. That misses
    a node that is smaller than its parent but too small for its grandparent.
    """
    if node is None:
        return True
    if not low < node.key < high:
        return False
    return (is_valid_bst(node.left, low, node.key)
            and is_valid_bst(node.right, node.key, high))


# ---------------------------------------------------------------------------
# 3. AVL tree — a BST that refuses to become a linked list
# ---------------------------------------------------------------------------

class AVLNode:
    __slots__ = ("key", "left", "right", "height")

    def __init__(self, key: Any) -> None:
        self.key = key
        self.left: Optional["AVLNode"] = None
        self.right: Optional["AVLNode"] = None
        self.height = 0                     # a leaf has height 0


class AVLTree:
    """Self-balancing: no node's subtrees may differ in height by more than 1.

    After each insert, the tree checks that rule on the way back up and fixes
    any violation with a ROTATION -- a local rearrangement of three nodes that
    reduces height while preserving the BST invariant.
    """

    def __init__(self, keys=None) -> None:
        self.root: Optional[AVLNode] = None
        self.rotations = 0
        for key in (keys or []):
            self.insert(key)

    # -- helpers ------------------------------------------------------------

    @staticmethod
    def _h(node: Optional[AVLNode]) -> int:
        return -1 if node is None else node.height

    def _update(self, node: AVLNode) -> None:
        node.height = 1 + max(self._h(node.left), self._h(node.right))

    def _balance(self, node: AVLNode) -> int:
        """Positive = left-heavy, negative = right-heavy. Legal range: -1..1."""
        return self._h(node.left) - self._h(node.right)

    # -- the two rotations --------------------------------------------------

    def _rotate_right(self, y: AVLNode) -> AVLNode:
        """      y            x
                / \\          / \\
               x   C   ->    A   y      B changes parent; order is preserved.
              / \\              / \\
             A   B            B   C
        """
        x = y.left
        y.left = x.right
        x.right = y
        self._update(y)
        self._update(x)
        self.rotations += 1
        return x                                 # x is the new subtree root

    def _rotate_left(self, x: AVLNode) -> AVLNode:
        """The mirror image."""
        y = x.right
        x.right = y.left
        y.left = x
        self._update(x)
        self._update(y)
        self.rotations += 1
        return y

    # -- insert with rebalancing -------------------------------------------

    def insert(self, key: Any) -> None:
        self.root = self._insert(self.root, key)

    def _insert(self, node: Optional[AVLNode], key: Any) -> AVLNode:
        if node is None:
            return AVLNode(key)
        if key < node.key:
            node.left = self._insert(node.left, key)
        elif key > node.key:
            node.right = self._insert(node.right, key)
        else:
            return node                          # duplicate, nothing to do

        self._update(node)
        balance = self._balance(node)

        # four cases, distinguished by WHERE the new key went
        if balance > 1 and key < node.left.key:          # left-left
            return self._rotate_right(node)
        if balance < -1 and key > node.right.key:        # right-right
            return self._rotate_left(node)
        if balance > 1 and key > node.left.key:          # left-right
            node.left = self._rotate_left(node.left)
            return self._rotate_right(node)
        if balance < -1 and key < node.right.key:        # right-left
            node.right = self._rotate_right(node.right)
            return self._rotate_left(node)
        return node

    def in_order(self) -> List[Any]:
        out: List[Any] = []

        def walk(node):
            if node is None:
                return
            walk(node.left)
            out.append(node.key)
            walk(node.right)

        walk(self.root)
        return out

    def height(self) -> int:
        return self._h(self.root)


# ---------------------------------------------------------------------------
# 4. Classic tree algorithms
# ---------------------------------------------------------------------------

def max_depth(node: Optional[Node]) -> int:
    """Nodes on the longest path. The template every tree recursion follows:
    handle the empty case, recurse on both children, combine."""
    if node is None:
        return 0
    return 1 + max(max_depth(node.left), max_depth(node.right))


def invert(node: Optional[Node]) -> Optional[Node]:
    """Mirror the tree. Famous for being a two-line interview question."""
    if node is None:
        return None
    node.left, node.right = invert(node.right), invert(node.left)
    return node


def lowest_common_ancestor(node: Optional[Node], a: Any, b: Any) -> Optional[Node]:
    """In a BST this is O(height): the LCA is the first node that SPLITS them.

    Walk down; while both targets are on the same side, follow that side. The
    moment they diverge -- or you land on one of them -- you are standing on it.
    """
    while node is not None:
        if a < node.key and b < node.key:
            node = node.left
        elif a > node.key and b > node.key:
            node = node.right
        else:
            return node
    return None


def has_path_sum(node: Optional[Node], target: int) -> bool:
    """Any root-to-leaf path adding up to target? Subtract on the way down."""
    if node is None:
        return False
    if node.left is None and node.right is None:
        return node.key == target
    remaining = target - node.key
    return has_path_sum(node.left, remaining) or has_path_sum(node.right, remaining)


def sorted_array_to_bst(values: List[Any]) -> Optional[Node]:
    """Build a PERFECTLY balanced BST from sorted input.

    Take the middle as the root and recurse on the halves -- which is binary
    search, run in reverse to construct instead of to search.
    """
    if not values:
        return None
    middle = len(values) // 2
    node = Node(values[middle])
    node.left = sorted_array_to_bst(values[:middle])
    node.right = sorted_array_to_bst(values[middle + 1:])
    return node


# ---------------------------------------------------------------------------
# 5. A trie — a tree whose EDGES carry the information
# ---------------------------------------------------------------------------

class Trie:
    """Prefix tree. The path from the root spells the key, so lookup costs
    O(length of the word) and does not depend on how many words are stored.

    This is what autocomplete and spell-checkers are built on.
    """

    def __init__(self) -> None:
        self._root: dict = {}
        self._END = "$"

    def insert(self, word: str) -> None:
        node = self._root
        for char in word:
            node = node.setdefault(char, {})
        node[self._END] = True

    def __contains__(self, word: str) -> bool:
        node = self._root
        for char in word:
            if char not in node:
                return False
            node = node[char]
        return self._END in node

    def starts_with(self, prefix: str) -> List[str]:
        """Every stored word beginning with prefix. A hash table cannot do this."""
        node = self._root
        for char in prefix:
            if char not in node:
                return []
            node = node[char]

        found: List[str] = []

        def collect(node: dict, so_far: str) -> None:
            for char, child in node.items():
                if char == self._END:
                    found.append(so_far)
                else:
                    collect(child, so_far + char)

        collect(node, prefix)
        return sorted(found)


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

def _demo() -> None:
    line = "-" * 70

    print(line)
    print("1. A BINARY SEARCH TREE")
    print(line)
    tree = BST([50, 30, 70, 20, 40, 60, 80])
    print("  inserted 50, 30, 70, 20, 40, 60, 80 — drawn sideways:")
    show(tree.root)
    print(f"  size {len(tree)}   height {tree.height()}   balanced {tree.is_balanced()}")
    print(f"  search(40)        {tree.search(40)}   <- 2 comparisons, not 7")
    print(f"  60 in tree        {60 in tree}")
    print(f"  99 in tree        {99 in tree}")
    print(f"  minimum / maximum {tree.minimum().key} / {tree.maximum().key}\n")

    print(line)
    print("2. FOUR TRAVERSALS, FOUR PURPOSES")
    print(line)
    print(f"  in-order    (L,self,R)  {tree.in_order()}")
    print("                          ^ SORTED, for free")
    print(f"  pre-order   (self,L,R)  {tree.pre_order()}   <- the shape; copy/serialize")
    print(f"  post-order  (L,R,self)  {tree.post_order()}   <- children first; free/delete")
    print(f"  level-order (BFS+queue) {tree.level_order()}   <- row by row")
    print(f"  in-order, iterative     {tree.in_order_iterative()}   <- explicit stack\n")

    print(line)
    print("3. DELETION — three cases")
    print(line)
    t = BST([50, 30, 70, 20, 40, 60, 80])
    t.delete(20)
    print(f"  delete(20)  leaf          -> {t.in_order()}")
    t.delete(30)
    print(f"  delete(30)  one child     -> {t.in_order()}")
    t.delete(50)
    print(f"  delete(50)  TWO children  -> {t.in_order()}   root is now {t.root.key}")
    print("  50 was replaced by its in-order successor: the smallest key")
    print("  to its right. Only that value keeps the invariant intact.")
    print(f"  still a valid BST? {is_valid_bst(t.root)}\n")

    print(line)
    print("4. THE BALANCE PROBLEM")
    print(line)
    sorted_keys = [10, 20, 30, 40, 50, 60, 70]
    degenerate = BST(sorted_keys)
    print(f"  inserting ALREADY SORTED keys {sorted_keys} into a plain BST:")
    show(degenerate.root)
    print(f"  height {degenerate.height()} for {len(degenerate)} nodes — this is a linked list.")
    print(f"  balanced? {degenerate.is_balanced()}   search is now O(n), not O(log n).\n")

    balanced = AVLTree(sorted_keys)
    print("  the SAME keys, in the same order, into an AVL tree:")
    show(balanced.root)
    print(f"  height {balanced.height()}   rotations performed {balanced.rotations}")
    print(f"  in-order still sorted: {balanced.in_order()}")
    print("  Rotations rearranged the shape without disturbing the order.\n")

    print(line)
    print("5. WHY HEIGHT IS EVERYTHING")
    print(line)
    print("  nodes          balanced height    degenerate height")
    print("  -------------  -----------------  -----------------")
    for n in (10, 1_000, 1_000_000, 1_000_000_000):
        print(f"  {n:>13,}  {int(math.log2(n)):>17}  {n:>17,}")
    print("  A billion keys: 30 comparisons balanced, a billion degenerate.\n")

    print(line)
    print("6. CLASSIC ALGORITHMS")
    print(line)
    t2 = BST([50, 30, 70, 20, 40, 60, 80])
    print(f"  max_depth                  {max_depth(t2.root)}")
    print(f"  lowest_common_ancestor(20,40) {lowest_common_ancestor(t2.root, 20, 40).key}")
    print(f"  lowest_common_ancestor(20,80) {lowest_common_ancestor(t2.root, 20, 80).key}")
    print(f"  has_path_sum(160)          {has_path_sum(t2.root, 160)}  (no root-to-leaf path sums to 160)")
    print(f"  has_path_sum(120)          {has_path_sum(t2.root, 120)}  (50 + 30 + 40)")
    perfect = sorted_array_to_bst([1, 2, 3, 4, 5, 6, 7])
    print(f"  sorted_array_to_bst        height {height(perfect)}, root {perfect.key}")
    invert(t2.root)
    print(f"  invert -> in-order is now  {t2.in_order()}  (reversed)\n")

    print(line)
    print("7. A TRIE — the edges carry the key")
    print(line)
    trie = Trie()
    for word in ["cat", "car", "card", "care", "dog", "do"]:
        trie.insert(word)
    print("  inserted: cat, car, card, care, dog, do")
    print(f"  'car' in trie        {'car' in trie}")
    print(f"  'ca' in trie         {'ca' in trie}   <- a prefix is not a word")
    print(f"  starts_with('car')   {trie.starts_with('car')}")
    print(f"  starts_with('do')    {trie.starts_with('do')}")
    print("  Lookup costs O(len(word)) — the number of stored words is irrelevant.")
    print("  A hash table cannot answer starts_with() at all.")


if __name__ == "__main__":
    _demo()
