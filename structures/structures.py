"""Examples of Python built-in types and collections and their methods.

Run with python3 structures.py
Each line shows an expression and its result.
"""

import copy
import math
import string
import unicodedata
from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN, ROUND_DOWN, ROUND_UP, getcontext, localcontext
from fractions import Fraction
from itertools import (
    accumulate,
    batched,
    chain,
    combinations,
    combinations_with_replacement,
    compress,
    count,
    cycle,
    dropwhile,
    filterfalse,
    groupby,
    islice,
    pairwise,
    permutations,
    product,
    repeat,
    starmap,
    takewhile,
    tee,
    zip_longest,
)
from collections import (
    ChainMap,
    Counter,
    OrderedDict,
    UserDict,
    UserList,
    UserString,
    defaultdict,
    deque,
    namedtuple,
)


def title(name):
    print(f"\n=== {name} ===")


def p(label, value):
    print(f"  {label:<48} -> {value!r}")


# ---------------------------------------------------------------- built-in
def demo_list():
    title("list")
    # Complexity (n = len(list), k = argument length). Format: time | extra space
    # append(x)            O(1) amortized | O(1)
    # extend(it)           O(k)            | O(1)
    # insert(i, x)         O(n)            | O(1)   (shifts items right)
    # pop()                O(1)            | O(1)
    # pop(i) / pop(0)      O(n)            | O(1)   (shifts items)
    # remove(x)            O(n)            | O(1)   (searches and shifts)
    # index(x) / count(x)  O(n)            | O(1)
    # x in list           O(n)            | O(1)
    # list[i] / len()     O(1)            | O(1)
    # reverse()            O(n)            | O(1)
    # sort()               O(n log n)      | O(n)   (Timsort, O(n) for sorted input)
    # copy() / list[:]    O(n)            | O(n)
    # clear()              O(n)            | O(1)
    # a + b                O(n + k)        | O(n + k)
    # a * m                O(n * m)        | O(n * m)
    # remove all matches (comprehension)  O(n) | O(n)
    a = [30, 10, 20]
    a.append(40); p("append(40) on [30,10,20]", a)  # -> [30, 10, 20, 40]
    a = [10, 20]; a.extend([30, 40]); p("extend([30,40]) on [10,20]", a)  # -> [10, 20, 30, 40]
    a = [10, 30]; a.insert(1, 20); p("insert(1, 20) on [10,30]", a)  # -> [10, 20, 30]
    a = [10, 20, 30]; p("pop() on [10,20,30]", a.pop()); p("  list afterward", a)  # -> 30 ; [10, 20]
    a = [10, 20, 30]; p("pop(0) on [10,20,30]", a.pop(0)); p("  list afterward", a)  # -> 10 ; [20, 30]
    a = [10, 20, 30]; p("pop(1) on [10,20,30]", a.pop(1)); p("  list afterward", a)  # -> 20 ; [10, 30]
    try:
        a = [10, 20, 30]; a.pop(4)
    except IndexError:
        p("pop(4) on [10,20,30]  IndexError", "IndexError")  # -> 'IndexError'
    a = [10, 20, 30, 20]; a.remove(20); p("remove(20) Remove first occurrence of value on [10,20,30,20]", a)  # -> [10, 30, 20]
    try:
        a = [10, 20, 30, 20]; a.remove(40)
    except ValueError:
        p("remove(40) on [10,20,30,20]  ValueError", "ValueError")  # -> 'ValueError'

    a = [10, 20, 30, 20, 40, 20]
    a = [x for x in a if x != 20]  # [10, 30, 40]
    p("remove all occurrences of 20 over [10, 20, 30, 20, 40, 20] in O(n)", a)  # -> [10, 30, 40]

    a = [10, 20, 30]; a.reverse(); p("reverse() on [10,20,30]", a)  # -> [30, 20, 10]
    a = [30, 10, 20]; a.sort(); p("sort() on [30,10,20]", a)  # -> [10, 20, 30]
    a = ["bb", "a", "ccc"]; a.sort(key=len, reverse=True); p("sort(key=len, reverse=True)", a)  # -> ['ccc', 'bb', 'a']
    a = ["bb", "a", "ccc"]; a.sort(key=len, reverse=False); p("sort(key=len, reverse=False)", a)  # -> ['a', 'bb', 'ccc']
    a = [10, 20, 20, 40]; p("count(20) on [10,20,20,40]", a.count(20))  # -> 2
    p("index(40) on [10,20,20,40]", a.index(40))  # -> 3
    b = a.copy(); b.append(90); p("copy() then append to b", (a, b))  # -> ([10, 20, 20, 40], [10, 20, 20, 40, 90])
    a = [10, 20, 20, 40]; b = a; b.append(90); p("b = a (same list)", a)  # -> [10, 20, 20, 40, 90]
    a.clear(); p("clear()", a)  # -> []


def demo_slices():
    title("slices [start:stop:step]")
    # Slicing a[i:j:k] creates a list of m elements in O(m) time and space.
    # Indexing takes O(1). Assigning a[i:j] = it takes O(n + k). Deleting a slice takes O(n).
    # Slicing makes a shallow copy that shares the original elements.
    a = [10, 20, 30, 40, 50]
    p("a = [10,20,30,40,50]; a[1:4] (index 1 through 3, excluding 4)", a[1:4])  # -> [20, 30, 40]
    p("a[:2] (from the start up to but excluding index 2)", a[:2])  # -> [10, 20]
    p("a[2:] (from index 2 through the end)", a[2:])  # -> [30, 40, 50]
    p("a[:] (shallow copy)", a[:])  # -> [10, 20, 30, 40, 50]
    # A shallow copy creates a new container.
    # Both containers still refer to the same objects.
    # After b = a[:], b is a is False. Assigning b[0] = 99 leaves a unchanged.
    # Immutable items such as numbers and strings cannot change in place.
    # Nested lists and dictionaries can change through either reference.
    #   a = [[1, 2], [3, 4]]; b = a[:]
    #   b.append([5]) leaves a unchanged.
    #   b[0].append(99) affects a because a[0] is b[0].
    # For independent nested objects use copy.deepcopy (see demo_copy()).
    # Other shallow copies include a.copy(), list(a), and copy.copy(a).
    p("a[-2:] (last two)", a[-2:])  # -> [40, 50]
    p("a[:-1] (all but the last)", a[:-1])  # -> [10, 20, 30, 40]
    p("a[1:-1] (exclude first and last)", a[1:-1])  # -> [20, 30, 40]
    p("a[::2] (every other item)", a[::2])  # -> [10, 30, 50]
    p("a[1::2] (every other item from index 1)", a[1::2])  # -> [20, 40]
    p("a[::-1] (reversed)", a[::-1])  # -> [50, 40, 30, 20, 10]
    p("a[3:0:-1] (backward, excluding index 0)", a[3:0:-1])  # -> [40, 30, 20]
    p("a[::-2] (every other item backward)", a[::-2])  # -> [50, 30, 10]
    p("a[1:100] (out of range without an error)", a[1:100])  # -> [20, 30, 40, 50]
    p("a[3:1] (start > stop -> empty)", a[3:1])  # -> []
    p("a[10:] (empty)", a[10:])  # -> []

    b = a[:]
    b[0] = 99
    p("a[:] makes a copy. Original after b[0] = 99", a)  # -> [10, 20, 30, 40, 50]

    b = [10, 20, 30, 40, 50]
    b[1:3] = [20, 30, 40]; p("assign slice [1:3] = [20,30,40]", b)  # -> [10, 20, 30, 40, 40, 50]
    b = [10, 20, 30, 40, 50]
    b[1:3] = []; p("assign an empty list to delete a slice", b)  # -> [10, 40, 50]
    b = [10, 20, 30, 40, 50]
    del b[::2]; p("del b[::2] (delete even indices)", b)  # -> [2, 4]
    b = [1, 2, 3, 4, 5]
    b[::2] = [0, 0, 0]; p("b[::2] = [0,0,0] (match the extended slice length)", b)  # -> [0, 2, 0, 4, 0]
    b = [10, 20, 30]
    b[1:1] = ["x", "y"]; p("b[1:1] = [...] insert without replacing", b)  # -> [10, 'x', 'y', 20, 30]
    b = [10, 20, 30]
    b[len(b):] = [40, 50]; p("b[len(b):] = [...] equivale a extend", b)  # -> [10, 20, 30, 40, 50]

    s = "abcdefg"
    p("str: 'abcdefg'[2:5]", s[2:5])  # -> 'cde'
    p("str: 'abcdefg'[::-1] (invertir)", s[::-1])  # -> 'gfedcba'
    p("str: palindrome 'wow' == 'wow'[::-1]", "wow" == "wow"[::-1])  # -> True
    p("tuple: (10,20,30,40)[1:3]", (10, 20, 30, 40)[1:3])  # -> (20, 30)
    p("range: range(10)[2:8:2]", range(10)[2:8:2])  # -> range(2, 8, 2)
    p("bytes: b'abcdef'[1:4]", b"abcdef"[1:4])  # -> b'bcd'

    sl = slice(1, 4)
    p("reusable slice(1, 4) object", (a[sl], s[sl]))  # -> ([20, 30, 40], 'bcd')
    p("slice(None, None, -1) equivale a [::-1]", a[slice(None, None, -1)])  # -> [50, 40, 30, 20, 10]
    p("slice.indices(5) normalizes bounds", slice(1, 100).indices(5))  # -> (1, 5, 1)

    m = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
    p("matrix first column [row[0] for row in m]", [row[0] for row in m])  # -> [1, 4, 7]
    p("matrix: first two rows m[:2]", m[:2])  # -> [[1, 2, 3], [4, 5, 6]]
    p("submatrix [row[:2] for row in m[:2]]", [row[:2] for row in m[:2]])  # -> [[1, 2], [4, 5]]

    n = [10, 20, 30, 40, 50, 60]
    k = 2
    p("rotate left n[k:] + n[:k]", n[k:] + n[:k])  # -> [3, 4, 5, 6, 1, 2]
    p("rotate right n[-k:] + n[:-k]", n[-k:] + n[:-k])  # -> [5, 6, 1, 2, 3, 4]
    p("split in half", (n[: len(n) // 2], n[len(n) // 2 :]))  # -> ([1, 2, 3], [4, 5, 6])
    p("group into pairs", [n[i : i + 2] for i in range(0, len(n), 2)])  # -> [[1, 2], [3, 4], [5, 6]]
    p("windows of size 3", [n[i : i + 3] for i in range(len(n) - 2)])  # -> [[1, 2, 3], [2, 3, 4], [3, 4, 5], [4, 5, 6]]

    p("deque does not support slicing (use itertools.islice)", list(islice(deque(n), 1, 4)))  # -> [2, 3, 4]
    try:
        deque(n)[1:3]
    except TypeError as e:
        p("deque[1:3] raises", type(e).__name__)  # -> 'TypeError'


def demo_tuple():
    title("tuple")
    # Complexity (n = len(tuple)). Format: time | extra space
    # t[i] / len(t)        O(1)     | O(1)
    # count(x) / index(x)  O(n)     | O(1)
    # x in t               O(n)     | O(1)
    # t[i:j]               O(m)     | O(m)   (m = slice elements)
    # t + u                O(n + k) | O(n + k)
    # tuple(it)            O(n)     | O(n)
    # Desempaquetado       O(n)     | O(1)
    # Tuples are immutable. Creating a modified tuple takes O(n).
    t = (10, 20, 20, 40)
    p("count(20) on (10,20,20,40)", t.count(20))  # -> 2
    p("index(40) on (10,20,20,40)", t.index(40))  # -> 3
    p("t[1:4]", t[1:4])  # -> (20, 20, 40)
    x, y = (10, 20); p("unpack x, y = (10, 20)", (x, y))  # -> (10, 20)
    x, y = [10, 20]; p("unpack x, y = [10, 20]", (x, y))  # -> [10, 20


def demo_dict():
    title("dict")
    # Complexity (n = len(dict), k = argument length). Average costs. Collisions can cause O(n) worst-case time.
    # Format: time | extra space
    # d[k] / get(k) / k in d   O(1)      | O(1)
    # d[k] = v / setdefault    O(1)      | O(1)
    # pop(k) / del d[k]        O(1)      | O(1)
    # popitem()                O(1)      | O(1)   (LIFO)
    # update(other)             O(k)      | O(1)
    # keys()/values()/items()  O(1)      | O(1)   (views share the underlying data)
    # list(d) / iterar         O(n)      | O(n) for a list, O(1) during iteration
    # copy()                   O(n)      | O(n)
    # clear()                  O(n)      | O(1)
    # fromkeys(it)             O(k)      | O(k)
    # d | other                 O(n + k)  | O(n + k)
    d = {"a": 10, "b": 20}
    p("get('a')", d.get("a"))  # -> 10
    p("get('z', 0)", d.get("z", 0))  # -> 0
    p("keys()", list(d.keys()))  # -> ['a', 'b']
    p("values()", list(d.values()))  # -> [10, 20]
    p("items()", list(d.items()))  # -> [('a', 10), ('b', 20)]
    d2 = dict(d); d2.update({"b": 20, "c": 30}); p("update({'b':20,'c':30})", d2)  # -> {'a': 10, 'b': 20, 'c': 30}
    d2 = dict(d); p("setdefault('c', 30)", d2.setdefault("c", 30)); p("  dict afterward", d2)  # -> 30 ; {'a': 10, 'b': 20, 'c': 30}
    d2 = dict(d); p("pop('a')", d2.pop("a")); p("pop('z', None)", d2.pop("z", None))  # -> 10 ; None
    d2 = dict(d); p("popitem() (last inserted)", d2.popitem())  # -> ('b', 20)
    p("fromkeys(['x','y'], 0)", dict.fromkeys(["x", "y"], 0))  # -> {'x': 0, 'y': 0}
    c = d.copy(); c["a"] = 99; p("copy() modify the copy (original)", d)  # -> {'a': 10, 'b': 20}
    d2 = dict(d); d2.clear(); p("clear()", d2)  # -> {}


def demo_set():
    title("set")
    # Complexity (n = len(a), k = len(b)). Average costs. Hash collisions can cause O(n) per operation.
    # Format: time | extra space
    # add(x) / remove(x) / discard(x) / x in s   O(1)               | O(1)
    # pop()                                      O(1)               | O(1)
    # union(b) / a | b                           O(n + k)           | O(n + k)
    # intersection(b) / a & b                    O(min(n, k))       | O(min(n, k))
    # Scan the smaller set and search the larger one. Worst case O(n * k).
    # difference(b) / a - b                      O(n)               | O(n)
    # symmetric_difference(b) / a ^ b            O(n + k)           | O(n + k)
    # update(b)                                  O(k)               | O(1)
    # intersection_update(b)                     O(min(n, k))       | O(min(n, k)) temporary
    # difference_update(b)                       O(k)               | O(1)
    # symmetric_difference_update(b)             O(k)               | O(k)
    # issubset(b) / a <= b                       O(n)               | O(1)
    # issuperset(b) / a >= b                     O(k)               | O(1)
    # isdisjoint(b)                              O(min(n, k))       | O(1)
    # copy() / set(a)                            O(n)               | O(n)
    # clear()                                    O(n)               | O(1)
    # len(s)                                     O(1)               | O(1)
    a, b = {10, 20, 30}, {30, 40}
    s = {10, 20}; s.add(30); p("add(30) on {10,20}", s)  # -> {10, 20, 30}
    s = {10, 20, 30}; s.remove(20); p("remove(20) on {10,20,30}", s)  # -> {10, 30}
    try:
        s = {10, 20, 30}; s.remove(99); p("remove(99) on {10,20,30}", s)  # -> KeyError
    except KeyError:
        p("remove(99) on {1,2,3}  KeyError", "KeyError")  # -> 'KeyError'
    s = {10, 20, 30}; s.discard(99); p("discard(99) (no error)", s)  # -> {10, 20, 30}
    s = {10}; p("pop() on {10}", s.pop())  # -> 10
    p("pop() on {10}", s)  # -> {}
    try:
        set().pop()  # KeyError: 'pop from an empty set'
    except KeyError:
        p("pop() on set()  KeyError", "KeyError")  # -> 'KeyError'
    p("union({30,40})", a.union(b))  # -> {10, 20, 30, 40}
    p("intersection({30,40})", a.intersection(b))  # -> {30}
    p("difference({30,40})", a.difference(b))  # -> {10, 20}
    p("symmetric_difference({30,40})", a.symmetric_difference(b))  # -> {10, 20, 40}
    # Symmetric difference keeps elements in exactly one set.
    # This is the union minus the intersection. Both sets contain 3, so it drops out.
    #   a ^ b  ==  (a | b) - (a & b)  ==  (a - b) | (b - a)
    # Unlike subtraction, symmetric difference is commutative (a ^ b == b ^ a).
    # The ^ operator requires sets. The method accepts any iterable.
    # symmetric_difference_update and ^= modify the set in place.
    # Compare IDs across systems to find records present in only one system.
    # {"t1","t2","t3"} ^ {"t2","t3","t4"} -> {'t1', 't4'}
    s = set(a); s.update({70}); p("update({70})", s)  # -> {10, 20, 30, 70}
    s = set(a); s.intersection_update(b); p("intersection_update({30,40})", s)  # -> {30}
    s = set(a); s.difference_update(b); p("difference_update({30,40})", s)  # -> {10, 20}
    s = set(a); s.symmetric_difference_update(b); p("symmetric_difference_update({30,40})", s)  # -> {10, 20, 40}
    p("issubset({10,20,30,40})", {10, 20}.issubset({10, 20, 30, 40}))  # -> True
    p("issuperset({10})", a.issuperset({10}))  # -> True
    p("isdisjoint({8,9})", a.isdisjoint({8, 9}))  # -> True
    c = a.copy(); c.add(90); p("copy() modify the copy (original)", a)  # -> {10, 20, 30}
    s = set(a); s.clear(); p("clear()", s)  # -> set()


def demo_frozenset():
    title("frozenset")
    # Read operations have the same cost as set operations (n = len(a), k = len(b)).
    # x in fs O(1) | union O(n + k) | intersection O(min(n, k)) | difference O(n)
    # symmetric_difference O(n + k) | issubset O(n) | issuperset O(k) | isdisjoint O(min(n, k))
    # Space for a new frozenset scales with the result size.
    # hash(fs) takes O(n) the first time. Immutable sets lack add, remove and update.
    a, b = frozenset({10, 20, 30}), frozenset({30, 40})
    p("union", set(a.union(b)))  # -> {10, 20, 30, 40}
    p("intersection", set(a.intersection(b)))  # -> {30}
    p("difference", set(a.difference(b)))  # -> {10, 20}
    p("symmetric_difference", set(a.symmetric_difference(b)))  # -> {10, 20, 40}
    p("issubset", frozenset({10}).issubset(a))  # -> True
    p("issuperset", a.issuperset({10, 20}))  # -> True
    p("isdisjoint", a.isdisjoint({8}))  # -> True
    p("copy() (same immutable object)", a.copy() is a)  # -> True
    p("used as a dictionary key", {frozenset({10, 20}): "ok"}[frozenset({20, 10})])  # -> 'ok'


def demo_sorted():
    title("sorted() vs list.sort()")
    # Complexity (n = items, Timsort):
    # sorted(it) takes O(n log n) time, O(n) on sorted input, and O(n) space for the new list.
    # list.sort() takes O(n log n) time and O(n) auxiliary space in the worst case.
    # A key function adds O(n) calls and O(n) space to store keys.
    # Stable sorting supports multiple criteria in successive passes.
    a = [30, 10, 20]
    p("sorted([30,10,20])", sorted(a))  # -> [10, 20, 30]
    p("  original unchanged", a)  # -> [30, 10, 20]
    r = a.sort(); p("a.sort() returns", r); p("  a afterward", a)  # -> None ; [10, 20, 30]
    p("sorted(..., reverse=True)", sorted([30, 10, 20], reverse=True))  # -> [30, 20, 10]
    p("sorted('cab') (string)", sorted("cab"))  # -> ['a', 'b', 'c']
    p("sorted((30,10,20)) (tuple) returns a list", sorted((30, 10, 20)))  # -> [10, 20, 30]
    p("sorted({30,10,20}) (set)", sorted({30, 10, 20}))  # -> [10, 20, 30]
    p("sorted({'b':10,'a':20}) (sorts keys)", sorted({"b": 10, "a": 20}))  # -> ['a', 'b']
    p("sorted(d.items()) (by key)", sorted({"b": 10, "a": 20}.items()))  # -> [('a', 20), ('b', 10)]
    p("sorted(d, key=d.get) (by value)", sorted({"b": 10, "a": 20, "c": 0}, key=lambda k: {"b": 10, "a": 20, "c": 0}[k]))  # -> ['c', 'b', 'a']
    p("sorted(gen) (generator)", sorted(x * x for x in (30, -10, 20)))  # -> [100, 400, 900]
    p("key=len", sorted(["ccc", "a", "bb"], key=len))  # -> ['a', 'bb', 'ccc']
    p("key=str.lower (case insensitive)", sorted(["b", "A", "c"], key=str.lower))  # -> ['A', 'b', 'c']
    p("key=abs", sorted([-3, 1, -2], key=abs))  # -> [1, -2, -3]

    pairs = [("a", 2), ("c", 3), ("b", 3), ("d", 1)]
    p("by second item ascending", sorted(pairs, key=lambda t: t[1]))  # -> [('d', 1), ('a', 2), ('c', 3), ('b', 3)]
    p("second descending and first desc (reverse=True)", sorted(pairs, key=lambda t: (t[1], t[0]), reverse=True))  # -> [('c', 3), ('b', 3), ('a', 2), ('d', 1)]
    p("second descending and first asc (-t[1], t[0])", sorted(pairs, key=lambda t: (-t[1], t[0])))  # -> [('b', 3), ('c', 3), ('a', 2), ('d', 1)]

    # Items with equal keys retain their relative order.
    p("stable sort with key=len on ['bb','aa','c','dd']", sorted(["bb", "aa", "c", "dd"], key=len))  # -> ['c', 'bb', 'aa', 'dd']

    # Use two stable passes to sort keys in different directions.
    words = ["pear", "plum", "kiwi", "fig"]
    alphabetical = sorted(words)
    p("length descending, alphabetic ascending (two passes)", sorted(alphabetical, key=len, reverse=True))  # -> ['kiwi', 'pear', 'plum', 'fig']

    p("sorted(counter.items(), key=...) top_k", sorted(Counter("abca").items(), key=lambda t: (-t[1], t[0])))  # -> [('a', 2), ('b', 1), ('c', 1)]
    p("sorted(list_of_lists) compares lexicographically", sorted([[2, 1], [1, 5], [1, 2]]))  # -> [[1, 2], [1, 5], [2, 1]]
    p("sorted(reverse=True) is stable", sorted([("a", 1), ("b", 1)], key=lambda t: t[1], reverse=True))  # -> [('a', 1), ('b', 1)]
    p("min / max with key (without sorting)", (min(["bb", "a"], key=len), max(["bb", "a"], key=len)))  # -> ('a', 'bb')

    b = ["bb", "a", "ccc"]
    b.sort(key=len, reverse=True); p("list.sort(key=len, reverse=True) in place", b)  # -> ['ccc', 'bb', 'a']
    try:
        sorted([1, "a"])
    except TypeError as e:
        p("mixed types raise TypeError", type(e).__name__)  # -> 'TypeError'


def demo_copy():
    title("copy vs deepcopy")
    # n counts container elements and N counts all nested objects.
    # b = a              O(1) | O(1)   (another reference)
    # copy.copy / .copy() O(n) | O(n)  (shallow copy with shared items)
    # copy.deepcopy       O(N) | O(N)  (memoizes objects to handle cycles)
    a = [[10, 20], [30, 40]]
    b = a
    b.append([50]); p("b = a shares everything: a after b.append", a)  # -> [[10, 20], [30, 40], [50]]

    a = [[10, 20], [30, 40]]
    for label, c in (("a.copy()", a.copy()), ("list(a)", list(a)), ("a[:]", a[:]), ("copy.copy(a)", copy.copy(a))):
        c[0].append(99)
        p(f"{label} shallow copy: a after c[0].append(99)", a)  # -> [[10, 20, 99], [30, 40]] (all four times)
        a[0].remove(99)

    d = copy.deepcopy(a)
    d[0].append(99); d[1].append(77)
    p("deepcopy: modified copy", d)  # -> [[10, 20, 99], [30, 40, 77]]
    p("deepcopy: original unchanged", a)  # -> [[10, 20], [30, 40]]
    p("deepcopy: same nested objects?", a[0] is d[0])  # -> False

    s = a.copy(); s.append([9])
    p("shallow copy after appending to the outer container", a)  # -> [[10, 20], [30, 40]]

    cfg = {"db": {"host": "x", "ports": [10, 20]}}
    shallow, deep = cfg.copy(), copy.deepcopy(cfg)
    shallow["db"]["host"] = "changed"
    p("nested dict: shallow copy changes the original", cfg)  # -> {'db': {'host': 'changed', 'ports': [10, 20]}}
    deep["db"]["ports"].append(3)
    p("nested dict: deepcopy leaves the original unchanged", cfg)  # -> {'db': {'host': 'changed', 'ports': [10, 20]}}

    ds = {"a": {10, 20}, "b": [10]}
    ds_shallow, ds_deep = ds.copy(), copy.deepcopy(ds)
    ds_shallow["a"].add(30)
    p("dict with a set: copy() shares the nested set", ds)  # -> {'a': {10, 20, 30}, 'b': [10]}
    ds_deep["a"].add(99)
    p("dict with a set: deepcopy leaves the original unchanged", ds)  # -> {'a': {10, 20, 30}, 'b': [10]}

    sc = {10, 20}; sc_copy = set(sc); sc_copy.add(30)
    p("immutable items only need set(s) (original)", sc)  # -> {10, 20}
    fs = {frozenset({10}), (10, 20)}
    p("set of immutable frozensets and tuples, safe to copy()", copy.copy(fs) == copy.deepcopy(fs))  # -> True

    shared = [[0] * 3] * 3
    shared[0][0] = 1
    p("pitfall [[0]*3]*3 (shared rows)", shared)  # -> [[1, 0, 0], [1, 0, 0], [1, 0, 0]]
    independent = [[0] * 3 for _ in range(3)]
    independent[0][0] = 1
    p("independent rows [[0]*3 for _ in range(3)]", independent)  # -> [[1, 0, 0], [0, 0, 0], [0, 0, 0]]

    m = [[10, 20], [30, 40]]
    m2 = copy.deepcopy(m); m2[0][0] = 100
    p("matrix: deepcopy", (m, m2))  # -> ([[10, 20], [30, 40]], [[100, 20], [30, 40]])

    t = ([10], [20])
    t2 = copy.deepcopy(t); t2[0].append(9)
    p("tuple of lists with independent deep copy", (t, t2))  # -> (([10], [20]), ([10, 9], [20]))
    p("atomic immutable objects can be reused: deepcopy(5) is 5", copy.deepcopy(5) == 5)  # -> True

    c1 = [10, 20]; c1.append(c1)
    c2 = copy.deepcopy(c1)
    p("circular reference preserved", (c2[2] is c2, c2[2] is c1))  # -> (True, False)

    class Point:
        def __init__(self, x, tags):
            self.x, self.tags = x, tags

    p1 = Point(1, ["a"])
    shallow_obj, deep_obj = copy.copy(p1), copy.deepcopy(p1)
    shallow_obj.tags.append("b")
    p("copy shares mutable attributes", p1.tags)  # -> ['a', 'b']
    deep_obj.tags.append("c")
    p("deepcopy isolates mutable attributes", p1.tags)  # -> ['a', 'b']

    class Connection:
        def __init__(self):
            self.resource = "open"

        def __deepcopy__(self, memo):
            clone = Connection()
            clone.resource = "new"
            return clone

    p("custom __deepcopy__", copy.deepcopy(Connection()).resource)  # -> 'new'

    od = OrderedDict(a=[1])
    od2 = copy.deepcopy(od); od2["a"].append(2)
    p("OrderedDict/defaultdict/deque also support copying", (od, od2))  # -> (OrderedDict({'a': [1]}), OrderedDict({'a': [1, 2]}))
    p("deepcopy of a deque", copy.deepcopy(deque([[1], [2]])))  # -> deque([[1], [2]])
    p("deepcopy of a set of tuples", copy.deepcopy({(1, 2), (3, 4)}) == {(1, 2), (3, 4)})  # -> True


def demo_range():
    title("range")
    # A range stores start, stop and step. Construction takes constant time and space.
    # len(r), r[i], r.start/.stop/.step: O(1) | O(1)
    # x in r (for integers): O(1) | O(1)  (arithmetic without traversal)
    # r.index(x) / r.count(x): O(1) for integers | O(1)
    # list(r) / iterar completo: O(n) | O(n) for a list, O(1) during iteration
    # reversed(r) and slices r[i:j]: O(1) | O(1)  (return another range)
    r = range(2, 10, 2)
    p("list(range(2, 10, 2))", list(r))  # -> [2, 4, 6, 8]
    p("start, stop, step", (r.start, r.stop, r.step))  # -> (2, 10, 2)
    p("count(4)", r.count(4))  # -> 1
    p("index(6)", r.index(6))  # -> 2
    p("len / 'in' in O(1): 8 in r", 8 in r)  # -> True


def demo_str():
    title("str")
    # n = len(s), k = argument length. Most string methods return new strings.
    # Format: time | extra space
    # len(s) / s[i]                         O(1)      | O(1)
    # s[i:j]                                O(m)      | O(m)
    # upper/lower/title/capitalize/swapcase/casefold  O(n) | O(n)
    # strip/lstrip/rstrip                   O(n)      | O(n)
    # replace(a, b)                         O(n)      | O(n)
    # split()/splitlines()/partition()      O(n)      | O(n)
    # "sep".join(list)                     O(total)  | O(total)   (repeated concatenation with + can take O(n^2))
    # find/index/count/in/startswith/endswith  O(n * k) worst case, typically O(n) | O(1)
    # isdigit/isalpha/isalnum/isspace/isupper/islower  O(n) | O(1)
    # zfill/center/ljust/rjust/expandtabs   O(n)      | O(n)
    # format / f-string                     O(output length) | O(output length)
    # encode(...)                           O(n)      | O(n)
    # s + t                                 O(n + k)  | O(n + k)
    # s * m                                 O(n * m)  | O(n * m)
    # s[::-1] / reversed                    O(n)      | O(n)
    # ==, <, >                              O(min(n, k)) | O(1)
    s = "  Code World  "
    t = "code world"
    p("capitalize() 'code world'", t.capitalize())  # -> 'Code world'
    p("casefold() 'Straße'", "Straße".casefold())  # -> 'strasse'
    p("center(14, '*') 'code'", "code".center(14, "*"))  # -> '*****code*****'
    p("count('o') 'code world'", t.count("o"))  # -> 2
    p("encode() 'añ'", "añ".encode("utf-8"))  # -> b'a\xc3\xb1'
    p("endswith('rld')", t.endswith("rld"))  # -> True
    p("expandtabs(4) 'a\\tb'", "a\tb".expandtabs(4))  # -> 'a   b'
    p("find('world') / find('x')", (t.find("world"), t.find("x")))  # -> (5, -1)
    p("format() '{} has {}'", "{} has {}".format("Ana", 3))  # -> 'Ana has 3'
    p("format_map({'n': 'Ana'})", "{n}".format_map({"n": "Ana"}))  # -> 'Ana'
    p("index('w')", t.index("w"))  # -> 5
    p("isalnum() 'abc123'", "abc123".isalnum())  # -> True
    p("isalpha() 'abc'", "abc".isalpha())  # -> True
    p("isascii() 'abc'", "abc".isascii())  # -> True
    p("isdecimal() '123'", "123".isdecimal())  # -> True
    p("isdigit() '²'", "²".isdigit())  # -> True
    p("isidentifier() 'var_1'", "var_1".isidentifier())  # -> True
    p("islower() 'abc'", "abc".islower())  # -> True
    p("isnumeric() '½'", "½".isnumeric())  # -> True
    p("isprintable() 'abc'", "abc".isprintable())  # -> True
    p("isspace() '   '", "   ".isspace())  # -> True
    p("istitle() 'Code World'", "Code World".istitle())  # -> True
    p("isupper() 'ABC'", "ABC".isupper())  # -> True
    p("join() '-'.join(['a','b','c'])", "-".join(["a", "b", "c"]))  # -> 'a-b-c'
    p("ljust(6, '.') 'ab'", "ab".ljust(6, "."))  # -> 'ab....'
    p("lower() 'CODE'", "CODE".lower())  # -> 'code'
    p("lstrip()", s.lstrip())  # -> 'Code World  '
    table = str.maketrans("ao", "01")
    p("maketrans + translate 'code world'", t.translate(table))  # -> 'c1de w1rld'
    p("partition(' ')", t.partition(" "))  # -> ('code', ' ', 'world')
    p("removeprefix('code ')", t.removeprefix("code "))  # -> 'world'
    p("removesuffix(' world')", t.removesuffix(" world"))  # -> 'code'
    p("replace('o', '0')", t.replace("o", "0"))  # -> 'c0de w0rld'
    p("rfind('o')", t.rfind("o"))  # -> 6
    p("rindex('o')", t.rindex("o"))  # -> 6
    p("rjust(6, '.') 'ab'", "ab".rjust(6, "."))  # -> '....ab'
    p("rpartition('o')", t.rpartition("o"))  # -> ('code w', 'o', 'rld')
    p("rsplit(' ', 1) 'a b c'", "a b c".rsplit(" ", 1))  # -> ['a b', 'c']
    p("rstrip()", s.rstrip())  # -> '  Code World'
    p("split() 'a b  c'", "a b  c".split())  # -> ['a', 'b', 'c']
    p("splitlines() 'a\\nb'", "a\nb".splitlines())  # -> ['a', 'b']
    p("startswith('cod')", t.startswith("cod"))  # -> True
    p("strip()", s.strip())  # -> 'Code World'
    p("swapcase() 'Code'", "Code".swapcase())  # -> 'cODE'
    p("title() 'code world'", t.title())  # -> 'Code World'
    p("upper() 'code'", "code".upper())  # -> 'CODE'
    p("zfill(5) '42'", "42".zfill(5))  # -> '00042'


def demo_bytes():
    title("bytes")
    # n = len(b). Like strings, bytes are immutable and methods can return new objects.
    # len(b) / b[i]                       O(1)     | O(1)
    # b[i:j], b + c, b * m                O(result) | O(result)
    # decode(...)                         O(n)     | O(n)
    # hex() / fromhex()                   O(n)     | O(n)
    # find/index/count/in/startswith/endswith  O(n * k) worst case, typically O(n) | O(1)
    # split/join/replace/strip/upper/lower     O(n) | O(n)
    b = b"code world"
    p("decode()", b.decode("utf-8"))  # -> 'code world'
    p("hex()", b"\x01\xff".hex())  # -> '01ff'
    p("fromhex('01ff')", bytes.fromhex("01ff"))  # -> b'\x01\xff'
    p("capitalize()", b.capitalize())  # -> b'Code world'
    p("center(14, b'*') b'code'", b"code".center(14, b"*"))  # -> b'*****code*****'
    p("count(b'o')", b.count(b"o"))  # -> 2
    p("endswith(b'rld')", b.endswith(b"rld"))  # -> True
    p("expandtabs(4) b'a\\tb'", b"a\tb".expandtabs(4))  # -> b'a   b'
    p("find(b'world')", b.find(b"world"))  # -> 5
    p("index(b'w')", b.index(b"w"))  # -> 5
    p("isalnum() b'abc1'", b"abc1".isalnum())  # -> True
    p("isalpha() b'abc'", b"abc".isalpha())  # -> True
    p("isascii() b'abc'", b"abc".isascii())  # -> True
    p("isdigit() b'123'", b"123".isdigit())  # -> True
    p("islower() b'abc'", b"abc".islower())  # -> True
    p("isspace() b' '", b" ".isspace())  # -> True
    p("istitle() b'Code World'", b"Code World".istitle())  # -> True
    p("isupper() b'ABC'", b"ABC".isupper())  # -> True
    p("join() b'-'.join([b'a', b'b'])", b"-".join([b"a", b"b"]))  # -> b'a-b'
    p("ljust(6, b'.') b'ab'", b"ab".ljust(6, b"."))  # -> b'ab....'
    p("lower() b'CODE'", b"CODE".lower())  # -> b'code'
    p("lstrip() b'  a'", b"  a".lstrip())  # -> b'a'
    p("maketrans + translate", b.translate(bytes.maketrans(b"o", b"0")))  # -> b'c0de w0rld'
    p("partition(b' ')", b.partition(b" "))  # -> (b'code', b' ', b'world')
    p("removeprefix(b'code ')", b.removeprefix(b"code "))  # -> b'world'
    p("removesuffix(b' world')", b.removesuffix(b" world"))  # -> b'code'
    p("replace(b'o', b'0')", b.replace(b"o", b"0"))  # -> b'c0de w0rld'
    p("rfind(b'o')", b.rfind(b"o"))  # -> 6
    p("rindex(b'o')", b.rindex(b"o"))  # -> 6
    p("rjust(6, b'.') b'ab'", b"ab".rjust(6, b"."))  # -> b'....ab'
    p("rpartition(b'o')", b.rpartition(b"o"))  # -> (b'code w', b'o', b'rld')
    p("rsplit(b' ', 1)", b"a b c".rsplit(b" ", 1))  # -> [b'a b', b'c']
    p("rstrip() b'a  '", b"a  ".rstrip())  # -> b'a'
    p("split()", b"a b  c".split())  # -> [b'a', b'b', b'c']
    p("splitlines() b'a\\nb'", b"a\nb".splitlines())  # -> [b'a', b'b']
    p("startswith(b'cod')", b.startswith(b"cod"))  # -> True
    p("strip() b'  a  '", b"  a  ".strip())  # -> b'a'
    p("swapcase() b'Code'", b"Code".swapcase())  # -> b'cODE'
    p("title()", b.title())  # -> b'Code World'
    p("upper()", b"code".upper())  # -> b'CODE'
    p("zfill(5) b'42'", b"42".zfill(5))  # -> b'00042'


def demo_bytearray():
    title("bytearray (mutable, also supports bytes methods)")
    # n = len(ba). Reading and searching have the same costs as bytes.
    # ba[i] = x                O(1)       | O(1)
    # append(x)                O(1) amortized | O(1)
    # extend(it)               O(k)       | O(1)
    # pop()                    O(1)       | O(1)
    # pop(i) / insert(i, x) / remove(x)   O(n) | O(1)
    # reverse() / clear()      O(n)       | O(1)
    # copy() / bytes(ba)       O(n)       | O(n)
    a = bytearray(b"ab"); a.append(99); p("append(99)", a)  # -> bytearray(b'abc')
    a = bytearray(b"ab"); a.extend(b"cd"); p("extend(b'cd')", a)  # -> bytearray(b'abcd')
    a = bytearray(b"ac"); a.insert(1, ord("b")); p("insert(1, ord('b'))", a)  # -> bytearray(b'abc')
    a = bytearray(b"abc"); p("pop()", a.pop()); p("  afterward", a)  # -> 99 ; bytearray(b'ab')
    a = bytearray(b"abca"); a.remove(ord("a")); p("remove(ord('a'))", a)  # -> bytearray(b'bca')
    a = bytearray(b"abc"); a.reverse(); p("reverse()", a)  # -> bytearray(b'cba')
    a = bytearray(b"abc"); c = a.copy(); c.append(100); p("copy() (original)", a)  # -> bytearray(b'abc')
    a = bytearray(b"abc"); a.clear(); p("clear()", a)  # -> bytearray(b'')
    a = bytearray(b"abc"); a[0] = ord("z"); p("assign by index a[0] = ord('z')", a)  # -> bytearray(b'zbc')
    a = bytearray(b"abc")
    if hasattr(a, "resize"):
        a.resize(5); p("resize(5) (Python 3.14+)", a)  # -> bytearray(b'abc\x00\x00')
    if hasattr(a, "take_bytes"):
        a = bytearray(b"abcd"); p("take_bytes(2) (Python 3.14+)", a.take_bytes(2)); p("  afterward", a)  # -> b'ab' ; bytearray(b'cd')
    p("decode() / hex() / split() / upper() ...", bytearray(b"code").upper())  # -> bytearray(b'CODE')


# ------------------------------------------------------------- collections
def demo_counter():
    title("Counter")
    # Complexity (n = items to count, m = distinct keys). Format: time | extra space
    # Counter(iterable)        O(n)        | O(m)
    # c[x] (0 si missing)    O(1)        | O(1)
    # update(it) / subtract    O(k)        | O(1)
    # most_common()            O(m log m)  | O(m)
    # most_common(k)           O(m log k)  | O(k)   (uses heapq.nlargest)
    # elements()               O(total count) | O(1) (generator)
    # total()                  O(m)        | O(1)
    # c + d, c - d, c & d, c | d   O(m + m') | O(m + m')
    c = Counter("abracadabra")
    p("Counter('abracadabra')", dict(c))  # -> {'a': 5, 'b': 2, 'r': 2, 'c': 1, 'd': 1}
    p("most_common(2)", c.most_common(2))  # -> [('a', 5), ('b', 2)]
    p("elements() (sorted)", sorted(Counter(a=2, b=1).elements()))  # -> ['a', 'a', 'b']
    d = Counter(a=3, b=1); d.subtract(Counter(a=1, b=2)); p("subtract(...)", dict(d))  # -> {'a': 2, 'b': -1}
    d = Counter(a=1); d.update("aab"); p("update('aab')", dict(d))  # -> {'a': 3, 'b': 1}
    p("total()", c.total())  # -> 11
    p("get('z', 0) / c['z'] (missing)", (c.get("z", 0), c["z"]))  # -> (0, 0)
    p("keys() / values() / items()", (list(Counter(a=1).keys()), list(Counter(a=1).values()), list(Counter(a=1).items())))  # -> (['a'], [1], [('a', 1)])
    d = Counter(a=1, b=2); p("pop('a')", d.pop("a")); p("popitem()", d.popitem())  # -> 1 ; ('b', 2)
    d = Counter(a=1); p("setdefault('z', 5)", d.setdefault("z", 5))  # -> 5
    p("fromkeys: Counter.fromkeys is unsupported", "use Counter(iterable)")  # -> 'use Counter(iterable)'
    e = c.copy(); e["a"] = 0; p("copy() modify the copy (original a)", c["a"])  # -> 5
    d = Counter(a=1); d.clear(); p("clear()", dict(d))  # -> {}
    p("sum of Counters", dict(Counter(a=1) + Counter(a=2, b=1)))  # -> {'a': 3, 'b': 1}


def demo_defaultdict():
    title("defaultdict")
    # Like dict, lookup, insertion and deletion average O(1) time and extra space.
    # For a missing key, d[k] inserts a default in O(1) plus the factory cost.
    # Total space and copy time are O(n).
    d = defaultdict(list)
    d["x"].append(1); d["x"].append(2); d["y"].append(3)
    p("defaultdict(list) grouping", dict(d))  # -> {'x': [1, 2], 'y': [3]}
    p("default_factory", d.default_factory)  # -> <class 'list'>
    n = defaultdict(int)
    for ch in "code": n[ch] += 1
    p("defaultdict(int) counting", dict(n))  # -> {'c': 1, 'o': 1, 'd': 1, 'e': 1}
    p("get('z') (does not create the key)", d.get("z"))  # -> None
    p("d['z'] creates the key with its default", d["z"])  # -> []
    p("keys() / values() / items()", (list(d.keys()), list(d.values()), list(d.items())))  # -> (['x', 'y', 'z'], [[1, 2], [3], []], [('x', [1, 2]), ('y', [3]), ('z', [])])
    e = defaultdict(int, a=1); e.update({"b": 2}); p("update", dict(e))  # -> {'a': 1, 'b': 2}
    e = defaultdict(int, a=1); p("pop('a')", e.pop("a")); e["k"] = 1; p("popitem()", e.popitem())  # -> 1 ; ('k', 1)
    e = defaultdict(int); p("setdefault('a', 9)", e.setdefault("a", 9))  # -> 9
    p("fromkeys(['a'], 0)", dict(defaultdict.fromkeys(["a"], 0)))  # -> {'a': 0}
    e = defaultdict(int, a=1); c = e.copy(); c["a"] = 5; p("copy() (original)", dict(e))  # -> {'a': 1}
    e.clear(); p("clear()", dict(e))  # -> {}


def demo_ordereddict():
    title("OrderedDict")
    # Complexity (n = len). Format: time | extra space
    # get/set/in/pop(k)/del     O(1)  | O(1)
    # move_to_end(k, last)      O(1)  | O(1)   (doubly linked list)
    # popitem(last=True/False)  O(1)  | O(1)
    # iterar / keys / items     O(n)  | O(1)
    # copy()                    O(n)  | O(n)
    # Total space is O(n). Ordering links add overhead compared with dict.
    # Comparing two OrderedDict instances takes O(n) and considers order.
    od = OrderedDict(a=1, b=2, c=3)
    od.move_to_end("a"); p("move_to_end('a')", list(od))  # -> ['b', 'c', 'a']
    od.move_to_end("a", last=False); p("move_to_end('a', last=False)", list(od))  # -> ['a', 'b', 'c']
    p("popitem() (last)", od.popitem())  # -> ('c', 3)
    p("popitem(last=False) (primero)", od.popitem(last=False))  # -> ('a', 1)
    p("get / keys / values / items", (od.get("b"), list(od.keys()), list(od.values()), list(od.items())))  # -> (2, ['b'], [2], [('b', 2)])
    od.update(z=26); p("update(z=26)", list(od))  # -> ['b', 'z']
    p("setdefault('q', 0)", od.setdefault("q", 0))  # -> 0
    p("pop('q')", od.pop("q"))  # -> 0
    p("fromkeys(['x','y'], 0)", list(OrderedDict.fromkeys(["x", "y"], 0)))  # -> ['x', 'y']
    c = od.copy(); c["new"] = 1; p("copy() (original)", list(od))  # -> ['b', 'z']
    p("order matters for equality", OrderedDict(a=1, b=2) == OrderedDict(b=2, a=1))  # -> False
    od.clear(); p("clear()", list(od))  # -> []


def demo_deque():
    title("deque")
    # Complexity (n = len(deque)). Format: time | extra space
    # append / appendleft         O(1) | O(1)
    # pop / popleft               O(1) | O(1)
    # extend / extendleft(it)     O(k) | O(1)
    # d[0] / d[-1]                O(1) | O(1)
    # d[i] in the middle            O(n) | O(1)   (linked blocks)
    # insert(i, x) / remove(x) / del d[i]   O(n) | O(1)
    # index(x) / count(x) / x in d          O(n) | O(1)
    # rotate(k)                   O(min(k, n)) | O(1)
    # reverse()                   O(n) | O(1)
    # copy() / clear()            O(n) | O(n) / O(1)
    # At maxlen, appending discards the opposite end in O(1).
    d = deque([10, 20, 30])
    d.append(40); p("append(40)", list(d))  # -> [10, 20, 30, 40]
    d.appendleft(0); p("appendleft(0)", list(d))  # -> [0, 10, 20, 30, 40]
    p("pop()", d.pop())  # -> 40
    p("popleft()", d.popleft())  # -> 0
    d.extend([70, 80]); p("extend([70,80])", list(d))  # -> [10, 20, 30, 70, 80]
    d.extendleft([90, 100]); p("extendleft([90,100]) (reverses the order)", list(d))  # -> [100, 90, 10, 20, 30, 70, 80]
    d = deque([10, 20, 30, 40, 50]); d.rotate(2); p("rotate(2)", list(d))  # -> [40, 50, 10, 20, 30]
    d.rotate(-2); p("rotate(-2)", list(d))  # -> [10, 20, 30, 40, 50]
    d = deque([10, 20, 30]); d.insert(1, 99); p("insert(1, 99)", list(d))  # -> [10, 99, 20, 30]
    d.remove(99); p("remove(99)", list(d))  # -> [10, 20, 30]
    d.reverse(); p("reverse()", list(d))  # -> [30, 20, 10]
    p("count(10) / index(30)", (d.count(10), d.index(30)))  # -> (1, 2)
    c = d.copy(); c.append(0); p("copy() (original)", list(d))  # -> [30, 20, 10]
    m = deque(maxlen=2)
    for i in range(4): m.append(i)
    p("maxlen=2 after appending 0..3", (list(m), m.maxlen))  # -> ([2, 3], 2)
    d.clear(); p("clear()", list(d))  # -> []


def demo_namedtuple():
    title("namedtuple")
    # n is the number of fields, usually small and fixed.
    # create Point(...)                        O(n) | O(n)
    # acceso p.x / p[i]                       O(1) | O(1)
    # _replace(**kw), _asdict()               O(n) | O(n)
    # _make(iterable)                         O(n) | O(n)
    # _fields                                 O(1) | O(1)
    # Same cost as a tuple with less memory than an equivalent dict.
    P = namedtuple("P", ["x", "y"], defaults=[0])
    pt = P(10, 20)
    p("fields pt.x, pt.y", (pt.x, pt.y))  # -> (10, 20)
    p("_fields", P._fields)  # -> ('x', 'y')
    p("_field_defaults", P._field_defaults)  # -> {'y': 0}
    p("_asdict()", pt._asdict())  # -> {'x': 10, 'y': 20}
    p("_replace(x=10)", pt._replace(x=10))  # -> P(x=10, y=20)
    p("_make([50, 60])", P._make([50, 60]))  # -> P(x=50, y=60)
    p("count(10) / index(20)", (pt.count(10), pt.index(20)))  # -> (1, 1)
    p("unpack", tuple(pt))  # -> (10, 20)


def demo_chainmap():
    title("ChainMap")
    # m counts chained mappings and n counts all keys.
    # ChainMap(a, b, ...)        O(m) | O(m)   (stores references to dictionaries)
    # cm[k] / k in cm            O(m) | O(1)   (searches one mapping at a time)
    # cm[k] = v / del cm[k]      O(1) | O(1)   (affects only the first mapping)
    # new_child()                O(1) | O(1)
    # parents                    O(m) | O(m)
    # maps                       O(1) | O(1)
    # len(cm) / iterar / keys    O(n) | O(n)   (combines keys from all mappings)
    base, local = {"a": 10, "b": 20}, {"b": 20}
    cm = ChainMap(local, base)
    p("cm['b'] (first mapping wins)", cm["b"])  # -> 20
    p("cm['a']", cm["a"])  # -> 10
    p("maps", cm.maps)  # -> [{'b': 20}, {'a': 10, 'b': 20}]
    child = cm.new_child({"c": 30}); p("new_child({'c':30}).maps", child.maps)  # -> [{'c': 30}, {'b': 20}, {'a': 10, 'b': 20}]
    p("parents.maps", child.parents.maps)  # -> [{'b': 20}, {'a': 10, 'b': 20}]
    p("get('z', 0)", cm.get("z", 0))  # -> 0
    p("keys / values / items", (sorted(cm.keys()), sorted(cm.values()), sorted(cm.items())))  # -> (['a', 'b'], [10, 20], [('a', 10), ('b', 20)])
    cm["n"] = 1; p("writes affect only the first mapping", local)  # -> {'b': 20, 'n': 1}
    cm.update(k=5); p("update(k=5)", local)  # -> {'b': 20, 'n': 1, 'k': 5}
    p("setdefault('s', 7)", cm.setdefault("s", 7))  # -> 7
    p("pop('n')", cm.pop("n"))  # -> 1
    p("popitem()", cm.popitem())  # -> ('s', 7)
    c = cm.copy(); p("copy() (copies only the first mapping)", type(c).__name__)  # -> 'ChainMap'
    cm.clear(); p("clear() (empties only the first mapping)", (local, cm["a"]))  # -> ({}, 1)
    p("fromkeys(['a'], 0)", dict(ChainMap.fromkeys(["a"], 0)))  # -> {'a': 0}


def demo_userdict():
    title("UserDict")
    # Operations go through Python methods such as __getitem__.
    # As with dict, get/set/del average O(1) and copying and iteration take O(n).
    # The internal data dictionary takes O(n) space.

    class UpperKeys(UserDict):
        def __setitem__(self, key, value):
            super().__setitem__(key.upper(), value)

    d = UpperKeys()
    d["a"] = 10
    p("subclass that stores uppercase keys", dict(d))  # -> {'A': 10}
    p("data (internal dict)", d.data)  # -> {'A': 10}
    p("get / keys / values / items", (d.get("A"), list(d.keys()), list(d.values()), list(d.items())))  # -> (10, ['A'], [10], [('A', 10)])
    d.update({"b": 20}); p("update({'b': 20})", dict(d))  # -> {'A': 10, 'B': 20}
    p("setdefault('c', 30)", d.setdefault("c", 30))  # -> 30
    p("pop('C')", d.pop("C"))  # -> 30
    p("popitem()", d.popitem())  # -> ('B', 20)
    p("copy()", dict(d.copy()))  # -> {'A': 1}
    p("fromkeys(['X'], 0)", dict(UserDict.fromkeys(["X"], 0)))  # -> {'X': 0}
    d.clear(); p("clear()", dict(d))  # -> {}


def demo_userlist():
    title("UserList")
    # As with list, append costs O(1) amortized. Insert, indexed pop, remove and search cost O(n).
    # Sorting costs O(n log n) and copying O(n). Wrapping data adds overhead.
    # Space is O(n).

    class UniqueList(UserList):
        def append(self, item):
            if item not in self.data:
                super().append(item)

    u = UniqueList([10, 20])
    u.append(20); u.append(30)
    p("subclass that skips duplicates on append", u.data)  # -> [10, 20, 30]
    u.extend([40]); p("extend([40])", u.data)  # -> [10, 20, 30, 40]
    u.insert(0, 0); p("insert(0, 0)", u.data)  # -> [0, 1, 2, 3, 4]
    p("pop()", u.pop())  # -> 4
    u.remove(0); p("remove(0)", u.data)  # -> [10, 20, 30]
    u.reverse(); p("reverse()", u.data)  # -> [30, 20, 10]
    u.sort(); p("sort()", u.data)  # -> [10, 20, 30]
    p("count(10) / index(20)", (u.count(10), u.index(20)))  # -> (1, 1)
    p("copy()", u.copy().data)  # -> [10, 20, 30]
    u.clear(); p("clear()", u.data)  # -> []


def demo_userstring():
    title("UserString")
    # Many string transformations take O(n) time and space and return a new UserString.
    # format returns str. Length takes O(1). Wrapping the underlying string adds overhead.

    class Shout(UserString):
        def shout(self):
            return self.data.upper() + "!"

    s = Shout("code world")
    p("custom method shout()", s.shout())  # -> 'CODE WORLD!'
    p("data (internal str)", s.data)  # -> 'code world'
    p("upper() / title() / capitalize()", (s.upper().data, s.title().data, s.capitalize().data))  # -> ('CODE WORLD', 'Code World', 'Code world')
    p("split()", s.split())  # -> ['code', 'world']
    p("replace('o', '0')", s.replace("o", "0").data)  # -> 'c0de w0rld'
    p("find('world') / count('o')", (s.find("world"), s.count("o")))  # -> (5, 2)
    p("startswith / endswith", (s.startswith("code"), s.endswith("x")))  # -> (True, False)
    p("strip / lstrip / rstrip", (Shout("  a ").strip().data, Shout("  a ").lstrip().data, Shout("  a ").rstrip().data))  # -> ('a', 'a ', '  a')
    p("join / format / encode", ("-".join(["a", "b"]), Shout("{}").format(1), s.encode()))  # -> ('a-b', '1', b'code world')
    p("isalpha / isdigit / islower ...", (Shout("abc").isalpha(), Shout("12").isdigit(), s.islower()))  # -> (True, True, True)
    p("other str methods behave similarly", "see demo_str()")  # -> 'see demo_str()'


# ---------------------------------------------------------------- itertools
def demo_itertools():
    title("itertools (iterators displayed using list(...))")
    # n counts input items and k is the group size. Iterators produce results lazily.
    # Many take O(1) to create. Costs below show total time and extra space during consumption.
    # count/cycle/repeat take O(1) per item. cycle caches O(n) items, the others use O(1) space.
    # accumulate/chain/compress/dropwhile/takewhile/filterfalse/starmap/pairwise  O(n) | O(1)
    # islice(it, a, b)              O(b) | O(1)
    # zip_longest                   O(n) | O(1)
    # groupby                       O(n) | O(1) (group equal keys together first)
    # batched(it, k)                O(n) | O(k)
    # tee(it, m)                    O(n) | O(n) (buffers items until all iterators consume them)
    # product(a, b)                 O(|a| * |b|) | O(|a| + |b|) (stores the iterables)
    # permutations(n, k)            O(n! / (n-k)!) | O(n)
    # combinations(n, k)            O(C(n, k)) | O(n)
    # combinations_with_replacement O(C(n + k - 1, k)) | O(n)
    # Materializing results with list adds space proportional to the output.

    # Limit infinite iterators with islice
    p("islice(count(10, 2), 4)", list(islice(count(10, 2), 4)))  # -> [10, 12, 14, 16]
    p("islice(cycle('AB'), 5)", list(islice(cycle("AB"), 5)))  # -> ['A', 'B', 'A', 'B', 'A']
    p("repeat(7, 3)", list(repeat(7, 3)))  # -> [7, 7, 7]

    # Combinatorics
    p("product('AB', [1, 2])", list(product("AB", [1, 2])))  # -> [('A', 1), ('A', 2), ('B', 1), ('B', 2)]
    p("product([0, 1], repeat=2)", list(product([0, 1], repeat=2)))  # -> [(0, 0), (0, 1), (1, 0), (1, 1)]
    p("permutations('ABC', 2)", list(permutations("ABC", 2)))  # -> [('A', 'B'), ('A', 'C'), ('B', 'A'), ('B', 'C'), ('C', 'A'), ('C', 'B')]
    p("combinations('ABC', 2)", list(combinations("ABC", 2)))  # -> [('A', 'B'), ('A', 'C'), ('B', 'C')]
    p("combinations_with_replacement('AB', 2)", list(combinations_with_replacement("AB", 2)))  # -> [('A', 'A'), ('A', 'B'), ('B', 'B')]

    # Slicing and filtering
    p("islice(range(10), 2, 8, 2)", list(islice(range(10), 2, 8, 2)))  # -> [2, 4, 6]
    p("takewhile(x < 3, [1, 2, 5, 1])", list(takewhile(lambda x: x < 3, [1, 2, 5, 1])))  # -> [1, 2]
    p("dropwhile(x < 3, [1, 2, 5, 1])", list(dropwhile(lambda x: x < 3, [1, 2, 5, 1])))  # -> [5, 1]
    p("filterfalse(x % 2, range(6)) (even numbers)", list(filterfalse(lambda x: x % 2, range(6))))  # -> [0, 2, 4]
    p("compress('ABC', [1, 0, 1])", list(compress("ABC", [1, 0, 1])))  # -> ['A', 'C']

    # Combining and transforming
    p("chain([1], [2, 3])", list(chain([1], [2, 3])))  # -> [1, 2, 3]
    p("chain.from_iterable([[1], [2, 3]]) (aplanar)", list(chain.from_iterable([[1], [2, 3]])))  # -> [1, 2, 3]
    p("zip_longest('AB', 'x', fillvalue='-')", list(zip_longest("AB", "x", fillvalue="-")))  # -> [('A', 'x'), ('B', '-')]
    p("accumulate([1, 2, 3]) (running sum)", list(accumulate([1, 2, 3])))  # -> [1, 3, 6]
    p("accumulate([1, 2, 3], producto)", list(accumulate([1, 2, 3], lambda a, b: a * b)))  # -> [1, 2, 6]
    p("accumulate([3, 1, 4, 1, 5], max)", list(accumulate([3, 1, 4, 1, 5], max)))  # -> [3, 3, 4, 4, 5]
    p("starmap(pow, [(2, 3), (3, 2)])", list(starmap(pow, [(2, 3), (3, 2)])))  # -> [8, 9]
    p("pairwise('ABC')", list(pairwise("ABC")))  # -> [('A', 'B'), ('B', 'C')]
    p("batched('ABCDE', 2)", list(batched("ABCDE", 2)))  # -> [('A', 'B'), ('C', 'D'), ('E',)]

    # Grouping and duplicating
    p("groupby('AABBBA') (consecutive items only)", [(k, list(g)) for k, g in groupby("AABBBA")])  # -> [('A', ['A', 'A']), ('B', ['B', 'B', 'B']), ('A', ['A'])]
    p("groupby with presorted input", [(k, len(list(g))) for k, g in groupby(sorted("AABBBA"))])  # -> [('A', 3), ('B', 3)]
    t1, t2 = tee([1, 2, 3])
    p("tee([1, 2, 3]) (two independent iterators)", (list(t1), list(t2)))  # -> ([1, 2, 3], [1, 2, 3])

    # Practice problems
    words = sorted(["eat", "tea", "tan", "nat"], key=sorted)
    p("anagrams with groupby", [list(g) for _, g in groupby(words, key=sorted)])  # -> [['eat', 'tea'], ['tan', 'nat']]
    p("two_sum by brute force with combinations", [c for c in combinations([2, 7, 11, 15], 2) if sum(c) == 9])  # -> [(2, 7)]
    p("adjacent differences with pairwise", [b - a for a, b in pairwise([1, 4, 9])])  # -> [3, 5]
    p("merge_intervals: check overlap with pairwise", [a[1] >= b[0] for a, b in pairwise([[1, 3], [2, 6], [8, 10]])])  # -> [True, False]
    p("flatten a matrix with chain.from_iterable", list(chain.from_iterable([[1, 2], [3, 4]])))  # -> [1, 2, 3, 4]
    p("running maximum", list(accumulate([2, 1, 5, 3], max)))  # -> [2, 2, 5, 5]
    p("group into batches of 3 with batched", [list(b) for b in batched(range(7), 3)])  # -> [[0, 1, 2], [3, 4, 5], [6]]


    # ASCII and UTF-8
def demo_encoding():
    title("ASCII and UTF-8")
    # n counts characters and b counts bytes. ord/chr take O(1). Encoding and decoding take linear time and output space.
    # len(str) counts characters and len(bytes) counts bytes in O(1). Normalization takes O(n) time and space.
    # Caesar cipher and letter counts take O(n) time with O(n) and O(alphabet size) space respectively.

    # Character codes
    p("ord('A') / chr(65)", (ord("A"), chr(65)))  # -> (65, 'A')
    p("ord('ñ'), ord('€'), ord('😀') (code points)", (ord("ñ"), ord("€"), ord("😀")))  # -> (241, 8364, 128512)
    p("'A'.isascii() / 'ñ'.isascii()", ("A".isascii(), "ñ".isascii()))  # -> (True, False)
    p("ASCII uses 0-127: ord('~'), ord(' ')", (ord("~"), ord(" ")))  # -> (126, 32)

    # str -> bytes (encode)
    p("'code'.encode('ascii')", "code".encode("ascii"))  # -> b'code'
    p("ASCII is a subset of UTF-8", "code".encode("ascii") == "code".encode("utf-8"))  # -> True
    p("'ñ'.encode('utf-8') (2 bytes)", "ñ".encode("utf-8"))  # -> b'\xc3\xb1'
    p("'€'.encode('utf-8') (3 bytes)", "€".encode("utf-8"))  # -> b'\xe2\x82\xac'
    p("'😀'.encode('utf-8') (4 bytes)", "😀".encode("utf-8"))  # -> b'\xf0\x9f\x98\x80'
    p("bytes per character in 'añ€😀'", [len(c.encode("utf-8")) for c in "añ€😀"])  # -> [1, 2, 3, 4]
    p("len(text) vs len(bytes) for 'añ€😀'", (len("añ€😀"), len("añ€😀".encode("utf-8"))))  # -> (4, 10)
    p("list('añ'.encode('utf-8')) (byte values)", list("añ".encode("utf-8")))  # -> [97, 195, 177]
    p("'ñ'.encode().hex()", "ñ".encode().hex())  # -> 'c3b1'

    # Other encodings
    p("'ñ'.encode('latin-1') (1 byte)", "ñ".encode("latin-1"))  # -> b'\xf1'
    p("'ñ'.encode('utf-16-le')", "ñ".encode("utf-16-le"))  # -> b'\xf1\x00'

    # Encoding errors
    try:
        "ñ".encode("ascii")
    except UnicodeEncodeError as e:
        p("'ñ'.encode('ascii') raises", type(e).__name__)  # -> 'UnicodeEncodeError'
    p("errors='ignore'", "añb".encode("ascii", errors="ignore"))  # -> b'ab'
    p("errors='replace'", "añb".encode("ascii", errors="replace"))  # -> b'a?b'
    p("errors='xmlcharrefreplace'", "añ".encode("ascii", errors="xmlcharrefreplace"))  # -> b'a&#241;'

    # bytes -> str (decode)
    p("b'\\xc3\\xb1'.decode('utf-8')", b"\xc3\xb1".decode("utf-8"))  # -> 'ñ'
    p("decode with the wrong encoding (latin-1)", b"\xc3\xb1".decode("latin-1"))  # -> 'Ã±'
    try:
        b"\xff".decode("utf-8")
    except UnicodeDecodeError as e:
        p("b'\\xff'.decode('utf-8') raises", type(e).__name__)  # -> 'UnicodeDecodeError'
    p("errors='replace' when decoding", b"a\xffb".decode("utf-8", errors="replace"))  # -> 'a�b'
    p("errors='ignore' when decoding", b"a\xffb".decode("utf-8", errors="ignore"))  # -> 'ab'

    # Applications
    p("check for ASCII-only text", ("code".isascii(), "café".isascii()))  # -> (True, False)
    p("alphabet with chr/ord", [chr(i) for i in range(ord("a"), ord("a") + 5)])  # -> ['a', 'b', 'c', 'd', 'e']
    p("letter position: ord('c') - ord('a')", ord("c") - ord("a"))  # -> 2
    p("letter from position: chr(ord('a') + 2)", chr(ord("a") + 2))  # -> 'c'
    p("lowercase to uppercase with ord: chr(ord('a') - 32)", chr(ord("a") - 32))  # -> 'A'
    counts = [0] * 26
    for ch in "hello":
        counts[ord(ch) - ord("a")] += 1
    p("count letters with 26 slots (anagrams)", {chr(97 + i): n for i, n in enumerate(counts) if n})  # -> {'e': 1, 'h': 1, 'l': 2, 'o': 1}
    p("Caesar cipher (+3) for 'abc'", "".join(chr((ord(c) - 97 + 3) % 26 + 97) for c in "abc"))  # -> 'def'
    p("string.ascii_lowercase", string.ascii_lowercase)  # -> 'abcdefghijklmnopqrstuvwxyz'
    p("string.digits", string.digits)  # -> '0123456789'
    p("does 'añ€😀' fit in 8 bytes?", len("añ€😀".encode("utf-8")) <= 8)  # -> False
    p("truncate to 5 bytes without splitting a character", "añ€😀".encode("utf-8")[:5].decode("utf-8", errors="ignore"))  # -> 'añ'

    # Unicode normalization handles equivalent representations of the same text.
    composed, decomposed = "\u00e9", "e\u0301"
    p("'é' composed vs 'e' + accent, equality and lengths", (composed == decomposed, len(composed), len(decomposed)))  # -> (False, 1, 2)
    p("normalize('NFC') makes them equal", unicodedata.normalize("NFC", decomposed) == composed)  # -> True
    p("remove accents from 'café'", "".join(c for c in unicodedata.normalize("NFD", "café") if not unicodedata.combining(c)))  # -> 'cafe'
    p("'ß'.upper() (can change length)", "ß".upper())  # -> 'SS'


def demo_bool_none():
    title("bool / None")
    # Basic bool and None operations take constant time and space.
    # any/all/sum take O(n) time and O(1) space. any and all short-circuit.
    p("True + True", True + True)  # -> 2
    p("isinstance(True, int)", isinstance(True, int))  # -> True
    p("bool(0), bool(''), bool([]), bool(None)", [bool(0), bool(''), bool([]), bool(None)])  # -> [False, False, False, False]
    p("bool(-1), bool('0'), bool([0])", [bool(-1), bool('0'), bool([0])])  # -> [True, True, True]
    p("True and 'x'", True and 'x')  # -> 'x'
    p("0 or 'default'", 0 or 'default')  # -> 'default'
    p("not []", not [])  # -> True
    p("True & False, True | False, True ^ True", [True & False, True | False, True ^ True])  # -> [False, True, False]
    p("sum([True, False, True])  (count True values)", sum([True, False, True]))  # -> 2
    p("any([0, 0, 1]), all([1, 1, 0])", [any([0, 0, 1]), all([1, 1, 0])])  # -> [True, False]
    p("None is None", None is None)  # -> True
    p("None == 0", None == 0)  # -> False
    p("x = None; x or 5", (lambda x: x or 5)(None))  # -> 5


def demo_int():
    title("int")
    # d counts digits or bits in an arbitrary-precision integer.
    # a + b, a - b, comparisons, &, |, ^, <<, >>, ~   O(d) | O(d)
    # a * b                                             O(d^1.58) (Karatsuba) | O(d)
    # a // b, a % b, divmod                             O(d^2) | O(d)
    # a ** n / pow(a, n, m)                             O(log n) multiplications | O(d)
    # int(str) / str(int)                               O(d^2) | O(d)
    # bin / hex / oct / bit_length / bit_count          O(d) | O(d)
    # to_bytes / from_bytes                             O(d) | O(d)
    # math.gcd                                          O(d^2) | O(d)
    # math.isqrt                                        O(M(d)) | O(d)
    # math.factorial(n)                                 ~O(n * M(bits)) | O(n log n bits)
    # math.comb / math.perm                             depends on k | O(result)
    # Basic arithmetic on small integers behaves like a constant-time operation.
    p("7 / 2", 7 / 2)  # -> 3.5
    p("7 // 2, -7 // 2", [7 // 2, -7 // 2])  # -> [3, -4]
    p("7 % 3, -7 % 3", [7 % 3, -7 % 3])  # -> [1, 2]
    p("divmod(17, 5)", divmod(17, 5))  # -> (3, 2)
    p("2 ** 10, 2 ** -1", [2 ** 10, 2 ** -1])  # -> [1024, 0.5]
    p("pow(2, 10, 1000)  (modulo)", pow(2, 10, 1000))  # -> 24
    p("abs(-5)", abs(-5))  # -> 5
    p("2 ** 100  (without overflow)", 2 ** 100)  # -> 1267650600228229401496703205376
    p("int('42'), int('ff', 16), int('101', 2)", [int('42'), int('ff', 16), int('101', 2)])  # -> [42, 255, 5]
    p("int(3.9), int(-3.9)  (truncates)", [int(3.9), int(-3.9)])  # -> [3, -3]
    p("bin(10), hex(255), oct(8)", [bin(10), hex(255), oct(8)])  # -> ['0b1010', '0xff', '0o10']
    p("5 & 3, 5 | 3, 5 ^ 3", [5 & 3, 5 | 3, 5 ^ 3])  # -> [1, 7, 6]
    p("~5, 1 << 4, 256 >> 2", [~5, 1 << 4, 256 >> 2])  # -> [-6, 16, 64]
    p("(10).bit_length()", (10).bit_length())  # -> 4
    p("(10).bit_count()", (10).bit_count())  # -> 2
    p("(255).to_bytes(2, 'big')", (255).to_bytes(2, 'big'))  # -> b'\x00\xff'
    p("int.from_bytes(b'\\x01\\x00', 'big')", int.from_bytes(b'\x01\x00', 'big'))  # -> 256
    p("math.gcd(12, 18), math.lcm(4, 6)", [math.gcd(12, 18), math.lcm(4, 6)])  # -> [6, 12]
    p("math.isqrt(17), math.factorial(5)", [math.isqrt(17), math.factorial(5)])  # -> [4, 120]
    p("math.comb(5, 2), math.perm(5, 2)", [math.comb(5, 2), math.perm(5, 2)])  # -> [10, 20]
    p("1_000_000", 1_000_000)  # -> 1000000
    p("x % 2 == 0 (par)", 10 % 2 == 0)  # -> True


def demo_float():
    title("float")
    # For fixed-width 64-bit floats, arithmetic, round, math functions (sqrt, log, floor,
    # ceil, trunc, hypot, isclose, isnan, isinf), as_integer_ratio, hex, is_integer: O(1) | O(1).
    # math.fsum(list) O(n) | O(n) (accurate sum using partial sums); sum(list) O(n) | O(1).
    # Formateo f'{x:.2f}' O(1) | O(1).
    p("0.1 + 0.2", 0.1 + 0.2)  # -> 0.30000000000000004
    p("0.1 + 0.2 == 0.3", 0.1 + 0.2 == 0.3)  # -> False
    p("math.isclose(0.1 + 0.2, 0.3)", math.isclose(0.1 + 0.2, 0.3))  # -> True
    p("round(2.5), round(3.5)  (banker's)", [round(2.5), round(3.5)])  # -> [2, 4]
    p("round(2.675, 2)", round(2.675, 2))  # -> 2.67
    p("round(1234.567, -2)", round(1234.567, -2))  # -> 1200.0
    p("math.floor(-2.5), math.ceil(-2.5), math.trunc(-2.5)", [math.floor(-2.5), math.ceil(-2.5), math.trunc(-2.5)])  # -> [-3, -2, -2]
    p("float('inf'), float('-inf')", [float('inf'), float('-inf')])  # -> [inf, -inf]
    p("float('nan') == float('nan')", float('nan') == float('nan'))  # -> False
    p("math.isnan(float('nan')), math.isinf(float('inf'))", [math.isnan(float('nan')), math.isinf(float('inf'))])  # -> [True, True]
    p("(0.5).is_integer(), (2.0).is_integer()", [(0.5).is_integer(), (2.0).is_integer()])  # -> [False, True]
    p("(0.75).as_integer_ratio()", (0.75).as_integer_ratio())  # -> (3, 4)
    p("(255.0).hex()", (255.0).hex())  # -> '0x1.fe00000000000p+7'
    p("math.sqrt(16), math.pow(2, 3)", [math.sqrt(16), math.pow(2, 3)])  # -> [4.0, 8.0]
    p("math.log(math.e), math.log10(1000), math.log2(8)", [math.log(math.e), math.log10(1000), math.log2(8)])  # -> [1.0, 3.0, 3.0]
    p("math.fsum([0.1] * 10), sum([0.1] * 10)", [math.fsum([0.1] * 10), sum([0.1] * 10)])  # -> [1.0, 1.0]
    p("math.hypot(3, 4)", math.hypot(3, 4))  # -> 5.0
    p("math.pi", math.pi)  # -> 3.141592653589793
    p("1e3, 1.5e-3", [1e3, 1.5e-3])  # -> [1000.0, 0.0015]
    p("f'{3.14159:.2f}', f'{1234567.891:,.1f}', f'{0.256:.1%}'", [f'{3.14159:.2f}', f'{1234567.891:,.1f}', f'{0.256:.1%}'])  # -> ['3.14', '1,234,567.9', '25.6%']
    p("1e16 + 1 == 1e16", 1e16 + 1 == 1e16)  # -> True
    p("0.1 + 0.2 - 0.3  (error)", 0.1 + 0.2 - 0.3)  # -> 5.551115123125783e-17


def demo_decimal():
    title("Decimal")
    # p is the precision in digits (default 28) and d counts operand digits.
    # +, -, comparisons            O(d) | O(d)
    # *                              O(d^2) (schoolbook) or better with libmpdec | O(d)
    # /, //, %                       O(p^2) | O(p)
    # quantize / normalize / round   O(d) | O(d)
    # sqrt                           O(p^2) | O(p)
    # as_tuple / str / float / int   O(d) | O(d)
    # localcontext / getcontext      O(1) | O(1)
    # At fixed precision, common operations behave like constant-time operations with higher overhead than float.
    p("Decimal('0.1') + Decimal('0.2')", Decimal('0.1') + Decimal('0.2'))  # -> Decimal('0.3')
    p("Decimal('0.1') + Decimal('0.2') == Decimal('0.3')", Decimal('0.1') + Decimal('0.2') == Decimal('0.3'))  # -> True
    p("Decimal(0.1)  (from a float)", Decimal(0.1))  # -> Decimal('0.1000000000000000055511151231257827021181583404541015625')
    p("Decimal('1.10') * 3", Decimal('1.10') * 3)  # -> Decimal('3.30')
    p("Decimal(1) / Decimal(3)", Decimal(1) / Decimal(3))  # -> Decimal('0.3333333333333333333333333333')
    p("Decimal('10') // 3, Decimal('10') % 3", [Decimal('10') // 3, Decimal('10') % 3])  # -> [Decimal('3'), Decimal('1')]
    p("Decimal('2.5').quantize(Decimal('1'), ROUND_HALF_UP)", Decimal('2.5').quantize(Decimal('1'), ROUND_HALF_UP))  # -> Decimal('3')
    p("Decimal('2.5').quantize(Decimal('1'), ROUND_HALF_EVEN)", Decimal('2.5').quantize(Decimal('1'), ROUND_HALF_EVEN))  # -> Decimal('2')
    p("Decimal('2.675').quantize(Decimal('0.01'), ROUND_HALF_UP)", Decimal('2.675').quantize(Decimal('0.01'), ROUND_HALF_UP))  # -> Decimal('2.68')
    p("Decimal('2.679').quantize(Decimal('0.01'), ROUND_DOWN)", Decimal('2.679').quantize(Decimal('0.01'), ROUND_DOWN))  # -> Decimal('2.67')
    p("Decimal('2.671').quantize(Decimal('0.01'), ROUND_UP)", Decimal('2.671').quantize(Decimal('0.01'), ROUND_UP))  # -> Decimal('2.68')
    p("Decimal('1.2300').normalize()", Decimal('1.2300').normalize())  # -> Decimal('1.23')
    p("Decimal('-3.7').copy_abs(), abs(Decimal('-3.7'))", [Decimal('-3.7').copy_abs(), abs(Decimal('-3.7'))])  # -> [Decimal('3.7'), Decimal('3.7')]
    p("Decimal('3.14').as_tuple()", Decimal('3.14').as_tuple())  # -> DecimalTuple(sign=0, digits=(3, 1, 4), exponent=-2)
    p("Decimal('3.14').sqrt()", Decimal('3.14').sqrt())  # -> Decimal('1.772004514666935040199112510')
    p("Decimal('100') * Decimal('0.029') + Decimal('0.30')", Decimal('100') * Decimal('0.029') + Decimal('0.30'))  # -> Decimal('3.200')
    p("Decimal('1.5') < Decimal('1.50'), Decimal('1.5') == Decimal('1.50')", [Decimal('1.5') < Decimal('1.50'), Decimal('1.5') == Decimal('1.50')])  # -> [False, True]
    p("str(Decimal('1.50')), float(Decimal('1.50')), int(Decimal('1.99'))", [str(Decimal('1.50')), float(Decimal('1.50')), int(Decimal('1.99'))])  # -> ['1.50', 1.5, 1]
    p("getcontext().prec", getcontext().prec)  # -> 28
    with localcontext() as ctx:
        ctx.prec = 5
        p("prec=5: Decimal(1) / Decimal(3)", Decimal(1) / Decimal(3))  # -> Decimal('0.33333')
    p("sum(Decimal('0.1') for _ in range(10))", sum(Decimal('0.1') for _ in range(10)))  # -> Decimal('1.0')
    p("Decimal('1.5') + 1  (works with int)", Decimal('1.5') + 1)  # -> Decimal('2.5')
    try:
        Decimal('1.5') + 0.5
    except TypeError as e:
        p("Decimal('1.5') + 0.5  (fails with float)", type(e).__name__)  # -> 'TypeError'


def demo_fraction_complex():
    title("Fraction / complex")
    # complex: +, -, *, /, abs, conjugate, real, imag      O(1) | O(1)
    # Fraction uses gcd to normalize results. d counts numerator and denominator digits.
    # +, -, *, /, comparisons                            O(d^2) | O(d)
    # limit_denominator(n)                                 O(log n) iterations | O(d)
    # numerator / denominator / float(Fraction)            O(1) / O(d)
    p("Fraction(1, 3) + Fraction(1, 6)", Fraction(1, 3) + Fraction(1, 6))  # -> Fraction(1, 2)
    p("Fraction('0.75'), Fraction(6, 8)", [Fraction('0.75'), Fraction(6, 8)])  # -> [Fraction(3, 4), Fraction(3, 4)]
    p("Fraction(7, 2).numerator, .denominator", [Fraction(7, 2).numerator, Fraction(7, 2).denominator])  # -> [7, 2]
    p("Fraction(1, 3).limit_denominator(2)", Fraction(1, 3).limit_denominator(2))  # -> Fraction(1, 2)
    p("float(Fraction(1, 4))", float(Fraction(1, 4)))  # -> 0.25
    p("complex(3, 4), abs(3 + 4j)", [complex(3, 4), abs(3 + 4j)])  # -> [(3+4j), 5.0]
    p("(1 + 2j) * (3 - 1j)", (1 + 2j) * (3 - 1j))  # -> (5+5j)
    p("(3 + 4j).real, .imag, .conjugate()", [(3 + 4j).real, (3 + 4j).imag, (3 + 4j).conjugate()])  # -> [3.0, 4.0, (3-4j)]


def demo_numeric_builtins():
    title("built-in numeric functions")
    # n = items in the iterable. Format: time | extra space
    # min(iterable) / max(iterable) / sum(iterable)   O(n) | O(1)
    # min/max(a, b, c) with separate arguments         O(arguments) | O(1)
    # round, abs, divmod, pow, int(), float(), isinstance, hash of a number   O(1) | O(1)
    # int('...') / float('...') on a string      O(string length) | O(1)
    # key=len in max/min                              O(n) key calls | O(1)
    p("min(30, 10, 20), max([40, 90, 20])", [min(30, 10, 20), max([40, 90, 20])])  # -> [10, 90]
    p("sum([10, 20, 30], 100)", sum([10, 20, 30], 100))  # -> 160
    p("max(['aa', 'b'], key=len)", max(['aa', 'b'], key=len))  # -> 'aa'
    p("round(7.5), round(-7.5)", [round(7.5), round(-7.5)])  # -> [8, -8]
    p("int('  12 '), float('1e2')", [int('  12 '), float('1e2')])  # -> [12, 100.0]
    p("isinstance(1, (int, float))", isinstance(1, (int, float)))  # -> True
    p("1 == 1.0, same type?", [1 == 1.0, type(1) is type(1.0)])  # -> [True, False]
    p("hash(1) == hash(1.0)", hash(1) == hash(1.0))  # -> True
    p("type(1 + 1.0), type(True + 1)", [type(1 + 1.0).__name__, type(True + 1).__name__])  # -> ['float', 'int']
    p("1 < 2 < 3", 1 < 2 < 3)  # -> True
    try:
        int('abc')
    except ValueError as e:
        p("int('abc')", type(e).__name__)  # -> 'ValueError'


if __name__ == "__main__":
    demo_bool_none()
    demo_int()
    demo_float()
    demo_decimal()
    demo_fraction_complex()
    demo_numeric_builtins()
    demo_itertools()
    demo_encoding()
    #demo_list()
    #demo_slices()
    #demo_tuple()
    #demo_dict()
    demo_set()
    #demo_sorted()
    #demo_copy()
    #demo_frozenset()
    #demo_range()
    #demo_str()
    #demo_bytes()
    #demo_bytearray()
    #demo_counter()
    #demo_defaultdict()
    #demo_ordereddict()
    #demo_deque()
    #demo_namedtuple()
    #demo_chainmap()
    #demo_userdict()
    #demo_userlist()
    #demo_userstring()
