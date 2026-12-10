"""Hosted exact conditional qualification on genuine W38 anchor universes."""
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from math import comb
import json

from frontier_c3_w38_progressive import frozen
from frontier_c3_compressed_index import geometry_text
from frontier_c3_incremental import assignment_text
from frontier_c3_w38_verifier import compile_native as compile_verify, native as verify
from frontier_c3_anchored_motif_census import compile_native as compile_census, census
from frontier_c3_exceptional_mass import compile_native as compile_events, event_census, canonical_sign
from frontier_c3_conditional_motif_weights import compile_native, events_from, evaluate

HERE=Path(__file__).resolve().parent


def digest(s):
    return sha256(s.encode("ascii")).hexdigest()


def require_complete(q):
    if q["status"]!="COMPLETE":
        raise ArithmeticError(f"incomplete conditional experiment: {q.get('reason')}")
    return q


def qualify_fixed(exe,ev,dim,split,S,I,E):
    n=len(I)
    q=require_complete(evaluate(exe,dim,split,S,E,I+(-1,),pivot=n))
    raw=event_census(ev,dim,split,S,I)
    if raw["status"]!="COMPLETE":raise ArithmeticError("incomplete fixed-prefix event oracle")
    want=set()
    for j,k,a,b in raw["events"]:
        ids=tuple(sorted(a+b+(n,)))
        plus=canonical_sign(2*k,[ids.index(i) for i in a+(n,)])
        want.add((ids,plus,j))
    got=set()
    for z in q["rows"]:
        if z["free"]!=1 or any(v not in (0,1) for v in z["hist"]):
            raise ArithmeticError("fixed-prefix conditional event is not Boolean")
        got.update((z["ids"],z["plus"],p) for p,v in enumerate(z["hist"]) if v)
    if (got!=want or q["expected"]!=Fraction(raw["exact_mass"],51)
            or q["scores"]!=tuple(Fraction(sum(row)) for row in raw["counts"])
            or tuple(p for p,v in enumerate(q["scores"]) if not v)!=raw["allowed"]):
        raise ArithmeticError("literal fixed-prefix event census disagreement")
    return dict(result=q,oracle_events=raw["events"],oracle_counts=raw["counts"],
                allowed=raw["allowed"],exact_mass=raw["exact_mass"],
                oracle_work=raw["charged_work"])


def experiment(work):
    g,A=frozen()
    oldgeo=geometry_text(g,range(768))
    anchor=verify(compile_verify(work),oldgeo,A,work,h=4,
                  bucket_cap=500_000,sum_cap=100_000_000,
                  pair_cap=comb(768,2),plan_cap=625*768)
    if anchor["status"]!="VERIFIED" or anchor["checked"]!=tuple(comb(768,k) for k in (1,2,3)):
        raise ArithmeticError("full old-prefix qualification required")
    c=compile_census(work);ev=compile_events(work);exe=compile_native(work)
    cases=[]
    for n,counts,expected in ((425,{2:10,3:663},Fraction(15495886,1035075753)),
                               (768,{2:1,3:314},Fraction(51961142,17596287801))):
        geo=geometry_text(g,range(n+1));lines=geo.splitlines()
        dim=int(lines[0].split()[1]);split=g["aP"]
        S=tuple(tuple(map(int,row.split())) for row in lines[1:])
        u=census(c,dim,split,S,work_cap=20_000_000,motif_cap=200_000)
        if u["status"]!="COMPLETE" or u["counts"]!=counts or u["expected"]!=expected:
            raise ArithmeticError("frozen #906 structural universe mismatch")
        E=events_from(u)
        fixed=qualify_fixed(exe,ev,dim,split,S,A[:n],E)
        case=dict(old=n,dim=dim,split=split,source_sha256=digest(geo),
                  assignment_sha256=digest(assignment_text(A[:n])),
                  counts=counts,expected_iid=expected,events=len(E),fixed=fixed,
                  universe=E,census_work=u["charged_work"])
        if n==768:
            free=(-1,)*(n+1)
            q=require_complete(evaluate(exe,dim,split,S,E,free,pivot=n))
            if q["expected"]!=expected:raise ArithmeticError("iid comparison mismatch")
            freq=Counter(i for ids,_,_ in E for i in ids if i<n)
            owner=min(freq,key=lambda i:(-freq[i],i))
            old=list(free);old[owner]=A[owner]
            partial=require_complete(evaluate(exe,dim,split,S,E,old,pivot=n))
            # The conditional mass may increase or decrease when an arbitrary
            # old value is fixed. No monotonicity is asserted for this choice.
            case.update(iid=q,one_fixed=partial,one_fixed_owner=owner,
                        one_fixed_pattern=A[owner],
                        iid_best_pattern=min(range(51),key=q["scores"].__getitem__),
                        iid_best_score=min(q["scores"]))
        cases.append(case)
    return dict(status="AGREEMENT",qualification="EXACT_FINITE_CONDITIONAL_MOTIF_WEIGHTS",
                full_anchor=anchor,anchor_source_sha256=digest(oldgeo),
                anchor_assignment_sha256=digest(assignment_text(A)),
                native_source_sha256=sha256((HERE/"frontier_c3_conditional_motif_weights.cpp").read_bytes()).hexdigest(),
                cases=cases)


if __name__=="__main__":
    with TemporaryDirectory() as work:
        print(json.dumps(experiment(work),sort_keys=True,default=str))
