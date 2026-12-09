"""Replay exactly the audited W38-1280 -> W38-1344 assignment, no growth claim."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from time import perf_counter_ns

from frontier_c3_sharded_delta_hosted import hosted1280, full_anchor
from frontier_c3_sharded_delta import identity as delta_identity, schedule as delta_schedule
from frontier_c3_compressed_index import geometry_text
from frontier_c3_structural_delta import compile_native, replay, compare, counts
from frontier_c3_weighted_shards_hosted import plain

CERT=Path(__file__).resolve().parents[1]/"docs/research/catalog/frontier-2026-c3-w38-1344-receipt.json"


def hosted1344():
    c=json.loads(CERT.read_text(encoding="utf-8"))
    g,A,frozen=hosted1280()
    I=A+tuple(c["suffix_palette_indices"])
    ident=delta_identity(geometry_text(g,range(len(I))),I,len(A),5)
    if (c["scope"]!="FIRST_ORIGINAL_FLAGS_ONLY" or c["anchor_length"]!=1280
            or c["prefix_length"]!=1344 or len(I)!=1344
            or c["sum_counts"]!=list(counts(1344))
            or c["source_sha256"]!=ident["source_sha256"]
            or c["assignment_sha256"]!=ident["assignment_sha256"]
            or c["anchor_source_sha256"]!=ident["anchor_source_sha256"]
            or c["anchor_assignment_sha256"]!=ident["anchor_assignment_sha256"]
            or c["delta_native_source_sha256"]!=ident["native_source_sha256"]):
        raise ArithmeticError("invalid original delta receipt")
    return g,A,I,frozen,c


def experiment(work):
    g,A,I,frozen,c=hosted1344()
    geo=geometry_text(g,range(len(I)))
    p=delta_schedule(geo,I,len(A))
    if (p["status"]!="PLAN_FEASIBLE" or plain(p["total"])!=c["coverage"]
            or plain(p["ranges"])!=c["ranges"]
            or p["max_delta_bucket"]!=c["max_delta_bucket"]
            or p["optimal_max_work"]!=c["optimal_max_work"]):
        raise ArithmeticError("original delta count ledger mismatch")
    # Actual full requalification of the old 1280, not a hash-only assertion.
    anchor,receipts=full_anchor(g,A,frozen,work=work)
    exe=compile_native(work)
    outputs={};elapsed={}
    for mode in ("parent","star"):
        t=perf_counter_ns()
        outputs[mode]=replay(exe,geo,I,len(A),g["aP"],anchor=anchor,mode=mode)
        elapsed[mode]=perf_counter_ns()-t
        if outputs[mode]["status"]!="COMPLETE":
            return dict(status="INCOMPLETE",mode=mode,outputs=outputs,
                        indices=I,anchor=anchor,anchor_receipts=receipts,
                        original_receipt=c,elapsed_ns_diagnostic=elapsed)
    z=compare(outputs["parent"],outputs["star"])
    if z["checked"]!=tuple(c["sum_counts"]):
        raise ArithmeticError("structural versus original delta coverage mismatch")
    z.update(qualification="CONDITIONAL_STRUCTURAL_EXACT",
             indices=I,anchor=anchor,anchor_receipts=receipts,
             original_receipt=c,elapsed_ns_diagnostic=elapsed,
             timing_scope="SINGLE_SEQUENTIAL_REPLAY_DIAGNOSTIC_NOT_BENCHMARK")
    return z


if __name__=="__main__":
    with TemporaryDirectory() as work:
        print(json.dumps(experiment(work),sort_keys=True))
