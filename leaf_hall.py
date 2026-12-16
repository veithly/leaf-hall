"""Certifying completion of a rooted tree with a preassigned internal prefix.

>>> extend([{1,2,3}, {2}, set(), set()], (0,0,0,1), (0,1))
Embedding(labels=(0, 1, 3, 2))
>>> extend([{1,2}, {2}, set(), set()], (0,0,0,1), (0,1))
Deficit(slots=(2, 3), available=(2,))
"""
from collections import deque
from dataclasses import dataclass


@dataclass(frozen=True)
class Embedding:
    labels: tuple


@dataclass(frozen=True)
class Deficit:
    slots: tuple
    available: tuple


def _check(children, parent, prefix):
    n = len(parent)
    k = len(prefix)
    if len(children) != n or not 1 <= k <= n:
        raise ValueError("sizes must agree; the root must be assigned")
    if any(type(j) is not int for j in parent) or parent[0] != 0:
        raise ValueError("root must have index zero as its own parent")
    if any(not 0 <= parent[i] < min(k, i) for i in range(1, n)):
        raise ValueError("each parent must precede its child and be assigned")
    if any(type(i) is not int or not 0 <= i < n for i in prefix):
        raise ValueError("invalid prefix label")
    if len(set(prefix)) != k:
        raise ValueError("prefix labels must be distinct")
    adj = []
    for row in children:
        labels = set()
        for i in row:
            if type(i) is not int or not 0 <= i < n:
                raise ValueError("invalid child label")
            labels.add(i)
        adj.append(labels)
    if any(prefix[i] not in adj[prefix[parent[i]]] for i in range(1, k)):
        raise ValueError("prefix violates adjacency")
    return adj, n, k


def extend(children, parent, prefix):
    """Return a full assignment or a verifiable shortage in unassigned slots."""
    adj, n, k = _check(children, parent, prefix)
    fixed = set(prefix)
    choices = {j: sorted(adj[j] - fixed) for j in prefix}
    labels = list(prefix) + [-1] * (n-k)
    holder = {}
    for start in range(k, n):
        queue = deque([start])
        reached = {start}
        back = {}
        free = -1
        while queue and free < 0:
            slot = queue.popleft()
            for lab in choices[labels[parent[slot]]]:
                if lab in back:
                    continue
                back[lab] = slot
                if lab not in holder:
                    free = lab
                    break
                other = holder[lab]
                if other not in reached:
                    reached.add(other)
                    queue.append(other)
        if free < 0:
            return Deficit(tuple(sorted(reached)), tuple(sorted(back)))
        while free >= 0:
            slot = back[free]
            holder[free] = slot
            labels[slot], free = free, labels[slot]
    return Embedding(tuple(labels))


def verify(children, parent, prefix, result):
    """Check an outcome without running a matching algorithm. Bad instances raise."""
    adj, n, k = _check(children, parent, prefix)
    if isinstance(result, Embedding):
        f = result.labels
        return (type(f) is tuple and len(f) == n and
                all(type(x) is int for x in f) and
                set(f) == set(range(n)) and f[:k] == tuple(prefix) and
                all(f[i] in adj[f[parent[i]]] for i in range(1, n)))
    if isinstance(result, Deficit):
        s, t = result.slots, result.available
        if type(s) is not tuple or type(t) is not tuple:
            return False
        if any(type(x) is not int or not k <= x < n for x in s):
            return False
        if any(type(y) is not int or not 0 <= y < n for y in t):
            return False
        if len(set(s)) != len(s) or len(set(t)) != len(t) or len(t) >= len(s):
            return False
        union = set()
        for i in s:
            union.update(adj[prefix[parent[i]]])
        return union.difference(prefix) == set(t)
    return False
