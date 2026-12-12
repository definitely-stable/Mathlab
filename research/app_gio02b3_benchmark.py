"""Frozen 02B.2 replay plus dense transition-cell stress; same count rows."""
import hashlib
import json
import platform

from app_gio02b2_components import ComponentCountDelta
from app_gio02b2_benchmark import workload, run, Global, Local, SIZES, summary
from app_gio02b3_sparse_vectors import SparseComponentCountDelta

# Independently read original artifact 16608926658, verified ZIP SHA256
# 53c5c2890292f965d29029a40b321cb0ab32e88d2413e5fe9630144782a865bb.
FROZEN = {
    "four_type_chain": (
        "5f126e141e9c736f194d157823bab3128d7c906dbf2044fc683779b593bd7777",
        "5e548f51ef5a95070e11c61bdf5cb86d88b6252246a2ec3ee3e0103b9115d468"),
    "isolated_background": (
        "ca42e418f729308f07b1fe4dcb5be5bd717b494977f2e827d4529c028967d373",
        "05660ae88a0946aea296a687455dff8689778225c1e286ee561c59c91211b6be"),
    "two_type_dense": (
        "3cb938d5937cf2f12aa886d71c4ad9dd61225f59c49c264bf7b981495e801125",
        "05660ae88a0946aea296a687455dff8689778225c1e286ee561c59c91211b6be"),
    "two_type_small": (
        "2129cd7a95f9f3ef94e24700979a80cdd2c07e498529ff1a96282c2281f34fd3",
        "05660ae88a0946aea296a687455dff8689778225c1e286ee561c59c91211b6be"),
}


class Sparse:
    def __init__(self):
        self.engine=SparseComponentCountDelta(SIZES,max_types=4)

    def apply(self,edits):
        r=self.engine.apply(edits)
        assert r.status=="COMPLETE",r
        return r.rows


def cases():
    for name,setup,trace,_ in workload():
        yield name,setup,trace
    # All 16 possible old/new type cells have one retained owner;
    # only 4 diagonal cells are unchanged. Restore exact initial state.
    base={i:(i//4,i//4+1) for i in range(16)}
    forward={i:(i%4,i%4+1) for i in range(16)}
    yield "sixteen_transition_cells",[base],[forward,base]*2


def ledger_digest(rows):
    return hashlib.sha256(json.dumps(rows,sort_keys=True,
                          separators=(",",":")).encode()).hexdigest()


def ledgers(setup,trace):
    a=ComponentCountDelta(SIZES,max_types=4)
    b=SparseComponentCountDelta(SIZES,max_types=4)
    result={"setup":[],"update":[]}
    for phase,sequence in (("setup",setup),("update",trace)):
        for edits in sequence:
            x,y=a.apply(edits),b.apply(edits)
            assert x.status==y.status=="COMPLETE",(x,y)
            assert x.rows==y.rows
            assert a.counts()==b.counts()
            assert x.work.postings==y.work.postings
            assert x.work.transition_pairs==y.work.transition_pairs
            assert y.work.vectors<=x.work.vectors
            assert y.work.branches<=max(SIZES)*y.work.vectors
            result[phase].append({"parent":vars(x.work),"sparse":vars(y.work)})
    assert a.snapshot()==b.snapshot()
    return result


def report():
    result=dict(python=platform.python_version(),platform=platform.platform(),
                scope="same count rows on legal synthetic traces; traced bytes not RSS",
                cases={})
    methods={"parent":Local,"sparse":Sparse}
    labels=list(methods)
    for name,setup,trace in cases():
        warm={label:run(cls,setup,trace) for label,cls in methods.items()}
        reference=warm["parent"]["digest"]
        assert warm["sparse"]["digest"]==reference
        ledger=ledgers(setup,trace)
        if name in FROZEN:
            assert reference==FROZEN[name][0]
            assert ledger_digest([x["parent"] for x in ledger["update"]])==FROZEN[name][1]
        else:
            assert run(Global,setup,trace)["digest"]==reference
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
