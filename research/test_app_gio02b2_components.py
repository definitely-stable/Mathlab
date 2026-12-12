"""Independent literal oracle, full type graph model check, adversarial transitions."""
import itertools
import random
import unittest
from collections import Counter
from math import comb

from app_gio02b1_factorized import CountRow, FactorizedCountDelta
from app_gio02b2_components import ComponentCountDelta, ComponentBudget
from test_app_gio01_motif_delta import literal
from test_app_gio02b1_factorized import final_state


def components(state):
    remaining = set(state.values())
    result = []
    while remaining:
        group = {remaining.pop()}
        while True:
            adjacent = {g for g in remaining if any(g & h for h in group)}
            if not adjacent:
                break
            group.update(adjacent)
            remaining.difference_update(adjacent)
        result.append(group)
    return result


def internal(e):
    return e.snapshot(),dict(e._groups),{c:set(g) for c,g in e._coords.items()}


def literal_rows(old,new,sizes):
    a,b=literal(old,sizes),literal(new,sizes)
    return tuple(CountRow(k,sum(len(s)==k for s in a),sum(len(s)==k for s in b),
                          sum(len(s)==k for s in b-a),sum(len(s)==k for s in a-b),
                          sum(len(s)==k for s in a&b)) for k in sizes)


class ComponentTests(unittest.TestCase):
    def compare(self,e,edits):
        saved=internal(e)
        old=saved[0][0]
        new=final_state(old,edits)
        r=e.apply(edits)
        if any(len(c)>e.max_types for c in components(new)):
            self.assertEqual(r.status,"OUT_OF_MODEL")
            self.assertIsNone(r.rows)
            self.assertEqual(internal(e),saved)
            return r
        self.assertEqual(r.status,"COMPLETE",r)
        self.assertEqual(r.rows,literal_rows(old,new,e.sizes))
        self.assertEqual(e.snapshot(),(new,{x.size:x.after for x in r.rows}))
        groups=Counter(tuple(sorted(g)) for g in new.values())
        self.assertEqual(e._groups,groups)
        coords={}
        for g in groups:
            for c in g:
                coords.setdefault(c,set()).add(g)
        self.assertEqual(e._coords,coords)
        w=r.work
        self.assertLessEqual(w.old_components,w.changed)
        self.assertLessEqual(w.new_components,w.changed)
        self.assertLessEqual(w.transition_pairs,w.changed)
        d=e.max_types
        self.assertLessEqual(w.postings,3*w.changed*d*d*e.max_rank)
        self.assertLessEqual(w.vectors,w.changed*sum(
            2*comb(d+k-1,k)+comb(d*d+k-1,k) for k in e.sizes))
        return r

    def test_exhaustive_three_owner_transitions(self):
        opts=(None,(0,),(1,),(0,1),(1,2))
        states=list(itertools.product(opts,repeat=3))
        for seed in states:
            if any(len(c)>2 for c in components(final_state({},dict(enumerate(seed))))):
                continue
            for target in states:
                e=ComponentCountDelta((2,3,4,6),max_types=2)
                self.compare(e,dict(enumerate(seed)))
                self.compare(e,dict(enumerate(target)))

    def test_mixed_seeded_and_retry(self):
        rng=random.Random(20261212)
        e=ComponentCountDelta((2,3,4,5,6),max_types=3)
        opts=(None,(0,),(1,),(0,1),(1,2),(2,3),(4,),(4,5))
        for _ in range(500):
            edits={i:rng.choice(opts) for i in rng.sample(range(9),rng.randrange(5))}
            if self.compare(e,edits).status=="OUT_OF_MODEL":
                self.compare(e,{i:None for i in edits})

    def test_mixed_motif_and_component_split_merge(self):
        e=ComponentCountDelta((2,3,4,6),max_types=3)
        r=self.compare(e,{0:[0,1],1:[0,1],2:[1,2],3:[1,2]})
        self.assertEqual(r.rows[2].created,1)
        self.compare(e,{4:[2,3]})
        self.assertEqual(self.compare(e,{5:[3,4]}).status,"OUT_OF_MODEL")
        self.compare(e,{4:None,5:[3,4]})
        self.compare(e,{3:None,2:None,6:[1,3]})
        self.compare(e,{0:[4],1:[4],5:None,6:None})
        # Oversize final component can be reached by an inserted bridge,
        # even though its endpoints were in different legal components.
        e=ComponentCountDelta((2,4,6),max_types=2)
        self.compare(e,{0:[0],1:[0,1],2:[2],3:[2,3]})
        self.assertEqual(self.compare(e,{4:[1,2]}).status,"OUT_OF_MODEL")
        self.compare(e,{1:None,3:None,4:[1,2]})

    def test_common_both_projections_and_off_diagonal_cells(self):
        e=ComponentCountDelta((2,3,4,6),max_types=2)
        self.compare(e,{0:[0,1],1:[0,1],2:[1,2],3:[1,2]})
        # All six 2-subsets need not be motifs; the size-four motif
        # survives a full relabel even though no diagonal cells remain.
        r=self.compare(e,{0:[4,5],1:[4,5],2:[5,6],3:[5,6]})
        self.assertEqual(r.rows[2],CountRow(4,1,1,0,0,1))
        self.compare(e,{0:[4,5],1:[5,6],2:[4,5]})
        self.compare(e,{0:[8],1:[8]})

    def test_alternating_time_components_do_not_need_joint_closure(self):
        # 12 old/new singleton types with two owners each. Stable diagonal
        # plus moved cyclic successor connects the entire bipartite graph.
        e=ComponentCountDelta((2,),max_types=1)
        seed={2*i+j:[i] for i in range(12) for j in range(2)}
        self.compare(e,seed)
        r=self.compare(e,{2*i:[(i+1)%12] for i in range(12)})
        self.assertEqual(r.rows,(CountRow(2,12,12,12,12,0),))
        self.assertEqual(r.work.transition_pairs,12)
        self.assertEqual((r.work.old_components,r.work.new_components),(12,12))

    def test_every_cap_refusal_and_retry(self):
        seed={0:[0,1],1:[0,1],2:[1,2],3:[1,2]}
        edits={0:[1,2],2:[0,1],4:[0,1]}
        e=ComponentCountDelta((2,4,6),max_types=2)
        self.compare(e,seed)
        probe=ComponentCountDelta(e.sizes,max_types=2)
        probe.apply(seed)
        complete=probe.apply(edits)
        saved=internal(e)
        for key in ("postings","vectors"):
            for cap in (0,getattr(complete.work,key)-1):
                r=e.apply(edits,ComponentBudget(**{key:cap}))
                self.assertEqual((r.status,r.reason),("UNKNOWN",key))
                self.assertIsNone(r.rows)
                self.assertEqual(internal(e),saved)
        self.assertEqual(e.apply(edits,ComponentBudget(complete.work.postings,
                            complete.work.vectors)),complete)
        self.assertEqual(internal(e),internal(probe))
        self.assertEqual(e.apply({},ComponentBudget(0,0)).status,"COMPLETE")
        with self.assertRaises(ValueError):
            e.apply({99:[0,0]})

    def test_large_two_type_closed_form_and_background(self):
        # A={0,1}, B={1,2}: admissible if all selected owners are
        # in one class, or both class multiplicities >=2.
        def total(a,b,k):
            return comb(a,k)+comb(b,k)+sum(comb(a,i)*comb(b,k-i)
                                          for i in range(2,k-1))
        def run(background):
            e=ComponentCountDelta((2,4,6),max_types=2)
            for start in range(0,20000,64):
                self.assertEqual(e.apply({i:([0,1] if i<10000 else [1,2])
                    for i in range(start,min(20000,start+64))}).status,"COMPLETE")
            for start in range(0,background,64):
                self.assertEqual(e.apply({30000+i:[10+i] for i in
                    range(start,min(background,start+64))}).status,"COMPLETE")
            r=e.apply({20000:[0,1]})
            for row in r.rows:
                before=total(10000,10000,row.size)
                after=total(10001,10000,row.size)
                self.assertEqual(row,CountRow(row.size,before,after,after-before,0,before))
            self.assertGreater(r.rows[-1].created,2**64)
            return r.work
        self.assertEqual(run(0),run(2048))

    def test_disjoint_parent_differential(self):
        a=FactorizedCountDelta((2,4,6))
        b=ComponentCountDelta(a.sizes,max_types=1)
        rng=random.Random(20261212)
        for _ in range(250):
            edits={i:rng.choice((None,(0,),(1,),(2,3))) for i in
                   rng.sample(range(20),rng.randrange(5))}
            self.assertEqual(a.apply(edits).rows,b.apply(edits).rows)
            self.assertEqual(a.snapshot(),b.snapshot())


if __name__=="__main__":
    unittest.main()
