"""Joint saturation, spectral pair-cover certificate and robust excess criterion."""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import combinations
from pathlib import Path
from fractions import Fraction as Q
import argparse,json

PARENT="693734d9ccb9c15ca19cfc3fea16399ac834e929"
KEYS=("kind","scheme","mask")


def ceil(x):return -(-x.numerator//x.denominator)


def pairs(e):return combinations(e,2)


def extract(n,E,L1,L2,T):
    if any(type(x) is not int or x<1 for x in (L1,L2,T)):
        raise ValueError("positive integral caps and target")
    E=list(map(tuple,E))
    if E!=sorted(set(E)) or any(len(e)!=6 or tuple(sorted(set(e)))!=e or min(e)<0 or max(e)>=n for e in E):
        raise ValueError("canonical sixsets")
    a=Counter();b=Counter();selected=[]
    for i,e in enumerate(E):
        if len(selected)==T:break
        if any(a[v]>=L1 for v in e) or any(b[p]>=L2 for p in pairs(e)):continue
        selected.append(i);a.update(e);b.update(pairs(e))
    W={v for v in a if a[v]==L1};S={p for p in b if b[p]==L2}
    residual=[i for i,e in enumerate(E) if not W.intersection(e)]
    F=sorted(p for p in S if not W.intersection(p))
    h=max(Counter(v for p in F for v in p).values(),default=0)
    exceptions=[i for i in residual if not any(p in S for p in pairs(E[i]))]
    success=len(selected)==T
    if not success:assert set(exceptions)<=set(selected)
    assert len(W)*L1<=6*len(selected) and len(S)*L2<=15*len(selected)
    assert h*L2<=5*(L1-1)
    return dict(cap1=L1,cap2=L2,target=T,selected=selected,status="TARGET_REACHED" if success else "MAXIMAL_SHORTFALL",
                saturated_vertices=sorted(W),saturated_pairs=[list(p) for p in sorted(S)],
                residual=residual,forbidden=[list(p) for p in F],forbidden_degree=h,exceptions=exceptions)


def edge(u,v):return tuple(sorted((u,v)))


def diagonal(c,i):
    p,l=c["flags"][i];a,b=c["f"][p];x,y=c["g"][l]
    return (edge((a,x),(b,y)),edge((a,y),(b,x)))


def cycle_edges(c,e):
    f,g=c["f"],c["g"];F=c["flags"]
    def intersection(i,j,k):
        return set((f,g)[k][F[i][k]])&set((f,g)[k][F[j][k]])
    neighbors={i:sorted(j for j in e if i!=j and intersection(i,j,0)) for i in e}
    assert all(len(v)==2 for v in neighbors.values())
    order=[min(e),neighbors[min(e)][0]]
    while len(order)<6:order.append(next(i for i in neighbors[order[-1]] if i!=order[-2]))
    assert len(set(order))==6 and order[0] in neighbors[order[-1]]
    corners=[tuple(next(iter(intersection(i,j,k))) for k in (0,1))
             for i,j in zip(order,order[1:]+order[:1])]
    assert all(len({u[k] for u in corners})==6 for k in (0,1))
    out={i:edge(corners[j-1],corners[j]) for j,i in enumerate(order)}
    assert all(v in diagonal(c,i) for i,v in out.items())
    return out


def clash(c,i,j):
    p,l=c["flags"][i];q,k=c["flags"][j]
    return (p==q and bool(set(c["g"][l])&set(c["g"][k]))) or (l==k and bool(set(c["f"][p])&set(c["f"][q])))


def selector(c,active,cycles):
    """Illustrative seeded coherent selector; not an estimator of its expectation."""
    seed=min(cycles) if cycles else ()
    fixed=cycle_edges(c,seed) if seed else {}
    independent=list(seed)
    for i in sorted(set(active)-set(seed)):
        if not any(clash(c,i,j) for j in independent):independent.append(i)
    # Seed's physical edges impose a consistent bipartite cut in each typed alphabet.
    bits=[]
    for k in (0,1):
        nb=defaultdict(set)
        for u,v in fixed.values():nb[u[k]].add(v[k]);nb[v[k]].add(u[k])
        d={}
        for u in sorted(nb):
            if u in d:continue
            d[u]=0;todo=[u]
            for x in todo:
                for y in sorted(nb[x]):
                    if y not in d:d[y]=1-d[x];todo.append(y)
                    else:assert d[y]!=d[x]
        bits.append(d)
    picked=[]
    for i in sorted(independent):
        u,v=fixed.get(i,min(diagonal(c,i)))
        if all(bits[k].get(u[k],u[k]%2)!=bits[k].get(v[k],v[k]%2) for k in (0,1)):
            picked.append([list(u),list(v),i])
    assert set(seed)<={row[2] for row in picked}
    actual={i:edge(tuple(u),tuple(v)) for u,v,i in picked}
    E=[e for e in cycles if all(actual.get(i)==v for i,v in cycle_edges(c,e).items())]
    return dict(seed=list(seed),independent=sorted(independent),
                bits=[sorted(d.items()) for d in bits],edges=picked,cycles=[list(e) for e in E])


def spectral(picked,E,forbidden,exceptions):
    adj=defaultdict(dict);physical={}
    for u,v,i in picked:
        u,v=tuple(u),tuple(v);assert i not in physical and v not in adj[u]
        physical[i]=(u,v);adj[u][v]=i;adj[v][u]=i
    F={tuple(p) for p in forbidden if all(i in physical for i in p)}
    h=max(Counter(i for p in F for i in p).values(),default=0)
    m=len(picked);D=max(map(len,adj.values()),default=0)
    # Direct walk posting powers, traces by Frobenius squared.
    T4=T6=0
    for u in adj:
        P2=Counter(w for v in adj[u] for w in adj[v])
        P3=Counter()
        for v,c in P2.items():
            for w in adj[v]:P3[w]+=c
        T4+=sum(v*v for v in P2.values());T6+=sum(v*v for v in P3.values())
    badA=badN=covered=0;free=[]
    for e in E:
        hit=[p for p in pairs(e) if p in F]
        A=any(set(physical[i])&set(physical[j]) for i,j in hit)
        N=any(not set(physical[i])&set(physical[j]) for i,j in hit)
        badA+=A;badN+=N;covered+=bool(hit)
        if not hit:free.append(list(e))
    C=len(E);X=2*len(exceptions)+(36*h+48*h*h)*m*D*D
    assert T4*T4<=2*m*T6 and T6<=24*C+72*m*D*D
    assert badA<=h*D*T4 and badN<=6*h*m*D*D
    if all(tuple(e) in exceptions for e in free):assert C<=X
    return dict(m=m,D=D,h=h,trace4=T4,trace6=T6,cycle_count=C,bad_adjacent=badA,bad_nonadjacent=badN,
                covered=covered,free=free,exception_count=len(exceptions),bound=X,
                cover_qualified=all(tuple(e) in exceptions for e in free))


def formal(n,d,K,t,ell,u):
    """Dimensionless envelope; n,d,K integral, t,ell exact positive rationals."""
    if any(type(x) is not int or x<1 for x in (n,d,u)) or type(K) is not int or K<0 or any(type(x) is not Q or x<=0 for x in (t,ell)):
        raise ValueError("formal domain")
    c=Q(1,65536*(K+1)**6);h=ceil(5*ell*u)
    A=(2*t+n*d*d*(36*(5*ell+1)+48*(5*ell+1)**2))/c
    exact=(2*t+n*d*d*(36*h+48*h*h))/c
    assert exact<=A*u*u
    return dict(n=n,d=d,K=K,t=str(t),ell=str(ell),u=u,selector_probability=str(c),h=h,
                excess_bound=str(exact),quadratic_coefficient=str(A),robust_sufficient_strict=str(A*u*u),
                FORMAL_ONLY=True)


def analyze(c,old):
    active=old["active"];E=sorted(map(tuple,old["E"]));r=min(c["s"],c["t"])
    T=max(1,len(E)//2);L1=r*r;rows=[]
    for H in (1,2,4,8):
        L2=max(1,(r*r+H-1)//H);rec=extract(c["n"],E,L1,L2,T)
        W=set(rec["saturated_vertices"]);remaining=sorted(set(active)-W)
        R=[E[i] for i in rec["residual"]];S=selector(c,remaining,R)
        Q0={E[i] for i in rec["selected"]}
        S["spectral"]=spectral(S["edges"],list(map(tuple,S["cycles"])),rec["forbidden"],Q0)
        if rec["status"]=="MAXIMAL_SHORTFALL":assert S["spectral"]["cover_qualified"]
        rows.append(dict(H=H,extraction=rec,selector=S))
    return dict(**{k:old[k] for k in (*KEYS,"h")},receipts=rows)


@lru_cache(maxsize=1)
def certificate(parent_path=None,dense_path=None):
    from gio_saturated_pair_spectrum_verify import verify,verify_formal
    if parent_path is None:
        from gio_weighted_triangles import certificate as parent
        from gio_dense_neighborhood import certificate as dense
        p=parent();d=dense()
    else:p=json.loads(Path(parent_path).read_text());d=json.loads(Path(dense_path).read_text())
    idx={tuple(c[k] for k in KEYS):c for c in d["cases"]};cases=[]
    for old in p["cases"]:
        c=idx[tuple(old[k] for k in KEYS)];z=json.loads(json.dumps(analyze(c,old)))
        verify(c,old,z);cases.append(z)
    ledgers=[formal(16,3,2,Q(1),Q(8),u) for u in (1,2,8,64)]
    for z in ledgers:verify_formal(z)
    return dict(schema="mathlab.gio002.saturated-pair-spectrum.v1",parent=PARENT,cases=cases,ledgers=ledgers,
                robust_excess_conditional_rank2=True,uniform_rank2_proved=False,
                conditional_sparse_containers=True,finite_checks_not_asymptotic=True)


if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--parent");ap.add_argument("--dense")
    ap.add_argument("--out",default="gio-saturated-pair-spectrum.json");a=ap.parse_args()
    c=certificate(a.parent,a.dense);Path(a.out).write_text(json.dumps(c,sort_keys=True,separators=(",",":"))+"\n")
    for x in c["cases"]:print("SATPAIR",*(x[k] for k in (*KEYS,"h")),[(z["H"],z["extraction"]["status"],len(z["extraction"]["selected"]),z["selector"]["spectral"]["cycle_count"]) for z in x["receipts"]])
