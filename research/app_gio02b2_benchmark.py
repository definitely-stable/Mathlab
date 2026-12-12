"""Matched count-row benchmark; global scan oracle with independent allocations."""
import gc
import hashlib
import json
import math
import platform
import statistics
import time
import tracemalloc
from collections import Counter, defaultdict
from math import comb, prod

from app_gio02b1_factorized import CountRow
from app_gio02b2_components import ComponentCountDelta
from app_gio02b1_benchmark import ExplicitCount, SIZES, summary


def partition(groups):
    # Rebuild complete support-type graph via coordinate postings.
    posts=defaultdict(set)
    for g in groups:
        for c in g:
            posts[c].add(g)
    remaining=set(groups)
    labels={}
    while remaining:
        root=remaining.pop()
        seen={root}
        stack=[root]
        while stack:
            g=stack.pop()
            for c in g:
                fresh=posts[c] & remaining
                remaining.difference_update(fresh)
                seen.update(fresh)
                stack.extend(fresh)
        label=min(seen)
        labels.update((g,label) for g in seen)
    return labels


def predicate(types):
    # Independent coverage and connectivity via owner-type expansion.
    if not types:
        return False
    union=set().union(*types)
    if any(sum(c in g for g in types)<2 for c in union):
        return False
    reached={0}
    while True:
        next_set={i for i,g in enumerate(types) if
                  any(g & types[j] for j in reached)}
        if next_set<=reached:
            return len(reached)==len(types)
        reached |= next_set


def block_count(block, k, joint):
    items=list(block.items())
    answer=0

    def visit(i,left,old,new,weight):
        nonlocal answer
        if not left:
            if predicate(old) and (not joint or predicate(new)):
                answer+=weight
            return
        if i==len(items):
            return
        (g,h),n=items[i]
        for x in range(min(n,left)+1):
            visit(i+1,left-x,old+[g]*x,new+[h]*x,weight*comb(n,x))

    visit(0,k,[],[],1)
    return answer


def global_rows(old,new):
    a=Counter(old.values())
    b=Counter(new.values())
    p=partition(a)
    q=partition(b)
    blocks0,blocks1,both=defaultdict(dict),defaultdict(dict),defaultdict(dict)
    for g,n in a.items():
        blocks0[p[g]][g,g]=n
    for h,n in b.items():
        blocks1[q[h]][h,h]=n
    for (g,h),n in Counter((g,new[i]) for i,g in old.items() if i in new).items():
        both[p[g],q[h]][g,h]=n
    rows=[]
    for k in SIZES:
        before=sum(block_count(v,k,False) for v in blocks0.values())
        after=sum(block_count(v,k,False) for v in blocks1.values())
        common=sum(block_count(v,k,True) for v in both.values())
        rows.append(CountRow(k,before,after,after-common,before-common,common))
    return tuple(rows)


class Global:
    def __init__(self):
        self.owners={}

    def apply(self,edits):
        new=self.owners.copy()
        for i,g in edits.items():
            if g is None:
                new.pop(i,None)
            else:
                new[i]=frozenset(g)
        rows=global_rows(self.owners,new)
        self.owners=new
        return rows


class Local:
    def __init__(self):
        self.engine=ComponentCountDelta(SIZES,max_types=4)

    def apply(self,edits):
        r=self.engine.apply(edits)
        assert r.status=="COMPLETE",r
        return r.rows


def workload():
    for name,hot,background,explicit in (
            ("two_type_small",6,0,True),
            ("two_type_dense",10000,0,False),
            ("four_type_chain",3,0,True),
            ("isolated_background",6,512,False)):
        types=4 if name=="four_type_chain" else 2
        base={i:(i//hot,i//hot+1) for i in range(types*hot)}
        base.update({types*hot+i:(100+i,) for i in range(background)})
        items=list(base.items())
        setup=[dict(items[i:i+64]) for i in range(0,len(items),64)]
        trace=[]
        newcomer=len(base)
        for i in range(3):
            trace.extend(({newcomer:[0,1]},{newcomer:None},
                          {i:[1,2],hot+i:[0,1]},
                          {i:[0,1],hot+i:[1,2]}))
        # Two changed owners move together into a fresh, overlapping type.
        trace.extend(({0:[0],1:[0]},{0:[0,1],1:[0,1]}))
        if types==4:
            # Avoid a fifth type in this bounded component.
            trace=trace[:-2]
        yield name,setup,trace,explicit


def run(cls,setup,trace,memory=False):
    gc.collect()
    if memory:
        tracemalloc.start()
    try:
        start=time.perf_counter_ns()
        engine=cls()
        digest=hashlib.sha256()
        for edits in setup:
            rows=engine.apply(edits)
            digest.update(repr(rows).encode())
        setup_ns=time.perf_counter_ns()-start
        durations=[]
        for edits in trace:
            start=time.perf_counter_ns()
            rows=engine.apply(edits)
            durations.append(time.perf_counter_ns()-start)
            digest.update(repr(rows).encode())
        peak=tracemalloc.get_traced_memory()[1] if memory else None
        return dict(setup_ns=setup_ns,update_ns=durations,
                    peak_python_bytes=peak,digest=digest.hexdigest(),
                    final_rows=[vars(row) for row in rows])
    finally:
        if memory:
            tracemalloc.stop()


def report():
    result=dict(python=platform.python_version(),platform=platform.platform(),
                scope="synthetic legal traces, count rows, traced allocations not RSS",
                cases={})
    for name,setup,trace,explicit in workload():
        methods={"global":Global,"local":Local}
        if explicit:
            methods["explicit"]=ExplicitCount
        labels=list(methods)
        warm={label:run(cls,setup,trace) for label,cls in methods.items()}
        reference=warm["global"]["digest"]
        assert all(r["digest"]==reference for r in warm.values())
        rows={label:[] for label in labels}
        for rep in range(3):
            for j in range(len(labels)):
                label=labels[(rep+j)%len(labels)]
                row=run(methods[label],setup,trace)
                assert row["digest"]==reference
                rows[label].append(row)
        memory={label:run(cls,setup,trace,True) for label,cls in methods.items()}
        assert all(r["digest"]==reference for r in memory.values())
        e=ComponentCountDelta(SIZES,max_types=4)
        for edits in setup:
            assert e.apply(edits).status=="COMPLETE"
        ledger=[]
        for edits in trace:
            r=e.apply(edits)
            assert r.status=="COMPLETE"
            ledger.append(vars(r.work))
        result["cases"][name]=dict(setup=setup,trace=trace,reference_digest=reference,
            summary={label:summary(rows[label],memory[label]) for label in labels},
            raw_timing=rows,raw_memory=memory,work=ledger,
            explicit_status="MEASURED" if explicit else "NOT_RUN")
    return result


if __name__=="__main__":
    print(json.dumps(report(),sort_keys=True,indent=2))
