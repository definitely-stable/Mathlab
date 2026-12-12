"""Integer-only checker for conditioned product-cover proofs.

Trust boundary: a qualified signed tensor, literal graph reconstruction,
finite residual reductions, checked odd cycles and rational capacities.
"""
from math import prod
from frontier_c3_product_cover_certificate import (
    SCALE,MAX_CUTS,need,bits,sizes,mask,domain_mask,graph,graph_id,
    packing_cut,merge_cuts,audit as parent_audit)

MAX_NODES=161
MAX_CYCLES=512


def residual(E,A,K,X):
    """Unit closure and subsumption. E contains original edge masks."""
    need(not K&X and not (K|X)&~A)
    while True:
        R={e&~K for e in E if not e&X}
        if 0 in R:return X,None
        forced=0
        for e in R:
            if e.bit_count()==1:forced|=e
        if not forced:break
        X|=forced
    pairs={e for e in R if e.bit_count()==2}
    R={e for e in R if e.bit_count()==2 or not any(p&e==p for p in pairs)}
    return X,tuple(sorted(R,key=lambda e:(e.bit_count(),e)))


def local_rows(R,cycles):
    """Each extra row is justified by an explicitly listed simple odd cycle."""
    rows=[(tuple(bits(e)),1) for e in R];seen=set()
    pairs={e for e in R if e.bit_count()==2}
    need(len(cycles)<=MAX_CYCLES)
    for cycle in cycles:
        c=tuple(cycle);m=mask(c)
        need(len(c) in (3,5,7) and len(set(c))==len(c) and
             all(type(v) is int and 0<=v<153 for v in c) and m not in seen)
        need(all(mask((a,b)) in pairs for a,b in zip(c,c[1:]+c[:1])))
        seen.add(m);rows.append((tuple(sorted(c)),(len(c)+1)//2))
    return tuple(rows)


def lattice(N,K,C,compatible):
    """Exact cardinality relaxation with both lower and upper sizes."""
    best=0;arg=(0,0,0)
    for a in range(max(1,K[0]),N[0]+1):
        for b in range(max(1,K[1]),N[1]+1):
            c=N[2];floor=max(1,K[2])
            for (x,y,z),rhs in C.items():
                t=rhs-x*a-y*b
                if z:c=min(c,t//z)
                elif t<0:c=0
                if c<floor:break
            if c>=floor and a*b*c>best:best=a*b*c;arg=(a,b,c)
    return min(best,compatible),arg


def audit(C,cert):
    """No numerical solver, no generator or cycle discovery imported."""
    D,E,compatible=graph(C);A=domain_mask(D);em=tuple(map(mask,E))
    need(cert["graph_sha256"]==graph_id(D,E) and cert["scale"]==SCALE)
    prior=cert["prior"]
    p=parent_audit(C,prior) if prior is not None else None
    global_cap=p["upper"] if p else compatible
    root_cuts={}
    if prior is not None:
        # Parent audit independently validates every root inequality.
        root_cuts=merge_cuts({},((tuple(c["weights"]),c["rhs"]) for c in prior["nodes"][0]["cuts"]))
    M=domain_mask(cert["domains"])
    need(not M&~A and not any(e&M==e for e in em))
    lower=prod(sizes(M));need(cert["lower"]==lower)
    nodes=cert["nodes"];node_cap=cert["node_cap"];cycle_cap=cert["cycle_cap"];path_cap=cert["path_cap"]
    need(type(node_cap) is int and 1<=len(nodes)<=node_cap<=MAX_NODES and
         type(cycle_cap) is int and 0<=cycle_cap<=MAX_CYCLES and
         type(path_cap) is int and 0<=path_cap<=50000)
    need(type(cert["path_work"]) is int and 0<=cert["path_work"]<=len(nodes)*path_cap)
    seen=set();leaves=[];cuts=coefficients=cycles=forced=conflicts=splits=0
    def visit(i,K,X,anc):
        nonlocal cuts,coefficients,cycles,forced,conflicts,splits
        need(type(i) is int and 0<=i<len(nodes) and i not in seen)
        seen.add(i);n=nodes[i];before=X;X,R=residual(em,A,K,X)
        forced+=(X^before).bit_count()
        need(tuple(n["keep"])==tuple(bits(K)) and tuple(n["removed"])==tuple(bits(X)))
        U=A&~X;branch=n["branch"];children=n["children"]
        if R is None:
            conflicts+=1
            need(n["conflict"] is True and not n["cycles"] and not n["cuts"] and
                 n["upper"]==0 and branch is None and not children)
            leaves.append(0);return
        need(n["conflict"] is False and len(n["cuts"])<=MAX_CUTS)
        need(len(n["cycles"])<=cycle_cap)
        rows=local_rows(R,n["cycles"]);cycles+=len(n["cycles"])
        # Rows contain only unassigned vertices. Kept vertices may not
        # be charged in additional deletion packing.
        need(all(not K&mask(e) for e,r in rows))
        C=merge_cuts(anc,(packing_cut(rows,U,c) for c in n["cuts"]))
        cuts+=len(n["cuts"]);coefficients+=sum(len(c["packing"]) for c in n["cuts"])
        b=min(global_cap,lattice(sizes(U),sizes(K),C,compatible)[0])
        need(n["upper"]==b)
        if branch is None:
            need(not children);leaves.append(b);return
        need(type(branch) is int and 0<=branch<153 and (U&~K)>>branch&1 and
             any(e>>branch&1 for e in R) and len(children)==2)
        splits+=1
        visit(children[0],K|1<<branch,X,C)
        visit(children[1],K,X|1<<branch,C)
    visit(0,0,0,root_cuts)
    need(len(seen)==len(nodes))
    upper=max(leaves);need(lower<=upper and cert["upper"]==upper and
                           cert["root_upper"]==nodes[0]["upper"])
    need(cert["status"]==("COMPLETE" if lower==upper else "BOUNDED"))
    return dict(status="VALID",lower=lower,upper=upper,root_upper=nodes[0]["upper"],
                nodes=len(nodes),leaves=len(leaves),splits=splits,cuts=cuts,coefficients=coefficients,
                cycles=cycles,forced=forced,conflicts=conflicts,prior_upper=global_cap)
