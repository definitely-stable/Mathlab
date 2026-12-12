"""Matched storage/dispatch/early-path ablations on frozen and transition traces."""
import hashlib
import json
import platform

from app_gio02b1_benchmark import summary
from app_gio02b2_benchmark import Global, run
from app_gio02b5_occupancy import OccupancyCountDelta
from app_gio02c1_adaptive import AdaptiveCountDelta
from app_gio02c1_benchmark import cases as previous_cases, Adapter, EXPECTED
from app_gio02c1a_compact import (CompactAdaptiveCountDelta, DirectOnlyCountDelta,
    CompactDirectCountDelta, CompactEarlyCountDelta)

# Original #927 artifact 16611353153, exact setup and update work hashes.
WORK_HASH={
    "chain_160":"2a2bdc625d130292eea91c2058afaf9f9bdb5c11f3ab25963c88d82d05d2eed3",
    "chain_32":"dcc52ab3b4e160d33a363364a157d3d12915ed9992bdced023ac94ecc8e49386",
    "disjoint_dense_large":"2e8c9ed7db675e3691987f69188e8b17731ffbaefbfc603e25a3ce1be45979fa",
    "disjoint_isolated_background":"a274712a203912919cc318d89dfc9b2f0ca3f3c6542e7e95260555f1450d654a",
    "four_type_chain":"cc542fb85b4c3a908aa7af98a23600f6c34892194b2708d4e732a549d7603f4f",
    "isolated_background":"be5c72a7cae803b44deeaab4007b1c2a0787e317949a19e479dedeb85eeda3d9",
    "mixed_k6":"dff9a87b09d5cccc0314d314c73402677b19f4b1eef09cf2ff96781ce0c0c56c",
    "sixteen_transition_cells":"296e25b0866098c1249544ee2e3c18b54e1a20cbac72c11df91c0dfc518212a8",
    "two_type_dense":"b11da057d0b1c32e263afc61f7e796ac72bcd958e5802c681f764e05a43d25c8",
    "two_type_small":"812acc7c22b5ec1dc71749848ead2180a21ded3f6f59f11ef3c268aff8a7317f",
}
OUTPUT={**EXPECTED,
    "mixed_k6":"0a24a98ba3cda67cd5b5f899a9f67433aa506fdc73b71cdabb4c600816f5236d"}
SHARED=("changed","old_balls","new_balls","move_anchors","peak_ball",
        "types","probes","postings")
VARIANTS={"adaptive":AdaptiveCountDelta,
          "compact_adaptive":CompactAdaptiveCountDelta,
          "direct":DirectOnlyCountDelta,
          "compact_direct":CompactDirectCountDelta,
          "compact_early":CompactEarlyCountDelta}


def cases():
    yield from previous_cases()
    # Repeated singleton -> 2 -> 3 -> 2 -> singleton transitions;
    # all states legal. Relabel and reuse in the same batch.
    setup=[{0:[0,1],1:[0,1],2:[4,5],3:[4,5]}]
    trace=[{10:[1,2]}, {11:[1,3]}, {10:None}, {11:None},
           {0:None,1:[0,4]}, {1:[0,1],0:[0,1]}]*3
    yield "posting_churn",setup,trace,(2,4,6),("global",Global)


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,
                          separators=(",",":")).encode()).hexdigest()


def ledgers(setup,trace,sizes):
    engines={label:cls(sizes) for label,cls in VARIANTS.items()}
    result={"setup":[],"update":[]}
    for phase,sequence in (("setup",setup),("update",trace)):
        for edits in sequence:
            rows={label:e.apply(edits) for label,e in engines.items()}
            a=rows["adaptive"]
            assert a.status=="COMPLETE"
            for label,r in rows.items():
                assert r.status=="COMPLETE" and r.rows==a.rows,(label,r,a)
                assert all(getattr(r.work,k)==getattr(a.work,k) for k in SHARED)
            assert rows["compact_adaptive"]==a
            assert rows["compact_direct"]==rows["direct"]
            result[phase].append({label:vars(r.work) for label,r in rows.items()})
    baseline=engines["adaptive"]
    posts={c:frozenset(v) for c,v in baseline._coords.items()}
    for label,e in engines.items():
        assert e.snapshot()==baseline.snapshot()
        assert {c:frozenset(e._posting_members(c)) for c in e._coords}==posts
        if hasattr(e,"posting_snapshot"):
            assert sum(isinstance(v,set) for v in e._coords.values())==sum(
                len(v)>1 for v in posts.values())
    shape=dict(coordinates=len(posts),memberships=sum(map(len,posts.values())),
               singleton=sum(len(v)==1 for v in posts.values()),
               multiple=sum(len(v)>1 for v in posts.values()))
    return result,shape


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
        reference=OUTPUT[name] if name in OUTPUT else warm["global"]["digest"]
        assert all(r["digest"]==reference for r in warm.values())
        ledger,shape=ledgers(setup,trace,sizes)
        if name in WORK_HASH:
            assert digest({phase:[row["adaptive"] for row in ledger[phase]]
                           for phase in ("setup","update")})==WORK_HASH[name]
        if name.startswith("chain_"):
            if chain is None:
                chain=ledger["update"]
            else:
                assert ledger["update"]==chain
        rows={label:[] for label in labels}
        # Three rotated and reversed runs; all methods on all cases.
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
            for label in labels},raw_timing=rows,raw_memory=memory,
            ledger=ledger,posting_shape=shape)
    return result


if __name__=="__main__":
    print(json.dumps(report(),sort_keys=True,indent=2))
