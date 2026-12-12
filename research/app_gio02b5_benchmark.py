"""Frozen 02B.4 replay; compare all three same-output strategies per trace."""
import json
import platform

from app_gio02b1_benchmark import ExplicitCount, SIZES, summary
from app_gio02b2_benchmark import run
from app_gio02b3_benchmark import Sparse
from app_gio02b4_benchmark import cases, Neighborhood, FROZEN
from app_gio02b4_neighborhoods import NeighborhoodCountDelta
from app_gio02b5_occupancy import OccupancyCountDelta

# Verified original #924 artifact 16610228405 sequence digests.
EXPECTED={**FROZEN,
    "chain_32":"9c8efa7e9cd8bf27bddbba8c6a1d59eac2b4d9894c64b5768322aab45260dc0f",
    "chain_160":"d5d69cfbbc6e0b6599d99fed976eb13797d40e8052253cd28b20e34871d87fad",
}
SHARED=("changed","old_balls","new_balls","move_anchors",
        "peak_ball","postings","types","probes")


class Occupancy:
    def __init__(self):
        self.engine=OccupancyCountDelta(SIZES)

    def apply(self,edits):
        r=self.engine.apply(edits)
        assert r.status=="COMPLETE",r
        return r.rows


def ledgers(setup,trace):
    a=NeighborhoodCountDelta(SIZES)
    b=OccupancyCountDelta(SIZES)
    result={"setup":[],"update":[]}
    for phase,sequence in (("setup",setup),("update",trace)):
        for edits in sequence:
            x,y=a.apply(edits),b.apply(edits)
            assert x.status==y.status=="COMPLETE",(x,y)
            assert x.rows==y.rows
            assert all(getattr(x.work,k)==getattr(y.work,k) for k in SHARED)
            assert y.work.vectors==0
            assert y.work.branches<=y.work.occupancies
            result[phase].append({"parent":vars(x.work),"occupancy":vars(y.work)})
    assert a.snapshot()==b.snapshot()
    return result


def report():
    result=dict(python=platform.python_version(),platform=platform.platform(),
                scope="matched count rows on frozen legal traces; traced bytes not RSS",
                cases={})
    chain_ledger=None
    for name,setup,trace,is_chain in cases():
        methods={"parent":Neighborhood,"occupancy":Occupancy,
                 "explicit" if is_chain else "component":
                     ExplicitCount if is_chain else Sparse}
        labels=list(methods)
        reference=EXPECTED[name]
        warm={label:run(cls,setup,trace) for label,cls in methods.items()}
        assert all(r["digest"]==reference for r in warm.values())
        ledger=ledgers(setup,trace)
        if is_chain:
            if chain_ledger is None:
                chain_ledger=ledger["update"]
            else:
                assert ledger["update"]==chain_ledger
        rows={label:[] for label in labels}
        for rep in range(3):
            for j in range(len(labels)):
                label=labels[(rep+j)%len(labels)]
                row=run(methods[label],setup,trace)
                assert row["digest"]==reference
                rows[label].append(row)
        memory={label:run(cls,setup,trace,True) for label,cls in methods.items()}
        assert all(r["digest"]==reference for r in memory.values())
        result["cases"][name]=dict(setup=setup,trace=trace,reference_digest=reference,
            summary={label:summary(rows[label],memory[label]) for label in labels},
            raw_timing=rows,raw_memory=memory,ledger=ledger)
    return result


if __name__=="__main__":
    print(json.dumps(report(),sort_keys=True,indent=2))
