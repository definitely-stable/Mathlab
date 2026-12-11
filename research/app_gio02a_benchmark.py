"""Same-output diagnostic; no timing threshold or production claim."""
import gc
import hashlib
import json
import math
import platform
import statistics
import time
import tracemalloc

from app_gio01_motif_delta import Budget, MotifDelta
from app_gio02a_canonical import CanonicalMotifDelta

# Unweighted Zachary Karate Club edge data, NetworkX 3.6.1 convention.
# https://networkx.org/documentation/stable/reference/generated/networkx.generators.social.karate_club_graph.html
# Observed topology, synthetic update trace; no measured production traffic.
KARATE = """0-1 0-2 0-3 0-4 0-5 0-6 0-7 0-8 0-10 0-11 0-12 0-13 0-17
0-19 0-21 0-31 1-2 1-3 1-7 1-13 1-17 1-19 1-21 1-30 2-3 2-7
2-8 2-9 2-13 2-27 2-28 2-32 3-7 3-12 3-13 4-6 4-10 5-6 5-10
5-16 6-16 8-30 8-32 8-33 9-33 13-33 14-32 14-33 15-32 15-33
18-32 18-33 19-33 20-32 20-33 22-32 22-33 23-25 23-27 23-29
23-32 23-33 24-25 24-27 24-31 25-31 26-29 26-33 27-33 28-31
28-33 29-32 29-33 30-32 30-33 31-32 31-33 32-33"""
BUDGET = Budget(states=2_000_000, postings=20_000_000, hits=1_000_000)


def workload():
    edges = [tuple(map(int, item.split("-"))) for item in KARATE.split()]
    assert len(edges) == len(set(edges)) == 78
    assert len({v for e in edges for v in e}) == 34
    specs = [
        ("sparse_cycle", (4, 6), [(i, (i+1)%128) for i in range(128)],
         [0, 17, 33, 63, 91, 127]),
        ("dense_shared_coordinate", (4, 6), [(0,)]*11,
         [0, 2, 4, 6, 8, 10]),
        ("overlapping_rank3", (4, 6),
         [(i, (i+1)%20, (i+3)%20) for i in range(20)],
         [0, 3, 6, 9, 12, 15]),
        ("karate_topology", (3, 4), edges, [0, 15, 24, 42, 59, 77]),
    ]
    for name, sizes, supports, selected in specs:
        setup = [{i: supports[i] for i in range(start, min(start+16, len(supports)))}
                 for start in range(0, len(supports), 16)]
        trace = []
        for i in selected:
            trace.extend(({i: None}, {i: supports[i]}))
        # One simultaneous move/restore; the two owners keep original IDs.
        i, j = selected[:2]
        trace.extend(({i: supports[j], j: supports[i]},
                      {i: supports[i], j: supports[j]}))
        yield name, sizes, setup, trace


def run(cls, sizes, setup, trace, memory=False):
    gc.collect()
    if memory:
        tracemalloc.start()
    try:
        start = time.perf_counter_ns()
        engine = cls(sizes)
        setup_ledger = []
        update_ledger = []
        signature = hashlib.sha256()
        for edits in setup:
            result = engine.apply(edits, BUDGET)
            assert result.status == "COMPLETE", result
            setup_ledger.append((result.states, result.postings, result.hits))
            signature.update(repr((result.created, result.removed)).encode())
        setup_ns = time.perf_counter_ns()-start
        durations = []
        for edits in trace:
            start = time.perf_counter_ns()
            result = engine.apply(edits, BUDGET)
            durations.append(time.perf_counter_ns()-start)
            assert result.status == "COMPLETE", result
            update_ledger.append((result.states, result.postings, result.hits))
            signature.update(repr((result.created, result.removed)).encode())
        # Snapshot outside timing and measured memory; digest final counts.
        peak = tracemalloc.get_traced_memory()[1] if memory else None
    finally:
        if memory:
            tracemalloc.stop()
    owners, counts = engine.snapshot()
    signature.update(repr((sorted((i, sorted(s)) for i,s in owners.items()),
                           sorted(counts.items()))).encode())
    return dict(setup_ns=setup_ns, update_ns=durations, peak_python_bytes=peak,
                setup_ledger=setup_ledger, update_ledger=update_ledger,
                digest=signature.hexdigest(), counts=counts)


def compare(a, b):
    assert (a["digest"], a["counts"]) == (b["digest"], b["counts"])
    for phase in ("setup_ledger", "update_ledger"):
        assert len(a[phase]) == len(b[phase])
        for (s,p,h), (s2,p2,h2) in zip(a[phase], b[phase]):
            assert (s,h) == (s2,h2) and p2 <= p


def summarize(rows, memory):
    samples = sorted(t for row in rows for t in row["update_ns"])
    first = rows[0]
    return dict(setup_median_ns=int(statistics.median(r["setup_ns"] for r in rows)),
                update_p50_ns=int(statistics.median(samples)),
                update_p95_ns=samples[math.ceil(.95*len(samples))-1],
                update_samples=len(samples),
                setup_postings=sum(r[1] for r in first["setup_ledger"]),
                update_postings=sum(r[1] for r in first["update_ledger"]),
                update_states=sum(r[0] for r in first["update_ledger"]),
                peak_python_bytes=memory["peak_python_bytes"])


def report():
    result = dict(python=platform.python_version(), platform=platform.platform(),
                  scope="diagnostic, synthetic updates; peak traced allocations not RSS",
                  budget=vars(BUDGET), cases={})
    classes = (MotifDelta, CanonicalMotifDelta)
    for name, sizes, setup, trace in workload():
        warm = [run(cls, sizes, setup, trace) for cls in classes]
        compare(*warm)
        rows = [[], []]
        for round_id in range(3):
            order = (0,1) if round_id%2 == 0 else (1,0)
            for i in order:
                rows[i].append(run(classes[i], sizes, setup, trace))
            compare(rows[0][-1], rows[1][-1])
        memory = [run(cls, sizes, setup, trace, True) for cls in classes]
        compare(*memory)
        for i in range(2):
            for row in rows[i] + [memory[i]]:
                assert row["digest"] == warm[i]["digest"]
                for key in ("setup_ledger", "update_ledger"):
                    assert row[key] == warm[i][key]
        result["cases"][name] = dict(sizes=sizes, setup=setup, trace=trace,
            parent=summarize(rows[0], memory[0]),
            canonical=summarize(rows[1], memory[1]),
            raw_parent=rows[0], raw_canonical=rows[1], raw_memory=memory)
    return result


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
