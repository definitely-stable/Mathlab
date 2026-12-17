"""Matched K6 original-ID churn replay and independent weighted census."""
import argparse
import itertools
import sys
import json
import math
import platform
from collections import Counter
from functools import lru_cache
from math import comb,prod

from app_gio02b1_factorized import CountRow
from app_gio02c1b_fused import LazyFusedCountDelta
from app_gio02c2a_benchmark import row_digest,timed,summarize
from app_gio02c2c_benchmark import encode_owners
from app_gio02c2d_benchmark import OwnerFour,replay
from app_gio02c2e4_benchmark import peel,qualifies
from app_gio02c2e5c_churn import (
    WeightedK6Delta,SmallestWeightedK6Delta,GatedWeightedK6Delta,
    GatedSmallestWeightedK6Delta)


class OwnerSix(OwnerFour):
    def snapshot(self):
        owners,counts=self.engine.snapshot()
        return owners,counts[6]


def generic():
    return LazyFusedCountDelta((6,),max_rank=2)


def cases():
    seed={i:(0,1) for i in range(6)}
    yield "same_capacity_churn",[seed],[{0:None,6:(0,1)},{6:None,0:(0,1)}]*6
    seed={0:(0,1),1:(0,1),2:(2,3),3:(2,3),4:(2,3),5:(0,2)}
    yield "disjoint_bridge",[seed],[{5:(1,3)},{5:(0,2)}]*6
    a=((0,1),(1,2),(2,3),(3,4),(4,5),(0,5))
    old={i:g for i,g in enumerate(a)}
    yield "cycle_swap",[old],[{0:a[1],1:a[0]},{0:a[0],1:a[1]}]*6
    old={i:g for i,g in enumerate([(0,1)]*3+[(0,2)]*3+[(1,2)]*3)}
    yield "mixed_triangle",[old],[{0:(0,2),3:(1,2),6:(0,1)},
                                {0:(0,1),3:(0,2),6:(1,2)}]*6
    for v,repeats in ((4,3),(5,2),(6,1)):
        a=tuple((i,i+1) for i in range(v-1))+((0,v-1),)
        old={v*i+j:g for i,g in enumerate(a) for j in range(v)}
        new={v*i+j:tuple(x+10 for x in h) for i,g in enumerate(a) for j,h in enumerate(a)}
        yield "positive_"+str(v*v)+"_cells",[old],[new,old]*repeats
    old={i:(0,i+1) for i in range(64)}
    new={i:(100,101+i) for i in range(64)}
    yield "negative_star",[old],[new,old]*3
    background=[{100+i:(100+2*i,101+2*i) for i in range(start,start+64)}
                for start in range(0,512,64)]
    yield "isolated_background",background+[seed],[{5:(1,3)},{5:(0,2)}]*6
    n=4000
    setup=[{i:(0,1) for i in range(start,min(n,start+64))}
           for start in range(0,n,64)]
    yield "large_multiplicity",setup,[{i:(2,3) for i in range(6)},
                                    {i:(0,1) for i in range(6)}]*4
    a=((0,1),(0,2),(1,2),(2,3))
    moves=[(g,h) for g in a for h in a if g!=h]
    old={i:g for i,(g,h) in enumerate(moves)}
    old.update({100+i:g for i,g in enumerate(a)})
    new={i:h for i,(g,h) in enumerate(moves)}
    yield "mixed_strata",[old],[new,{i:g for i,(g,h) in enumerate(moves)}]*2


def census(cells):
    """Independent full occupancy enumeration, including unaffected J0.

    For unit cells use subsets rather than repeated cell indices. Cache
    the literal degree/connectivity predicate by projected multiset.
    No rooted, completion, margin-DP or local-ball production code.
    """
    left,right=Counter(),Counter()
    for (g,h),n in cells.items():
        left[g]+=n
        right[h]+=n
    left,right=peel(left),peel(right)
    cells={c:n for c,n in cells.items() if c[0] in left and c[1] in right}
    out=[0]*7
    @lru_cache(maxsize=65536)
    def valid(edges):
        return qualifies(edges)
    unit=all(n==1 for n in cells.values())
    selections=(itertools.combinations(sorted(cells),6) if unit else
                itertools.combinations_with_replacement(sorted(cells),6))
    for selection in selections:
        if unit:
            weight=1
        else:
            used=Counter(selection)
            if any(cells[c]<n for c,n in used.items()):
                continue
            weight=prod(comb(cells[c],n) for c,n in used.items())
        if valid(tuple(g for g,h in selection)) and valid(tuple(sorted(h for g,h in selection))):
            out[sum(g!=h for g,h in selection)]+=weight
    return tuple(out)


def reference(setup,trace):
    state={}
    total=0
    rows=[]
    diagnostics=[]
    for edits in setup+trace:
        new=state.copy()
        for i,e in edits.items():
            if e is None:
                new.pop(i,None)
            else:
                new[i]=tuple(sorted(e))
        after=sum(census(Counter((e,e) for e in new.values())))
        common=census(Counter((state[i],new[i]) for i in state.keys()&new.keys()))
        preserved=sum(common)
        rows.append(vars(CountRow(6,total,after,after-preserved,total-preserved,preserved)))
        diagnostics.append(dict(old_affected=total-common[0],new_affected=after-common[0],
                                common_by_stratum=common[1:]))
        state,total=new,after
    return rows,diagnostics,({i:frozenset(e) for i,e in state.items()},total)


def report(case=None,head=None):
    out=dict(schema="exact-k6-churn-v1",python=platform.python_version(),
             platform=platform.platform(),cases={})
    if head is not None:
        out["head"]=head
    methods={label:(lambda cls=cls:OwnerSix(cls)) for label,cls in (
        ("gated",GatedWeightedK6Delta),("gated_smallest",GatedSmallestWeightedK6Delta),
        ("mask",WeightedK6Delta),("mask_smallest",SmallestWeightedK6Delta),("generic",generic))}
    for name,setup,trace in cases():
        if case is not None and name!=case:
            continue
        print(f'{name}: independent reference',file=sys.stderr,flush=True)
        expected,diagnostics,snapshot=reference(setup,trace)
        evidence={}
        for label,cls in methods.items():
            print(f'{name}: evidence {label}',file=sys.stderr,flush=True)
            ev,actual=replay(cls,setup,trace,expected)
            evidence[label]=ev
            if ev["complete"]:
                assert ev["rows"]==expected and actual==snapshot
            elif label!="generic":
                assert name=="positive_36_cells",(name,label,ev["records"][-1])
            if label!="generic":
                for rec,ref in zip(ev["records"],diagnostics):
                    if rec["status"]=="COMPLETE":
                        assert all(rec["work"][k]==v for k,v in ref.items())
                    elif rec["status"]=="UNKNOWN":
                        assert rec["state_unchanged"]
                        assert rec["work"]["common_by_stratum"] is None
        for a,b in (("gated","gated_smallest"),("mask","mask_smallest")):
            for x,y in zip(evidence[a]["records"],evidence[b]["records"]):
                if x["status"]==y["status"]=="COMPLETE":
                    assert y["work"]["probes"]<=x["work"]["probes"]
                    for key in ("plans","orientations","bindings","embeddings",
                                "ball_probes","ball_types","prefixes","completions","candidates","terms"):
                        assert x["work"][key]==y["work"][key]
        labels=[label for label in methods if evidence[label]["complete"]]
        raw={label:[] for label in labels}
        orders=[]
        for rep in range(3):
            shift=rep%len(labels) if labels else 0
            order=labels[shift:]+labels[:shift]
            orders.append(order)
            for label in order:
                print(f'{name}: timing {rep+1}/3 {label}',file=sys.stderr,flush=True)
                raw[label].append(timed(methods[label],setup,trace,expected))
        mem={}
        for label in labels:
            print(f'{name}: traced memory {label}',file=sys.stderr,flush=True)
            mem[label]=timed(methods[label],setup,trace,expected,True)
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
            reference_rows=expected,reference_diagnostics=diagnostics,evidence=evidence,
            timing_orders=orders,summary=sums,raw_timing=raw,raw_memory=mem)
    if not out['cases']:
        raise ValueError(f'unknown case: {case}')
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case',choices=[name for name,_,_ in cases()])
    parser.add_argument('--head',help='exact checked-out commit for qualification shards')
    args=parser.parse_args()
    print(json.dumps(report(args.case,args.head),sort_keys=True,indent=2))
