"""Conditioned odd-cycle product-cover generator. LP is a proposal only."""
from collections import Counter
from itertools import product
from math import prod
import heapq

from frontier_c3_product_cover_certificate import (
    SCALE,graph,graph_id,bits,sizes,mask,domain_mask,packing_cut,merge_cuts,
    audit as parent_audit)
from frontier_c3_certified_product_cover import ROOT_WEIGHTS,CHILD_WEIGHTS,improve
from frontier_c3_conditioned_cover_certificate import (
    MAX_NODES,MAX_CYCLES,residual,local_rows,lattice,audit)


def odd_cycles(R,cycle_cap=256,path_cap=50000):
    """Bounded discovery of literal triangles, pentagons and heptagons.

    Missing cycles only weaken a relaxation; every emitted cycle is checked.
    """
    if (type(cycle_cap) is not int or not 0<=cycle_cap<=MAX_CYCLES or
            type(path_cap) is not int or not 0<=path_cap<=50000):raise ValueError("cycle cap")
    adj=[0]*153
    for e in R:
        if e.bit_count()==2:
            a,b=tuple(bits(e));adj[a]|=1<<b;adj[b]|=1<<a
    out=[];seen=set();work=0
    # Shortest first, canonical smallest start and direction.
    for length in (3,5,7):
        def walk(path,M):
            nonlocal work
            if work>=path_cap or len(out)>=cycle_cap:return
            work+=1;a=path[0];b=path[-1]
            if len(path)==length:
                if adj[b]>>a&1 and path[1]<b and M not in seen:
                    seen.add(M);out.append(tuple(path))
                return
            for v in bits(adj[b]&~M&~((1<<(a+1))-1)):
                if work>=path_cap or len(out)>=cycle_cap:break
                walk(path+(v,),M|1<<v)
        for a in range(153):
            if work>=path_cap or len(out)>=cycle_cap:break
            if adj[a]:walk((a,),1<<a)
    return tuple(out),work


def conditioned(C,incumbent,prior=None,node_cap=81,proposer="lp",
                attempts=300,cycle_cap=256,path_cap=50000):
    if (type(node_cap) is not int or not 1<=node_cap<=MAX_NODES or
            proposer not in ("lp","greedy") or type(attempts) is not int or not 0<=attempts<=1500 or
            type(cycle_cap) is not int or not 0<=cycle_cap<=MAX_CYCLES or
            type(path_cap) is not int or not 0<=path_cap<=50000):
        raise ValueError("conditioned envelope")
    D,E,compatible=graph(C);A=domain_mask(D);em=tuple(map(mask,E))
    global_cap=compatible;root_cuts={}
    if prior is not None:
        p=parent_audit(C,prior);global_cap=p["upper"]
        root_cuts=merge_cuts({},((tuple(c["weights"]),c["rhs"]) for c in prior["nodes"][0]["cuts"]))
        if p["lower"]>prod(map(len,incumbent)):incumbent=prior["domains"]
    M=domain_mask(improve(D,E,incumbent,attempts=attempts));lower=prod(sizes(M))
    if proposer=="lp":
        import numpy as np
        from scipy.optimize import linprog
        from scipy.sparse import csr_matrix
    nodes=[];queue=[];states={};queries=path_work=0
    def propose(U,K,rows,weights):
        nonlocal queries
        V=tuple(bits(U&~K));ids={v:i for i,v in enumerate(V)}
        if proposer=="lp" and rows:
            ii=[];jj=[]
            for j,(e,r) in enumerate(rows):
                for v in e:ii.append(j);jj.append(ids[v])
            mat=csr_matrix((np.ones(len(ii)),(ii,jj)),shape=(len(rows),len(V)))
            rhs=np.array([r for e,r in rows])
        cuts=[];fraction={}
        for w in weights:
            cap=[w[v//51]*SCALE for v in range(153)];Y={}
            if proposer=="lp" and rows:
                queries+=1
                q=linprog(np.array([w[v//51] for v in V]),A_ub=-mat,b_ub=-rhs,
                          bounds=(0,None),method="highs")
                if q.success:
                    if w==(1,1,1):fraction=dict(zip(V,map(float,q.x)))
                    for j,y in enumerate(-q.ineqlin.marginals):
                        if np.isfinite(y) and y>0:
                            e,r=rows[j];a=min(int(y*SCALE),min(cap[v] for v in e))
                            if a:
                                Y[j]=a
                                for v in e:cap[v]-=a
            for j in sorted(range(len(rows)),key=lambda j:(-rows[j][1],len(rows[j][0]),j)):
                e,r=rows[j];a=min(cap[v] for v in e)
                if a:
                    Y[j]=Y.get(j,0)+a
                    for v in e:cap[v]-=a
            cut=dict(weights=w,packing=tuple(sorted(Y.items())),
                     rhs=sum(a*b for a,b in zip(w,sizes(U)))-
                         (sum(rows[j][1]*a for j,a in Y.items())+SCALE-1)//SCALE)
            packing_cut(rows,U,cut);cuts.append(cut)
        return tuple(cuts),fraction
    def candidate(U,K,R):
        """Conditional greedy completion, then maximal reinsertion."""
        m=U;rest=list(R)
        while rest:
            n=sizes(m);degree=Counter(v for e in rest for v in bits(e))
            v=max(degree,key=lambda v:(degree[v]*n[v//51],-v))
            m^=1<<v;rest=[e for e in rest if not e>>v&1]
        for v in bits(U&~m):
            z=m|1<<v
            if not any(e&z==e for e in em):m=z
        if K&~m or any(e&m==e for e in em):raise ArithmeticError("conditional candidate")
        return m
    def add(K,X,anc,root=False):
        nonlocal M,lower,path_work
        X,R=residual(em,A,K,X);U=A&~X;i=len(nodes)
        cycles=();cuts=();merged=anc;fraction={}
        if R is None:b=0
        else:
            if all(sizes(U)):
                m=candidate(U,K,R);p=prod(sizes(m))
                if p>lower:lower=p;M=m
            b,arg=lattice(sizes(U),sizes(K),anc,compatible);b=min(b,global_cap)
            if b>lower and R:
                cycles,w=odd_cycles(R,cycle_cap,path_cap);path_work+=w
                rows=local_rows(R,cycles)
                weights=ROOT_WEIGHTS if root else CHILD_WEIGHTS
                cuts,fraction=propose(U,K,rows,weights)
                merged=merge_cuts(anc,(packing_cut(rows,U,c) for c in cuts))
                b,arg=lattice(sizes(U),sizes(K),merged,compatible);b=min(b,global_cap)
                # Select additional directions nearest to the reciprocal
                # size vector at the current lattice maximizer. Heuristic
                # ordering only; all resulting inequalities checked.
                if not root and b>lower and all(arg):
                    target=tuple(max(arg)/a for a in arg)
                    extra=tuple(sorted((w for w in ROOT_WEIGHTS if w not in weights and all(w)),
                        key=lambda w:(sum((w[j]/min(w)-target[j])**2 for j in range(3)),w))[:3])
                    more,_=propose(U,K,rows,extra);cuts+=more
                    merged=merge_cuts(merged,(packing_cut(rows,U,c) for c in more))
                    b=min(global_cap,lattice(sizes(U),sizes(K),merged,compatible)[0])
            if b>lower and R:
                degree=Counter(v for e in R for v in bits(e))
                v=max(degree,key=lambda v:(degree[v]*(.25+min(fraction.get(v,.5),1-fraction.get(v,.5))),-v))
                heapq.heappush(queue,(-b,i,v))
        nodes.append(dict(keep=tuple(bits(K)),removed=tuple(bits(X)),conflict=R is None,
                          cycles=cycles,cuts=cuts,upper=b,branch=None,children=()))
        states[i]=(K,X,merged)
        return i
    add(0,0,root_cuts,True)
    while queue and -queue[0][0]>lower and len(nodes)+2<=node_cap:
        _,i,v=heapq.heappop(queue);K,X,Cut=states[i]
        children=(add(K|1<<v,X,Cut),add(K,X|1<<v,Cut))
        nodes[i]["branch"]=v;nodes[i]["children"]=children
    upper=max(n["upper"] for n in nodes if n["branch"] is None)
    if lower>upper:raise ArithmeticError("conditioned bounds")
    out=dict(status="COMPLETE" if lower==upper else "BOUNDED",graph_sha256=graph_id(D,E),scale=SCALE,
             prior=prior,domains=tuple(tuple(v%51 for v in bits(M) if v//51==i) for i in range(3)),
             lower=lower,upper=upper,root_upper=nodes[0]["upper"],nodes=nodes,
             node_cap=node_cap,cycle_cap=cycle_cap,path_cap=path_cap,
             proposer=proposer,lp_queries=queries,path_work=path_work)
    audit(C,out);return out
