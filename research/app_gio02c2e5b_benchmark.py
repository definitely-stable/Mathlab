"""Frozen K6 replay with separate grouping, anchor, and bitmask controls."""
import itertools
import json
import platform
from dataclasses import asdict

from app_gio02c2e3_benchmark import digest,summary,PARENT
from app_gio02c2e5a_rooted import plans6,FirstAnchorK6,LocalRootedK6,GatedRootedK6
from app_gio02c2e5a_benchmark import cases as parent_cases,reference,replay
from app_gio02c2e5b_grouped import (
    skeletons6,GatedSmallestK6,GroupedFirstK6,GroupedSmallestK6,
    MaskFirstK6,MaskSmallestK6)

PARENT_PLAN="42ee277c1b589a3aad8cf7971003124dba9bf2306a76ab62eef39d499d5bd18f"
FROZEN={
    "cycle_chords":"84a57a7e8b1dd501d2ecc34ac74f87f470e16a95463aebd914633210c5490c85",
    "dense_k5":"40496f3d7a511e1c70d4a06a8d7c49c7e2d65e8df8d71a2e83cf028a16af4818",
    "isolated_background":"ad67977a0f0dd21f13b2c52c48d0a365a5d74953e23eb9f5b9af2ecfe13a8be5",
    "large_capacity":"f469f185f34c6b7d89d3d6a29a4d6d4504bca25bd7eba0f11ea734644ebf6d86",
    "negative_star":"891581d07893f8ccfe4dbd8b448ec45f6f714d14450ff17c4aa6ce9cf521da7b",
    "root_bridge":"d038f4bdc7605674a8d9ef8cab19a92d67b51c4b6a99336b23762624b6d8799b",
    "six_bridge":"958a822fc6b59148432e3d95431ae6da97eddc82f548d07563f9e73298b05f7c",
    "six_cycle":"d9598dcb7a09444ccaf9842758144ca723a119ecaa82b0f93782ec335b2a2189",
    "skewed_anchor":"9ab8547f31a0309fca9f9cf649325001fb64e56b17c5aa3bc72748c312f0097b",
    "tetrahedron":"e150302d982a7d74329923fba32fad8417810bdf06a1fd744868ec05a7dd2371",
    "triangle_weights":"9b8d14cdd6f8d2e2176ffb46eb6403fde12350f5b822dccdd7ce1d929185bb0b",
}
METHODS={"first":FirstAnchorK6,"smallest":LocalRootedK6,
         "gated":GatedRootedK6,"gated_smallest":GatedSmallestK6,
         "grouped_first":GroupedFirstK6,"grouped_smallest":GroupedSmallestK6,
         "mask_first":MaskFirstK6,"mask_smallest":MaskSmallestK6}


def cases():
    yield from parent_cases()
    yield "weighted_k4",[(e,6) for e in itertools.combinations(range(4),2)],[
        ((0,1),7),((1,2),1),((1,2),6),((0,1),6)]*4


def report():
    assert digest([asdict(p) for p in plans6()])==PARENT_PLAN
    compiled=[asdict(g) for g in skeletons6()]
    out=dict(schema="grouped-rooted-k6-v1",python=platform.python_version(),
        platform=platform.platform(),parent_catalog_sha256=PARENT,
        parent_plan_sha256=PARENT_PLAN,skeletons=compiled,
        skeletons_sha256=digest(compiled),cases={})
    for name,setup,trace in cases():
        expected,target=reference(setup,trace)
        evidence={label:replay(cls,setup,trace,expected,target)
                  for label,cls in METHODS.items()}
        frozen=dict(setup=setup,trace=trace,expected=expected,
            reference_sha256=digest(expected),
            evidence={k:evidence[k] for k in ("first","smallest","gated")},
            final_supports=len(target[0]),final_total=target[1])
        if name in FROZEN:
            assert digest(frozen)==FROZEN[name],name
        for a,b in (("grouped_first","mask_first"),("grouped_smallest","mask_smallest")):
            assert evidence[a]==evidence[b],(name,a,b)
        for a,b in (("gated","gated_smallest"),("grouped_first","grouped_smallest"),
                    ("mask_first","mask_smallest")):
            for x,y in zip(evidence[a]["records"],evidence[b]["records"]):
                if x["status"]==y["status"]=="COMPLETE":
                    assert y["work"]["probes"]<=x["work"]["probes"]
                    for key in ("plans","orientations","bindings","embeddings"):
                        assert x["work"][key]==y["work"][key]
        labels=[label for label in METHODS if evidence[label]["complete"]]
        raw={label:[] for label in labels}
        orders=[]
        # Four runs: two opposite starting orders and their reversals.
        for shift in (0,len(labels)//2):
            order=labels[shift:]+labels[:shift]
            orders.extend((order,order[::-1]))
        for order in orders:
            for label in order:
                raw[label].append(replay(METHODS[label],setup,trace,expected,target,True))
        mem={label:replay(METHODS[label],setup,trace,expected,target,True,True)
             for label in labels}
        out["cases"][name]={**frozen,"evidence":evidence,"timing_orders":orders,
            "raw_timing":raw,"raw_memory":mem,
            "summary":{label:summary(raw[label],mem[label]) for label in labels}}
    return out


if __name__=="__main__":
    print(json.dumps(report(),sort_keys=True,indent=2))
