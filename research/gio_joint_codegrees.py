"""Joint original-ID codegree caps, abstract obstruction, typed parity strata."""
from collections import Counter
from itertools import combinations
from functools import lru_cache
from math import comb
from pathlib import Path
import argparse
import json

PARENT="7656edc6befa34bc0c5ebab63b4182f7f707aa7f"
RANKS=(1,2,3,4)
MAX_EDGES=100000


def validate(n,edges,caps,target):
    if (type(n) is not int or n<0 or type(target) is not int or target<0 or
            not isinstance(caps,dict) or not caps or any(
                type(k) is not int or k not in RANKS or type(v) is not int or v<1
                for k,v in caps.items())):
        raise ValueError("invalid joint cap parameters")
    edges=tuple(tuple(e) for e in edges)
    if len(edges)>MAX_EDGES or list(edges)!=sorted(set(edges)) or any(
            len(e)!=6 or any(type(i) is not int or not 0<=i<n for i in e)
            or tuple(sorted(set(e)))!=e for e in edges):
        raise ValueError("invalid canonical sixset family")
    return edges


def joint_extract(n,edges,caps,target):
    edges=validate(n,edges,caps,target)
    ranks=sorted(caps)
    loads={j:Counter() for j in ranks}
    selected=[]
    for idx,e in enumerate(edges):
        if len(selected)==target:
            break
        subs={j:tuple(combinations(e,j)) for j in ranks}
        if all(loads[j][t]<caps[j] for j in ranks for t in subs[j]):
            selected.append(idx)
            for j in ranks:
                loads[j].update(subs[j])
    saturated={j:sorted(t for t,x in loads[j].items() if x==caps[j]) for j in ranks}
    # A vertex cover of saturated subsets is a sufficient deletion witness;
    # choose a deterministic maximum-frequency vertex, not an optimal cover.
    remaining=set(t for family in saturated.values() for t in family)
    cover=[]
    while remaining:
        counts=Counter(i for t in remaining for i in t)
        i=min(counts,key=lambda x:(-counts[x],x))
        cover.append(i)
        remaining={t for t in remaining if i not in t}
    return dict(caps={str(j):caps[j] for j in ranks},target=target,selected=selected,
                saturated={str(j):[list(t) for t in saturated[j]] for j in ranks},
                cover=sorted(cover),max_codegrees={str(j):max(loads[j].values(),default=0) for j in ranks},
                status="TARGET_REACHED" if len(selected)==target else "MAXIMAL_SHORTFALL")


def sufficient_budget(target,caps):
    """Sufficient vertex deletion budget for the joint-cap theorem."""
    validate(0,[],caps,target)
    if target<1:
        raise ValueError("positive target required")
    return sum(comb(6,j)*(target-1)//v for j,v in caps.items())


def block_obstruction(r):
    """Abstract six-uniform counterexample; not a GQ construction."""
    if type(r) is not int or not 2<=r<=6:
        raise ValueError("bounded integer r in [2,6]")
    n=r**4; d=r*r
    edges=sorted((2*i,2*i+1,*range(2*n+4*((i+k)%n),2*n+4*((i+k)%n)+4))
                 for i in range(n) for k in range(d))
    return 6*n,edges,dict(r=r,blocks_per_side=n,degree=d,edges=n*d,
                          deletion_budget=n//2,retained_lower=(n-n//2)*d)


def odd_symbols(pairs):
    odd=set()
    for a,b in pairs:
        odd.symmetric_difference_update((a,b))
    return tuple(sorted(odd))


def syndrome(m,ids):
    return tuple(odd_symbols([m[key][m["flags"][i][index]] for i in ids])
                 for key,index in (("f",0),("g",1)))


def parity_upper(s,t,aP,aL,k,l):
    """Bounds for motif completions of four original IDs, by syndrome sizes."""
    if (k,l) in ((0,0),(0,2),(2,0)):
        return 0
    if (k,l) in ((0,4),(4,0)):
        return 3
    if (k,l)==(4,4):
        return 18
    if (k,l)==(2,4):
        return 3*(s+1)
    if (k,l)==(4,2):
        return 3*(t+1)
    if (k,l)==(2,2):
        return min(max(0,aP-2)*(t+1),max(0,aL-2)*(s+1))
    return 0


def parity_census(m,edges):
    counts=Counter(t for e in edges for t in combinations(e,4))
    aP=len({x for p in m["f"] for x in p})
    aL=len({x for p in m["g"] for x in p})
    strata={}
    for ids,c in counts.items():
        p,q=syndrome(m,ids)
        k,l=len(p),len(q)
        upper=parity_upper(m["s"],m["t"],aP,aL,k,l)
        if c>upper:
            raise AssertionError(("parity bound",ids,k,l,c,upper))
        key=f"{k},{l}"
        row=strata.setdefault(key,dict(subsets=0,incidences=0,maximum=0,upper=upper,histogram={}))
        row["subsets"]+=1;row["incidences"]+=c;row["maximum"]=max(row["maximum"],c)
        row["histogram"][str(c)]=row["histogram"].get(str(c),0)+1
    assert sum(x["incidences"] for x in strata.values())==15*len(edges)
    return dict(aP=aP,aL=aL,strata=strata)


@lru_cache(maxsize=1)
def certificate():
    from gio_rooted_codegrees import certificate as parent
    from gio_resilience import model as original_model
    from gio_generalized_gq import model
    from gio_joint_codegree_verify import verify
    cases=[]
    for p in parent()["cases"]:
        kind,scheme=p["kind"],p["scheme"]
        m=original_model(2,scheme,"full") if kind=="original-W32" else model(kind,scheme)
        if kind=="original-W32":
            m=dict(m,t=m["s"])
        edges=[tuple(row[1]) for row in p["edges"]]
        n=p["n"]
        receipts=[]
        for L in (2,4,8):
            for caps in ({1:L},{1:L,2:max(1,L//2),3:1,4:1},{1:L,2:1,3:1,4:1}):
                receipt=joint_extract(n,edges,caps,len(edges))
                verify(n,edges,receipt)
                receipts.append(receipt)
        # Exact regression: rank-one-only selection is the same scan as P4C.
        for j,L in enumerate((2,4,8)):
            assert receipts[3*j]["selected"]==next(x["selected"] for x in p["extractions"] if x["cap"]==L)
        cases.append(dict(kind=kind,scheme=scheme,mask=p["mask"],n=n,s=m["s"],t=m["t"],
                          available=p["available"],edges=p["edges"],graph_sha256=p["graph_sha256"],
                          parity=parity_census(m,edges),receipts=receipts))
    controls=[]
    for r in (2,3,4):
        n,edges,proof=block_obstruction(r)
        degrees=Counter(i for e in edges for i in e)
        fives=Counter(t for e in edges for t in combinations(e,5))
        assert set(degrees.values())=={r*r} and max(fives.values())==1
        rec=joint_extract(n,edges,{1:r*r,4:1},len(edges))
        verify(n,edges,rec)
        assert len(rec["selected"])<=r**4
        controls.append(dict(proof,n=n,delta5=1,cap4_one_selected=len(rec["selected"]),
                             degree_counts=len(degrees),five_subsets=len(fives)))
    return dict(schema="mathlab.gio002.joint-codegrees.v1",parent=PARENT,
                claim="ABSTRACT_NO_GO_AND_TYPED_PARITY_REFINEMENT_PROOF_CANDIDATE",
                cases=cases,abstract_controls=controls,finite_checks_not_all_order_proof=True,
                general_ASET_exponent=False,container_theorem=False)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",default="gio-joint-codegrees.json")
    args=ap.parse_args()
    c=certificate()
    Path(args.out).write_text(json.dumps(c,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    for x in c["cases"]:
        print("JOINT",x["kind"],x["scheme"],x["mask"],"strata",
              {k:(v["subsets"],v["maximum"]) for k,v in x["parity"]["strata"].items()},
              "selected",[len(z["selected"]) for z in x["receipts"]])
    for x in c["abstract_controls"]:
        print("ABSTRACT",x)
