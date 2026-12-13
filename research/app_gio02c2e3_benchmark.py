"""Matched local K5 one-assignment replay; original static reference."""
import gc
import hashlib
import itertools
import json
import math
import platform
import statistics
import time
import tracemalloc
from dataclasses import asdict

from app_gio02c2e1_catalog import catalog,weighted_counts,rooted_delta
from app_gio02c2e3_rooted import plans,LocalRootedK5,FirstAnchorK5,RootBudget

PARENT="c64f3e1b67bbec4652b0867ce519a5d5a8454221f69bcc6dc86064f5eded86ed"


def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":")).encode()).hexdigest()


def cases():
    triangle=[((0,1),2),((0,2),3),((1,2),2)]
    yield "triangle_weights",triangle,[((0,1),3),((0,2),0),((0,2),3),((0,1),2)]*4
    dense=[(e,2) for e in itertools.combinations(range(5),2)]
    yield "dense_k5",dense,[((0,1),3),((1,2),0),((1,2),2),((0,1),2)]*4
    yield "root_bridge",[((0,1),2),((2,3),2)],[
        ((0,2),1),((0,2),0),((1,3),1),((1,3),0)]*4
    cycle=[((0,1),1),((1,2),1),((2,3),1),((3,4),1),((0,4),1)]
    yield "cycle_chords",cycle,[((0,2),1),((0,1),2),((0,2),0),((0,1),1)]*4
    yield "skewed_anchor",dense+[((0,v),1) for v in range(10,74)],[
        ((0,1),3),((0,1),2),((1,2),3),((1,2),2)]*4
    yield "isolated_background",dense+[((100+2*i,101+2*i),1) for i in range(512)],[
        ((0,1),3),((1,2),0),((1,2),2),((0,1),2)]*4
    yield "large_capacity",[((0,1),10**9)],[((0,1),10**9+1),((0,1),10**9)]*8
    yield "negative_star",[((0,i),1) for i in range(1,65)],[
        ((0,65),1),((0,65),0),((1,2),1),((1,2),0)]*4


def core(counts):
    """Reference-only weighted degree peeling; every selected motif
    has degree >=2, hence survives this global peeling unchanged.
    """
    live=dict(counts)
    while live:
        degree={}
        for (u,v),n in live.items():
            degree[u]=degree.get(u,0)+n
            degree[v]=degree.get(v,0)+n
        nxt={e:n for e,n in live.items() if all(degree[v]>=2 for v in e)}
        if nxt==live:
            break
        live=nxt
    return live


def reference(setup,trace):
    state={}
    old=(0,)*9
    rows=[]
    for edge,n in setup+trace:
        if n:
            state[edge]=n
        else:
            state.pop(edge,None)
        after=weighted_counts(core(state),5)
        rows.append(dict(before=old,after=after,delta=tuple(y-x for x,y in zip(old,after))))
        old=after
    return rows,(state,old)


def replay(cls,setup,trace,expected,target,measure=False,memory=False):
    gc.collect()
    if memory:
        tracemalloc.start()
    start=time.perf_counter_ns()
    e=cls()
    rows=[]
    times=[]
    setup_ns=0
    for i,(edge,n) in enumerate(setup+trace):
        t=time.perf_counter_ns()
        r=e.assign(edge,n)
        elapsed=time.perf_counter_ns()-t
        assert r.status=="COMPLETE"
        row=dict(before=r.before,after=r.after,delta=r.delta)
        assert row==expected[i]
        if not measure:
            rows.append(dict(**row,work=asdict(r.work)))
        if i<len(setup):
            if i==len(setup)-1:
                setup_ns=time.perf_counter_ns()-start
        else:
            times.append(elapsed)
    peak=tracemalloc.get_traced_memory()[1] if memory else None
    if memory:
        tracemalloc.stop()
    assert e.snapshot()==target
    if measure:
        return dict(setup_ns=setup_ns,update_ns=times,peak_python_bytes=peak,
                    final_total=target[1],final_supports=len(target[0]))
    return rows


def summary(runs,mem):
    ns=sorted(t for run in runs for t in run["update_ns"])
    return dict(setup_median_ns=statistics.median(r["setup_ns"] for r in runs),
        p50_ns=statistics.median(ns),p95_ns=ns[math.ceil(.95*len(ns))-1],
        p99_ns=ns[math.ceil(.99*len(ns))-1],max_ns=max(ns),
        samples=len(ns),peak_python_bytes=mem["peak_python_bytes"])


def report():
    records=[]
    for k in range(2,7):
        for i,p in enumerate(catalog(k)):
            records.append(dict(id=f"K{k}-V{p.vertices}-T{i+1:02d}",**asdict(p),
                stabilizers=[p.automorphisms//len(block) for block in p.edge_orbits]))
    assert digest(records)==PARENT
    compiled=[asdict(p) for p in plans()]
    out=dict(schema="local-rooted-k5-v1",python=platform.python_version(),
        platform=platform.platform(),parent_catalog_sha256=PARENT,
        plans=compiled,plans_sha256=digest(compiled),cases={})
    methods={"first":FirstAnchorK5,"smallest":LocalRootedK5}
    for name,setup,trace in cases():
        expected,target=reference(setup,trace)
        evidence={label:replay(cls,setup,trace,expected,target) for label,cls in methods.items()}
        for a,b in zip(evidence["first"],evidence["smallest"]):
            assert b["work"]["probes"]<=a["work"]["probes"]
            for key in ("plans","orientations","bindings","embeddings"):
                assert a["work"][key]==b["work"][key]
        raw={label:[] for label in methods}
        for rep in range(3):
            order=list(methods) if rep%2==0 else list(reversed(methods))
            for label in order:
                raw[label].append(replay(methods[label],setup,trace,expected,target,True))
        mem={label:replay(cls,setup,trace,expected,target,True,True)
             for label,cls in methods.items()}
        out["cases"][name]=dict(setup=setup,trace=trace,expected=expected,
            reference_sha256=digest(expected),evidence=evidence,raw_timing=raw,raw_memory=mem,
            summary={label:summary(raw[label],mem[label]) for label in methods},
            final_supports=len(target[0]),final_total=target[1])
    # Original bounded rooted oracle kept as a separate exact static gate.
    # No timing comparison with global reference on large states.
    return out


if __name__=="__main__":
    print(json.dumps(report(),sort_keys=True,indent=2))
