"""Same-output differential tests against parent and full subset oracle."""
import itertools
import random
import unittest

from app_gio01_motif_delta import Budget, MotifDelta
from app_gio02a_canonical import CanonicalMotifDelta
from test_app_gio01_motif_delta import literal


class CanonicalTests(unittest.TestCase):
    def compare(self, a, b, edits, oracle=True):
        before, _ = a.snapshot()
        x = a.apply(edits)
        y = b.apply(edits)
        self.assertEqual((x.status, y.status), ("COMPLETE", "COMPLETE"))
        self.assertEqual((x.created, x.removed, x.states, x.hits),
                         (y.created, y.removed, y.states, y.hits))
        self.assertLessEqual(y.postings, x.postings)
        self.assertEqual(a.snapshot(), b.snapshot())
        if oracle:
            after, counts = b.snapshot()
            old, new = literal(before, b.sizes), literal(after, b.sizes)
            self.assertEqual(y.created, tuple(sorted(new-old)))
            self.assertEqual(y.removed, tuple(sorted(old-new)))
            self.assertEqual(counts, {k: sum(len(m) == k for m in new)
                                      for k in b.sizes})
        return x, y

    def pair(self, sizes=(2, 3, 4, 5, 6)):
        return MotifDelta(sizes), CanonicalMotifDelta(sizes)

    def test_exhaustive_k4(self):
        edges = list(itertools.combinations(range(4), 2))
        for mask in range(64):
            a, b = self.pair()
            base = {i: e for i, e in enumerate(edges) if mask >> i & 1}
            self.compare(a, b, base)
            for i, edge in enumerate(edges):
                self.compare(a, b, {i: None if i in base else edge})
                self.compare(a, b, {i: base.get(i)})

    def test_all_small_support_assignments_and_batch(self):
        # All 4^4 states with absent, {0}, {1}, {0,1}; every owner can
        # be absent, share exact supports, or close a collective motif.
        options = (None, (0,), (1,), (0, 1))
        for state in itertools.product(options, repeat=4):
            a, b = self.pair()
            self.compare(a, b, dict(enumerate(state)))
            self.compare(a, b, {0: state[3], 3: state[0]})
            self.compare(a, b, {1: None, 2: (0, 1)})

    def test_seeded_mixed_updates(self):
        rng = random.Random(20261211)
        for _ in range(12):
            a, b = self.pair()
            for _ in range(32):
                edits = {i: (None if rng.randrange(4) == 0 else
                             rng.sample(range(7), rng.randint(1, 4)))
                         for i in rng.sample(range(10), rng.randint(0, 4))}
                self.compare(a, b, edits)

    def test_nonmonotone_owner_order_and_old_new_overlay(self):
        a, b = self.pair()
        self.compare(a, b, {8: [0, 1], 2: [1, 2], 5: [2, 3]})
        _, y = self.compare(a, b, {0: [3, 0]})
        self.assertIn((0, 2, 5, 8), y.created)
        self.compare(a, b, {8: [4, 1], 0: [3, 4]})
        self.compare(a, b, {2: None, 5: [1, 3]})

    def test_strict_posting_reduction_and_output_floor(self):
        a, b = self.pair((4, 6))
        self.compare(a, b, {i: [0] for i in range(10)})
        x, y = self.compare(a, b, {10: [0]})
        self.assertEqual(len(y.created), 120+252)
        self.assertLess(y.postings, x.postings)
        self.assertEqual(y.postings, 11)
        self.assertEqual(y.states, sum(
            len(tuple(itertools.combinations(range(10), j)))
            for j in range(6)))

    def test_all_caps_refuse_without_mutation_and_exact_retry(self):
        a, b = self.pair()
        seed = {0: [1], 1: [1], 2: [2]}
        self.compare(a, b, seed)
        saved = b.snapshot()
        edits = {0: [2], 1: None, 3: [2]}
        probe = CanonicalMotifDelta(b.sizes)
        probe.apply(seed)
        exact = probe.apply(edits)
        for key in ("states", "postings", "hits"):
            for cap in (0, getattr(exact, key)-1):
                refused = b.apply(edits, Budget(**{key: cap}))
                self.assertEqual(refused.status, "UNKNOWN")
                self.assertIsNone(refused.created)
                self.assertIsNone(refused.removed)
                self.assertEqual(b.snapshot(), saved)
        result = b.apply(edits, Budget(exact.states, exact.postings, exact.hits))
        self.assertEqual(result, exact)
        self.assertEqual(b.snapshot(), probe.snapshot())
        # Check the parent's validation and no-op behavior on child.
        with self.assertRaises(ValueError):
            b.apply({99: [1, 1]})
        self.assertEqual(b.snapshot(), probe.snapshot())
        self.assertEqual(b.apply({}, Budget(0, 0, 0)).states, 0)


if __name__ == "__main__":
    unittest.main()
