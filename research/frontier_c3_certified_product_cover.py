"""Untrusted LP proposal + exact integer certificate validation.

SciPy is optional outside this experimental generator. The independent
verifier needs only Python standard library. No solver infeasibility or
optimality status is used as a proof.
"""
from collections import Counter
from itertools import product
from math import gcd,prod
import heapq
import random

from frontier_c3_product_cover_certificate import (
    SCALE,MAX_NODES,graph,constraints,graph_id,bits,sizes,mask,domain_mask,
    packing_cut,merge_cuts,cardinality_upper,audit)

ROOT_WEIGHTS=tuple(w for w in product(range(5),repeat=3) if any(w) and gcd(*w)==1)
CHILD_WEIGHTS=((1,1,1),(2,2,1),(2,1,1),(1,2,1),(1,1,2),
               (3,3,2),(3,2,2),(2,3,2),(2,2,3))


def improve(D,E,incumbent,attempts=1500,seed=926):
    """Bounded randomized proposal; safe verification is independent."""
    if type(attempts) is not int or not 0<=attempts<=1500:raise ValueError("attempt cap")
    A=domain_mask(D);M=domain_mask(incumbent)
    em=tuple(mask(e) for e in E);inc=[0]*153;V=list(bits(A))
    if M&~A or any(e&M==e for e in em):raise ValueError("unsafe incumbent")
    for j,e in enumerate(E):
        for v in e:inc[v]|=1<<j
    rng=random.Random(seed)
    def extend(m,order):
        for v in order:
            if not m>>v&1 and not any(em[i]&(m|1<<v)==em[i] for i in bits(inc[v])):m|=1<<v
        return m
    best=prod(sizes(M))
    for j in range(attempts):
        if j%2 and M.bit_count()>=2:
            m=M
            for v in rng.sample(list(bits(m)),rng.randint(2,min(15,m.bit_count()))):m^=1<<v
        else:
            m=A;rest=(1<<len(E))-1;weights=[rng.uniform(.4,1.6) for _ in range(3)]
            while rest:
                n=sizes(m);cand=[v for v in bits(m) if n[v//51]>1 and inc[v]&rest]
                if not cand:break
                v=max(cand,key=lambda v:(inc[v]&rest).bit_count()*n[v//51]*weights[v//51]*rng.uniform(.6,1.4))
                m^=1<<v;rest&=~inc[v]
            if rest:continue
        order=V.copy();rng.shuffle(order);m=extend(m,order)
        p=prod(sizes(m))
        if p>best:best=p;M=m
    return tuple(tuple(v%51 for v in bits(M) if v//51==i) for i in range(3))


def certify(C,incumbent,attempts=1500,node_cap=41,proposer="lp"):
    """Generate a finite proof tree; every unsplit leaf retains an upper bound."""
    if type(node_cap) is not int or not 1<=node_cap<=MAX_NODES:raise ValueError("node cap")
    if proposer not in ("lp","greedy"):raise ValueError("proposer")
    D,E,compatible=graph(C);A=domain_mask(D);rows=constraints(D,E)
    M=improve(D,E,incumbent,attempts=attempts)
    lower=prod(map(len,M));V=tuple(bits(A));ids={v:i for i,v in enumerate(V)}
    # Exact greedy packing available without optional numerical packages.
    if proposer=="lp":
        import numpy as np
        from scipy.optimize import linprog
        mat=np.zeros((len(rows),len(V)))
        for j,(e,k) in enumerate(rows):
            for v in e:mat[j,ids[v]]=1
        rhs=np.array([k for e,k in rows])
    nodes=[];queue=[];states={};queries=0
    def propose(U,w,live):
        nonlocal queries
        cap=[w[v//51]*SCALE for v in range(153)];Y={}
        if proposer=="lp" and live:
            queries+=1
            q=linprog(np.array([w[v//51] for v in V]),A_ub=-mat[live],
                      b_ub=-rhs[live],bounds=(0,None),method="highs")
            if q.success:
                for j,y in zip(live,-q.ineqlin.marginals):
                    if np.isfinite(y) and y>0:
                        # Clamp each proposal to exact residual vertex capacity.
                        e,k=rows[j];a=min(int(y*SCALE),min(cap[v] for v in e))
                        if a>0:
                            Y[j]=a
                            for v in e:cap[v]-=a
        # Fill any residual capacities exactly. Never trust a float bound.
        for j in sorted(live,key=lambda j:(-rows[j][1],len(rows[j][0]),j)):
            e,k=rows[j];a=min(cap[v] for v in e)
            if a:
                Y[j]=Y.get(j,0)+a
                for v in e:cap[v]-=a
        cut=dict(weights=w,packing=tuple(sorted(Y.items())),
                 rhs=sum(a*b for a,b in zip(w,sizes(U)))-
                 (sum(rows[j][1]*a for j,a in Y.items())+SCALE-1)//SCALE)
        packing_cut(rows,U,cut)
        return cut
    def add(U,ancestor,root=False):
        live=[j for j,(e,k) in enumerate(rows) if all(U>>v&1 for v in e)]
        cuts=tuple(propose(U,w,live) for w in (ROOT_WEIGHTS if root else CHILD_WEIGHTS))
        merged=merge_cuts(ancestor,(packing_cut(rows,U,c) for c in cuts))
        b=cardinality_upper(sizes(U),merged,compatible)
        i=len(nodes);nodes.append(dict(removed=tuple(bits(A&~U)),cuts=cuts,upper=b,branch=None,children=()))
        states[i]=(U,merged)
        heapq.heappush(queue,(-b,i))
        return i
    add(A,{},True)
    while queue and -queue[0][0]>lower:
        b,i=heapq.heappop(queue);U,merged=states[i]
        live=[e for e in E if all(U>>v&1 for v in e)]
        if not live:continue
        degree=Counter(v for e in live for v in e)
        edge=max(live,key=lambda e:(-len(e),sum(degree[v] for v in e),e))
        if len(nodes)+len(edge)>node_cap:break
        children=tuple(add(U^(1<<v),merged) for v in edge)
        nodes[i]["branch"]=edge;nodes[i]["children"]=children
    upper=max(n["upper"] for n in nodes if n["branch"] is None)
    if lower>upper:raise ArithmeticError("proposal bounds")
    q=dict(status="COMPLETE" if lower==upper else "BOUNDED",graph_sha256=graph_id(D,E),
           scale=SCALE,compatible=compatible,edges=len(E),triangles=len(rows)-len(E),
           domains=M,lower=lower,upper=upper,root_upper=nodes[0]["upper"],
           nodes=nodes,proposer=proposer,lp_queries=queries,attempts=attempts,node_cap=node_cap)
    audit(C,q)
    return q
