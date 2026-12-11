"""Independent literal oracle and all-state contingency reference."""
import itertools
import random
import unittest
from collections import Counter
from math import comb

from app_gio02b1_factorized import FactorizedCountDelta, CountRow
from test_app_gio01_motif_delta import literal


def final_state(old, edits):
    new = dict(old)
    for i, support in edits.items():
        if support is None:
            new.pop(i, None)
        else:
            new[i] = frozenset(support)
    return new


def valid(state):
    supports = set(state.values())
    return all(not (a & b) for a,b in itertools.combinations(supports, 2))


def full_census(old, new, sizes):
    """Same count contract, independent global owner scans, no maintained state."""
    before = Counter(old.values())
    after = Counter(new.values())
    both = Counter((g, new[i]) for i,g in old.items() if i in new)
    rows = []
    for k in sizes:
        x = sum(comb(n,k) for n in before.values())
        y = sum(comb(n,k) for n in after.values())
        z = sum(comb(n,k) for n in both.values())
        rows.append(CountRow(k, x,y,y-z,x-z,z))
    return tuple(rows)


def internal(engine):
    return (engine.snapshot(), dict(engine._groups), dict(engine._coords))


class FactorizedTests(unittest.TestCase):
    def compare(self, engine, edits, use_literal=True):
        saved = internal(engine)
        old, counts = saved[0]
        new = final_state(old, edits)
        result = engine.apply(edits)
        if not valid(new):
            self.assertEqual(result.status, "OUT_OF_MODEL")
            self.assertIsNone(result.rows)
            self.assertEqual(internal(engine), saved)
            return result
        self.assertEqual(result.status, "COMPLETE")
        self.assertEqual(result.rows, full_census(old,new,engine.sizes))
        if use_literal:
            a,b = literal(old,engine.sizes),literal(new,engine.sizes)
            for row in result.rows:
                k = row.size
                self.assertEqual(row, CountRow(k, counts[k],
                    sum(len(s)==k for s in b),
                    sum(len(s)==k for s in b-a),
                    sum(len(s)==k for s in a-b),
                    sum(len(s)==k for s in a&b)))
        self.assertEqual(engine.snapshot(),
                         (new,{r.size:r.after for r in result.rows}))
        expected_groups = Counter(tuple(sorted(g)) for g in new.values())
        self.assertEqual(engine._groups, expected_groups)
        self.assertEqual(engine._coords,
            {c:g for g in expected_groups for c in g})
        w = result.work
        self.assertLessEqual(w.groups, 2*w.changed)
        self.assertLessEqual(w.moved_cells, w.changed)
        self.assertLessEqual(w.coordinate_checks, w.groups*engine.max_rank)
        self.assertEqual(w.binomials,
                         len(engine.sizes)*(3*w.groups+w.moved_cells))
        return result

    def test_exhaustive_three_owner_old_new_states(self):
        options = (None,(0,),(1,),(0,1),(2,))
        states = list(itertools.product(options,repeat=3))
        accepted = rejected = 0
        for state in states:
            seed = dict(enumerate(state))
            if not valid(final_state({},seed)):
                continue
            for target in states:
                e = FactorizedCountDelta((2,3,4,6))
                self.compare(e,seed)
                r = self.compare(e,dict(enumerate(target)))
                accepted += r.status == "COMPLETE"
                rejected += r.status == "OUT_OF_MODEL"
        self.assertGreater(accepted, 5000)
        self.assertGreater(rejected, 1000)

    def test_seeded_batches_and_retries(self):
        rng = random.Random(20261211)
        e = FactorizedCountDelta((2,3,4,5,6))
        for _ in range(600):
            edits = {i:rng.choice((None,(0,),(1,),(2,),(0,1),(1,2),(3,4)))
                     for i in rng.sample(range(8),rng.randrange(5))}
            result = self.compare(e,edits)
            if result.status == "OUT_OF_MODEL":
                self.compare(e,{i:None for i in edits})
        self.assertEqual(e.counts(),e.snapshot()[1])

    def test_zero_net_nonzero_churn(self):
        e = FactorizedCountDelta((2,))
        self.compare(e,{0:[0],1:[0],2:[1],3:[1]})
        result = self.compare(e,{1:[1],2:[0]})
        self.assertEqual(result.rows,(CountRow(2,2,2,2,2,0),))

    def test_whole_group_move_split_merge_and_reuse(self):
        e = FactorizedCountDelta((2,3,4,6))
        self.compare(e,{i:[0,1] for i in range(6)})
        r = self.compare(e,{i:[1,2] for i in range(6)})
        self.assertTrue(all(x.created==x.removed==0 for x in r.rows))
        self.compare(e,{0:[0],1:[0],2:[0]})
        self.compare(e,{3:[0],4:[0],5:[0]})
        self.compare(e,{0:[0,2]})  # incumbent survives: reject
        self.compare(e,{i:[0,2] for i in range(6)})
        self.compare(e,{0:None,1:[1],2:[1]})

    def test_final_overlay_rejects_both_conflict_types(self):
        e = FactorizedCountDelta((2,4,6))
        self.compare(e,{0:[0,1],1:[0,1]})
        saved = internal(e)
        self.assertEqual(self.compare(e,{0:[0,2]}).status,"OUT_OF_MODEL")
        self.assertEqual(self.compare(e,{2:[2,3],3:[3,4]}).status,"OUT_OF_MODEL")
        self.assertEqual(internal(e),saved)
        self.compare(e,{0:[0,2],1:None})
        self.compare(e,{2:[0,2]})
        self.assertEqual(e.counts()[2],1)

    def test_input_validation_noop_and_unchanged_counts(self):
        e = FactorizedCountDelta((2,4,6),max_edits=2)
        self.compare(e,{1:[0,1]})
        saved = internal(e)
        for bad in ({True:[0]}, {0:[False]}, {-1:[0]}, {2:[]},
                    {2:[1,1]}, {2:list(range(9))}, {2:"0"},
                    {2:[2],3:[3],4:[4]}):
            with self.assertRaises(ValueError):
                e.apply(bad)
            self.assertEqual(internal(e),saved)
        r=self.compare(e,{1:[1,0],99:None})
        self.assertEqual((r.work.changed,r.work.groups,r.work.binomials),(0,0,0))
        self.assertTrue(all(x.created==x.removed==0 for x in r.rows))

    def test_large_integer_counts_and_locality(self):
        def run(background):
            e=FactorizedCountDelta((2,4,6))
            for start in range(0,20000,64):
                self.assertEqual(e.apply({i:[0] for i in
                    range(start,min(start+64,20000))}).status,"COMPLETE")
            for start in range(0,background,64):
                self.assertEqual(e.apply({30000+i:[1+i] for i in
                    range(start,min(start+64,background))}).status,"COMPLETE")
            r=e.apply({20000:[0]})
            self.assertEqual(r.status,"COMPLETE")
            for row in r.rows:
                k=row.size
                self.assertEqual(row,CountRow(k,comb(20000,k),comb(20001,k),
                    comb(20000,k-1),0,comb(20000,k)))
            self.assertGreater(r.rows[-1].created,2**64)
            return r.work
        self.assertEqual(run(0),run(4096))


if __name__=="__main__":
    unittest.main()
