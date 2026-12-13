"""K4 matched replay: independent static cycle and weighted cell census."""
import itertools
import json
import math
import platform
from collections import Counter
from math import comb,prod

from app_gio02b1_factorized import CountRow
from app_gio02c1b_fused import LazyFusedCountDelta
from app_gio02c2a_triangles import edge_id
from app_gio02c2a_benchmark import row_digest,timed,summarize,encode
from app_gio02c2b_benchmark import cases as graph_cases
from app_gio02c2c_benchmark import weighted_cases,Owners,encode_owners
from app_gio02c2d_four import WeightedFourDelta


def generic():
    return LazyFusedCountDelta((4,),max_rank=2)


class Graph:
    def __init__(self,cls):
        self.engine=cls()

    def apply(self,edits):
        return self.engine.apply({edge_id(e):e if p else None for e,p in edits.items()})

    def snapshot(self):
        owners,counts=self.engine.snapshot()
        return frozenset(tuple(sorted(g)) for g in owners.values()),counts[4]


class OwnerFour:
    def __init__(self,cls):
        self.engine=cls()

    def apply(self,edits):
        return self.engine.apply(edits)

    def snapshot(self):
        owners,counts=self.engine.snapshot()
        return owners,counts[4]


def cycles(edges):
    """Independent static cycle identity sets via opposite-vertex wedges.

    Each cycle has two opposite-vertex pairs. Deduplicate literal edge
    sets, including cycles with chords. No production derivative used.
    """
    adj={}
    for u,v in edges:
        adj.setdefault(u,set()).add(v)
        adj.setdefault(v,set()).add(u)
    wedges={}
    for center,ns in adj.items():
        for ends in itertools.combinations(sorted(ns),2):
            wedges.setdefault(ends,[]).append(center)
    result=set()
    for (u,v),centers in wedges.items():
        for a,b in itertools.combinations(centers,2):
            result.add(frozenset(tuple(sorted(e)) for e in
                       ((u,a),(a,v),(v,b),(b,u))))
    return result


def qualifies(edges):
    degree=Counter(v for e in edges for v in e)
    if min(degree.values())<2:
        return False
    seen={0}
    while True:
        expanded=seen|{i for i,e in enumerate(edges)
                      if any(set(e)&set(edges[j]) for j in seen)}
        if expanded==seen:
            return len(seen)==4
        seen=expanded


def census(cells):
    """Independent complete multiset census, only for small type tables."""
    total=0
    for quad in itertools.combinations_with_replacement(sorted(cells),4):
        usage=Counter(quad)
        if any(cells[c]<n for c,n in usage.items()):
            continue
        if qualifies([c[0] for c in quad]) and qualifies([c[1] for c in quad]):
            total+=prod(comb(cells[c],n) for c,n in usage.items())
    return total


def graph_reference(setup,trace):
    state=set()
    motifs=set()
    rows=[]
    for edits in setup+trace:
        new=(state-{e for e,p in edits.items() if not p})|{e for e,p in edits.items() if p}
        nxt=cycles(new)
        common=len(motifs&nxt)
        rows.append(vars(CountRow(4,len(motifs),len(nxt),len(nxt)-common,
                                   len(motifs)-common,common)))
        state,motifs=new,nxt
    return rows,(frozenset(state),len(motifs))


def owner_reference(setup,trace,negative_star=False):
    state={}
    total=0
    rows=[]
    for edits in setup+trace:
        new=state.copy()
        for i,g in edits.items():
            if g is None:
                new.pop(i,None)
            else:
                new[i]=tuple(sorted(g))
        if negative_star:
            # Independent certificate: every owner support distinct and
            # all supports form a star, hence no leafless four-subset.
            assert len(set(new.values()))==len(new)
            if new:
                assert set.intersection(*(set(g) for g in new.values()))
            after=common=0
        else:
            after=census(Counter((g,g) for g in new.values()))
            common=census(Counter((state[i],new[i]) for i in state.keys()&new.keys()))
        rows.append(vars(CountRow(4,total,after,after-common,total-common,common)))
        state,total=new,after
    return rows,({i:frozenset(g) for i,g in state.items()},total)


def cases():
    for name,s,t in graph_cases():
        yield name,s,t,True,False
    for name,s,t in weighted_cases():
        yield name,s,t,False,name=="move_cell_stress"
    # Positive 16-cell contingency, repeated and distinct types.
    edges=((0,1),(1,2),(2,3),(0,3))
    old={4*i+j:edges[i] for i in range(4) for j in range(4)}
    new={4*i+j:tuple(v+10 for v in edges[j]) for i in range(4) for j in range(4)}
    yield "positive_16_cells",[old],[new,old]*4,False,False
    # Explicit single-move bridge; net count can be unchanged.
    old={0:(0,1),1:(0,1),2:(0,2),3:(1,2)}
    yield "single_move_bridge",[old],[{0:(0,2)},{0:(0,1)}]*8,False,False


def replay(cls,setup,trace,expected):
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
                assert row==expected[len(rows)]
                rows.append(row)
            else:
                assert r.status=="UNKNOWN" and r.rows is None and before==after
                stopped=True
                row=None
            records.append(dict(phase=phase,index=i,status=r.status,
                reason=r.reason,rows=row,work=vars(r.work),
                state_unchanged=before==after))
    return dict(rows=rows,records=records,complete=not stopped,
                digest=row_digest(rows)),e.snapshot()


def report():
    out=dict(python=platform.python_version(),platform=platform.platform(),
             scope="exact rank2 K4, synthetic updates; traced bytes not RSS",
             cases={})
    for name,setup,trace,isgraph,negative in cases():
        if isgraph:
            methods={"four":lambda:Graph(WeightedFourDelta),
                     "generic":lambda:Graph(generic)}
            expected,snapshot=graph_reference(setup,trace)
            enc=encode
        else:
            methods={"four":lambda:OwnerFour(WeightedFourDelta),
                     "generic":lambda:OwnerFour(generic)}
            expected,snapshot=owner_reference(setup,trace,negative)
            enc=encode_owners
        evidence={}
        for label,cls in methods.items():
            ev,actual=replay(cls,setup,trace,expected)
            evidence[label]=ev
            if ev["complete"]:
                assert ev["rows"]==expected and actual==snapshot
            else:
                assert label=="generic"
        assert evidence["four"]["complete"]
        labels=[label for label in methods if evidence[label]["complete"]]
        raw={label:[] for label in labels}
        for rep in range(3):
            order=labels[rep:]+labels[:rep]
            if rep%2:
                order.reverse()
            for label in order:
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
        out["cases"][name]=dict(graph=isgraph,negative_star=negative,
            setup=[enc(x) for x in setup],trace=[enc(x) for x in trace],
            reference_digest=row_digest(expected),reference_rows=expected,
            evidence=evidence,summary=sums,raw_timing=raw,raw_memory=memory)
    return out


if __name__=="__main__":
    print(json.dumps(report(),sort_keys=True,indent=2))
