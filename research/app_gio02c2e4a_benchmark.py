"""Frozen nine-case K5 factorial replay; same state/phase contract."""
import hashlib
import json
import math
import platform
from dataclasses import asdict

from app_gio02c2a_benchmark import row_digest,timed,summarize
from app_gio02c2c_benchmark import encode_owners
from app_gio02c2d_benchmark import replay
from app_gio02c2e4_benchmark import OwnerFive,generic,cases,reference
from app_gio02c2e4_churn import WeightedK5Delta,SmallestWeightedK5Delta
from app_gio02c2e4a_factorized import (
    GatedK5Delta,GroupedK5Delta,MarginK5Delta,FactorizedK5Delta,groups)

FROZEN={
    "cycle_swap":"e343f39026277151f9d59a8e8b92daaa43ac78e7ad4e0087e43bf60c8eabd254",
    "disjoint_bridge":"4e13c1c06c925999ed579a8c704035468dff18b29dd23687781420440b5e13db",
    "isolated_background":"1872630c2cbe9edfd918a0f9cd78075bff2b9d324c4f52aa6642bb4128e95320",
    "large_multiplicity":"ee43f4653be5b53fdb4e7a5e85794f36cde41a261a022894bd060aa513f383c9",
    "mixed_triangle":"44bcc2e059c5da71c8cd378f50063f8afea8ba9d71ae521758c7c4feaa6dfcdd",
    "negative_star":"8fc4f743cf2a51169e71a609152175f29887c09952412fee51ad700bfcea7c05",
    "positive_16_cells":"6fd1dc0693503fa6f1488bf6324c17e95084e73a3137dd443a6fa02e4a8998a4",
    "positive_25_cells":"9bf366e971880fecdb014c54eda04c62309b513c4635573d2ff74ff1a0fab1b6",
    "same_capacity_churn":"fd3979e0f38a0c60df4fc2f0c6d8a4de627f1caf1a3c4e61137cb21d746d4f6a",
}
CLASSES={"first":WeightedK5Delta,"smallest":SmallestWeightedK5Delta,
         "generic":generic,"gated":GatedK5Delta,"grouped":GroupedK5Delta,
         "margin":MarginK5Delta,"factorized":FactorizedK5Delta}


def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(",",":")).encode()).hexdigest()


def report():
    compiled=groups()
    out=dict(schema="factorized-k5-v1",python=platform.python_version(),
        platform=platform.platform(),groups=compiled,groups_sha256=digest(compiled),cases={})
    for name,setup,trace in cases():
        expected,snapshot=reference(setup,trace)
        methods={label:(lambda cls=cls:OwnerFive(cls)) for label,cls in CLASSES.items()}
        evidence={}
        for label,cls in methods.items():
            ev,actual=replay(cls,setup,trace,expected)
            evidence[label]=ev
            if ev["complete"]:
                assert ev["rows"]==expected and actual==snapshot
            else:
                assert label=="generic"
        frozen=dict(setup=[encode_owners(x) for x in setup],
            trace=[encode_owners(x) for x in trace],reference_rows=expected,
            reference_digest=row_digest(expected),
            evidence={k:evidence[k] for k in ("first","smallest","generic")})
        assert digest(frozen)==FROZEN[name],name
        # All new variants must preserve full rows; gate-only changes
        # cannot change common-search counters; margin-only cannot
        # change rooted work except shared coefficient counter.
        for a,b,c,d in zip(*(evidence[x]["records"] for x in
                            ("first","gated","grouped","margin"))):
            for key in ("ball_probes","ball_types","prefixes","completions","candidates","terms"):
                assert a["work"][key]==b["work"][key]==c["work"][key]
            for key in ("plans","orientations","probes","lookups","bindings","embeddings"):
                assert a["work"][key]==d["work"][key]
        labels=[label for label in methods if evidence[label]["complete"]]
        raw={label:[] for label in labels}
        for rep in range(3):
            order=labels[rep:]+labels[:rep]
            if rep%2:
                order.reverse()
            for label in order:
                raw[label].append(timed(methods[label],setup,trace,expected))
        mem={label:timed(methods[label],setup,trace,expected,True) for label in labels}
        sums={}
        for label in labels:
            samples=sorted(t for row in raw[label] for t in row["update_ns"])
            sums[label]={**summarize(raw[label],mem[label]),
                         "update_p99_ns":samples[math.ceil(.99*len(samples))-1]}
            for run in raw[label]+[mem[label]]:
                assert run["final_total"]==snapshot[1]
                assert run["final_edge_count"]==len(snapshot[0])
        out["cases"][name]={**frozen,"evidence":evidence,"summary":sums,
            "raw_timing":raw,"raw_memory":mem}
    return out


if __name__=="__main__":
    print(json.dumps(report(),sort_keys=True,indent=2))
