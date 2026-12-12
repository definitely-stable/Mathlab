"""Independent literal and explicit-ID oracle tests for bounded neighborhoods."""
import itertools
import random
import unittest
from collections import Counter

from app_gio01_motif_delta import Budget
from app_gio02a1_lifetime import LifetimeMotifDelta
from app_gio02b1_factorized import CountRow
from app_gio02b3_sparse_vectors import SparseComponentCountDelta
from app_gio02b4_neighborhoods import NeighborhoodCountDelta, NeighborhoodBudget
from test_app_gio02b1_factorized import final_state
from test_app_gio02b2_components import internal, literal_rows, components


FIELDS=("postings","vectors","branches","cells","coefficients","types","probes")


class NeighborhoodTests(unittest.TestCase):
    def compare(self,e,edits):
        old=e.snapshot()[0]
        new=final_state(old,edits)
        r=e.apply(edits)
        self.assertEqual(r.status,"COMPLETE",r)
        self.assertEqual(r.rows,literal_rows(old,new,e.sizes))
        self.assertEqual(e.snapshot(),(new,{x.size:x.after for x in r.rows}))
        groups=Counter(tuple(sorted(g)) for g in new.values())
        coords={}
        for g in groups:
            for c in g:
                coords.setdefault(c,set()).add(g)
        self.assertEqual(e._groups,groups)
        self.assertEqual(e._coords,coords)
        w=r.work
        self.assertLessEqual(w.old_balls,w.changed)
        self.assertLessEqual(w.new_balls,w.changed)
        self.assertLessEqual(w.move_anchors,w.changed)
        self.assertLessEqual(w.types,(w.old_balls+w.new_balls)*w.peak_ball)
        self.assertLessEqual(w.probes,w.types*e.max_rank)
        self.assertLessEqual(w.branches,max(e.sizes)*w.vectors)
        return r

    def test_exhaustive_small_transitions(self):
        opts=(None,(0,),(0,1),(1,2))
        states=list(itertools.product(opts,repeat=3))
        for seed in states:
            for target in states:
                e=NeighborhoodCountDelta((2,3,4,6))
                self.compare(e,dict(enumerate(seed)))
                self.compare(e,dict(enumerate(target)))

    def test_mixed_seeded_and_component_differential(self):
        rng=random.Random(20261212)
        e=NeighborhoodCountDelta((2,3,4,5,6))
        parent=SparseComponentCountDelta(e.sizes,max_types=8)
        opts=(None,(0,),(1,),(0,1),(1,2),(2,3),(3,4),(7,),(7,8))
        for _ in range(500):
            edits={i:rng.choice(opts) for i in rng.sample(range(9),rng.randrange(5))}
            r=self.compare(e,edits)
            self.assertEqual(parent.apply(edits).rows,r.rows)
            self.assertEqual(parent.snapshot(),e.snapshot())

    def test_old_new_anchor_min_changed_not_min_occupied(self):
        e=NeighborhoodCountDelta((2,3,4,5,6))
        self.compare(e,{0:[0,1],1:[0,1],2:[1,2],3:[1,2],
                        4:[2,3],5:[2,3]})
        # The least occupied type may be unchanged; multiple moved
        # owners share cells and a common motif may use several cells.
        self.compare(e,{2:[2,3],3:[2,3],4:[1,2],5:[1,2]})
        self.compare(e,{0:[0,1],1:[0,1],2:[1,2],3:[1,2]})
        # Entire original-ID motif relocated far away in both views.
        r=self.compare(e,{i:[100+c for c in g] for i,g in e.snapshot()[0].items()})
        self.assertTrue(all(x.created==x.removed==0 for x in r.rows))

    def test_cross_time_cycle_and_diagonal_exclusion(self):
        e=NeighborhoodCountDelta((2,4,6))
        self.assertEqual(e.apply({2*i+j:[i] for i in range(12) for j in range(2)}).status,"COMPLETE")
        # Literal oracle on 24 owners is deliberately avoided for this
        # large fixture; independent disjoint-class engine is exact here.
        from app_gio02b1_factorized import FactorizedCountDelta
        a=FactorizedCountDelta(e.sizes)
        a.apply({2*i+j:[i] for i in range(12) for j in range(2)})
        edits={2*i:[(i+1)%12] for i in range(12)}
        x,y=a.apply(edits),e.apply(edits)
        self.assertEqual(x.rows,y.rows)
        self.assertEqual(y.rows[0],CountRow(2,12,12,12,12,0))
        self.assertEqual(y.work.move_anchors,12)
        self.assertEqual(y.work.peak_ball,1)

    def test_all_caps_refuse_and_exact_retry(self):
        seed={0:[0,1],1:[0,1],2:[1,2],3:[1,2]}
        edits={0:[1,2],2:[0,1],4:[0,1]}
        a=NeighborhoodCountDelta((2,4,6))
        b=NeighborhoodCountDelta(a.sizes)
        self.assertEqual(a.apply(seed),b.apply(seed))
        complete=b.apply(edits)
        saved=internal(a)
        for key in FIELDS+("ball_types",):
            value=complete.work.peak_ball if key=="ball_types" else getattr(complete.work,key)
            for cap in (0,value-1):
                r=a.apply(edits,NeighborhoodBudget(**{key:cap}))
                self.assertEqual((r.status,r.reason),("UNKNOWN",key))
                self.assertIsNone(r.rows)
                self.assertEqual(internal(a),saved)
                measured=r.work.peak_ball if key=="ball_types" else getattr(r.work,key)
                self.assertEqual(measured,cap)
        caps={k:getattr(complete.work,k) for k in FIELDS}
        caps["ball_types"]=complete.work.peak_ball
        self.assertEqual(a.apply(edits,NeighborhoodBudget(**caps)),complete)
        self.assertEqual(internal(a),internal(b))
        self.assertEqual(a.apply({},NeighborhoodBudget(**dict.fromkeys(
            FIELDS+("ball_types",),0))).status,"COMPLETE")
        with self.assertRaises(ValueError):
            a.apply({99:[0,0]})
        with self.assertRaises(ValueError):
            NeighborhoodBudget(probes=-1)

    def test_large_component_radius_boundary_and_locality(self):
        def run(n):
            e=NeighborhoodCountDelta((2,4,6))
            for start in range(0,n,16):
                edits={i:[i,i+1] for i in range(start,min(n,start+16))}
                r=e.apply(edits)
                self.assertEqual(r.status,"COMPLETE",r)
            # Add two duplicates at separated positions. With k<=6,
            # all relevant connected motifs lie in bounded neighborhoods.
            r=e.apply({n:[15,16],n+1:[17,18]},
                      NeighborhoodBudget(ball_types=11))
            self.assertEqual(r.status,"COMPLETE",r)
            self.assertEqual(r.work.peak_ball,11)
            # Independent explicit enumeration with identical identity output.
            a=LifetimeMotifDelta(e.sizes)
            for start in range(0,n,16):
                self.assertEqual(a.apply({i:[i,i+1] for i in
                    range(start,min(n,start+16))}).status,"COMPLETE")
            old=a.snapshot()[1]
            x=a.apply({n:[15,16],n+1:[17,18]})
            self.assertEqual(x.status,"COMPLETE")
            c,d=Counter(map(len,x.created)),Counter(map(len,x.removed))
            self.assertEqual(r.rows,tuple(CountRow(k,old[k],old[k]+c[k]-d[k],
                                 c[k],d[k],old[k]-d[k]) for k in e.sizes))
            self.assertEqual(e.snapshot(),a.snapshot())
            return r.work
        self.assertEqual(run(32),run(160))

    def test_large_degree_refusal_not_model_failure(self):
        e=NeighborhoodCountDelta((2,))
        seed={i:[0,i+1] for i in range(12)}
        self.assertEqual(e.apply(seed,NeighborhoodBudget(ball_types=12)).status,
                         "COMPLETE")
        saved=internal(e)
        edits={99:[0,1]}
        r=e.apply(edits,NeighborhoodBudget(ball_types=4))
        self.assertEqual((r.status,r.reason),("UNKNOWN","ball_types"))
        self.assertEqual(internal(e),saved)
        r=e.apply(edits,NeighborhoodBudget(ball_types=12))
        self.assertEqual(r.status,"COMPLETE")
        self.assertEqual(r.rows,(CountRow(2,0,1,1,0,0),))

    def test_new_bridge_and_large_component_parent_refusal(self):
        e=NeighborhoodCountDelta((2,4))
        # Two long components joined by a final new type.
        seed={i:[i,i+1] for i in range(16) if i!=7}
        self.compare(e,seed)
        r=self.compare(e,{7:[7,8]})
        self.assertEqual(r.status,"COMPLETE")
        self.assertEqual(r.work.peak_ball,7)
        a=SparseComponentCountDelta(e.sizes,max_types=8)
        self.assertEqual(a.apply(seed).status,"COMPLETE")
        self.assertEqual(a.apply({7:[7,8]}).status,"OUT_OF_MODEL")
        self.compare(e,{7:None})


if __name__=="__main__":
    unittest.main()
