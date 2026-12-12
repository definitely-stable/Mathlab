"""Generalized product-cover generator. All LP output is untrusted proposal."""
from collections import Counter
from itertools import product
from math import gcd,prod
import heapq
from frontier_c3_generalized_product_certificate import (
    SCALE,MAX_NODES,MAX_LATTICE,MAX_COMPONENT_WORK,graph,graph_id,validate,
    bits,mask,sizes,domains,domain_mask,residual,rows_for,packing_cut,merge,
    lattice,component_exact,audit)


def directions(k,root):
    one=(1,)*k
    if root and k<=4:
        return tuple(w for w in product(range(3),repeat=k) if any(w) and gcd(*w)==1)
    out={one}
    for i in range(k):
        for v in (0,2):out.add(one[:i]+(v,)+one[i+1:])
        if root:out.add(tuple(int(j==i) for j in range(k)))
    if root:
        for i in range(k):
            for j in range(i+1,k):out.add(tuple(int(t in (i,j)) for t in range(k)))
    return (one,)+tuple(sorted(out-{one}))


def odd_cycles(R,k,cap=128,path_cap=20000):
    adj=[0]*(51*k)
    for e in R:
        if e.bit_count()==2:
            a,b=tuple(bits(e));adj[a]|=1<<b;adj[b]|=1<<a
    out=[];seen=set();work=0
    for length in (3,5,7):
        def walk(path,M):
            nonlocal work
            if work>=path_cap or len(out)>=cap:return
            work+=1;a=path[0];b=path[-1]
            if len(path)==length:
                if adj[b]>>a&1 and path[1]<b and M not in seen:
                    seen.add(M);out.append(path)
                return
            for v in bits(adj[b]&~M&~((1<<(a+1))-1)):
                if work>=path_cap or len(out)>=cap:break
                walk(path+(v,),M|1<<v)
        for a in range(51*k):
            if work>=path_cap or len(out)>=cap:break
            if adj[a]:walk((a,),1<<a)
    return tuple(out)


def certify(D,E,incumbent,*,node_cap=81,lattice_cap=2048,
            component_cap=MAX_COMPONENT_WORK,proposer="lp"):
    A,em=validate(D,E);k=len(D);M=domain_mask(incumbent)
    if len(incumbent)!=k or M&~A or any(e&M==e for e in em):raise ValueError("unsafe incumbent")
    if (type(node_cap) is not int or not 1<=node_cap<=MAX_NODES or
            type(lattice_cap) is not int or not 0<=lattice_cap<=MAX_LATTICE or
            type(component_cap) is not int or not 0<=component_cap<=MAX_COMPONENT_WORK or
            proposer not in ("lp","greedy")):raise ValueError("solver envelope")
    base=dict(graph_sha256=graph_id(D,E),groups=k,scale=SCALE,component_cap=component_cap)
    x=component_exact(D,E,cap=component_cap)
    if x["status"]=="COMPLETE":
        z=dict(base,method="components",status="COMPLETE",domains=x["domains"],
               lower=x["volume"],upper=x["volume"],nodes=(),component_work=x["work"])
        audit(D,E,z);return z
    lower=prod(sizes(M,k));nodes=[];states={};Q=[];queries=0
    if proposer=="lp":
        import numpy as np
        from scipy.optimize import linprog
        from scipy.sparse import csr_matrix
    def propose(U,K,rows,W):
        nonlocal queries
        V=tuple(bits(U&~K));ids={v:i for i,v in enumerate(V)}
        if proposer=="lp" and rows:
            ii=[];jj=[]
            for i,(e,r) in enumerate(rows):
                for v in e:ii.append(i);jj.append(ids[v])
            mat=csr_matrix((np.ones(len(ii)),(ii,jj)),shape=(len(rows),len(V)))
            rhs=np.array([r for e,r in rows])
        cuts=[];fraction={}
        for w in W:
            cap=[w[v//51]*SCALE for v in range(51*k)];Y={}
            if proposer=="lp" and rows:
                queries+=1
                q=linprog(np.array([w[v//51] for v in V]),A_ub=-mat,b_ub=-rhs,
                          bounds=(0,None),method="highs")
                if q.success:
                    if w==(1,)*k:fraction=dict(zip(V,map(float,q.x)))
                    for i,y in enumerate(-q.ineqlin.marginals):
                        if np.isfinite(y) and y>0:
                            e,r=rows[i];a=min(int(y*SCALE),min(cap[v] for v in e))
                            if a:
                                Y[i]=a
                                for v in e:cap[v]-=a
            for i in sorted(range(len(rows)),key=lambda i:(-rows[i][1],len(rows[i][0]),i)):
                e,r=rows[i];a=min(cap[v] for v in e)
                if a:
                    Y[i]=Y.get(i,0)+a
                    for v in e:cap[v]-=a
            cut=dict(weights=w,packing=tuple(sorted(Y.items())),
                     rhs=sum(a*b for a,b in zip(w,sizes(U,k)))-
                         (sum(rows[i][1]*a for i,a in Y.items())+SCALE-1)//SCALE)
            packing_cut(rows,U,K,k,cut);cuts.append(cut)
        return tuple(cuts),fraction
    def candidate(U,K,R):
        m=U;rest=list(R)
        while rest:
            n=sizes(m,k);degree=Counter(v for e in rest for v in bits(e))
            v=max(degree,key=lambda v:(degree[v]*n[v//51],-v))
            m^=1<<v;rest=[e for e in rest if not e>>v&1]
        for v in bits(U&~m):
            z=m|1<<v
            if not any(e&z==e for e in em):m=z
        if K&~m or any(e&m==e for e in em):raise ArithmeticError("candidate")
        return m
    def add(K,X,C,prior,root=False):
        nonlocal M,lower
        X,R=residual(em,A,K,X);U=A&~X;i=len(nodes)
        cycles=();cuts=();merged=C;fraction={};work=0
        if R is None:b=0;floor=lower
        else:
            if all(sizes(U,k)):
                m=candidate(U,K,R);p=prod(sizes(m,k))
                if p>lower:lower=p;M=m
            floor=lower
            # Cheap first bound avoids LP when raw box is already closed.
            if min(prior,prod(sizes(U,k)))>lower and R:
                cycles=odd_cycles(R,k);rows=rows_for(R,cycles)
                cuts,fraction=propose(U,K,rows,directions(k,root))
                merged=merge(C,(packing_cut(rows,U,K,k,c) for c in cuts))
            b,work=lattice(sizes(U,k),sizes(K,k),merged,lattice_cap,floor)
            b=min(prior,b)
            if b>lower and R:
                degree=Counter(v for e in R for v in bits(e))
                v=max(degree,key=lambda v:(degree[v]*(.25+min(fraction.get(v,.5),1-fraction.get(v,.5))),-v))
                heapq.heappush(Q,(-b,i,v))
        nodes.append(dict(keep=tuple(bits(K)),removed=tuple(bits(X)),conflict=R is None,
                          cycles=cycles,cuts=cuts,upper=b,floor=floor,lattice_work=work,branch=None,children=()))
        states[i]=(K,X,merged)
        return i
    add(0,0,{},prod(map(len,D)),True)
    while Q and -Q[0][0]>lower and len(nodes)+2<=node_cap:
        b,i,v=heapq.heappop(Q);K,X,C=states[i]
        nodes[i]["branch"]=v
        nodes[i]["children"]=(add(K|1<<v,X,C,-b),add(K,X|1<<v,C,-b))
    upper=max([lower]+[n["upper"] for n in nodes if n["branch"] is None])
    z=dict(base,method="conditioned",status="COMPLETE" if lower==upper else "BOUNDED",
           domains=domains(M,k),lower=lower,upper=upper,root_upper=nodes[0]["upper"],
           nodes=nodes,node_cap=node_cap,lattice_cap=lattice_cap,proposer=proposer,lp_queries=queries)
    audit(D,E,z);return z
