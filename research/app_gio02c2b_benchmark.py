"""Matched external native replay and isolated process RSS qualification."""
import gc
import json
import math
import platform
import resource
import statistics
import subprocess
import sys
from importlib.metadata import version

from app_gio02b1_factorized import CountRow
from app_gio02c2a_triangles import MathlabTriangles, LocalTriangles, NetworkXTriangles
from app_gio02c2a_benchmark import cases as prior_cases, batches, encode, row_digest, timed, summarize
from app_gio02c2b_native import DynGTriangles, DynGPhasedTriangles, PIN


METHODS={"mathlab":MathlabTriangles,"local":LocalTriangles,
         "networkx":NetworkXTriangles,"dyng":DynGTriangles,
         "dyng_phased":DynGPhasedTriangles}
EXPECTED={
    "dense_k9":"2a0d2a1bab57e6e0d8b7d87c65c7f19eebaadd49d4afa7683583eaa5fca2cefd",
    "florentine_synthetic_updates":"cff8262d6d1fd4f5c95f9ef324169d9489b1f87cc7f84fad38638452283f37a5",
    "hub_book":"26a11a1edfed0ba9bbaec8e5d318de11bec34a3036223b0d124f37577a57ee27",
    "isolated_background":"b27abd2f679d898e2152e6b86b5d9ca8b0d378a3063531c9c6faf73369e92787",
    "triangle_chain":"bf14a1e992071ea92c00b02686187d8a74721d812380286a2ecfadcba98df44c",
    "zero_net_churn":"e5f0d32636047e615909c15248a909d8e358b1d6a639e5ab9f77cf0faf3943cd",
}


def cases():
    yield from prior_cases()
    yield "star_refusal",[{(0,v):True for v in range(1,49)}],[
        {(0,v):True for v in range(49,81)},{(1,2):True}]
    # Deterministic skewed degrees: one hub, a smaller hub and
    # a chain among leaves. Synthetic, not a measured real stream.
    edges={(0,v) for v in range(2,130)}|{
        (1,v) for v in range(2,34)}|{(v,v+1) for v in range(2,129)}
    yield "skewed_hubs",batches(edges),[
        {(0,2):False,(1,2):False,(0,130):True,(1,130):True},
        {(0,2):True,(1,2):True,(0,130):False,(1,130):False},
        {(0,1):True,(10,11):False},
        {(0,1):False,(10,11):True}]*4


def replay(cls,setup,trace,expected=None):
    engine=cls()
    rows=[]
    records=[]
    stopped=False
    for phase,sequence in (("setup",setup),("update",trace)):
        for index,edits in enumerate(sequence):
            if stopped:
                records.append(dict(phase=phase,index=index,status="NOT_ATTEMPTED",
                    reason="earlier refusal",rows=None,work=None))
                continue
            before=engine.snapshot()
            r=engine.apply(edits)
            after=engine.snapshot()
            if r.status=="COMPLETE":
                row=vars(r.rows[0])
                if expected is not None:
                    assert row==expected[len(rows)]
                rows.append(row)
            else:
                assert r.status=="UNKNOWN" and r.rows is None and before==after
                assert isinstance(engine,MathlabTriangles)
                stopped=True
                row=None
            records.append(dict(phase=phase,index=index,status=r.status,
                reason=r.reason,rows=row,
                work=r.work if isinstance(r.work,dict) else vars(r.work),
                before_edges=len(before[0]),after_edges=len(after[0]),
                state_unchanged=before==after))
    edges,total=engine.snapshot()
    return dict(rows=rows,records=records,final_edges=sorted(edges),
                final_total=total,digest=row_digest(rows),complete=not stopped)


def proc_memory():
    with open("/proc/self/status",encoding="utf-8") as file:
        fields={line.split(":",1)[0]:line.split()[1]
                for line in file if line.startswith(("VmHWM:","VmRSS:"))}
    return {key:int(value) for key,value in fields.items()}


def rss_child(label,name):
    """Absolute fresh Linux process high-water mark, includes imports/setup.

    Expected rows provided by parent; no reference engine or diagnostic
    snapshot is constructed here, so native CSR copies do not contaminate RSS.
    """
    assert sys.platform.startswith("linux")
    expected=tuple((CountRow(**row),) for row in json.load(sys.stdin))
    setup,trace=next((s,t) for n,s,t in cases() if n==name)
    gc.collect()
    initial=proc_memory()
    engine=METHODS[label]()
    for i,edits in enumerate(setup+trace):
        r=engine.apply(edits)
        assert r.status=="COMPLETE" and r.rows==expected[i]
    final=proc_memory()
    print(json.dumps(dict(initial_rss_kib=initial["VmRSS"],
                          initial_hwm_kib=initial["VmHWM"],
                          peak_rss_kib=final["VmHWM"],final_rss_kib=final["VmRSS"],
                          ru_maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
                          transactions=len(expected),final_total=r.rows[0].after)))


def rss(label,name,expected):
    p=subprocess.run([sys.executable,__file__,"--rss",label,name],
        input=json.dumps(expected),text=True,capture_output=True,check=True)
    return json.loads(p.stdout)


def report():
    assert version("dyng")==PIN and version("numpy")=="2.2.6"
    assert version("networkx")=="3.6.1"
    result=dict(python=platform.python_version(),platform=platform.platform(),
        dyng=PIN,numpy=version("numpy"),networkx=version("networkx"),
        backend="sequential CPU",
        scope="stable simple graph edge identities; synthetic edits; absolute RSS in fresh process",
        cases={})
    for name,setup,trace in cases():
        reference=replay(LocalTriangles,setup,trace)
        assert reference["complete"]
        if name in EXPECTED:
            assert reference["digest"]==EXPECTED[name]
        evidence={"local":reference}
        for label,cls in METHODS.items():
            if label!="local":
                evidence[label]=replay(cls,setup,trace,reference["rows"])
        for label,e in evidence.items():
            if e["complete"]:
                assert e["rows"]==reference["rows"] and e["digest"]==reference["digest"]
                assert e["final_edges"]==reference["final_edges"]
            else:
                assert label=="mathlab" and name not in EXPECTED
        labels=[label for label in METHODS if evidence[label]["complete"]]
        if name=="star_refusal":
            refused=evidence["mathlab"]["records"]
            assert [(r["status"],r["reason"]) for r in refused[:2]]==[
                ("COMPLETE",None),("UNKNOWN","ball_types")]
            assert refused[2]["status"]=="NOT_ATTEMPTED"
        rows={label:[] for label in labels}
        for rep in range(3):
            order=labels[rep:]+labels[:rep]
            for label in order:
                rows[label].append(timed(METHODS[label],setup,trace,reference["rows"]))
        memory={label:timed(METHODS[label],setup,trace,reference["rows"],True)
                for label in labels}
        rss_rows={label:rss(label,name,reference["rows"]) for label in labels}
        summaries={}
        for label in labels:
            samples=sorted(t for row in rows[label] for t in row["update_ns"])
            summaries[label]={**summarize(rows[label],memory[label]),
                "update_p99_ns":samples[math.ceil(.99*len(samples))-1],
                "peak_rss_kib":rss_rows[label]["peak_rss_kib"]}
            for run in rows[label]+[memory[label]]:
                assert run["final_total"]==reference["final_total"]
                assert run["final_edge_count"]==len(reference["final_edges"])
            assert rss_rows[label]["final_total"]==reference["final_total"]
        result["cases"][name]=dict(setup=[encode(x) for x in setup],
            trace=[encode(x) for x in trace],reference_digest=reference["digest"],
            evidence=evidence,summary=summaries,raw_timing=rows,raw_memory=memory,
            raw_rss=rss_rows)
    return result


if __name__=="__main__":
    if len(sys.argv)==4 and sys.argv[1]=="--rss":
        rss_child(sys.argv[2],sys.argv[3])
    else:
        print(json.dumps(report(),sort_keys=True,indent=2))
