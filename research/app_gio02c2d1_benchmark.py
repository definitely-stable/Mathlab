"""Frozen K4 evidence and same-storage factorial pruning replay."""
import hashlib
import json
import math
import platform

from app_gio02c2a_benchmark import encode,row_digest,timed,summarize
from app_gio02c2c_benchmark import encode_owners
from app_gio02c2d_benchmark import (cases as previous_cases,Graph,OwnerFour,
    graph_reference,owner_reference,replay)
from app_gio02c2d_four import WeightedFourDelta
from app_gio02c2d1_pruning import (DeferredFourDelta,ZeroFourDelta,
    StrataFourDelta,PrunedFourDelta)

# Original #940 ZIP 16664600900: canonical JSON SHA256 of full
# parent result/record ledgers, including every row and all work fields.
FROZEN={
"dense_k9":"f79bf5b8945ce7b8f89c1dd7951bf6c5d16e76fdbb0cd3bca9ce1443b5308c93",
"florentine_synthetic_updates":"3dfdac93d3461356e479d778c503599ec57cc1f034545e65545487bfc6e545ff",
"four_transition_classes":"b307a921d59317bc642f70cdae5fa7b41816473d66fd75aec00271857d8412ef",
"full_relabel":"9f803dda946f3832a779bf1b0e658fe4f476b45402338384279352bf8762215f",
"hub_book":"def79238d075ad0059185f5c5c1f949e79deedb3b5b04f62c7d43018ba0c49a6",
"isolated_background":"86a08277483ec7e1175a8eca39ca7600d0bbd99a36ac4b207225d5ba9aa00bf3",
"move_cell_stress":"addf7f0924e5b1a0b38682673b602cdb171ddabd4c899b35695b5eac6dbd859a",
"positive_16_cells":"b685d593f6ee22c08dfaa22b2ee2ceb182eee880edcdd6a0d42a516573933ec5",
"single_move_bridge":"e5a3e7381cd4e77b7488dfe641d637363be345fec432d133823e2285aa135cc6",
"skewed_hubs":"cc832ce119843e774123405b7468e3950c013e6fd550e1a7fb221a8c66b0dc0c",
"star_refusal":"9541e96b867de3f6808685ec5a49ac077d65bae6c444cee5e549d56d3cc928ba",
"triangle_chain":"63ed068fa7eaac734053459181b01baa71b5d2350468f0f611e335b214279afa",
"weighted_dense":"c7cc776c91202396b341a6362011497b5d13777bcef1202e145d1e2420b15aab",
"zero_net_churn":"717efd818a8159d4f11a2e8ef62b5561e5eee688707116776e48e6d83d0418ab",
}
CLASSES={"four":WeightedFourDelta,"deferred":DeferredFourDelta,
         "zero":ZeroFourDelta,"strata":StrataFourDelta,"pruned":PrunedFourDelta}
CAPS=("probes","pairs","triples","completions","coefficients","terms")


def cases():
    yield from previous_cases()
    # Both graph totals are positive due to an unchanged isolated quartet.
    # Exactly one affected phase is zero, alternating directions.
    old={i:(0,1) for i in range(4)}
    old.update({i:(100,101) for i in range(4,8)})
    star={i:(10,11+i) for i in range(4)}
    yield "asymmetric_zero",[old],[star,{i:(0,1) for i in range(4)}]*6,False,False


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,
                          separators=(",",":")).encode()).hexdigest()


def report():
    out=dict(python=platform.python_version(),platform=platform.platform(),
             scope="exact rank2 K4; same-storage factorial; synthetic; traced bytes not RSS",
             cases={})
    for name,setup,trace,isgraph,negative in cases():
        adapter=Graph if isgraph else OwnerFour
        methods={label:(lambda cls=cls:adapter(cls)) for label,cls in CLASSES.items()}
        expected,snapshot=(graph_reference(setup,trace) if isgraph else
                           owner_reference(setup,trace,negative))
        enc=encode if isgraph else encode_owners
        evidence={}
        for label,cls in methods.items():
            ev,actual=replay(cls,setup,trace,expected)
            assert ev["complete"] and ev["rows"]==expected and actual==snapshot
            evidence[label]=ev
        if name in FROZEN:
            assert digest(evidence["four"])==FROZEN[name]
        assert evidence["four"]==evidence["deferred"]
        for label in ("zero","strata","pruned"):
            for a,b in zip(evidence["four"]["records"],evidence[label]["records"]):
                assert a["rows"]==b["rows"]
                assert all(b["work"][k]<=a["work"][k] for k in CAPS)
        if name in ("move_cell_stress","asymmetric_zero"):
            for row in evidence["pruned"]["records"][len(setup):]:
                assert all(row["work"][k]==0 for k in ("pairs","triples","completions"))
        if name=="positive_16_cells":
            assert any(row["work"]["triples"]>0 for row in
                       evidence["pruned"]["records"][len(setup):])
        labels=list(methods)
        raw={label:[] for label in labels}
        for rep in range(3):
            order=labels[rep:]+labels[:rep]
            if rep%2:
                order.reverse()
            for label in order:
                raw[label].append(timed(methods[label],setup,trace,expected))
        memory={label:timed(methods[label],setup,trace,expected,True) for label in labels}
        sums={}
        for label in labels:
            samples=sorted(t for row in raw[label] for t in row["update_ns"])
            sums[label]={**summarize(raw[label],memory[label]),
                         "update_p99_ns":samples[math.ceil(.99*len(samples))-1]}
            for run in raw[label]+[memory[label]]:
                assert run["final_total"]==snapshot[1]
                assert run["final_edge_count"]==len(snapshot[0])
        out["cases"][name]=dict(graph=isgraph,negative_star=negative,
            setup=[enc(x) for x in setup],trace=[enc(x) for x in trace],
            reference_digest=row_digest(expected),reference_rows=expected,
            evidence=evidence,summary=sums,raw_timing=raw,raw_memory=memory)
    return out


if __name__=="__main__":
    print(json.dumps(report(),sort_keys=True,indent=2))
