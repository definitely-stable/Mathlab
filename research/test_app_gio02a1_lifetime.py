"""Lifetime controls and exact differential (no timing/byte assertions)."""
import gc
import itertools
import random
import unittest
import weakref

from app_gio01_motif_delta import Budget, MotifDelta, _Meter
from app_gio02a_canonical import CanonicalMotifDelta
from app_gio02a1_lifetime import LifetimeMotifDelta
from test_app_gio01_motif_delta import literal


def hit_ref(cls, budget):
    engine = cls((2, 4, 6))
    # Direct new-view call on an empty base; distinct IDs, identical supports.
    changed = {i: frozenset((0,)) for i in range(5)}
    hits = engine._anchored(changed, {0: set(changed)}, True, _Meter(budget))
    assert len(hits) == 10 + 5
    return weakref.ref(hits), weakref.ref(engine)


def refused_ref(cls):
    engine = cls((2, 4, 6))
    result = engine.apply({0: [0], 1: [0]}, Budget(states=1))
    assert result.status == "UNKNOWN"
    assert engine.snapshot() == ({}, {2: 0, 4: 0, 6: 0})
    return weakref.ref(engine)


class LifetimeTests(unittest.TestCase):
    def compare(self, a, b, edits, budget=Budget()):
        x, y = a.apply(edits, budget), b.apply(edits, budget)
        self.assertEqual(x, y)
        self.assertEqual(a.snapshot(), b.snapshot())
        self.assertEqual(a._posts, b._posts)
        return x

    def test_direct_lifetime_positive_negative_controls(self):
        # CPython 3.12 hosted, ordinary refcounting; temporarily disable only
        # automatic cyclic GC and restore prior state in finally.
        enabled = gc.isenabled()
        gc.collect()
        gc.disable()
        try:
            old_hits, old_engine = hit_ref(CanonicalMotifDelta, Budget())
            new_hits, new_engine = hit_ref(LifetimeMotifDelta, Budget())
            self.assertIsNotNone(old_hits())
            self.assertIsNotNone(old_engine())
            self.assertIsNone(new_hits())
            self.assertIsNone(new_engine())
            old_refused = refused_ref(CanonicalMotifDelta)
            new_refused = refused_ref(LifetimeMotifDelta)
            self.assertIsNotNone(old_refused())
            self.assertIsNone(new_refused())
            gc.collect()
            self.assertIsNone(old_hits())
            self.assertIsNone(old_engine())
            self.assertIsNone(old_refused())
        finally:
            gc.collect()
            if enabled:
                gc.enable()

    def test_exhaustive_k4_same_ledger_and_oracle(self):
        edges = tuple(itertools.combinations(range(4), 2))
        for mask in range(64):
            a = CanonicalMotifDelta((2, 3, 4, 5, 6))
            b = LifetimeMotifDelta(a.sizes)
            edits = {i: e for i, e in enumerate(edges) if mask >> i & 1}
            self.compare(a, b, edits)
            for i, e in enumerate(edges):
                before = literal(b.snapshot()[0], b.sizes)
                update = {i: None if i in edits else e}
                result = self.compare(a, b, update)
                after = literal(b.snapshot()[0], b.sizes)
                self.assertEqual(result.created, tuple(sorted(after-before)))
                self.assertEqual(result.removed, tuple(sorted(before-after)))
                self.compare(a, b, {i: edits.get(i)})

    def test_every_cap_on_same_traversal(self):
        seed = {0: [0, 1], 1: [0, 1], 2: [0], 3: [1]}
        edits = {0: [1], 3: None, 4: [0]}
        a = CanonicalMotifDelta((2, 3, 4, 5, 6))
        b = LifetimeMotifDelta(a.sizes)
        self.compare(a, b, seed)
        saved = b.snapshot()
        probe = CanonicalMotifDelta(a.sizes)
        probe.apply(seed)
        complete = probe.apply(edits)
        for key in ("states", "postings", "hits"):
            for cap in range(getattr(complete, key)):
                self.assertEqual(self.compare(a, b, edits, Budget(**{key: cap})).status,
                                 "UNKNOWN")
                self.assertEqual(b.snapshot(), saved)
        self.assertEqual(self.compare(a, b, edits,
            Budget(complete.states, complete.postings, complete.hits)), complete)

    def test_random_batches_and_literal(self):
        rng = random.Random(20261211)
        a = CanonicalMotifDelta((2, 3, 4, 6))
        b = LifetimeMotifDelta(a.sizes)
        for _ in range(256):
            old = literal(b.snapshot()[0], b.sizes)
            edits = {i: None if rng.randrange(3)==0 else
                     rng.sample(range(6), rng.randint(1, 4))
                     for i in rng.sample(range(8), rng.randint(0, 4))}
            result = self.compare(a, b, edits)
            new = literal(b.snapshot()[0], b.sizes)
            self.assertEqual(result.created, tuple(sorted(new-old)))
            self.assertEqual(result.removed, tuple(sorted(old-new)))
        self.assertEqual(b.apply({}, Budget(0,0,0)).status, "COMPLETE")
        with self.assertRaises(ValueError):
            b.apply({99: [1,1]})


if __name__ == "__main__":
    unittest.main()
