"""Matched count-output replay; large enumeration is deliberately not run."""
import gc
import hashlib
import json
import math
import platform
import statistics
import time
import tracemalloc
from collections import Counter

from app_gio01_motif_delta import Budget
from app_gio02a1_lifetime import LifetimeMotifDelta
from app_gio02b1_factorized import FactorizedCountDelta, CountRow
from test_app_gio02b1_factorized import full_census

SIZES = (2,4,6)


class GlobalCount:
    """Full owner scan and old/new contingency, same legal count output.

    Rebuild final-model validation using a coordinate map, not all group pairs.
    Frozen workload is legal; invalid inputs are outside this comparator.
    """
    def __init__(self):
        self.owners = {}

    def apply(self, edits):
        new = self.owners.copy()
        for i,g in edits.items():
            if g is None:
                new.pop(i,None)
            else:
                new[i] = frozenset(g)
        coords = {}
        for g in set(new.values()):
            for c in g:
                assert coords.setdefault(c,g)==g
        rows = full_census(self.owners,new,SIZES)
        self.owners = new
        return rows


class LocalCount:
    def __init__(self):
        self.engine=FactorizedCountDelta(SIZES)

    def apply(self,edits):
        result=self.engine.apply(edits)
        assert result.status=="COMPLETE"
        return result.rows


class ExplicitCount:
    """Adapt exact identity delta to count rows; legal traces only.

    Does not pay isolated-class validation (parent model is more general).
    """
    def __init__(self):
        self.engine=LifetimeMotifDelta(SIZES)
        self.counts=dict.fromkeys(SIZES,0)

    def apply(self,edits):
        result=self.engine.apply(edits,Budget(2_000_000,20_000_000,1_000_000))
        assert result.status=="COMPLETE",result
        added=Counter(map(len,result.created))
        lost=Counter(map(len,result.removed))
        rows=[]
        for k in SIZES:
            old=self.counts[k]
            common=old-lost[k]
            self.counts[k]=common+added[k]
            rows.append(CountRow(k,old,self.counts[k],added[k],lost[k],common))
        return tuple(rows)


def workload():
    for name, hot, background, explicit in (
            ("dense_small",12,0,True),
            ("two_groups_small",8,8,True),
            ("dense_large",20000,0,False),
            ("isolated_background",8,8192,False)):
        assignments={i:(0,) for i in range(hot)}
        if name=="two_groups_small":
            assignments.update({hot+i:(1,) for i in range(background)})
        else:
            assignments.update({hot+i:(i+1,) for i in range(background)})
        items=list(assignments.items())
        setup=[dict(items[i:i+64]) for i in range(0,len(items),64)]
        trace=[]
        # Insert/retract new owner, delete/restore old owner; same identities
        # can move as a group even when the total count is unchanged.
        new=hot+background
        for i in range(4):
            trace.extend(({new:[0]},{new:None},{i:None},{i:[0]}))
        # Split/merge two hot owners to a fresh support.
        trace.extend(({0:[hot+background+1],1:[hot+background+1]},
                      {0:[0],1:[0]}))
        if name=="two_groups_small":
            trace.extend(({0:[1],hot:[0]},{0:[0],hot:[1]}))
        yield name,setup,trace,explicit


def run(cls,setup,trace,memory=False):
    gc.collect()
    if memory:
        tracemalloc.start()
    try:
        start=time.perf_counter_ns()
        engine=cls()
        digest=hashlib.sha256()
        for edits in setup:
            rows=engine.apply(edits)
            digest.update(repr(rows).encode())
        setup_ns=time.perf_counter_ns()-start
        durations=[]
        for edits in trace:
            start=time.perf_counter_ns()
            rows=engine.apply(edits)
            durations.append(time.perf_counter_ns()-start)
            digest.update(repr(rows).encode())
        peak=tracemalloc.get_traced_memory()[1] if memory else None
        return dict(setup_ns=setup_ns,update_ns=durations,
                    peak_python_bytes=peak,digest=digest.hexdigest(),
                    final_rows=[vars(row) for row in rows])
    finally:
        if memory:
            tracemalloc.stop()


def summary(rows,memory):
    samples=sorted(x for r in rows for x in r["update_ns"])
    return dict(setup_median_ns=int(statistics.median(r["setup_ns"] for r in rows)),
                update_p50_ns=int(statistics.median(samples)),
                update_p95_ns=samples[math.ceil(.95*len(samples))-1],
                update_samples=len(samples),
                peak_python_bytes=memory["peak_python_bytes"])


def report():
    result=dict(python=platform.python_version(),platform=platform.platform(),
                scope="same count rows on legal synthetic traces; traced bytes not RSS",
                cases={})
    for name,setup,trace,explicit in workload():
        methods={"global":GlobalCount,"local":LocalCount}
        if explicit:
            methods["explicit"]=ExplicitCount
        labels=list(methods)
        warm={label:run(cls,setup,trace) for label,cls in methods.items()}
        reference=warm["global"]["digest"]
        assert all(r["digest"]==reference for r in warm.values())
        rows={label:[] for label in labels}
        for rep in range(3):
            for j in range(len(labels)):
                label=labels[(rep+j)%len(labels)]
                row=run(methods[label],setup,trace)
                assert row["digest"]==reference
                rows[label].append(row)
        memory={label:run(cls,setup,trace,True) for label,cls in methods.items()}
        assert all(r["digest"]==reference for r in memory.values())
        e=FactorizedCountDelta(SIZES)
        for edits in setup:
            assert e.apply(edits).status=="COMPLETE"
        ledger=[]
        for edits in trace:
            r=e.apply(edits)
            assert r.status=="COMPLETE"
            ledger.append(vars(r.work))
        result["cases"][name]=dict(
            owners=sum(len(x) for x in setup),setup=setup,trace=trace,
            reference_digest=reference,summary={label:summary(rows[label],memory[label])
                for label in labels},raw_timing=rows,raw_memory=memory,work=ledger,
            explicit_status="MEASURED" if explicit else "NOT_RUN_OUTPUT_FLOOR")
    return result


if __name__=="__main__":
    print(json.dumps(report(),sort_keys=True,indent=2))
