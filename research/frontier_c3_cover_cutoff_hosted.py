"""Frozen #904 receipt checks and controlled same-runner replay benchmark."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from statistics import median
from time import perf_counter_ns
import json
import platform

from frontier_c3_structural_delta_hosted import hosted1344
from frontier_c3_sharded_delta_hosted import full_anchor
from frontier_c3_compressed_index import geometry_text
from frontier_c3_cover_cutoff import compile_native, replay, compare_cutoff
from frontier_c3_structural_delta import identity as original_identity
from frontier_c3_weighted_shards_hosted import plain

CERT=Path(__file__).resolve().parents[1]/"docs/research/catalog/frontier-2026-c3-cover-cutoff-baseline.json"
MODES=("parent","star","cutoff")


def step_digest(steps):
    return sha256(json.dumps(steps,sort_keys=True,separators=(",",":")).encode()).hexdigest()


def experiment(work,repeats=3):
    if type(repeats) is not int or repeats!=3:
        raise ValueError("fixed three-round protocol")
    c=json.loads(CERT.read_text(encoding="utf-8"))
    g,A,I,frozen,receipt=hosted1344()
    geo=geometry_text(g,range(len(I)))
    if (original_identity(geo,I,len(A),g["aP"])!=c["identity"]
            or receipt["assignment_sha256"]!=c["identity"]["assignment_sha256"]):
        raise ArithmeticError("foreign frozen structural baseline")
    anchor,raw=full_anchor(g,A,frozen,work=work)
    exe=compile_native(work)
    outputs={}
    samples={m:[] for m in MODES}
    def run(mode):
        start=perf_counter_ns()
        z=replay(exe,geo,I,len(A),g["aP"],anchor=anchor,mode=mode)
        elapsed=perf_counter_ns()-start
        if z["status"]!="COMPLETE":
            raise ArithmeticError(f"incomplete {mode}: {z['status']} {z['reason']}")
        if mode in ("parent","star"):
            if z["ledger"]!=c[mode]["ledger"] or step_digest(z["steps"])!=c[mode]["steps_sha256"]:
                raise ArithmeticError("frozen #904 baseline changed")
        if mode in outputs and z!=outputs[mode]:
            raise ArithmeticError("repeated exact receipt changed")
        outputs[mode]=z
        return elapsed
    # Compile and full anchor excluded; native process startup/index setup
    # and Python validation included. One untimed warmup per mode.
    warmup={m:run(m) for m in MODES}
    q=compare_cutoff(*(outputs[m] for m in MODES))
    order=[]
    for i in range(repeats):
        round_order=MODES[i:]+MODES[:i];order.append(round_order)
        for m in round_order:
            samples[m].append(run(m))
        compare_cutoff(*(outputs[m] for m in MODES))
    q.update(indices=I,anchor=anchor,anchor_receipts=raw,baseline=c,
             qualification="CONDITIONAL_STRUCTURAL_EXACT",
             timing_scope="SAME_RUNNER_SERIAL_ROTATED_END_TO_END_REPLAY",
             warmup_ns=warmup,round_order=order,samples_ns=samples,
             timing={m:dict(median_ns=int(median(v)),min_ns=min(v),max_ns=max(v))
                     for m,v in samples.items()},
             runner=dict(machine=platform.machine(),system=platform.platform(),
                         python=platform.python_version()))
    return q


if __name__=="__main__":
    with TemporaryDirectory() as work:
        print(json.dumps(experiment(work),sort_keys=True))
