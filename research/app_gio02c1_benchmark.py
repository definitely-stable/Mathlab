"""Frozen 02B.5 and 02B.1 replay plus mixed-strategy K=6 boundary."""
import json
import platform

from app_gio02b1_benchmark import ExplicitCount, LocalCount, SIZES, summary
from app_gio02b1_benchmark import workload as disjoint_workload
from app_gio02b2_benchmark import Global, run
from app_gio02b3_benchmark import Sparse
from app_gio02b4_benchmark import cases as prior_cases
from app_gio02b4_neighborhoods import NeighborhoodCountDelta
from app_gio02b5_occupancy import OccupancyCountDelta
from app_gio02b5_benchmark import EXPECTED as PREVIOUS, SHARED
from app_gio02c1_adaptive import AdaptiveCountDelta

# Recomputed from original #919 and #926 artifact files.
EXPECTED={**PREVIOUS,
    "disjoint_dense_large":"597dceb7dc2314c4d2feaa2c82469cccfdf811064309e86304ede8f835e3e0fb",
    "disjoint_isolated_background":"6be23c218ff1554ccaa131ceb27757e9c0a7861d7d4321dcfd8c8baa6fa7e46d",
}
UNIT=((0,1),(0,2),(0,3),(0,1,2),(0,2,3),(0,1,3))


class Adapter:
    def __init__(self,cls,sizes):
        self.engine=cls(sizes)

    def apply(self,edits):
        r=self.engine.apply(edits)
        assert r.status=="COMPLETE",r
        return r.rows


class GlobalSix:
    def __init__(self):
        self.engine=Global()

    def apply(self,edits):
        return tuple(row for row in self.engine.apply(edits) if row.size==6)


def cases():
    for name,setup,trace,is_chain in prior_cases():
        yield name,setup,trace,SIZES,("explicit",ExplicitCount) if is_chain else ("component",Sparse)
    for name,setup,trace,_ in disjoint_workload():
        if name in ("dense_large","isolated_background"):
            yield "disjoint_"+name,setup,trace,SIZES,("disjoint",LocalCount)
    base=dict(enumerate(UNIT[:-1]))
    base.update({i:(100,) for i in range(10,16)})
    base.update({i:(200,201) if i<23 else (201,202) for i in range(20,26)})
    forward={i:tuple(c+1000 for c in g) for i,g in enumerate(UNIT)}
    trace=[{5:UNIT[-1],16:[100],26:[200,201]},
           forward,
           dict(enumerate(UNIT)),
           {5:None,16:None,26:None}]*3
    yield "mixed_k6",[base],trace,(6,),("sparse",lambda:Adapter(NeighborhoodCountDelta,(6,)))


def ledgers(setup,trace,sizes):
    a=OccupancyCountDelta(sizes)
    b=AdaptiveCountDelta(sizes)
    result={"setup":[],"update":[]}
    for phase,sequence in (("setup",setup),("update",trace)):
        for edits in sequence:
            x,y=a.apply(edits),b.apply(edits)
            assert x.status==y.status=="COMPLETE",(x,y)
            assert x.rows==y.rows
            assert all(getattr(x.work,k)==getattr(y.work,k) for k in SHARED)
            w=y.work
            assert w.direct_blocks+w.sparse_blocks+w.occupancy_blocks==(
                w.old_balls+w.new_balls+w.move_anchors)
            result[phase].append({"occupancy":vars(x.work),"adaptive":vars(y.work)})
    assert a.snapshot()==b.snapshot()
    return result


def report():
    result=dict(python=platform.python_version(),platform=platform.platform(),
                scope="matched exact COUNT rows; synthetic traces; traced bytes not RSS",
                cases={})
    chain_ledger=None
    for name,setup,trace,sizes,(alternative,cls) in cases():
        methods={"occupancy":lambda:Adapter(OccupancyCountDelta,sizes),
                 "adaptive":lambda:Adapter(AdaptiveCountDelta,sizes),
                 alternative:cls}
        labels=list(methods)
        warm={label:run(factory,setup,trace) for label,factory in methods.items()}
        reference=EXPECTED[name] if name in EXPECTED else run(GlobalSix,setup,trace)["digest"]
        assert all(r["digest"]==reference for r in warm.values())
        ledger=ledgers(setup,trace,sizes)
        if name.startswith("chain_"):
            if chain_ledger is None:
                chain_ledger=ledger["update"]
            else:
                assert ledger["update"]==chain_ledger
        if name=="mixed_k6":
            assert any(all(row["adaptive"][k]>0 for k in
                ("direct_blocks","sparse_blocks","occupancy_blocks"))
                for row in ledger["update"])
        if name.startswith("disjoint_"):
            assert all(row["adaptive"]["sparse_blocks"]==row["adaptive"]["occupancy_blocks"]==0
                       for phase in ledger.values() for row in phase)
        rows={label:[] for label in labels}
        for rep in range(3):
            for j in range(len(labels)):
                label=labels[(rep+j)%len(labels)]
                row=run(methods[label],setup,trace)
                assert row["digest"]==reference
                rows[label].append(row)
        memory={label:run(factory,setup,trace,True) for label,factory in methods.items()}
        assert all(r["digest"]==reference for r in memory.values())
        result["cases"][name]=dict(sizes=sizes,setup=setup,trace=trace,reference_digest=reference,
            summary={label:summary(rows[label],memory[label]) for label in labels},
            raw_timing=rows,raw_memory=memory,ledger=ledger)
    return result


if __name__=="__main__":
    print(json.dumps(report(),sort_keys=True,indent=2))
