"""Independent full-subset oracle: no posting lists or anchored search."""
import itertools
import random
import unittest

from app_gio01_motif_delta import Budget, MotifDelta


def literal(owners, sizes):
    result = set()
    for k in sizes:
        for ids in itertools.combinations(sorted(owners), k):
            union = set().union(*(owners[i] for i in ids))
            if any(sum(c in owners[i] for i in ids) < 2 for c in union):
                continue
            reached = {ids[0]}
            while True:
                more = {i for i in ids if any(owners[i] & owners[j]
                                               for j in reached)}
                if more <= reached:
                    break
                reached |= more
            if len(reached) == k:
                result.add(ids)
    return result


class TestMotifDelta(unittest.TestCase):
    def compare(self, engine, edits):
        before, counts = engine.snapshot()
        old = literal(before, engine.sizes)
        after = dict(before)
        for i, support in edits.items():
            if support is None:
                after.pop(i, None)
            else:
                after[i] = frozenset(support)
        new = literal(after, engine.sizes)
        result = engine.apply(edits)
        self.assertEqual(result.status, "COMPLETE")
        self.assertEqual(result.created, tuple(sorted(new-old)))
        self.assertEqual(result.removed, tuple(sorted(old-new)))
        self.assertEqual(engine.snapshot(),
                         (after, {k: sum(len(m) == k for m in new)
                                  for k in engine.sizes}))
        return result

    def test_all_k4_states_and_single_edge_toggles(self):
        edges = list(itertools.combinations(range(4), 2))
        for mask in range(64):
            base = {i: e for i, e in enumerate(edges) if mask >> i & 1}
            engine = MotifDelta(sizes=(2, 3, 4, 5, 6))
            self.compare(engine, base)
            for i, edge in enumerate(edges):
                self.compare(engine, {i: None if i in base else edge})
                self.compare(engine, {i: base.get(i)})

    def test_random_atomic_batches_with_duplicate_supports(self):
        rng = random.Random(20261211)
        for _ in range(16):
            engine = MotifDelta(sizes=(2, 3, 4, 6))
            for _ in range(36):
                edits = {i: (None if rng.randrange(4) == 0 else
                             rng.sample(range(7), rng.randint(1, 4)))
                         for i in rng.sample(range(9), rng.randint(0, 4))}
                self.compare(engine, edits)

    def test_joint_edits_cancel_or_create(self):
        engine = MotifDelta(sizes=(2, 4, 6))
        self.compare(engine, {0: [1], 1: [1]})
        both = self.compare(engine, {0: [2], 1: [2]})
        self.assertEqual((both.created, both.removed), ((), ()))
        self.compare(engine, {0: None, 1: None})
        created = self.compare(engine, {0: [3], 1: [3]})
        self.assertEqual(created.created, ((0, 1),))
        self.compare(engine, {2: [4], 3: [4]})
        self.assertEqual(engine.snapshot()[1], {2: 2, 4: 0, 6: 0})

    def test_refusal_atomic_on_all_caps_and_retry(self):
        engine = MotifDelta(sizes=(2, 4, 6))
        self.compare(engine, {0: [1], 1: [1], 2: [2]})
        saved = engine.snapshot()
        edits = {0: [2], 1: None, 3: [2]}
        for key in ("states", "postings", "hits"):
            result = engine.apply(edits, Budget(**{key: 0}))
            self.assertEqual((result.status, result.reason), ("UNKNOWN", key))
            self.assertIsNone(result.created)
            self.assertIsNone(result.removed)
            self.assertEqual(engine.snapshot(), saved)
        # Exact boundary: one unit below each actually used cap refuses.
        probe = MotifDelta(sizes=(2, 4, 6))
        self.compare(probe, {0: [1], 1: [1], 2: [2]})
        full = self.compare(probe, edits)
        for key in ("states", "postings", "hits"):
            result = engine.apply(edits, Budget(**{key: getattr(full, key)-1}))
            self.assertEqual(result.status, "UNKNOWN")
            self.assertEqual(engine.snapshot(), saved)
        exact = engine.apply(edits, Budget(full.states, full.postings, full.hits))
        self.assertEqual(exact, full)
        self.assertEqual(engine.snapshot(), probe.snapshot())

    def test_validation_and_noop(self):
        engine = MotifDelta(max_edits=2)
        self.compare(engine, {1: [1, 2]})
        saved = engine.snapshot()
        for bad in ({True: [1]}, {2: [True]}, {2: []}, {2: [1, 1]},
                    {-1: [1]}, {2: list(range(9))}, {2: "12"},
                    {2: [1], 3: [2], 4: [3]}):
            with self.assertRaises(ValueError):
                engine.apply(bad)
            self.assertEqual(engine.snapshot(), saved)
        result = engine.apply({1: [2, 1], 99: None}, Budget(0, 0, 0))
        self.assertEqual((result.status, result.states, result.postings,
                          result.hits), ("COMPLETE", 0, 0, 0))

    def test_isolated_background_does_not_increase_local_work(self):
        def run(n):
            e = MotifDelta(sizes=(2, 4, 6))
            for start in range(0, n, 64):
                result = e.apply({i: [i] for i in range(start, min(n,start+64))})
                self.assertEqual(result.status, "COMPLETE")
            result = e.apply({n: [0]})
            self.assertEqual(result.created, ((0, n),))
            self.assertEqual(e.snapshot()[1], {2: 1, 4: 0, 6: 0})
            return result.states, result.postings, result.hits
        self.assertEqual(run(1), run(1024))

    def test_cycle_and_high_degree_output_floor(self):
        engine = MotifDelta(sizes=(4, 6))
        self.compare(engine, {i: [i, (i+1)%6] for i in range(6)})
        self.assertEqual(engine.snapshot()[1], {4: 0, 6: 1})
        self.compare(engine, {0: None})
        self.assertEqual(engine.snapshot()[1], {4: 0, 6: 0})
        engine = MotifDelta(sizes=(4, 6))
        self.compare(engine, {i: [0] for i in range(8)})
        result = self.compare(engine, {8: [0]})
        self.assertEqual(len(result.created), 56+56)


if __name__ == "__main__":
    unittest.main()
