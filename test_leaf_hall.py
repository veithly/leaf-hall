import random
import unittest
from itertools import permutations, product
from leaf_hall import Deficit, Embedding, extend, verify


class Tests(unittest.TestCase):
    def compare(self, adj, parent, prefix):
        n = len(parent)
        result = extend(adj, parent, prefix)
        self.assertTrue(verify(adj, parent, prefix, result))
        avail = set(range(n)).difference(prefix)
        def valid(f):
            return all(f[i] in adj[f[parent[i]]] for i in range(1, n))
        expected = any(valid(tuple(prefix)+tail) for tail in permutations(avail))
        self.assertEqual(isinstance(result, Embedding), expected)

    def test_exhaustive(self):
        for k in (1, 2, 3, 4):
            for par in product(range(k), repeat=4-k):
                for mask in range(1 << (k*(4-k))):
                    adj = [set() for _ in range(4)]
                    adj[0].update(range(1, k))
                    for i in range(k):
                        for j in range(k, 4):
                            if mask & (1 << (i*(4-k)+j-k)):
                                adj[i].add(j)
                    self.compare(adj, (0,)*k+par, tuple(range(k)))

    def test_random(self):
        rng = random.Random(412)
        for _ in range(2000):
            n = rng.randrange(1, 9)
            k = rng.randrange(max(1, n-5), n+1)
            parent = [0] + [rng.randrange(min(k, i)) for i in range(1, n)]
            prefix = rng.sample(range(n), k)
            adj = [set(rng.sample(range(n), rng.randrange(n+1))) for _ in range(n)]
            for i in range(1, k):
                adj[prefix[parent[i]]].add(prefix[i])
            self.compare(adj, parent, prefix)

    def test_long_reroute(self):
        n = 1200
        adj = [set() for _ in range(2*n)]
        adj[0].update(range(1, n))
        for j in range(n-1):
            adj[j].update([n+j, n+j+1])
        adj[n-1].add(n)
        args = adj, [0]*n+list(range(n)), tuple(range(n))
        res = extend(*args)
        self.assertTrue(verify(*args, res))
        self.assertEqual(res.labels[-1], n)

    def test_invalid(self):
        for args in [([], [], []), ([[]], [1], [0]), ([[]], [False], [0]),
                     ([[]], [0], [True]), ([[True]], [0], [0]),
                     ([[], []], [0, 0], [0, 0]), ([[], []], [0, 0], [0, 1]),
                     ([[], []], [0, 1], [0]), ([[], [], []], [0, 0, 1], [0])]:
            with self.assertRaises(ValueError):
                extend(*args)

    def test_reject_corruption(self):
        args = ([{1}, {2}, set(), set()], (0, 0, 0, 1), (0, 1))
        for res in [Deficit((2, 3), ()), Deficit((3, 3), (2,)),
                    Deficit((1,), ()), Deficit((2, 3), (2, 2)), Embedding((0, 1, 3, 2)),
                    Embedding((0, 1, 2, 2)), Embedding((0, True, 3, 2)), None]:
            self.assertFalse(verify(*args, res))


if __name__ == '__main__':
    unittest.main()
