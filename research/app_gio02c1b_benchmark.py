"""Frozen 02C.1a replay; same-storage 2x2 policy ablation and lazy discovery."""
import json
import platform

from app_gio02b1_benchmark import summary
from app_gio02b2_benchmark import run
from app_gio02b5_occupancy import OccupancyCountDelta
from app_gio02c1_benchmark import Adapter, GlobalSix, UNIT
from app_gio02c1a_benchmark import cases as previous_cases, digest, WORK_HASH, OUTPUT
from app_gio02c1a_compact import CompactAdaptiveCountDelta
from app_gio02c1b_fused import (CompactFusedCountDelta,NoSparseCountDelta,
    NoZeroCountDelta,NeitherCountDelta,LazyFusedCountDelta)

EXPECTED={**OUTPUT,
    "posting_churn":"1b6f2f44ed722c7596fa482db2fd74e71d19c321a389f8f736a157c2b3f3befa"}
LEDGER_HASH={**WORK_HASH,
    "posting_churn":"70f0f8b42a46ce787bd137d155c23e49425b2efbc8d5fc0b747681a7b43ea8f6"}
SHARED=("changed","old_balls","new_balls","move_anchors","peak_ball",
        "types","probes","postings")
SAME_KERNEL=("direct_blocks","sparse_blocks","occupancy_blocks","vectors",
             "branches","occupancies","incidences","convolutions")
VARIANTS={"compact_adaptive":CompactAdaptiveCountDelta,
          "fused":CompactFusedCountDelta,"no_sparse":NoSparseCountDelta,
          "no_zero":NoZeroCountDelta,"neither":NeitherCountDelta,
          "lazy":LazyFusedCountDelta}


def cases():
    yield from previous_cases()
    # Independent held-out boundary: cross K=6 total capacity both
    # directions in a unit clique and a non-unit overlapping block.
    base={i:g for i,g in enumerate(UNIT[:3])}
    base.update({10:[100,101],11:[100,101],12:[101,102]})
    trace=[{3:UNIT[3],13:[101,102]},
           {4:UNIT[4],14:[100,101]},
           {5:UNIT[5],15:[101,102]},
           {5:None,15:None},
           {4:None,14:None},
           {3:None,13:None}]*3
    yield "policy_boundary_k6",[base],trace,(6,),("global",GlobalSix)


def ledgers(setup,trace,sizes):
    engines={label:cls(sizes) for label,cls in VARIANTS.items()}
    result={"setup":[],"update":[]}
    for phase,sequence in (("setup",setup),("update",trace)):
        for edits in sequence:
            rows={label:e.apply(edits) for label,e in engines.items()}
            a=rows["compact_adaptive"]
            assert a.status=="COMPLETE"
            for label,r in rows.items():
                assert r.status=="COMPLETE" and r.rows==a.rows,(label,r,a)
                assert all(getattr(r.work,k)==getattr(a.work,k) for k in SHARED)
                if label in ("fused","lazy"):
                    assert all(getattr(r.work,k)==getattr(a.work,k) for k in SAME_KERNEL)
                if label in ("no_sparse","neither"):
                    assert r.work.sparse_blocks==r.work.vectors==0
                w=r.work
                assert w.direct_blocks+w.sparse_blocks+w.occupancy_blocks==(
                    w.old_balls+w.new_balls+w.move_anchors)
            assert rows["fused"]==rows["lazy"]
            result[phase].append({label:vars(r.work) for label,r in rows.items()})
    baseline=engines["compact_adaptive"]
    for e in engines.values():
        assert e.snapshot()==baseline.snapshot()
        assert e.posting_snapshot()==baseline.posting_snapshot()
    return result


def report():
    result=dict(python=platform.python_version(),platform=platform.platform(),
                scope="exact COUNT rows; synthetic traces; traced bytes not RSS",
                cases={})
    chain=None
    for name,setup,trace,sizes,(alternative,cls) in cases():
        methods={label:(lambda klass=klass:Adapter(klass,sizes))
                 for label,klass in VARIANTS.items()}
        methods["occupancy"]=lambda:Adapter(OccupancyCountDelta,sizes)
        methods[alternative]=cls
        labels=list(methods)
        warm={label:run(factory,setup,trace) for label,factory in methods.items()}
        reference=EXPECTED[name] if name in EXPECTED else warm["global"]["digest"]
        assert all(r["digest"]==reference for r in warm.values())
        ledger=ledgers(setup,trace,sizes)
        if name in LEDGER_HASH:
            assert digest({phase:[row["compact_adaptive"] for row in ledger[phase]]
                           for phase in ("setup","update")})==LEDGER_HASH[name]
        if name.startswith("chain_"):
            if chain is None:
                chain=ledger["update"]
            else:
                assert ledger["update"]==chain
        if name=="policy_boundary_k6":
            assert any(row["fused"]["sparse_blocks"] for row in ledger["update"])
            assert any(row["fused"]["direct_blocks"]!=row["no_zero"]["direct_blocks"]
                       for row in ledger["update"])
        rows={label:[] for label in labels}
        for rep in range(3):
            order=labels[rep:]+labels[:rep]
            if rep%2:
                order.reverse()
            for label in order:
                row=run(methods[label],setup,trace)
                assert row["digest"]==reference
                rows[label].append(row)
        memory={label:run(factory,setup,trace,True) for label,factory in methods.items()}
        assert all(r["digest"]==reference for r in memory.values())
        result["cases"][name]=dict(sizes=sizes,setup=setup,trace=trace,
            reference_digest=reference,summary={label:summary(rows[label],memory[label])
            for label in labels},raw_timing=rows,raw_memory=memory,ledger=ledger)
    return result


if __name__=="__main__":
    print(json.dumps(report(),sort_keys=True,indent=2))
