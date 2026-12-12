"""Independent integer-only certificate verifier, k<=8, rank<=6.

Trust boundary: qualified signed tensor. No numerical optimizer imported.
"""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import prod
import heapq
import json

SCALE=1<<20
FULL=(1<<51)-1
MAX_NODES=161
MAX_CUTS=256
MAX_CYCLES=256
MAX_LATTICE=4096
MAX_COMPONENT_WORK=500_000


def need(ok):
    if not ok:raise ArithmeticError("invalid generalized product certificate")


def bits(m):
    while m:
        b=m&-m;yield b.bit_length()-1;m^=b


def mask(v):return sum(1<<j for j in v)


def groups(k):return tuple(FULL<<(51*j) for j in range(k))


def sizes(m,k):return tuple((m&g).bit_count() for g in groups(k))


def domains(m,k):return tuple(tuple(bits(m>>51*j&FULL)) for j in range(k))


def domain_mask(D):
    need(1<=len(D)<=8 and all(tuple(d)==tuple(sorted(set(d))) and
         all(type(p) is int and 0<=p<51 for p in d) for d in D))
    return mask(51*j+p for j,d in enumerate(D) for p in d)


def graph(C,k):
    """Reconstruct minimal forbidden tuples without the compiler's reducer."""
    need(type(k) is int and 1<=k<=8)
    expected={(m,s,t) for m in range(1,1<<k) if m.bit_count()<=6
              for s in range(1,1<<k) if s&m==s and s&(m&-m)
              for t in (2,3) if max(s.bit_count(),(m^s).bit_count())<=t}
    raw=set();seen=set()
    for key,row in C:
        m,s,t=key;key=tuple(key)
        need(key in expected and key not in seen);seen.add(key)
        need(tuple(i for i,c in row)==tuple(sorted(set(i for i,c in row))))
        active=tuple(bits(m))
        for idx,c in row:
            need(type(idx) is int and type(c) is int and 0<=idx<51**len(active) and c>0)
            a=[]
            for j in reversed(active):a.append(51*j+idx%51);idx//=51
            raw.add(tuple(reversed(a)))
    need(seen==expected)
    E=set()
    for e in sorted(raw,key=lambda e:(len(e),e)):
        if not any(t in E for h in range(1,len(e)) for t in combinations(e,h)):E.add(e)
    A=((1<<(51*k))-1)^mask(e[0] for e in E if len(e)==1)
    return domains(A,k),tuple(sorted((e for e in E if len(e)>1),key=lambda e:(len(e),e)))


def validate(D,E):
    A=domain_mask(D);k=len(D)
    E=tuple(tuple(e) for e in E)
    need(E==tuple(sorted(set(E),key=lambda e:(len(e),e))))
    for e in E:
        need(2<=len(e)<=6 and e==tuple(sorted(set(e))) and
             all(type(v) is int and 0<=v<51*k and A>>v&1 for v in e) and
             len({v//51 for v in e})==len(e))
    return A,tuple(map(mask,E))


def graph_id(D,E):
    return sha256(json.dumps((D,E),separators=(",",":")).encode()).hexdigest()


def residual(E,A,K,X):
    need(not K&X and not (K|X)&~A)
    while True:
        R={e&~K for e in E if not e&X}
        if 0 in R:return X,None
        force=0
        for e in R:
            if e.bit_count()==1:force|=e
        if not force:break
        X|=force
    # General rank<=6 subsumption by enumerating proper submasks.
    out=set()
    for e in sorted(R,key=lambda e:(e.bit_count(),e)):
        x=(e-1)&e
        while x and x not in out:x=(x-1)&e
        if not x:out.add(e)
    return X,tuple(sorted(out,key=lambda e:(e.bit_count(),e)))


def rows_for(R,cycles):
    rows=[(tuple(bits(e)),1) for e in R]
    pairs={e for e in R if e.bit_count()==2};seen=set()
    need(len(cycles)<=MAX_CYCLES)
    for c in cycles:
        c=tuple(c)
        need(len(c) in (3,5,7) and len(set(c))==len(c) and
             all(type(v) is int and 0<=v<408 for v in c))
        m=mask(c);need(m not in seen);seen.add(m)
        need(all(mask((a,b)) in pairs for a,b in zip(c,c[1:]+c[:1])))
        rows.append((tuple(sorted(c)),(len(c)+1)//2))
    return tuple(rows)


def packing_cut(rows,U,K,k,cut):
    w=tuple(cut["weights"]);P=tuple(tuple(p) for p in cut["packing"])
    need(len(w)==k and any(w) and all(type(x) is int and 0<=x<=4 for x in w))
    need(tuple(i for i,a in P)==tuple(sorted(set(i for i,a in P))))
    used=[0]*(51*k);z=0
    for i,a in P:
        need(type(i) is int and 0<=i<len(rows) and type(a) is int and 0<a<=4*SCALE)
        e,b=rows[i];need(all((U&~K)>>v&1 for v in e))
        for v in e:used[v]+=a
        z+=a*b
    need(all(a<=w[v//51]*SCALE for v,a in enumerate(used)))
    rhs=sum(a*b for a,b in zip(w,sizes(U,k)))-(z+SCALE-1)//SCALE
    need(type(cut["rhs"]) is int and cut["rhs"]==rhs)
    return w,rhs


def merge(C,cuts):
    out=dict(C)
    for w,b in cuts:out[w]=min(out.get(w,b),b)
    return out


def lattice(N,K,C,cap=2048,floor=0):
    """Certified upper over integer cardinalities, not a feasibility oracle.

    A deterministic bounded priority search partitions disjoint boxes.
    Every queued box has a valid integer AM-GM upper. On exhaustion
    retain the max queue bound. floor is an already verified global
    incumbent volume; dropping smaller boxes cannot change the optimum.
    """
    need(type(cap) is int and 0<=cap<=MAX_LATTICE)
    k=len(N);L=tuple(max(1,a) for a in K);N=tuple(N)
    if any(a>b for a,b in zip(L,N)):return floor,0
    cuts=[]
    for W,b in sorted(C.items(),key=lambda x:(-sum(v>0 for v in x[0]),x)):
        w=tuple((j,v) for j,v in enumerate(W) if v)
        cuts.append((w,b,len(w)**len(w)*prod(v for j,v in w)))
    def bound(l,u):
        u=list(u)
        for W,b,d in cuts:
            t=b-sum(w*l[j] for j,w in W)
            if t<0:return 0,tuple(u)
            for j,w in W:u[j]=min(u[j],l[j]+t//w)
        if any(a>b for a,b in zip(l,u)):return 0,tuple(u)
        full=prod(u);p=full
        for W,b,d in cuts:
            q=prod(u[j] for j,w in W)
            p=min(p,b**len(W)*(full//q)//d)
        return p,tuple(u)
    b,u=bound(L,N);Q=[(-b,L,u)];best=0;work=0
    while Q and work<cap:
        b,l,u=heapq.heappop(Q);b=-b
        if b<=max(best,floor):return max(best,floor),work
        work+=1
        if l==u or all(sum(w*u[j] for j,w in W)<=rhs for W,rhs,d in cuts):
            best=max(best,prod(u));continue
        j=max(range(k),key=lambda j:(Fraction(u[j]-l[j],u[j]),-j));m=(l[j]+u[j])//2
        for a,z in ((l,u[:j]+(m,)+u[j+1:]),(l[:j]+(m+1,)+l[j+1:],u)):
            v,z=bound(a,z)
            if v>max(best,floor):heapq.heappush(Q,(-v,a,z))
    return max(best,floor,-Q[0][0] if Q else 0),work


def components(E):
    inc=defaultdict(list)
    for e in E:
        for v in bits(e):inc[v].append(e)
    todo=set(inc);out=[]
    while todo:
        v=min(todo);V={v};Q=[v];todo.remove(v);F=set()
        for u in Q:
            for e in inc[u]:
                F.add(e)
                for w in bits(e):
                    if w not in V:V.add(w);Q.append(w);todo.remove(w)
        out.append((tuple(sorted(V)),tuple(sorted(F))))
    return tuple(out)


def component_exact(D,E,cap=MAX_COMPONENT_WORK):
    """Exact cardinality convolution, deliberately bounded.

    Keep all distinct count vectors (a superset of Pareto frontier).
    For each small component enumerate every subset. Isolated vertices
    always included. Return UNKNOWN on cap, with no claimed optimum.
    """
    need(type(cap) is int and 0<=cap<=MAX_COMPONENT_WORK)
    A,em=validate(D,E);k=len(D);parts=components(em);work=0
    if any(len(V)>12 for V,F in parts):return dict(status="UNKNOWN",work=0)
    active=0
    for e in em:active|=e
    isolated=A&~active;T={sizes(isolated,k):isolated};local=[]
    for V,F in parts:
        H={}
        for i in range(1<<len(V)):
            if work==cap:return dict(status="UNKNOWN",work=work)
            work+=1;m=mask(V[j] for j in bits(i))
            if any(e&m==e for e in F):continue
            key=sizes(m,k);H.setdefault(key,m)
        local.append(len(H));B={}
        for a,m in T.items():
            for b,n in H.items():
                if work==cap:return dict(status="UNKNOWN",work=work)
                work+=1;key=tuple(x+y for x,y in zip(a,b));B.setdefault(key,m|n)
        T=B
    M=max(T.values(),key=lambda m:(prod(sizes(m,k)),-m))
    return dict(status="COMPLETE",volume=prod(sizes(M,k)),domains=domains(M,k),
                work=work,components=tuple(len(V) for V,F in parts),
                vectors=len(T),local_vectors=tuple(local))


def audit(D,E,cert):
    A,em=validate(D,E);k=len(D)
    need(cert["graph_sha256"]==graph_id(D,E) and cert["scale"]==SCALE and cert["groups"]==k)
    M=domain_mask(cert["domains"]);need(len(cert["domains"])==k and not M&~A and not any(e&M==e for e in em))
    lower=prod(sizes(M,k));need(cert["lower"]==lower)
    component_cap=cert["component_cap"];need(type(component_cap) is int and 0<=component_cap<=MAX_COMPONENT_WORK)
    if cert["method"]=="components":
        x=component_exact(D,E,cap=component_cap)
        need(x["status"]=="COMPLETE" and x["volume"]==lower==cert["upper"] and
             cert["status"]=="COMPLETE" and not cert["nodes"])
        need(cert["component_work"]==x["work"])
        return dict(status="VALID",lower=lower,upper=lower,nodes=0,leaves=0,cuts=0,
                    coefficients=0,cycles=0,forced=0,lattice_work=0,component_work=x["work"])
    need(cert["method"]=="conditioned")
    nodes=cert["nodes"];node_cap=cert["node_cap"];lcap=cert["lattice_cap"]
    need(type(node_cap) is int and 1<=len(nodes)<=node_cap<=MAX_NODES and
         type(lcap) is int and 0<=lcap<=MAX_LATTICE)
    seen=set();leaves=[];cuts=coefficients=cycles=forced=work=0
    def visit(i,K,X,C,parent_bound):
        nonlocal cuts,coefficients,cycles,forced,work
        need(type(i) is int and 0<=i<len(nodes) and i not in seen)
        seen.add(i);n=nodes[i];before=X;X,R=residual(em,A,K,X);U=A&~X
        forced+=(X^before).bit_count()
        need(tuple(n["keep"])==tuple(bits(K)) and tuple(n["removed"])==tuple(bits(X)))
        branch=n["branch"];children=n["children"];floor=n["floor"]
        need(type(floor) is int and 0<=floor<=lower)
        if R is None:
            need(n["conflict"] is True and not n["cycles"] and not n["cuts"] and
                 n["upper"]==n["lattice_work"]==0 and branch is None and not children)
            leaves.append(0);return
        need(n["conflict"] is False and len(n["cuts"])<=MAX_CUTS)
        rows=rows_for(R,n["cycles"]);cycles+=len(n["cycles"])
        C=merge(C,(packing_cut(rows,U,K,k,c) for c in n["cuts"]))
        cuts+=len(n["cuts"]);coefficients+=sum(len(c["packing"]) for c in n["cuts"])
        b,w=lattice(sizes(U,k),sizes(K,k),C,lcap,floor)
        b=min(parent_bound,b);work+=w
        need(n["upper"]==b and n["lattice_work"]==w)
        if branch is None:
            need(not children);leaves.append(b);return
        need(type(branch) is int and 0<=branch<51*k and (U&~K)>>branch&1 and
             any(e>>branch&1 for e in R) and len(children)==2)
        visit(children[0],K|1<<branch,X,C,b)
        visit(children[1],K,X|1<<branch,C,b)
    visit(0,0,0,{},prod(map(len,D)))
    need(len(seen)==len(nodes))
    upper=max([lower]+leaves)
    need(cert["upper"]==upper and cert["root_upper"]==nodes[0]["upper"] and
         cert["status"]==("COMPLETE" if lower==upper else "BOUNDED"))
    return dict(status="VALID",lower=lower,upper=upper,root_upper=nodes[0]["upper"],nodes=len(nodes),
                leaves=len(leaves),cuts=cuts,coefficients=coefficients,cycles=cycles,
                forced=forced,lattice_work=work,component_work=0)
