"""Matched lifetime A/B/C, frozen #914 exact replay, no timing gates."""
import gc
import hashlib
import json
import platform
import tracemalloc

from app_gio01_motif_delta import MotifDelta
from app_gio02a_canonical import CanonicalMotifDelta
from app_gio02a1_lifetime import LifetimeMotifDelta
from app_gio02a_benchmark import workload, run, summarize, BUDGET, compare

# Digests recomputed from original artifact 16519855465 (not copied logs).
# Each row: output digest, parent ledger digest, canonical ledger digest.
FROZEN = {
    "dense_shared_coordinate": (
        "180694e14cbc188fd5da984a4dac8131107dcb7e423d49fe5fb3ca66b6e803a8",
        "99acc06474b325871b3e852dac01198bc99d18539b48fc80d985b1f400e19667",
        "e4be0614ee1a93a8fed0f29c5be4ed1ba9aecfa6d8c83fec50249ba759d9d890"),
    "karate_topology": (
        "0cda48173fcb039b2adb68e16eccaef8f75c0ca879c011cb63de1d7479cc8922",
        "c2d0ac359fb2bb5e4b6dd2e8d8d93ff93f78ee25ed81203a1532117dbec5ee56",
        "9c2daab4a31d6cf3969f5592f826214ca0c8a660c5fd66a8ac2b632ea09e5564"),
    "overlapping_rank3": (
        "358f88a3be825197109c7d2dadc03cba1e5c1fe303e8d95f56fae62018d4e05e",
        "0dcd5d4fa482f02cfda1d0d9322c554c03cab8c389405cb12a15d1003755f868",
        "45dd27ce2f431dae53f167e0a7f671ed2ca83f77ffcfdcda76159842dc035ad4"),
    "sparse_cycle": (
        "85b3bc445d18b5029e654d3ffbbb4dab2b0e8a52e6c7bbe2bb6ad4d62922f1a4",
        "15cd7101bdd46c68167ee204477c513536883b1fbb99960fcca3216ccb464730",
        "554acc2d239477deb7c48434c14fa2ce24a2841f1f610c0061782d23ec193f4c"),
}


def ledger_digest(setup, update):
    return hashlib.sha256(json.dumps([setup, update],
                          separators=(",", ":")).encode()).hexdigest()


def check(name, i, row):
    output, parent, canonical = FROZEN[name]
    assert row["digest"] == output, (name, i, "output")
    assert ledger_digest(row["setup_ledger"], row["update_ledger"]) == (
        parent if i == 0 else canonical), (name, i, "ledger")


def phase_run(cls, sizes, setup, trace, cyclic_gc):
    # Separate instrumented measurement; never mix timings with tracing.
    enabled = gc.isenabled()
    gc.collect()
    if cyclic_gc:
        gc.enable()
    else:
        gc.disable()
    try:
        # Keep diagnostic bookkeeping outside most measurements; values are
        # whole-process traced Python bytes, not exact ownership attribution.
        rows = []
        signature = hashlib.sha256()
        tracemalloc.start()
        engine = cls(sizes)
        initial = tracemalloc.get_traced_memory()[0]
        for label, sequence in (("setup", setup), ("update", trace)):
            for step, edits in enumerate(sequence):
                before = tracemalloc.get_traced_memory()[0]
                tracemalloc.reset_peak()
                result = engine.apply(edits, BUDGET)
                with_result, peak = tracemalloc.get_traced_memory()
                assert result.status == "COMPLETE", result
                signature.update(repr((result.created, result.removed)).encode())
                ledger = (result.states, result.postings, result.hits)
                del result
                after_drop = tracemalloc.get_traced_memory()[0]
                rows.append(dict(phase=label, step=step, before=before,
                    peak=peak, peak_extra=max(0, peak-before),
                    with_result=with_result, after_drop=after_drop, ledger=ledger))
        # Explicit collection at trace boundary only, not inside the algorithm.
        pre_gc = tracemalloc.get_traced_memory()[0]
        collected = gc.collect()
        post_gc = tracemalloc.get_traced_memory()[0]
        tracemalloc.stop()
        owners, counts = engine.snapshot()
        signature.update(repr((sorted((i, sorted(s)) for i,s in owners.items()),
                               sorted(counts.items()))).encode())
        return dict(cyclic_gc=cyclic_gc, initial=initial, rows=rows,
                    pre_gc=pre_gc, post_gc=post_gc, collected=collected,
                    digest=signature.hexdigest(),
                    setup_ledger=[r["ledger"] for r in rows if r["phase"]=="setup"],
                    update_ledger=[r["ledger"] for r in rows if r["phase"]=="update"])
    finally:
        if tracemalloc.is_tracing():
            tracemalloc.stop()
        gc.collect()
        if enabled:
            gc.enable()
        else:
            gc.disable()


def summary_phase(row):
    return dict(setup_peak=max(r["peak"] for r in row["rows"] if r["phase"]=="setup"),
                update_peak=max(r["peak"] for r in row["rows"] if r["phase"]=="update"),
                max_apply_extra=max(r["peak_extra"] for r in row["rows"]),
                retained_pre_gc=row["pre_gc"], retained_post_gc=row["post_gc"],
                collected=row["collected"])


def report():
    classes = (MotifDelta, CanonicalMotifDelta, LifetimeMotifDelta)
    labels = ("parent", "canonical", "lifetime")
    result = dict(python=platform.python_version(), platform=platform.platform(),
                  scope="diagnostic; traced Python allocations, not RSS",
                  budget=vars(BUDGET), cases={})
    for name, sizes, setup, trace in workload():
        warm = [run(cls, sizes, setup, trace) for cls in classes]
        rows = [[], [], []]
        for round_id in range(3):
            for i in ((round_id+j)%3 for j in range(3)):
                rows[i].append(run(classes[i], sizes, setup, trace))
        memory = [run(cls, sizes, setup, trace, True) for cls in classes]
        phases = [[phase_run(cls, sizes, setup, trace, g) for g in (True,False)]
                  for cls in classes]
        for i in range(3):
            for row in [warm[i], *rows[i], memory[i], *phases[i]]:
                check(name, i, row)
        compare(warm[0], warm[1])
        compare(warm[0], warm[2])
        result["cases"][name] = dict(
            summaries={label: summarize(rows[i], memory[i]) for i,label in enumerate(labels)},
            phase_summary={label: {"gc_on": summary_phase(phases[i][0]),
                                   "gc_off": summary_phase(phases[i][1])}
                           for i,label in enumerate(labels)},
            raw_timing=rows, raw_memory=memory, raw_phases=phases,
            sizes=sizes, setup=setup, trace=trace)
    return result


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
