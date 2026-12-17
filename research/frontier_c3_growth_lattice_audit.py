"""Independent set-based proof audit and clipped weighted-product bounds.

No import from the primary product checker, lattice or LP optimizer.
This proves bounds on a qualified hypergraph, not tensor completeness.
"""
from collections import Counter
from hashlib import sha256
from math import prod
import heapq
import json

SCALE=1<<20
MAX_LATTICE=4096
MAX_PAIR_CHECK=300_000


def need(ok):
    if not ok:raise ArithmeticError("independent growth certificate")


def digest(x):
    return sha256(json.dumps(x,separators=(",",":"),sort_keys=True).encode()).hexdigest()


def vertices(D):
    need(1<=len(D)<=8 and all(tuple(d)==tuple(sorted(set(d))) and
         all(type(p) is int and 0<=p<51 for p in d) for d in D))
    return {51*j+p for j,d in enumerate(D) for p in d}


def sizes(M,k):
    return tuple(sum(v//51==j for v in M) for j in range(k))


def domains(M,k):
    return tuple(tuple(sorted(v%51 for v in M if v//51==j)) for j in range(k))


def check_graph(D,E):
    A=vertices(D);k=len(D);E=tuple(tuple(e) for e in E)
    need(E==tuple(sorted(set(E),key=lambda e:(len(e),e))))
    need(all(2<=len(e)<=6 and tuple(sorted(set(e)))==e and set(e)<=A and
             len({v//51 for v in e})==len(e) for e in E))
    return A,tuple(map(frozenset,E))


def clipped_product(lo,hi,b):
    """Floor maximum product of positive continuous y_i with box and sum.

    lo/hi are weighted cardinalities (positive integers). At optimum
    all nonsaturated y_i are equal; find the exact rational water level.
    Returns zero for infeasible box. No floating point.
    """
    need(len(lo)==len(hi) and len(lo)>0 and all(0<a<=z for a,z in zip(lo,hi)))
    if sum(lo)>b:return 0
    if sum(hi)<=b:return prod(hi)
    # Caller needs a rational rather than prematurely rounded weighted
    # product when dividing by the original weights; use exact numerator.
    p,q=water_level(lo,hi,b)
    return prod(min(z*q,max(a*q,p)) for a,z in zip(lo,hi))//q**len(lo)


def water_level(lo,hi,b):
    pts=sorted(set(lo+hi))
    for a,z in zip(pts,pts[1:]):
        fa=sum(min(y,max(x,a)) for x,y in zip(lo,hi))
        fz=sum(min(y,max(x,z)) for x,y in zip(lo,hi))
        if fa<=b<=fz:
            q=sum(x<=a<y for x,y in zip(lo,hi))
            return (a*q+b-fa,q) if q else (a,1)
    raise ArithmeticError("water level not found")


def clipped_lattice(N,K,C,cap=1024,floor=0):
    """Exact integer upper on the cardinality relaxation, even at cap.

    A single cut is relaxed continuously and solved by exact water
    filling with each weighted coordinate clamped to its own interval.
    Combine by minimum; split disjoint integer boxes. Every pending
    box retains an upper. floor is a verified global safe volume.
    """
    need(type(cap) is int and 0<=cap<=MAX_LATTICE and type(floor) is int and floor>=0)
    k=len(N);L=tuple(max(1,a) for a in K);N=tuple(N)
    need(1<=k<=8 and len(K)==k and all(type(a) is int and 0<=a<=51 for a in N) and
         all(type(a) is int and 0<=a<=51 for a in K))
    if any(a>b for a,b in zip(L,N)):return floor,0
    cuts=[]
    for w,b in sorted(C.items(),key=lambda x:-sum(v>0 for v in x[0])):
        need(len(w)==k and any(w) and all(type(v) is int and 0<=v<=4 for v in w) and type(b) is int)
        J=tuple(j for j,v in enumerate(w) if v)
        cuts.append((J,tuple(j for j,v in enumerate(w) if not v),w,b,prod(w[j] for j in J)))
    def bound(l,u):
        u=list(u)
        for J,_,w,b,_ in cuts:
            slack=b-sum(w[j]*l[j] for j in J)
            if slack<0:return 0,tuple(u)
            for j in J:u[j]=min(u[j],l[j]+slack//w[j])
        if any(a>b for a,b in zip(l,u)):return 0,tuple(u)
        z=prod(u)
        if z<=floor:return z,tuple(u)
        for J,O,w,b,d in cuts:
            hi=[w[j]*u[j] for j in J]
            if sum(hi)<=b:continue
            lo=[w[j]*l[j] for j in J]
            p,q=water_level(lo,hi,b)
            v=prod(min(y*q,max(x*q,p)) for x,y in zip(lo,hi))*prod(u[j] for j in O)//(q**len(J)*d)
            z=min(z,v)
            if z<=floor:break
        return z,tuple(u)
    a,u=bound(L,N);Q=[(-a,L,u)];best=floor;work=0
    while Q and work<cap:
        a,l,u=heapq.heappop(Q);a=-a
        if a<=best:return best,work
        work+=1
        if l==u or all(sum(w[j]*u[j] for j in J)<=b for J,_,w,b,_ in cuts):
            best=max(best,prod(u));continue
        j=max(range(k),key=lambda j:(u[j]-l[j],-j));m=(l[j]+u[j])//2
        for l1,u1 in ((l,u[:j]+(m,)+u[j+1:]),(l[:j]+(m+1,)+l[j+1:],u)):
            a1,u1=bound(l1,u1)
            if a1>best:heapq.heappush(Q,(-a1,l1,u1))
    return max(best,-Q[0][0] if Q else 0),work


def audit_tightened(D,E,c,cap=1024):
    """Rebuild residual sets, cycles, capacities and every branch.

    Does not use any claimed primary node upper or its lattice.
    Derive a second upper from the same rational packings. A failed
    independent search cap preserves all queued bounds.
    """
    A,F=check_graph(D,E);k=len(D);M=vertices(c["domains"])
    need(len(c["domains"])==k and M<=A and not any(e<=M for e in F))
    lower=prod(sizes(M,k));need(c["lower"]==lower and c["groups"]==k and c["scale"]==SCALE)
    need(c["graph_sha256"]==digest((D,E)))
    need(type(cap) is int and 0<=cap<=MAX_LATTICE)
    if c["method"]!="conditioned":return dict(status="NOT_APPLICABLE",upper=None)
    nodes=c["nodes"];need(1<=len(nodes)<=161)
    stats=Counter();seen=set();leaves=[];ledger=[]
    def visit(i,K,X,C,prior):
        need(type(i) is int and 0<=i<len(nodes) and i not in seen and not K&X and K|X<=A)
        seen.add(i);n=nodes[i];before=set(X);X=set(X)
        while True:
            R={e-K for e in F if not e&X}
            if frozenset() in R:break
            units={next(iter(e)) for e in R if len(e)==1}
            if not units:break
            X|=units
        stats["forced"]+=len(X-before)
        need(tuple(n["keep"])==tuple(sorted(K)) and tuple(n["removed"])==tuple(sorted(X)))
        if frozenset() in R:
            need(n["conflict"] is True and not n["children"] and n["branch"] is None and not n["cuts"] and not n["cycles"])
            leaves.append(0);ledger.append((i,0,0));return
        need(n["conflict"] is False and len(n["cuts"])<=256 and len(n["cycles"])<=256)
        # Different residual implementation: literal strict subset tests.
        R=sorted((e for e in R if not any(f<e for f in R)),
                 key=lambda e:(len(e),sum(1<<v for v in e)))
        rows=[(tuple(sorted(e)),1) for e in R];B={e for e in R if len(e)==2};cy=set()
        for cycle in n["cycles"]:
            a=frozenset(cycle)
            need(len(a)==len(cycle) and len(a) in (3,5,7) and a not in cy and
                 all(frozenset((v,w)) in B for v,w in zip(cycle,cycle[1:]+cycle[:1])))
            cy.add(a);rows.append((tuple(sorted(a)),(len(a)+1)//2))
        stats["cycles"]+=len(cy);U=A-X;Ns=sizes(U,k);Ks=sizes(K,k);C=dict(C)
        for cut in n["cuts"]:
            stats["cuts"]+=1;w=tuple(cut["weights"]);used=Counter();z=0;ii=[]
            need(len(w)==k and any(w) and all(type(v) is int and 0<=v<=4 for v in w))
            for j,a in cut["packing"]:
                need(type(j) is int and 0<=j<len(rows) and type(a) is int and 0<a<=4*SCALE)
                ii.append(j);e,r=rows[j];need(set(e)<=U-K)
                used.update({v:a for v in e});z+=a*r;stats["coefficients"]+=1
            need(ii==sorted(set(ii)) and all(a<=w[v//51]*SCALE for v,a in used.items()))
            rhs=sum(a*b for a,b in zip(w,Ns))-(z+SCALE-1)//SCALE
            need(type(cut["rhs"]) is int and rhs==cut["rhs"]);C[w]=min(C.get(w,rhs),rhs)
        b,w=clipped_lattice(Ns,Ks,C,cap,lower) if prior>lower else (lower,0)
        b=min(prior,b);stats["work"]+=w;ledger.append((i,b,w))
        if n["branch"] is None:
            need(not n["children"]);leaves.append(b);return
        v=n["branch"]
        need(type(v) is int and v in U-K and any(v in e for e in R) and len(n["children"])==2)
        visit(n["children"][0],K|{v},X,C,b)
        visit(n["children"][1],K,X|{v},C,b)
    visit(0,set(),set(),{},prod(map(len,D)))
    need(len(seen)==len(nodes))
    return dict(status="VALID",lower=lower,upper=max([lower]+leaves),root_upper=ledger[0][1],
                cap=cap,nodes=len(seen),leaves=len(leaves),closed=sum(b<=lower for b in leaves),
                ledger=tuple(sorted(ledger)),**stats)


def independent_pair_optima(D,E,q,cap=MAX_PAIR_CHECK):
    """Check all conditional matrices and upper areas with another search.

    Rows with identical neighborhoods may be selected all-or-none at
    maximum: adding identical rows cannot remove a compatible column.
    Enumerate subsets of these row groups, pruning with the number
    of remaining rows times the current common neighborhood size.
    """
    need(type(cap) is int and 0<=cap<=MAX_PAIR_CHECK)
    A,F=check_graph(D,E);k=len(D);M=vertices(q["pair_seed"])
    need(M<=A and not any(e<=M for e in F) and prod(sizes(M,k))==q["coordinate"])
    checked=unknown=cap_stops=work=improved=0
    for r in q["receipts"]:
        i,j=r["pair"];need(type(i) is int and type(j) is int and 0<=i<j<k)
        need(prod(sizes(M,k))==r["before"])
        L=set(D[i]);R=set(D[j]);B=[]
        for e in F:
            ext={v for v in e if v//51 not in (i,j)}
            if not ext<=M:continue
            x=e-ext;need(bool(x))
            if len(x)==1:
                v=next(iter(x));(L if v//51==i else R).discard(v%51)
            else:
                a,b=sorted(x);B.append((a%51,b%51))
        rows=[sum(1<<p for p in R) if p0 in L else 0 for p0 in range(51)]
        for a,b in B:rows[a]&=~(1<<b)
        need(digest(rows)==r["matrix_sha256"])
        if r["status"]=="COMPLETE":
            a,b=r["left"],r["right"];area=r["area"]
            need(tuple(a)==tuple(sorted(set(a))) and tuple(b)==tuple(sorted(set(b))) and
                 all(type(v) is int and 0<=v<51 for v in a+b) and
                 len(a)*len(b)==area and all(rows[x]>>y&1 for x in a for y in b))
            items=sorted(Counter(x for x in rows if x).items(),key=lambda z:(z[0].bit_count(),-z[1],z[0]))
            tail=[0]*(len(items)+1)
            for h in range(len(items)-1,-1,-1):tail[h]=tail[h+1]+items[h][1]
            visits=0;stack=[(0,0,(1<<51)-1)]
            while stack and visits<cap:
                h,n,rr=stack.pop();visits+=1
                if (n+tail[h])*rr.bit_count()<=area:continue
                need(h<len(items))
                mm,cnt=items[h];stack.append((h+1,n,rr));stack.append((h+1,n+cnt,rr&mm))
            work+=visits;checked+=not stack;cap_stops+=bool(stack)
            old=sizes(M,k);need(area>=old[i]*old[j])
            if area>old[i]*old[j]:
                M={v for v in M if v//51 not in (i,j)}|{51*i+x for x in a}|{51*j+x for x in b};improved+=1
        else:
            need(r["status"]=="UNKNOWN" and r["area"] is None);unknown+=1
        need(M<=A and not any(e<=M for e in F) and prod(sizes(M,k))==r["after"])
    need(domains(M,k)==tuple(map(tuple,q["domains"])) and prod(sizes(M,k))==q["lower"])
    return dict(checked=checked,unknown=unknown,cap_stops=cap_stops,work=work,improved=improved)
