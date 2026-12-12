"""Same-output dynamic graph benchmark; refusals are not timed successes."""
import gc
import hashlib
import itertools
import json
import math
import platform
import statistics
import time
import tracemalloc

from app_gio02c2a_triangles import MathlabTriangles,LocalTriangles,NetworkXTriangles
from app_gio02b1_factorized import CountRow


PIN="3.6.1"
METHODS={"mathlab":MathlabTriangles,"local":LocalTriangles,"networkx":NetworkXTriangles}
FLORENTINE=((0,8),(1,5),(1,6),(1,8),(2,4),(2,8),(3,6),(3,10),(3,13),
            (4,10),(4,13),(6,7),(6,14),(8,11),(8,12),(8,14),(9,12),
            (10,13),(11,13),(11,14))


def batches(edges):
    edges=sorted(edges)
    return [dict.fromkeys(edges[i:i+48],True) for i in range(0,len(edges),48)]


def cases():
    yield "zero_net_churn",batches([(0,1),(0,2),(1,2)]),[
        {(0,2):False,(1,2):False,(0,3):True,(1,3):True},
        {(0,2):True,(1,2):True,(0,3):False,(1,3):False},
        {(0,1):True,(9,10):False},
        {(0,1):False,(0,2):False,(1,2):False},
        {(0,1):True,(0,2):True,(1,2):True}]*4
    clique=list(itertools.combinations(range(9),2))
    yield "dense_k9",batches(clique),[
        {(0,1):False,(0,2):False,(1,2):False},
        {(0,1):True,(0,2):True,(1,2):True},
        {(0,8):False,(2,7):False,(3,6):False},
        {(0,8):True,(2,7):True,(3,6):True}]*3
    chain={(2*i,2*i+1) for i in range(48)}|{
        (2*i+1,2*i+2) for i in range(48)}|{
        (2*i,2*i+2) for i in range(48)}
    yield "triangle_chain",batches(chain),[
        {(30,31):False,(31,32):False,(30,32):False},
        {(30,31):True,(31,32):True,(30,32):True},
        {(40,42):False,(41,43):True},
        {(40,42):True,(41,43):False}]*4
    background={(0,1),(0,2),(1,2)}|{
        e for i in range(256) for e in itertools.combinations(range(10+3*i,13+3*i),2)}
    yield "isolated_background",batches(background),[
        {(0,2):False,(1,2):False,(0,3):True,(1,3):True},
        {(0,2):True,(1,2):True,(0,3):False,(1,3):False}]*8
    book={(0,1)}|{(u,v) for u in (0,1) for v in range(2,26)}
    yield "hub_book",batches(book),[
        {(0,1):False},{(0,1):True},
        {(0,2):False,(1,2):False,(0,26):True,(1,26):True},
        {(0,2):True,(1,2):True,(0,26):False,(1,26):False}]*4
    yield "florentine_synthetic_updates",batches(FLORENTINE),[
        {(0,8):False,(0,11):True,(0,14):True},
        {(0,8):True,(0,11):False,(0,14):False},
        {(3,10):False,(4,13):False},
        {(3,10):True,(4,13):True}]*4


def encode(edits):
    return [[u,v,p] for (u,v),p in sorted(edits.items())]


def row_digest(rows):
    return hashlib.sha256(json.dumps(rows,sort_keys=True,
                          separators=(",",":")).encode()).hexdigest()


def replay(cls,setup,trace):
    engine=cls()
    rows=[]
    work=[]
    for phase,sequence in (("setup",setup),("update",trace)):
        for index,edits in enumerate(sequence):
            r=engine.apply(edits)
            assert r.status=="COMPLETE",(phase,index,r)
            rows.append(vars(r.rows[0]))
            work.append(r.work if isinstance(r.work,dict) else vars(r.work))
    edges,total=engine.snapshot()
    return dict(rows=rows,work=work,final_edges=sorted(edges),final_total=total,
                digest=row_digest(rows))


def timed(cls,setup,trace,expected,memory=False):
    # Expected rows are prepared before the measured run.
    expected=tuple((CountRow(**row),) for row in expected)
    gc.collect()
    if memory:
        tracemalloc.start()
    try:
        start=time.perf_counter_ns()
        engine=cls()
        for i,edits in enumerate(setup):
            r=engine.apply(edits)
            assert r.status=="COMPLETE" and r.rows==expected[i],r
        setup_ns=time.perf_counter_ns()-start
        durations=[]
        for i,edits in enumerate(trace,len(setup)):
            start=time.perf_counter_ns()
            r=engine.apply(edits)
            durations.append(time.perf_counter_ns()-start)
            assert r.status=="COMPLETE" and r.rows==expected[i],r
        # Diagnostic snapshot outside both timing and memory measurement.
        peak=tracemalloc.get_traced_memory()[1] if memory else None
        if memory:
            tracemalloc.stop()
        edges,total=engine.snapshot()
        return dict(setup_ns=setup_ns,update_ns=durations,
                    peak_python_bytes=peak,final_total=total,
                    final_edge_count=len(edges))
    finally:
        if memory and tracemalloc.is_tracing():
            tracemalloc.stop()


def summarize(rows,memory):
    samples=sorted(t for row in rows for t in row["update_ns"])
    return dict(setup_median_ns=int(statistics.median(r["setup_ns"] for r in rows)),
                update_p50_ns=int(statistics.median(samples)),
                update_p95_ns=samples[math.ceil(.95*len(samples))-1],
                update_max_ns=max(samples),update_samples=len(samples),
                peak_python_bytes=memory["peak_python_bytes"])


def refusal_control():
    # 48-edge star is legal. Adding 32 leaves exceeds 64-type ball cap.
    # No hidden raised budget, retry or skipped continuation.
    setup=[{(0,v):True for v in range(1,49)}]
    trace=[{(0,v):True for v in range(49,81)},{(1,2):True}]
    out={}
    for label,cls in METHODS.items():
        engine=cls()
        records=[]
        stopped=False
        for phase,sequence in (("setup",setup),("update",trace)):
            if stopped:
                break
            for index,edits in enumerate(sequence):
                before=engine.snapshot()
                r=engine.apply(edits)
                after=engine.snapshot()
                records.append(dict(phase=phase,index=index,status=r.status,
                    reason=r.reason,rows=None if r.rows is None else [vars(x) for x in r.rows],
                    work=r.work if isinstance(r.work,dict) else vars(r.work),
                    before_edge_count=len(before[0]),after_edge_count=len(after[0]),
                    state_unchanged=before==after))
                if r.status!="COMPLETE":
                    assert r.status=="UNKNOWN" and r.rows is None and before==after
                    stopped=True
                    break
        out[label]=records
    assert out["mathlab"][-1]["status"]=="UNKNOWN"
    assert out["mathlab"][-1]["reason"]=="ball_types"
    assert out["mathlab"][-1]["index"]==0
    assert all(r["status"]=="COMPLETE" for k in ("local","networkx") for r in out[k])
    assert [r["rows"] for r in out["local"]]==[r["rows"] for r in out["networkx"]]
    return dict(setup=[encode(x) for x in setup],trace=[encode(x) for x in trace],
                status="REFUSAL_CONTROL_NOT_TIMED",records=out)


def report():
    import networkx as nx
    assert nx.__version__==PIN,(nx.__version__,PIN)
    # Verify the pinned real initial topology independently of literal fixture.
    graph=nx.florentine_families_graph()
    labels={v:i for i,v in enumerate(sorted(graph))}
    assert sorted(tuple(sorted((labels[u],labels[v]))) for u,v in graph.edges)==list(FLORENTINE)
    result=dict(python=platform.python_version(),platform=platform.platform(),
                networkx=nx.__version__,scope="simple stable-edge graphs, exact churn; "
                "synthetic updates; traced allocations not RSS",cases={})
    for name,setup,trace in cases():
        evidence={label:replay(cls,setup,trace) for label,cls in METHODS.items()}
        reference=evidence["local"]
        for e in evidence.values():
            assert e["rows"]==reference["rows"] and e["digest"]==reference["digest"]
            assert e["final_edges"]==reference["final_edges"]
        labels=list(METHODS)
        rows={label:[] for label in labels}
        for rep in range(3):
            order=labels[rep:]+labels[:rep]
            for label in order:
                rows[label].append(timed(METHODS[label],setup,trace,reference["rows"]))
        memory={label:timed(cls,setup,trace,reference["rows"],True) for label,cls in METHODS.items()}
        for run in [r for rs in rows.values() for r in rs]+list(memory.values()):
            assert run["final_total"]==reference["final_total"]
            assert run["final_edge_count"]==len(reference["final_edges"])
        result["cases"][name]=dict(setup=[encode(x) for x in setup],
            trace=[encode(x) for x in trace],reference_digest=reference["digest"],
            evidence=evidence,summary={label:summarize(rows[label],memory[label])
            for label in labels},raw_timing=rows,raw_memory=memory)
    result["refusal_control"]=refusal_control()
    return result


if __name__=="__main__":
    print(json.dumps(report(),sort_keys=True,indent=2))
