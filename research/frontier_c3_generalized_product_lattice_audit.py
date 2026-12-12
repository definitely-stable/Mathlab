"""Independent four-group full integer-lattice audit (optional NumPy).

Given the already qualified graph, do not import the primary checker,
AM-GM algorithm, numerical optimizer, or generator. Enumerate every
positive cardinality vector, filter by exact integer inequalities and
conditional states, and recompute every rational capacity from sets.
Only sizes with product > the verified incumbent need be retained.
"""
from collections import Counter
from hashlib import sha256
from math import prod
import json


def need(ok):
    if not ok:raise ArithmeticError("independent four-group proof")


def audit_four(D,E,c):
    import numpy as np
    need(len(D)==4 and c["groups"]==4 and c["method"]=="conditioned" and c["scale"]==2**20)
    need(all(tuple(d)==tuple(sorted(set(d))) and all(type(p) is int and 0<=p<51 for p in d) for d in D))
    N=tuple(map(len,D));A={51*j+p for j,d in enumerate(D) for p in d}
    E=tuple(tuple(e) for e in E);F=tuple(map(frozenset,E))
    need(all(2<=len(e)<=4 and len(e)==len(set(e)) and set(e)<=A and
             len({v//51 for v in e})==len(e) for e in E))
    need(c["graph_sha256"]==sha256(json.dumps((D,E),separators=(",",":")).encode()).hexdigest())
    M={51*j+p for j,d in enumerate(c["domains"]) for p in d}
    need(len(c["domains"])==4 and all(tuple(d)==tuple(sorted(set(d))) and
         all(type(p) is int and 0<=p<51 for p in d) for d in c["domains"]))
    lower=prod(map(len,c["domains"]));need(lower==c["lower"] and M<=A and not any(e<=M for e in F))
    need(prod(N)<=51**4 and 1<=len(c["nodes"])<=161)
    L=np.indices(N,dtype=np.int16).reshape(4,-1).T+1
    V=np.prod(L,axis=1,dtype=np.int64);keep=V>lower;L=L[keep];V=V[keep]
    seen=set();leaves=[];exact_leaves=[];stats=Counter();relax=[]
    def visit(i,K,X,L,V,prior,depth):
        need(type(i) is int and 0<=i<len(c["nodes"]) and i not in seen)
        seen.add(i);n=c["nodes"][i];stats["depth"]=max(stats["depth"],depth)
        before=set(X);X=set(X)
        while True:
            R={e-K for e in F if not e&X}
            if frozenset() in R:break
            units={next(iter(e)) for e in R if len(e)==1}
            if not units:break
            X|=units
        stats["forced"]+=len(X-before)
        need(tuple(n["keep"])==tuple(sorted(K)) and tuple(n["removed"])==tuple(sorted(X)))
        if frozenset() in R:
            need(n["conflict"] is True and n["upper"]==0 and not n["children"] and
                 n["branch"] is None and not n["cuts"] and not n["cycles"])
            leaves.append(0);exact_leaves.append(0);return
        need(n["conflict"] is False)
        # Independent strict subset elimination, not submask enumeration.
        R=sorted((e for e in R if not any(f<e for f in R)),
                 key=lambda e:(len(e),sum(1<<v for v in e)))
        rows=[(tuple(sorted(e)),1) for e in R];pairs={e for e in R if len(e)==2};cy=set()
        for cycle in n["cycles"]:
            cycle=tuple(cycle);m=frozenset(cycle)
            need(len(cycle) in (3,5,7) and len(cycle)==len(m) and m not in cy and
                 all(frozenset((a,b)) in pairs for a,b in zip(cycle,cycle[1:]+cycle[:1])))
            cy.add(m);rows.append((tuple(sorted(cycle)),(len(cycle)+1)//2))
        stats["cycles"]+=len(cy);U=A-X
        Ns=tuple(sum(v//51==j for v in U) for j in range(4))
        Ks=tuple(sum(v//51==j for v in K) for j in range(4))
        keep=np.all((L<=Ns)&(L>=Ks),axis=1);L=L[keep];V=V[keep]
        for cut in n["cuts"]:
            stats["cuts"]+=1;w=tuple(cut["weights"]);used=Counter();z=0;idx=[]
            need(len(w)==4 and any(w) and all(type(x) is int and 0<=x<=4 for x in w))
            for j,a in cut["packing"]:
                need(type(j) is int and 0<=j<len(rows) and type(a) is int and 0<a<=4*2**20)
                idx.append(j);e,r=rows[j];need(set(e)<=U-K)
                used.update({v:a for v in e});z+=a*r;stats["coefficients"]+=1
            need(idx==sorted(set(idx)) and all(a<=w[v//51]*2**20 for v,a in used.items()))
            rhs=sum(a*b for a,b in zip(w,Ns))-(z+2**20-1)//2**20
            need(rhs==cut["rhs"])
            # int16 dot safe: at most 4 groups * 4 weight * 51 values.
            keep=L@np.array(w,dtype=np.int16)<=rhs;L=L[keep];V=V[keep]
        exact=int(V.max()) if len(V) else 0
        need(exact<=n["upper"]<=prior and 0<=n["floor"]<=lower)
        relax.append((i,exact,n["upper"]))
        if n["branch"] is None:
            need(not n["children"]);leaves.append(n["upper"]);exact_leaves.append(exact);return
        v=n["branch"];need(v in U-K and any(v in e for e in R) and len(n["children"])==2)
        visit(n["children"][0],K|{v},X,L,V,n["upper"],depth+1)
        visit(n["children"][1],K,X|{v},L,V,n["upper"],depth+1)
    visit(0,set(),set(),L,V,prod(N),0)
    need(len(seen)==len(c["nodes"]) and max([lower]+leaves)==c["upper"] and
         c["root_upper"]==c["nodes"][0]["upper"] and
         c["status"]==("COMPLETE" if lower==c["upper"] else "BOUNDED"))
    return dict(status="VALID",lower=lower,upper=max([lower]+exact_leaves),
                cardinalities=prod(N),nodes=len(seen),leaves=len(leaves),
                closed=sum(b<=lower for b in leaves),root_relaxation_above_incumbent=relax[0][1] if relax else 0,
                slack_nodes=sum(b>v and b>lower for _,v,b in relax),**stats)
