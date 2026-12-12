"""Frozen 02B.3 replay plus long-chain locality against explicit identity counts."""
import json
import platform

from app_gio02b1_benchmark import ExplicitCount, SIZES, summary
from app_gio02b2_benchmark import run
from app_gio02b3_benchmark import cases as previous_cases, Sparse
from app_gio02b4_neighborhoods import NeighborhoodCountDelta

# Recomputed/read from original #923 ZIP artifact 16608974413.
FROZEN = {
    "four_type_chain":"5f126e141e9c736f194d157823bab3128d7c906dbf2044fc683779b593bd7777",
    "isolated_background":"ca42e418f729308f07b1fe4dcb5be5bd717b494977f2e827d4529c028967d373",
    "sixteen_transition_cells":"30ec6a9b6429b8a3fe34ce5a9354352fee46068d95c60b85dd14bbad345e0938",
    "two_type_dense":"3cb938d5937cf2f12aa886d71c4ad9dd61225f59c49c264bf7b981495e801125",
    "two_type_small":"2129cd7a95f9f3ef94e24700979a80cdd2c07e498529ff1a96282c2281f34fd3",
}


class Neighborhood:
    def __init__(self):
        self.engine=NeighborhoodCountDelta(SIZES)

    def apply(self,edits):
        r=self.engine.apply(edits)
        assert r.status=="COMPLETE",r
        return r.rows


def cases():
    for name,setup,trace in previous_cases():
        yield name,setup,trace,False
    trace=[{100000:[15,16],100001:[17,18]},
           {100000:[16,17],100001:[18,19]},
           {100000:[24,25],100001:[26,27]},
           {100000:None,100001:None}]*2
    for n in (32,160):
        setup=[{i:[i,i+1] for i in range(start,min(n,start+16))}
               for start in range(0,n,16)]
        yield "chain_"+str(n),setup,trace,True


def ledger(setup,trace):
    e=NeighborhoodCountDelta(SIZES)
    result={"setup":[],"update":[]}
    for phase,sequence in (("setup",setup),("update",trace)):
        for edits in sequence:
            r=e.apply(edits)
            assert r.status=="COMPLETE",r
            w=r.work
            assert w.types<=(w.old_balls+w.new_balls)*w.peak_ball
            assert w.probes<=w.types*e.max_rank
            assert w.branches<=max(SIZES)*w.vectors
            result[phase].append(vars(w))
    return result


def report():
    result=dict(python=platform.python_version(),platform=platform.platform(),
                scope="same COUNT rows; synthetic traces; traced bytes not RSS",
                cases={})
    chain_ledger=None
    for name,setup,trace,is_chain in cases():
        methods={"neighborhood":Neighborhood,
                 "explicit" if is_chain else "component":
                     ExplicitCount if is_chain else Sparse}
        labels=list(methods)
        warm={label:run(cls,setup,trace) for label,cls in methods.items()}
        reference=warm[labels[1]]["digest"]
        assert warm["neighborhood"]["digest"]==reference
        if not is_chain:
            assert reference==FROZEN[name]
        work=ledger(setup,trace)
        if is_chain:
            if chain_ledger is None:
                chain_ledger=work["update"]
            else:
                assert work["update"]==chain_ledger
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
            raw_timing=rows,raw_memory=memory,ledger=work,
            component_status="NOT_APPLICABLE_COMPONENT_BOUND" if is_chain else "MEASURED")
    return result


if __name__=="__main__":
    print(json.dumps(report(),sort_keys=True,indent=2))
