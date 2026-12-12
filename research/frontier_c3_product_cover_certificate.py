"""Integer-only independent verifier of product-cover certificates.

The input signed tensor must already be qualified. No optimizer, numpy,
floating point, or search heuristic is imported in this module.
"""
from hashlib import sha256
from itertools import product
from math import prod
import json

SCALE=1<<20
MAX_NODES=81
MAX_CUTS=124
GROUPS=tuple(((1<<51)-1)<<(51*i) for i in range(3))


def need(ok):
    if not ok:raise ArithmeticError("invalid product-cover certificate")


def bits(m):
    while m:
        b=m&-m;yield b.bit_length()-1;m^=b


def sizes(m):
    return tuple((m&g).bit_count() for g in GROUPS)


def mask(v):
    return sum(1<<i for i in v)


def domain_mask(D):
    need(len(D)==3 and all(tuple(d)==tuple(sorted(set(d))) and
         all(type(p) is int and 0<=p<51 for p in d) for d in D))
    return mask(51*i+p for i,d in enumerate(D) for p in d)


def graph(C):
    """Reconstruct exactly the essential rank2/3 hypergraph from counts."""
    bad={m:set() for m in range(1,8)};seen=set()
    expected={(m,s,t) for m in range(1,8) for s in range(1,8)
              if s&m==s and s&(m&-m) for t in (2,3)
              if max(s.bit_count(),(m^s).bit_count())<=t}
    for key,row in C:
        m,s,t=key;k=tuple(key)
        need(k in expected and k not in seen);seen.add(k)
        need(tuple(i for i,c in row)==tuple(sorted(set(i for i,c in row))))
        for i,c in row:
            need(type(i) is int and type(c) is int and 0<=i<51**m.bit_count() and c>0)
            bad[m].add(i)
    need(seen==expected)
    D=tuple(tuple(p for p in range(51) if p not in bad[1<<i]) for i in range(3))
    pairs={(51*i+p,51*j+q) for i,j in ((0,1),(0,2),(1,2))
           for p,q in product(D[i],D[j]) if 51*p+q in bad[(1<<i)|(1<<j)]}
    E=set(pairs);compatible=0
    for p,q,z in product(*D):
        a,b,c=p,51+q,102+z
        if any(e in pairs for e in ((a,b),(a,c),(b,c))):continue
        if (51*p+q)*51+z in bad[7]:E.add((a,b,c))
        else:compatible+=1
    E=tuple(sorted(E,key=lambda e:(len(e),e)))
    return D,E,compatible


def constraints(D,E):
    """Every row is a rank-one edge or a rank-two literal pair triangle."""
    pairs={e for e in E if len(e)==2}
    triangles=tuple((a,51+b,102+c) for a,b,c in product(*D)
                    if {(a,51+b),(a,102+c),(51+b,102+c)}<=pairs)
    return tuple((e,1) for e in E)+tuple((e,2) for e in triangles)


def graph_id(D,E):
    return sha256(json.dumps((D,E),separators=(",",":")).encode()).hexdigest()


def packing_cut(rows,avail,cut):
    """Return exact surviving-cardinality inequality w dot s <= rhs."""
    w=tuple(cut["weights"]);pairs=tuple(tuple(p) for p in cut["packing"])
    need(len(w)==3 and any(w) and all(type(x) is int and 0<=x<=4 for x in w))
    need(tuple(i for i,a in pairs)==tuple(sorted(set(i for i,a in pairs))))
    used=[0]*153;numerator=0
    for i,a in pairs:
        need(type(i) is int and 0<=i<len(rows) and type(a) is int and 0<a<=4*SCALE)
        e,k=rows[i]
        need(all(avail>>v&1 for v in e))
        for v in e:used[v]+=a
        numerator+=k*a
    need(all(a<=w[v//51]*SCALE for v,a in enumerate(used)))
    deletion=(numerator+SCALE-1)//SCALE
    rhs=sum(a*b for a,b in zip(w,sizes(avail)))-deletion
    need(cut["rhs"]==rhs)
    return w,rhs


def merge_cuts(old,new):
    C=dict(old)
    for w,b in new:C[w]=min(C.get(w,b),b)
    return C


def cardinality_upper(N,C,compatible):
    """Exhaust all first two positive cardinalities, exact max third.
    Only nonnegative weights. Zero-weight third constraints checked too.
    """
    if not all(N):return 0
    best=0;rows=tuple(C.items())
    for a in range(1,N[0]+1):
        for b in range(1,N[1]+1):
            c=N[2]
            for (x,y,z),rhs in rows:
                t=rhs-x*a-y*b
                if z:c=min(c,t//z)
                elif t<0:c=0
                if c<=0:break
            if c>0:best=max(best,a*b*c)
    return min(best,compatible)


def audit(C,cert):
    """Recompute every cut and lattice bound; verify exhaustive edge branches.

    A leaf may remain unresolved, but its certified upper bound is
    retained. COMPLETE means lower==upper, not necessarily every leaf
    is solved. All ancestors' cuts remain valid at descendants.
    """
    D,E,compatible=graph(C);avail=domain_mask(D);rows=constraints(D,E)
    need(cert["graph_sha256"]==graph_id(D,E))
    need(cert["scale"]==SCALE and cert["compatible"]==compatible)
    need(cert["edges"]==len(E) and cert["triangles"]==len(rows)-len(E))
    M=domain_mask(cert["domains"])
    need(not M&~avail and not any(mask(e)&M==mask(e) for e in E))
    lower=prod(sizes(M));need(cert["lower"]==lower)
    nodes=cert["nodes"];need(1<=len(nodes)<=MAX_NODES)
    seen=set();leaves=[];cuts=0;coefficients=0
    def visit(i,U,ancestor,depth):
        nonlocal cuts,coefficients
        need(type(i) is int and 0<=i<len(nodes) and i not in seen and depth<=MAX_NODES)
        seen.add(i);node=nodes[i]
        need(tuple(node["removed"])==tuple(bits(avail&~U)))
        need(len(node["cuts"])<=MAX_CUTS)
        C=merge_cuts(ancestor,(packing_cut(rows,U,c) for c in node["cuts"]))
        cuts+=len(node["cuts"]);coefficients+=sum(len(c["packing"]) for c in node["cuts"])
        b=cardinality_upper(sizes(U),C,compatible);need(node["upper"]==b)
        branch=node["branch"];children=node["children"]
        if branch is None:
            need(not children);leaves.append(b);return
        e=tuple(branch);need(e in E and all(U>>v&1 for v in e) and len(children)==len(e))
        for v,j in zip(e,children):visit(j,U^(1<<v),C,depth+1)
    visit(0,avail,{},0)
    need(len(seen)==len(nodes))
    upper=max(leaves);need(lower<=upper and cert["upper"]==upper)
    need(cert["root_upper"]==nodes[0]["upper"])
    need(cert["status"]==("COMPLETE" if lower==upper else "BOUNDED"))
    return dict(status="VALID",lower=lower,upper=upper,root_upper=nodes[0]["upper"],
                nodes=len(nodes),leaves=len(leaves),cuts=cuts,coefficients=coefficients)
