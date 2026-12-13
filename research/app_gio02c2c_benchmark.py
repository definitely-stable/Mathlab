"""Frozen native graph replay and independent weighted identity census."""
import itertools
import json
import math
import platform
from collections import Counter
from math import comb,prod
from importlib.metadata import version

from app_gio02b1_factorized import CountRow
from app_gio02c1b_fused import LazyFusedCountDelta
from app_gio02c2a_triangles import MathlabTriangles,LocalTriangles,edge_id
from app_gio02c2a_benchmark import encode,row_digest,timed,summarize
from app_gio02c2b_native import DynGTriangles
from app_gio02c2b_benchmark import cases as graph_cases,EXPECTED as PREVIOUS
from app_gio02c2c_weighted import WeightedTriangleDelta


EXPECTED={**PREVIOUS,
    "skewed_hubs":"08ffce2e78181f3dcd13553639a3bad8f0e2d27116a908a6d42e0ade41fc34d8",
    "star_refusal":"c7fed0970291cc26dd5315fe3b0c4b3c434cb55e4dffbe1c54a1ed0b38b3f0e8"}


class WeightedGraph:
    def __init__(self):
        self.engine=WeightedTriangleDelta()

    def apply(self,edits):
        # Input is the validated frozen graph trace. Stable endpoint IDs.
        return self.engine.apply({edge_id(e):e if p else None for e,p in edits.items()})

    def snapshot(self):
        owners,counts=self.engine.snapshot()
        return frozenset(tuple(sorted(g)) for g in owners.values()),counts[3]


class Owners:
    def __init__(self,cls):
        self.engine=cls()

    def apply(self,edits):
        return self.engine.apply(edits)

    def snapshot(self):
        owners,counts=self.engine.snapshot()
        return owners,counts[3]


def weighted_cases():
    edges=((0,1),(0,2),(1,2))
    n=4000
    setup=[{i:edges[i//n] for i in range(start,min(3*n,start+64))}
           for start in range(0,3*n,64)]
    yield "weighted_dense",setup,[
        {0:edges[1],n:edges[0]},
        {0:edges[0],n:edges[1]},
        {3*n:edges[2],3*n+1:edges[2]},
        {3*n:None,3*n+1:None}]*3
    # Four occupancy classes plus exact two-move/one-diagonal swap.
    old={i:g for i,g in enumerate([(0,1)]*3+[(0,1),(0,2),(1,2)]+
            [(4,5)]*3+[(4,5),(4,6),(5,6)])}
    new={i:g for i,g in enumerate([(8,9)]*3+[(8,9)]*3+
            [(12,13),(12,14),(13,14)]+[(12,13),(12,14),(13,14)])}
    yield "four_transition_classes",[old],[new,old,{4:(1,2),5:(0,2)},old]*3
    # Large multiplicity with disjoint old/new supports, exact churn
    # counts unchanged IDs, not endpoint intersection.
    old={i:edges[i%3] for i in range(60)}
    new={i:tuple(c+10 for c in e) for i,e in old.items()}
    yield "full_relabel",[old],[new,old]*6
    # 64 distinct moved cells, sparse transition table with many
    # incompatible pairs. Held-out quadratic pair-budget stress.
    old={i:(0,i+1) for i in range(64)}
    new={i:(100,101+i) for i in range(64)}
    yield "move_cell_stress",[old],[new,old]*3


def qualifies(supports):
    cover=Counter(c for g in supports for c in g)
    if not cover or min(cover.values())<2:
        return False
    # Independent literal connectedness on three support occurrences.
    return all(any(set(g)&set(h) for j,h in enumerate(supports) if i!=j)
               for i,g in enumerate(supports))


def census(cells):
    """Global reference, independent full cell-multiset enumeration."""
    keys=sorted(cells)
    total=0
    for triple in itertools.combinations_with_replacement(keys,3):
        usage=Counter(triple)
        if any(cells[c]<n for c,n in usage.items()):
            continue
        if not qualifies([c[0] for c in triple]) or not qualifies([c[1] for c in triple]):
            continue
        total+=prod(comb(cells[c],n) for c,n in usage.items())
    return total


def weighted_reference(setup,trace):
    state={}
    rows=[]
    total=0
    for edits in setup+trace:
        new=state.copy()
        for i,g in edits.items():
            if g is None:
                new.pop(i,None)
            else:
                new[i]=tuple(sorted(g))
        after=census(Counter((g,g) for g in new.values()))
        common=census(Counter((state[i],new[i]) for i in state.keys()&new.keys()))
        rows.append(vars(CountRow(3,total,after,after-common,total-common,common)))
        state,total=new,after
    return rows,(dict((i,frozenset(g)) for i,g in state.items()),total)


def replay(cls,setup,trace,expected=None):
    e=cls()
    rows=[]
    records=[]
    stopped=False
    for phase,sequence in (("setup",setup),("update",trace)):
        for i,edits in enumerate(sequence):
            if stopped:
                records.append(dict(phase=phase,index=i,status="NOT_ATTEMPTED",
                    reason="earlier refusal",rows=None,work=None))
                continue
            before=e.snapshot()
            r=e.apply(edits)
            after=e.snapshot()
            if r.status=="COMPLETE":
                row=vars(r.rows[0])
                if expected is not None:
                    assert row==expected[len(rows)]
                rows.append(row)
            else:
                assert r.status=="UNKNOWN" and r.rows is None and before==after
                stopped=True
                row=None
            records.append(dict(phase=phase,index=i,status=r.status,
                reason=r.reason,rows=row,
                work=r.work if isinstance(r.work,dict) else vars(r.work),
                state_unchanged=before==after))
    return dict(rows=rows,records=records,complete=not stopped,
                digest=row_digest(rows)),e.snapshot()


def encode_owners(edits):
    return [[i,g] for i,g in sorted(edits.items())]


def report():
    assert version("dyng")=="0.3.0"
    out=dict(python=platform.python_version(),platform=platform.platform(),
             dyng=version("dyng"),scope="rank exactly two, K=3; synthetic traces; traced bytes not RSS",
             cases={})
    graphs=[(n,s,t,True) for n,s,t in graph_cases()]
    weights=[(n,s,t,False) for n,s,t in weighted_cases()]
    for name,setup,trace,graph in graphs+weights:
        if graph:
            methods={"weighted":WeightedGraph,"generic":MathlabTriangles,
                     "local":LocalTriangles,"dyng":DynGTriangles}
            ref,snapshot=replay(LocalTriangles,setup,trace)
            expected=ref["rows"]
            assert ref["digest"]==EXPECTED[name]
            enc=encode
        else:
            methods={"weighted":lambda:Owners(WeightedTriangleDelta),
                     "generic":lambda:Owners(lambda:LazyFusedCountDelta((3,),max_rank=2))}
            expected,snapshot=weighted_reference(setup,trace)
            enc=encode_owners
        evidence={}
        for label,cls in methods.items():
            ev,actual=replay(cls,setup,trace,expected)
            evidence[label]=ev
            if ev["complete"]:
                assert ev["rows"]==expected and actual==snapshot
            else:
                assert label=="generic"
        assert evidence["weighted"]["complete"]
        labels=[label for label in methods if evidence[label]["complete"]]
        raw={label:[] for label in labels}
        for rep in range(3):
            for label in labels[rep:]+labels[:rep]:
                raw[label].append(timed(methods[label],setup,trace,expected))
        memory={label:timed(methods[label],setup,trace,expected,True) for label in labels}
        sums={}
        for label in labels:
            samples=sorted(t for row in raw[label] for t in row["update_ns"])
            sums[label]={**summarize(raw[label],memory[label]),
                         "update_p99_ns":samples[math.ceil(.99*len(samples))-1]}
            for run in raw[label]+[memory[label]]:
                assert run["final_total"]==snapshot[1]
                assert run["final_edge_count"]==len(snapshot[0])
        out["cases"][name]=dict(graph=graph,setup=[enc(x) for x in setup],
            trace=[enc(x) for x in trace],reference_digest=row_digest(expected),
            reference_rows=expected,evidence=evidence,summary=sums,
            raw_timing=raw,raw_memory=memory)
    return out


if __name__=="__main__":
    print(json.dumps(report(),sort_keys=True,indent=2))
