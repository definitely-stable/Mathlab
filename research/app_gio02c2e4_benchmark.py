"""Matched K5 churn qualification; independent binomial cell census."""
import itertools
import json
import math
import platform
from collections import Counter
from math import comb,prod

from app_gio02b1_factorized import CountRow
from app_gio02c1b_fused import LazyFusedCountDelta
from app_gio02c2a_benchmark import row_digest,timed,summarize
from app_gio02c2c_benchmark import encode_owners
from app_gio02c2d_benchmark import OwnerFour,replay
from app_gio02c2e4_churn import WeightedK5Delta,SmallestWeightedK5Delta


class OwnerFive(OwnerFour):
    def snapshot(self):
        owners,counts=self.engine.snapshot()
        return owners,counts[5]


def generic():
    return LazyFusedCountDelta((5,),max_rank=2)


def cases():
    seed={i:(0,1) for i in range(5)}
    yield "same_capacity_churn",[seed],[{0:None,5:(0,1)},{5:None,0:(0,1)}]*6
    seed={0:(0,1),1:(0,1),2:(2,3),3:(2,3),4:(0,2)}
    yield "disjoint_bridge",[seed],[{4:(1,3)},{4:(0,2)}]*6
    a=((0,1),(1,2),(2,3),(3,4),(0,4))
    old={i:g for i,g in enumerate(a)}
    yield "cycle_swap",[old],[{0:a[1],1:a[0]},{0:a[0],1:a[1]}]*6
    old={i:g for i,g in enumerate([(0,1)]*3+[(0,2)]*3+[(1,2)]*3)}
    yield "mixed_triangle",[old],[{0:(0,2),3:(1,2),6:(0,1)},
                                {0:(0,1),3:(0,2),6:(1,2)}]*6
    a=((0,1),(1,2),(2,3),(0,3))
    old={4*i+j:g for i,g in enumerate(a) for j in range(4)}
    new={4*i+j:tuple(v+10 for v in h) for i,g in enumerate(a) for j,h in enumerate(a)}
    yield "positive_16_cells",[old],[new,old]*3
    a=((0,1),(1,2),(2,3),(3,4),(0,4))
    old={5*i+j:g for i,g in enumerate(a) for j in range(5)}
    new={5*i+j:tuple(v+10 for v in h) for i,g in enumerate(a) for j,h in enumerate(a)}
    yield "positive_25_cells",[old],[new,old]*2
    old={i:(0,i+1) for i in range(64)}
    new={i:(100,101+i) for i in range(64)}
    yield "negative_star",[old],[new,old]*3
    seed={0:(0,1),1:(0,1),2:(2,3),3:(2,3),4:(0,2)}
    background=[{100+i:(100+2*i,101+2*i) for i in range(start,start+64)}
                for start in range(0,512,64)]
    yield "isolated_background",background+[seed],[{4:(1,3)},{4:(0,2)}]*6
    n=4000
    setup=[{i:(0,1) for i in range(start,min(n,start+64))}
           for start in range(0,n,64)]
    yield "large_multiplicity",setup,[{i:(2,3) for i in range(5)},
                                    {i:(0,1) for i in range(5)}]*4


def peel(counts):
    live=dict(counts)
    while live:
        deg=Counter()
        for (u,v),n in live.items():
            deg[u]+=n
            deg[v]+=n
        nxt={e:n for e,n in live.items() if all(deg[v]>=2 for v in e)}
        if nxt==live:
            break
        live=nxt
    return live


def qualifies(edges):
    deg=Counter(v for e in edges for v in e)
    if min(deg.values())<2:
        return False
    seen={edges[0][0]}
    while True:
        nxt=seen|{v for u,v in edges if u in seen}|{u for u,v in edges if v in seen}
        if nxt==seen:
            return len(seen)==len(deg)
        seen=nxt


def census(cells):
    # Independent reference-only peeling in both views. All selected
    # identities survive each view's weighted degree-one peeling.
    left,right=Counter(),Counter()
    for (g,h),n in cells.items():
        left[g]+=n
        right[h]+=n
    left,right=peel(left),peel(right)
    cells={c:n for c,n in cells.items() if c[0] in left and c[1] in right}
    total=0
    for selection in itertools.combinations_with_replacement(sorted(cells),5):
        used=Counter(selection)
        if any(cells[c]<n for c,n in used.items()):
            continue
        if qualifies([c[0] for c in selection]) and qualifies([c[1] for c in selection]):
            total+=prod(comb(cells[c],n) for c,n in used.items())
    return total


def reference(setup,trace):
    state={}
    total=0
    rows=[]
    for edits in setup+trace:
        new=state.copy()
        for i,e in edits.items():
            if e is None:
                new.pop(i,None)
            else:
                new[i]=tuple(sorted(e))
        after=census(Counter((e,e) for e in new.values()))
        common=census(Counter((state[i],new[i]) for i in state.keys()&new.keys()))
        rows.append(vars(CountRow(5,total,after,after-common,total-common,common)))
        state,total=new,after
    return rows,({i:frozenset(e) for i,e in state.items()},total)


def report():
    out=dict(schema="exact-k5-churn-v1",python=platform.python_version(),
             platform=platform.platform(),cases={})
    methods={"first":lambda:OwnerFive(WeightedK5Delta),
             "smallest":lambda:OwnerFive(SmallestWeightedK5Delta),
             "generic":lambda:OwnerFive(generic)}
    for name,setup,trace in cases():
        expected,snapshot=reference(setup,trace)
        evidence={}
        for label,cls in methods.items():
            ev,actual=replay(cls,setup,trace,expected)
            evidence[label]=ev
            if ev["complete"]:
                assert ev["rows"]==expected and actual==snapshot
            else:
                assert label=="generic"
        for a,b in zip(evidence["first"]["records"],evidence["smallest"]["records"]):
            assert a["rows"]==b["rows"]
            assert b["work"]["probes"]<=a["work"]["probes"]
            for key in ("plans","orientations","bindings","embeddings","ball_probes",
                        "ball_types","prefixes","completions","candidates","terms"):
                assert a["work"][key]==b["work"][key]
        labels=[label for label in methods if evidence[label]["complete"]]
        raw={label:[] for label in labels}
        for rep in range(3):
            order=labels[rep:]+labels[:rep]
            for label in order:
                raw[label].append(timed(methods[label],setup,trace,expected))
        mem={label:timed(methods[label],setup,trace,expected,True) for label in labels}
        sums={}
        for label in labels:
            samples=sorted(t for row in raw[label] for t in row["update_ns"])
            sums[label]={**summarize(raw[label],mem[label]),
                         "update_p99_ns":samples[math.ceil(.99*len(samples))-1]}
            for run in raw[label]+[mem[label]]:
                assert run["final_total"]==snapshot[1]
                assert run["final_edge_count"]==len(snapshot[0])
        out["cases"][name]=dict(setup=[encode_owners(x) for x in setup],
            trace=[encode_owners(x) for x in trace],reference_digest=row_digest(expected),
            reference_rows=expected,evidence=evidence,summary=sums,
            raw_timing=raw,raw_memory=mem)
    return out


if __name__=="__main__":
    print(json.dumps(report(),sort_keys=True,indent=2))
