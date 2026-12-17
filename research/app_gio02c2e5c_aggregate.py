"""Fail-closed aggregation of exact-head K6 qualification shards."""
import argparse
import hashlib
import json
import math
from pathlib import Path

from app_gio02c2e5c_benchmark import cases
from app_gio02c2c_benchmark import encode_owners
from app_gio02c2a_benchmark import row_digest,summarize
from app_gio02c2e5c_churn import K6BatchBudget

# Independent local preflight from 2026-12-16, before this CI repair.
# ZIP SHA256 5797399bc22a07660f89ad7f464b5ab4ba86f7adfa68fb51d8b06d5260565f8d.
# Each receipt contains every reference row, O/N/J diagnostics and
# the 13 expected event counts of all four specialized methods.
PREFLIGHT={
    "cycle_swap":"ab4635de90adaad31bda8a5a4e4a178368ab3dba3ad66d43989b3b3ab22ebff0",
    "disjoint_bridge":"b93ff6badaf4950163efe611545c0ef4270d3e572107aab18e5688141e4f1988",
    "isolated_background":"db833fc5de7b22d86ef4d57c77d780721732f5de2d4ae85108e0492e98e38885",
    "large_multiplicity":"c1abd139b74658e9b66a8e632d302ed03596b32f5b2b4efb5d1c274205972292",
    "mixed_strata":"261759cbcf75af37c0fbae4a6d73a3718f67cc637d0c31f013c1b25043bd2a63",
    "mixed_triangle":"69c600d2b3c4829f88b809daf29f1540f51a599cca785f23b9e4dd798886ece3",
    "negative_star":"567a7cd14bfbc8c3716c6eb8b7f5f95127f85dbca40337a9694ebde3b0fcbcdc",
    "positive_16_cells":"7e9fb8c91d533d8e448fc09f4a54391ca9b60acce4d38818c865355e79436b54",
    "positive_25_cells":"6bd34cb055f618769d5a45ea7cefa0625407eb91cd102ce3c122a3b156d6c715",
    "positive_36_cells":"b527600e45c944b9ec6ee0451f51f3661f8be3ed897a5213da7ede951914db0b",
    "same_capacity_churn":"bae4e558474eeed1258c6ad29fa45177944b733cbcb81738d8f997fcd8cbc47c",
}
SPECIAL=("gated","gated_smallest","mask","mask_smallest")
METHODS=SPECIAL+("generic",)
CAPS=vars(K6BatchBudget())


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":")).encode()).hexdigest()


def plain(value):
    return json.loads(json.dumps(value))


def validate_case(name,c,setup,trace):
    assert c["setup"]==plain([encode_owners(x) for x in setup]),name
    assert c["trace"]==plain([encode_owners(x) for x in trace]),name
    rows=c["reference_rows"]
    diags=c["reference_diagnostics"]
    n=len(setup)+len(trace)
    assert len(rows)==len(diags)==n and row_digest(rows)==c["reference_digest"],name
    assert set(c["evidence"])==set(METHODS),name
    completed=[]
    receipt=[dict(row=row,diagnostics=diag,work={}) for row,diag in zip(rows,diags)]
    state={}
    for edits in setup+trace:
        for i,g in edits.items():
            if g is None:
                state.pop(i,None)
            else:
                state[i]=g
    for method in METHODS:
        ev=c["evidence"][method]
        assert len(ev["records"])==n
        got=[]
        stopped=False
        for i,rec in enumerate(ev["records"]):
            phase="setup" if i<len(setup) else "update"
            assert rec["phase"]==phase
            assert rec["index"]==(i if phase=="setup" else i-len(setup))
            if stopped:
                assert rec["status"]=="NOT_ATTEMPTED" and rec["rows"] is None
                continue
            if rec["status"]=="UNKNOWN":
                # All specialized fixtures were independently predicted to
                # finish under unchanged caps; a refusal is a failed gate.
                assert method=="generic", (name,method,rec)
                assert rec["rows"] is None and rec["state_unchanged"]
                stopped=True
                continue
            assert rec["status"]=="COMPLETE" and rec["rows"]==rows[i]
            got.append(rows[i])
            if method in SPECIAL:
                w=rec["work"]
                assert all(w[k]==v for k,v in diags[i].items())
                assert all(type(w[k]) is int and 0<=w[k]<=cap for k,cap in CAPS.items())
                receipt[i]["work"][method]={k:w[k] for k in CAPS}
        assert ev["rows"]==got and ev["digest"]==row_digest(got)
        assert ev["complete"]==(not stopped)
        if not stopped:
            completed.append(method)
    assert digest(receipt)==PREFLIGHT[name],(name,"independent receipt mismatch",digest(receipt))
    for k in ("summary","raw_timing","raw_memory"):
        assert set(c[k])==set(completed), (name,k)
    expected_orders=[completed[i:]+completed[:i] for i in
                     (rep%len(completed) for rep in range(3))]
    assert c["timing_orders"]==expected_orders,name
    for method in completed:
        rr=c["raw_timing"][method]
        mm=c["raw_memory"][method]
        assert len(rr)==3
        for rep in rr+[mm]:
            assert len(rep["update_ns"])==len(trace)
            assert all(type(x) is int and x>=0 for x in rep["update_ns"])
            assert rep["final_total"]==rows[-1]["after"] and rep["final_edge_count"]==len(state)
        assert type(mm["peak_python_bytes"]) is int and mm["peak_python_bytes"]>=0
        samples=sorted(x for rep in rr for x in rep["update_ns"])
        summary={**summarize(rr,mm),"update_p99_ns":samples[math.ceil(.99*len(samples))-1]}
        assert summary==c["summary"][method], (name,method)
    return digest(receipt)


def combine(paths,head):
    expected={name:(setup,trace) for name,setup,trace in cases()}
    assert set(expected)==set(PREFLIGHT)
    out=dict(schema="exact-k6-churn-v1",head=head,python="see per-case runners",
             platform="see per-case runners",cases={},shards={})
    for path in paths:
        raw=Path(path).read_bytes()
        d=json.loads(raw)
        assert d["schema"]==out["schema"] and d["head"]==head,path
        assert len(d["cases"])==1,path
        name,c=next(iter(d["cases"].items()))
        assert name in expected and name not in out["cases"],(path,name)
        receipt=validate_case(name,c,*expected[name])
        out["cases"][name]=c
        out["shards"][name]=dict(sha256=hashlib.sha256(raw).hexdigest(),
            independent_receipt_sha256=receipt,python=d["python"],platform=d["platform"])
    assert set(out["cases"])==set(expected),set(expected)-set(out["cases"])
    assert sum(len(c["setup"])+len(c["trace"]) for c in out["cases"].values())==171
    return out


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--head",required=True)
    p.add_argument("paths",nargs="+")
    a=p.parse_args()
    print(json.dumps(combine(a.paths,a.head),sort_keys=True,indent=2))
