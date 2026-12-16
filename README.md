# Leaf Hall

Complete a partially labelled rooted tree, or exhibit an independently
checkable set of leaves competing for too few labels. Python 3.9+, no
external dependencies. Each assigned label determines the permitted
child labels. Use this for assignments where a scheduler has fixed the
supervisors but not the leaves.

    >>> from leaf_hall import extend, verify
    >>> slots = (0,0,0,1)
    >>> fixed = (0,1)
    >>> rules = [{1,2,3}, {2}, set(), set()]
    >>> result = extend(rules, slots, fixed)
    >>> result
    Embedding(labels=(0, 1, 3, 2))
    >>> verify(rules, slots, fixed, result)
    True
    >>> rules[0].remove(3)
    >>> deficit = extend(rules, slots, fixed)
    >>> deficit
    Deficit(slots=(2, 3), available=(2,))
    >>> verify(rules, slots, fixed, deficit)
    True

Slots and labels are both numbered from 0 to n−1. The root has parent
0 by convention, not an actual self-loop. Each other parent index must
be strictly smaller than its slot and inside the assigned prefix. Use
reusable sequences for rules, parent indices and prefix; each rule is a
collection of legal child labels. Invalid indices raise ValueError.

The solver iteratively augments a matching. If the search cannot reach
a free label, its reached slots and all their available labels form a
shortage certificate: every reached label is occupied by one reached
slot other than the unmatched starting slot. Failure applies only to
the specified partial assignment. The verifier reconstructs the exact
neighbor union for a deficit, or checks every arc of a permutation.

Worst case O(n³) time and O(n²) space for simple adjacency; repeated
labels in rules additionally cost linear input processing. No recursion.
Run python -m unittest and python -m doctest README.md leaf_hall.py.
MIT.
