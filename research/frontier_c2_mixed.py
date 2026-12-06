"""C2-mixed: exact pencil loss, mixed-role bounds and theorem-C input gate."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
from math import comb

from frontier_c2_anchor import (anchor_projection_table, endpoint_certificate,
                                role_bounds, role_counts)
from frontier_c2_codegrees import max_codegrees
from hyp105_aa4_branch_a_integrated_referee import actual_edges


def _int(x,lo=0):
    return type(x) is int and x>=lo


def _ceil(x):
    x=Q(x)
    return -(-x.numerator//x.denominator)


def pencil_tables(model):
    P,L=Counter(),Counter()
    for p,l in model["flags"]:
        P.update((l,x) for x in model["f"][p])
        L.update((p,y) for y in model["g"][l])
    SP=sum(v*v for v in P.values())
    SL=sum(v*v for v in L.values())
    return P,L,SP,SL


def bad_endpoint_pairs(model,H,tables=None):
    if not _int(H,1):
        raise ValueError("positive integer pencil cap required")
    P,L,SP,SL=pencil_tables(model) if tables is None else tables
    bad=set()
    for (q,z),(p,l) in model["projection"].items():
        if (any(P[l,x]>H for x in model["f"][q]) or
                any(L[p,y]>H for y in model["g"][z])):
            bad.add((q,z))
    charge=model["s"]*model["t"]*(sum(v for v in P.values() if v>H)
                                  +sum(v for v in L.values() if v>H))
    upper=Q(model["s"]*model["t"]*(SP+SL),H+1)
    if not len(bad)<=charge<=upper:
        raise ArithmeticError("bad endpoint loss bound failed")
    return bad,charge,upper


def core_conflict_cap(model,core):
    """Literal original J_C and physical neighbor-symbol clique check."""
    ids=tuple(core)
    if any(not _int(i) or i>=len(model["flags"]) for i in ids) or len(set(ids))!=len(ids):
        raise ValueError("invalid original core IDs")
    flags=model["flags"]
    degree=Counter()
    for i,j in combinations(ids,2):
        p,l=flags[i]
        q,z=flags[j]
        if ((p==q and set(model["g"][l])&set(model["g"][z])) or
                (l==z and set(model["f"][p])&set(model["f"][q]))):
            degree[i]+=1
            degree[j]+=1
    K=max(degree.values(),default=0)
    adj,owner=actual_edges(model,ids)
    d=max(1,max(map(len,adj.values()),default=0))
    mx=0
    for u,neighbors in adj.items():
        for axis in (0,1):
            counts=Counter(v[axis] for v in neighbors)
            mx=max(mx,max(counts.values(),default=0))
            if any(n>K+1 for n in counts.values()):
                raise ArithmeticError("neighbor-symbol clique bound failed")
    return dict(K=K,L=K+1,d=d,max_symbol_neighbors=mx)


def mixed_bounds(s,t,d,K,H):
    if any(not _int(x,1) for x in (s,t,d,H)) or not _int(K):
        raise ValueError("invalid integer model parameters")
    b=role_bounds(s,t,d)
    L=K+1
    M11=8*d*L+4*H*H+8*(s+2)*L*L
    M22=max(16,4*L)
    mixed=dict(b["mixed"])
    mixed[1,1]=min(mixed[1,1],M11)
    mixed[2,2]=min(mixed[2,2],M22)
    total={j:sum(comb(j,a)*mixed[a,j-a] for a in range(max(0,j-3),min(3,j)+1))
           for j in range(1,6)}
    total[6]=1
    return dict(residual=b["residual"],anchor=b["anchor"],mixed=mixed,total=total,
                M11=M11,M22=M22)


def _root5(n):
    lo,hi=0,1
    while hi**5<=n:
        hi*=2
    while hi-lo>1:
        mid=(lo+hi)//2
        if mid**5<=n:
            lo=mid
        else:
            hi=mid
    return lo


def container_gate(N,e,upper,r):
    """Exact Campos–Samotij Theorem C sufficient input, not container builder."""
    if not _int(N,6) or not _int(e,1) or e>comb(N,6) or not _int(r,1):
        raise ValueError("nonempty simple sixgraph input required")
    if set(upper)!=set(range(1,7)) or any(not _int(x,1) for x in upper.values()):
        raise ValueError("six positive integer valid codegree upper bounds required")
    u=_root5(r*r)
    B=max(6,max(_ceil(Q(N*upper[j]*u**(j-1),e)) for j in range(1,7)))
    tau=Q(32*B*36,u)
    rhs={j:B*Q(e,N)*Q(1,u)**(j-1) for j in range(1,7)}
    if any(upper[j]>rhs[j] for j in rhs):
        raise ArithmeticError("theorem-C inequality failed")
    admissible=0<tau<1
    return dict(u=u,B=B,tau=tau,rhs=rhs,admissible=admissible,
                fingerprint_size_bound=(tau*N).__floor__() if admissible else None,
                container_size_bound=(Q(N)*(1-Q(1,2*B))).__floor__() if admissible else None)


def mixed_certificate(model,available,core=None,H=None):
    ep=endpoint_certificate(model,available,core)
    F0=ep["selected_rows"]
    P,L,SP,SL=pencil_tables(model)
    if H is None:
        # Instance-specific finite retention certificate; theorem fixes H before geometry.
        H=max(1,_ceil(Q(2*model["s"]*model["t"]*(SP+SL),max(1,len(F0)))))
    bad,charge,upper=bad_endpoint_pairs(model,H,(P,L,SP,SL))
    projection=anchor_projection_table(model)
    F=tuple(row for row in F0 if projection[row[2]] not in bad)
    if len(F0)-len(F)>len(bad):
        raise ArithmeticError("endpoint-simple loss violated")
    core_cap=core_conflict_cap(model,ep["core"])
    bounds=mixed_bounds(model["s"],model["t"],core_cap["d"],core_cap["K"],H)
    roles=role_counts(F)
    deg=max_codegrees(range(len(model["flags"])),(row[0] for row in F),6)
    if any(v>bounds["mixed"][key] for key,v in roles.items()):
        raise ArithmeticError("mixed role bound violated")
    if any(v>bounds["total"][j] for j,v in deg.items()):
        raise ArithmeticError("total codegree bound violated")
    gate=container_gate(len(model["flags"]),len(F),bounds["total"],
                        min(model["s"],model["t"])) if F else None
    return dict(H=H,SP=SP,SL=SL,bad=bad,charge=charge,loss_upper=upper,
                before=F0,after=F,core=ep["core"],available=ep["available"],
                core_cap=core_cap,bounds=bounds,actual_roles=roles,actual_degrees=deg,
                container_gate=gate)
