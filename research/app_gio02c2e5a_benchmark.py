"""K6 rooted capacity replay and frozen K5 compiler/refactor regression."""
import gc
import itertools
import json
import platform
import time
import tracemalloc
from dataclasses import asdict

from app_gio02c2e1_catalog import catalog,weighted_counts
from app_gio02c2e3_rooted import plans,FirstAnchorK5,LocalRootedK5
from app_gio02c2e3_benchmark import (
    cases as cases5,reference as reference5,replay as replay5,core,digest,summary,PARENT)
from app_gio02c2e5a_rooted import plans6,FirstAnchorK6,LocalRootedK6,GatedRootedK6

FROZEN_PLAN5="0b7f27c699c886bfaf63c50c92bff8586c135bd68ff6f21dc52d6dea1227d560"
FROZEN5={
    "cycle_chords":"2310c07415e9960bc6895856449f9e82447955203e7813aaf17a7b692e3dfea1",
    "dense_k5":"31dab7590d1cc95f6f4ab9fb52c79ab4b548d67f569a5f4118203219f6f0afcf",
    "isolated_background":"708874dc90309ca208604a7219d2adf7a9906773b188ed48547b645a7147e637",
    "large_capacity":"3faf8a846f4cd2784deea636a31e8b1c69ce54c3134d63d09fe7c2ae86a05dbb",
    "negative_star":"9e40a9818ef8e2fd8b62ae050262a5d16c21ac8b64e5055b2eee92e40ef6af21",
    "root_bridge":"70fc2d3303f953bded26eef9ebed04a9de261819ea5e6731e03086a5ca689201",
    "skewed_anchor":"a9e13e4b195942a7e41ed281c1f2ac07ba3ca9cbcfd989d4e8d137872d2fed8a",
    "triangle_weights":"e81f4b4814945b4588f3570eeee0da493583150d3fe07ee8b3389db3b242d6f9",
}


def cases():
    yield from cases5()
    cycle=[((i,i+1),1) for i in range(5)]+[((0,5),1)]
    yield "six_cycle",cycle,[((0,3),1),((0,1),2),((0,3),0),((0,1),1)]*4
    yield "six_bridge",[((0,1),2),((2,3),3)],[
        ((0,2),1),((0,2),0),((1,3),1),((1,3),0)]*4
    yield "tetrahedron",[(e,1) for e in itertools.combinations(range(4),2)],[
        ((0,1),0),((0,1),1),((2,3),2),((2,3),1)]*4


def reference(setup,trace):
    state={}
    old=(0,)*26
    rows=[]
    for edge,n in setup+trace:
        if n:
            state[edge]=n
        else:
            state.pop(edge,None)
        after=weighted_counts(core(state),6)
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
    stopped=False
    for i,(edge,n) in enumerate(setup+trace):
        if stopped:
            rows.append(dict(status="NOT_ATTEMPTED",row=None,work=None,reason=None))
            continue
        saved=(e.snapshot(),{u:frozenset(vs) for u,vs in e._adj.items()}) if not measure else None
        t=time.perf_counter_ns()
        r=e.assign(edge,n)
        elapsed=time.perf_counter_ns()-t
        if r.status=="UNKNOWN":
            assert not measure
            assert r.before is r.after is r.delta is None
            assert (e.snapshot(),{u:frozenset(vs) for u,vs in e._adj.items()})==saved
            rows.append(dict(status="UNKNOWN",row=None,work=asdict(r.work),reason=r.reason))
            stopped=True
            continue
        assert r.status=="COMPLETE"
        row=dict(before=r.before,after=r.after,delta=r.delta)
        assert row==expected[i]
        if not measure:
            rows.append(dict(status="COMPLETE",row=row,work=asdict(r.work),reason=None))
        if i<len(setup):
            if i==len(setup)-1:
                setup_ns=time.perf_counter_ns()-start
        else:
            times.append(elapsed)
    peak=tracemalloc.get_traced_memory()[1] if memory else None
    if memory:
        tracemalloc.stop()
    if not stopped:
        assert e.snapshot()==target
    if measure:
        return dict(setup_ns=setup_ns,update_ns=times,peak_python_bytes=peak,
                    final_total=target[1],final_supports=len(target[0]))
    return dict(complete=not stopped,records=rows)


def report():
    records=[]
    for k in range(2,7):
        for i,p in enumerate(catalog(k)):
            records.append(dict(id=f"K{k}-V{p.vertices}-T{i+1:02d}",**asdict(p),
                stabilizers=[p.automorphisms//len(block) for block in p.edge_orbits]))
    assert digest(records)==PARENT
    assert digest([asdict(p) for p in plans()])==FROZEN_PLAN5
    verified={}
    for name,setup,trace in cases5():
        expected,target=reference5(setup,trace)
        evidence={label:replay5(cls,setup,trace,expected,target) for label,cls in
                  (("first",FirstAnchorK5),("smallest",LocalRootedK5))}
        observed=digest(dict(setup=setup,trace=trace,expected=expected,
                             evidence=evidence,reference_sha256=digest(expected)))
        assert observed==FROZEN5[name],name
        verified[name]=observed
    compiled=[asdict(p) for p in plans6()]
    out=dict(schema="local-rooted-k6-v1",python=platform.python_version(),
        platform=platform.platform(),parent_catalog_sha256=PARENT,
        frozen_k5_plan_sha256=FROZEN_PLAN5,frozen_k5_cases=verified,
        plans=compiled,plans_sha256=digest(compiled),cases={})
    methods={"first":FirstAnchorK6,"smallest":LocalRootedK6,"gated":GatedRootedK6}
    for name,setup,trace in cases():
        expected,target=reference(setup,trace)
        evidence={label:replay(cls,setup,trace,expected,target) for label,cls in methods.items()}
        for a,b in zip(evidence["first"]["records"],evidence["smallest"]["records"]):
            if a["status"]==b["status"]=="COMPLETE":
                assert b["work"]["probes"]<=a["work"]["probes"]
                for key in ("plans","orientations","bindings","embeddings"):
                    assert a["work"][key]==b["work"][key]
        assert evidence["gated"]["complete"],name
        labels=[label for label in methods if evidence[label]["complete"]]
        raw={label:[] for label in labels}
        for rep in range(3):
            order=labels[rep:]+labels[:rep]
            for label in order:
                raw[label].append(replay(methods[label],setup,trace,expected,target,True))
        mem={label:replay(methods[label],setup,trace,expected,target,True,True)
             for label in labels}
        out["cases"][name]=dict(setup=setup,trace=trace,expected=expected,
            reference_sha256=digest(expected),evidence=evidence,raw_timing=raw,raw_memory=mem,
            summary={label:summary(raw[label],mem[label]) for label in labels},
            final_supports=len(target[0]),final_total=target[1])
    return out


if __name__=="__main__":
    print(json.dumps(report(),sort_keys=True,indent=2))
