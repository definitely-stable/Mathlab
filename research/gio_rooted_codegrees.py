"""Source-native five-owner recovery, rooted bounds, and degree-cap extraction."""
from collections import Counter, defaultdict
from functools import lru_cache
from fractions import Fraction as Q
from itertools import combinations
from math import comb, perm
from pathlib import Path
import argparse
import json

PARENT = "df30d8c3b5a259c9dc923d8af9ff7a1321d33e3b"
ROLES = ("D6", "anchor_left", "anchor_middle", "anchor_right",
         "residual_middle", "residual_outer")


def path_closure(edges):
    """Missing closing pair of a simple path; reject disconnected lookalikes."""
    edges = tuple(edges)
    if not edges or len(set(edges)) != len(edges) or any(
            len(e)!=2 or e[0]>=e[1] for e in edges):
        return None
    adj = defaultdict(set)
    for a,b in edges:
        adj[a].add(b); adj[b].add(a)
    ends = sorted(v for v,nb in adj.items() if len(nb)==1)
    if len(ends)!=2 or len(adj)!=len(edges)+1 or any(len(nb)>2 for nb in adj.values()):
        return None
    seen = {ends[0]}; stack = [ends[0]]
    while stack:
        for v in adj[stack.pop()]-seen:
            seen.add(v); stack.append(v)
    return tuple(ends) if len(seen)==len(adj) else None


def typed_completion(pairs):
    """Necessary five-pair signature, not a sufficient motif classifier."""
    if len(pairs)!=5 or any(len(e)!=2 or e[0]>=e[1] for e in pairs):
        raise ValueError("five canonical typed pairs required")
    counts = Counter(pairs)
    if len(counts)==4 and sorted(counts.values())==[1,1,1,2]:
        isolated = next(e for e,n in counts.items() if n==2)
        others = [e for e,n in counts.items() if n==1]
        close = path_closure(others)
        if close is not None and set(isolated).isdisjoint(v for e in others for v in e):
            return "BBo_produced", close
    if len(counts)==5:
        close = path_closure(pairs)
        if close is not None:
            return "D6", close
        degree = Counter(v for e in pairs for v in e)
        isolated = [e for e in pairs if all(degree[v]==1 for v in e)]
        if len(isolated)==1:
            edge = isolated[0]
            other = Counter(v for e in pairs if e!=edge for v in e)
            # Four distinct simple edges on four vertices, all degree two:
            # necessarily one C4 (no 2-cycles in a simple graph).
            if len(other)==4 and set(other.values())=={2}:
                return "BBo_produced", edge
    return None


def recover_missing(m, ids):
    ids = tuple(ids)
    if len(ids)!=5 or len(set(ids))!=5 or any(type(i) is not int or
            not 0<=i<len(m["flags"]) for i in ids):
        raise ValueError("five distinct original IDs required")
    point = typed_completion([tuple(m["f"][m["flags"][i][0]]) for i in ids])
    line = typed_completion([tuple(m["g"][m["flags"][i][1]]) for i in ids])
    if point is None or line is None or point[0]!=line[0]:
        return None
    p = m["point_by_pair"].get(point[1])
    l = m["line_by_pair"].get(line[1])
    if p is None or l is None:
        return None
    i = m["flag_to_id"].get((p,l))
    return (point[0],i) if i is not None and i not in ids else None


def rank_bounds(s,t,D):
    """Conservative all-order upper envelopes with residual physical degree D."""
    if any(type(x) is not int or x<1 for x in (s,t,D)):
        raise ValueError("positive integral parameters required")
    result = {}
    for j in range(1,5):
        d6 = 4**j*perm(6,j)*D**(5-j)
        bbo = 0
        for a in range(4):
            k = j-a
            if not 0<=k<=3:
                continue
            placements = comb(j,a)*perm(3,a)*perm(3,k)
            if k==3:
                # The three residual owners determine endpoints and projection.
                bound = 4**3
            elif a==0:
                bound = 4**k*D**(3-k)
            else:
                projections = (s*t,max(s,t),1)[a-1]
                bound = 4**(k+1)*projections*D**max(0,2-k)
            bbo += placements*bound
        result[str(j)] = {"D6":d6,"BBo_produced":bbo,"union":d6+bbo}
    for j in (5,6):
        result[str(j)] = {"D6":1,"BBo_produced":1,"union":1}
    return result


def role_census(m, A, d6, bbo):
    from hyp105_aa4_branch_a_integrated_referee import actual_edges
    adj,owner = actual_edges(m,A)
    D = max(1,max(map(len,adj.values()),default=0))
    counts = {role:Counter() for role in ROLES}
    for ids in d6:
        counts["D6"].update(ids)
    for ids,paths in bbo.items():
        flags = {i:m["flags"][i] for i in ids}
        p = next(p for p,n in Counter(p for p,l in flags.values()).items() if n==2)
        l = next(l for l,n in Counter(l for p,l in flags.values()).items() if n==2)
        middle = m["flag_to_id"][p,l]
        left = next(i for i,(q,r) in flags.items() if r==l and q!=p)
        right = next(i for i,(q,r) in flags.items() if q==p and r!=l)
        path = min(paths)
        assert paths=={path,path[::-1]}
        residual = [owner[tuple(sorted((u,v)))] for u,v in zip(path,path[1:])]
        assert set(residual)|{left,middle,right}==set(ids)
        assert len(set(residual))==3
        for role,i in zip(ROLES[1:5],(left,middle,right,residual[1])):
            counts[role][i]+=1
        counts["residual_outer"].update((residual[0],residual[2]))
    limits = dict(D6=4*D**4,anchor_left=4*m["s"]*m["t"]*D**2,
                  anchor_middle=4*m["s"]*m["t"]*D**2,
                  anchor_right=4*m["s"]*m["t"]*D**2,
                  residual_middle=4*D**2,residual_outer=8*D**2)
    out={}
    for role,c in counts.items():
        expected = 6*len(d6) if role=="D6" else len(bbo)*(2 if role=="residual_outer" else 1)
        assert sum(c.values())==expected
        assert max(c.values(),default=0)<=limits[role]
        out[role]={"degrees":[c[i] for i in range(len(m["flags"]))],
                   "maximum":max(c.values(),default=0),"total":expected,
                   "upper":limits[role]}
    # Return independently reconstructed total original-flag degree vector.
    return D,out,[sum(counts[role][i] for role in ROLES) for i in range(len(m["flags"]))]


def degree_cap_extract(n, edges, cap, target, deleted=()):
    """Deterministic one-pass extraction; a shortfall has a maximality witness."""
    if any(type(x) is not int for x in (n,cap,target)) or n<0 or cap<1 or target<0:
        raise ValueError("invalid extraction parameters")
    deleted = tuple(deleted)
    if any(type(i) is not int or not 0<=i<n for i in deleted) or len(set(deleted))!=len(deleted):
        raise ValueError("invalid deletion IDs")
    Z=set(deleted)
    edges = [tuple(e) for e in edges]
    if edges!=sorted(set(edges)) or any(len(e)!=6 or e!=tuple(sorted(set(e))) or
            any(type(i) is not int or not 0<=i<n for i in e) for e in edges):
        raise ValueError("canonical distinct sixsets required")
    load=[0]*n; chosen=[]
    for j,e in enumerate(edges):
        if len(chosen)==target:
            break
        if not Z.intersection(e) and all(load[i]<cap for i in e):
            chosen.append(j)
            for i in e:
                load[i]+=1
    sat=[i for i,v in enumerate(load) if v==cap]
    return dict(cap=cap,target=target,deleted=sorted(Z),selected=chosen,loads=load,
                saturated=sat,status="TARGET_REACHED" if len(chosen)==target else "MAXIMAL_SHORTFALL")


def sufficient_cap(target,budget):
    """B=remaining permitted deletion count; L=ceil(6T/(B+1))."""
    if type(target) is not int or target<1 or type(budget) is not int or budget<0:
        raise ValueError("positive target and nonnegative budget required")
    return (6*target+budget)//(budget+1)


def verify_extraction(n,edges,receipt):
    """Independent literal certificate verification; no producer replay."""
    from gio_rooted_codegree_verify import verify_extraction as check
    return check(n,edges,receipt)


@lru_cache(maxsize=1)
def certificate():
    from gio_fractional_motifs import certificate as parent_certificate
    from gio_resilience import model as original_model, source_first_d6, source_first_bbo
    from gio_generalized_gq import model
    cases=[]
    for parent in parent_certificate(False)["cases"]:
        kind,scheme = parent["kind"],parent["scheme"]
        if kind=="original-W32":
            # Legacy symplectic model is equal-order and stores only s.
            m = original_model(2,scheme,"full")
            m = dict(m,t=m["s"])
        else:
            m = model(kind,scheme)
        n=parent["n"];A=frozenset(parent["available"])
        d=source_first_d6(m,A);b=source_first_bbo(m,A)
        edges=sorted(set(d)|set(b))
        assert parent["edges"]==[["D6" if e in d else "BBo_produced",list(e)] for e in edges]
        D,roles,degree=role_census(m,A,d,b)
        assert degree==[sum(i in e for e in edges) for i in range(n)]
        seen={}
        recovery_roles=Counter()
        for e in edges:
            kind0="D6" if e in d else "BBo_produced"
            for missing in e:
                five=tuple(i for i in e if i!=missing)
                assert five not in seen
                seen[five]=missing
                assert recover_missing(m,five)==(kind0,missing)
                recovery_roles[kind0]+=1
        bounds=rank_bounds(m["s"],m["t"],D)
        for label,family in (("D6",d),("BBo_produced",b),("union",edges)):
            for j in range(1,7):
                cnt=Counter(z for e in family for z in combinations(e,j))
                assert max(cnt.values(),default=0)<=bounds[str(j)][label]
        extracts=[]
        for cap in (1,2,4,8):
            row=degree_cap_extract(n,edges,cap,len(edges))
            verify_extraction(n,edges,row)
            extracts.append(row)
        cases.append(dict(kind=kind,scheme=scheme,mask=parent["mask"],n=n,s=m["s"],t=m["t"],
                          available=sorted(A),edges=parent["edges"],graph_sha256=parent["graph_sha256"],
                          physical_max_degree=D,role_degrees=roles,rank_bounds=bounds,
                          five_subsets=len(seen),recovery_counts=dict(recovery_roles),extractions=extracts))
    return dict(schema="mathlab.gio002.rooted-codegrees.v1",parent=PARENT,cases=cases,
                claim="FIVE_OWNER_UNIQUENESS_AND_RESILIENT_DEGREE_CAP_PROOF_CANDIDATE",
                finite_checks_not_all_order_proof=True,general_ASET_exponent=False)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",default="gio-rooted-codegrees.json")
    args=ap.parse_args()
    c=certificate()
    Path(args.out).write_text(json.dumps(c,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    for x in c["cases"]:
        print("ROOTED",x["kind"],x["scheme"],x["mask"],"edges",len(x["edges"]),
              "five",x["five_subsets"],"D",x["physical_max_degree"],
              "roles",{r:v["maximum"] for r,v in x["role_degrees"].items()},
              "caps",[(z["cap"],len(z["selected"])) for z in x["extractions"]])
