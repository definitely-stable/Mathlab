"""Exact alternating-triangle D6 census, adjacent tails and factor-reuse ledger."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, product
from math import prod
from pathlib import Path
import argparse, json, random

PARENT="effef529af80995e87fdbc6e7f23eeb8623378fd"


def ep(a,b):
    return tuple(sorted((a,b)))


def graph(c,active):
    adj=defaultdict(set); own={}
    for i in active:
        p,l=c["flags"][i];a,b=c["f"][p];x,y=c["g"][l]
        for u,v in (((a,x),(b,y)),((a,y),(b,x))):
            assert ep(u,v) not in own
            own[ep(u,v)]=i;adj[u].add(v);adj[v].add(u)
    return adj,own


def separate(seq):
    return all(len({v[j] for v in seq})==len(seq) for j in (0,1))


def lists_by_triangle(adj):
    pairs=defaultdict(set);nb=defaultdict(set)
    for x,N in adj.items():
        for u,v in combinations(sorted(N),2):
            if separate((u,v)):
                pairs[u,v].add(x);nb[u].add(v);nb[v].add(u)
    for u,v in sorted(pairs):
        for w in sorted(nb[u]&nb[v]):
            T=(u,v,w)
            if w<=v or not separate(T):continue
            L=[tuple(x for x in sorted(pairs[e]) if separate((*T,x))) for e in combinations(T,2)]
            if all(L):yield T,L


def extensions(x,B,C):
    """Count B,C choices avoiding x and one another in BOTH coordinates."""
    B={y for y in B if separate((x,y))};C={z for z in C if separate((x,z))}
    ans=len(B)*len(C)+len(B&C)
    for j in (0,1):
        a,b=Counter(y[j] for y in B),Counter(z[j] for z in C)
        ans-=sum(v*b[k] for k,v in a.items())
    assert ans>=0
    return ans


def coordinate_cap(adj):
    return max((n for N in adj.values() for j in (0,1)
                for n in Counter(x[j] for x in N).values()),default=0)


def pack(data,own):
    """Owner-disjoint wing blocks; no maximality or optimum claimed."""
    used=set();blocks=[]
    for T,L in sorted(data,key=lambda z:(-prod(map(len,z[1])),z[0])):
        pairs=list(combinations(T,2))
        def ids(i,x):return {own[ep(u,x)] for u in pairs[i]}
        free=[tuple(x for x in L[i] if not ids(i,x)&used) for i in range(3)]
        seed=next((x for x in product(*free) if separate(x)),None)
        if seed is None:continue
        wings=[[x] for x in seed];leaves=list(seed)
        for i in sorted(range(3),key=lambda j:(len(free[j]),j)):
            for x in free[i]:
                if separate((*leaves,x)):
                    leaves.append(x);wings[i].append(x)
        I=sorted(set().union(*(ids(i,x) for i in range(3) for x in wings[i])))
        assert len(I)==2*len(leaves) and not set(I)&used
        used.update(I)
        blocks.append(dict(centers=[list(x) for x in T],
                           wings=[[list(x) for x in sorted(L0)] for L0 in wings],
                           owners=I,cycles=prod(map(len,wings))))
    return blocks


def reuse(c,blocks,D):
    F=c["flags"];P=Counter();L=Counter();M=self_mass=total=0
    used=set()
    for z in blocks:
        I=z["owners"];assert not used.intersection(I);used.update(I)
        ps={F[i][0] for i in I};ls={F[i][1] for i in I};k=len(I)
        assert len(ps)==len(ls)==k
        P.update(ps);L.update(ls);M+=k;total+=z["cycles"]
        local=sum(p in ps and l in ls for p,l in F);self_mass+=local
        assert local>=k and (local-k)**2<=k**3
    assert 24*total<=D*D*M
    eP=sum(x*x for x in P.values());eL=sum(x*x for x in L.values())
    I=sum(P[p]*L[l] for p,l in F)
    np,nl=len(c["f"]),len(c["g"])
    mean=Q((c["t"]+1)*M*M,nl)
    bound=(c["s"]+c["t"])*(eP-Q(M*M,np))*(eL-Q(M*M,nl))
    assert (I-mean)**2<=bound and I>=self_mass
    assert all(v<=c["t"]+1 for v in P.values()) and all(v<=c["s"]+1 for v in L.values())
    return dict(owners=M,cycles=total,point_energy=eP,line_energy=eL,
                point_reuse=sorted(P.items()),line_reuse=sorted(L.items()),
                point_overlap=(eP-M)//2,line_overlap=(eL-M)//2,
                weighted_incidence=I,self_incidence=self_mass,cross_incidence=I-self_mass,
                mean=str(mean),mixing_bound=str(bound))


def analyze(c,active,E):
    adj,own=graph(c,active);D=max(map(len,adj.values()),default=0);k=max(1,coordinate_cap(adj))
    data=list(lists_by_triangle(adj));roots=Counter();W=Counter();mass=[];total=0
    for T,L in data:
        pairs=list(combinations(T,2));sizes=list(map(len,L));raw=prod(sizes)
        counts=[]
        for i,e in enumerate(pairs):
            j,h=[x for x in range(3) if x!=i]
            W[e]+=sizes[j]*sizes[h]
            d=0
            for x in L[i]:
                n=extensions(x,L[j],L[h]);d+=n
                if n:roots[e,x]+=n
            counts.append(d)
        assert len(set(counts))==1
        exact=counts[0];med=sorted(sizes)[1]
        assert exact<=raw and med*(raw-exact)<=6*k*raw
        total+=exact;mass.append(dict(centers=[list(x) for x in T],sizes=sizes,raw=raw,exact=exact))
    E=sorted(map(tuple,E));assert total==2*len(E)
    loads={tuple(sorted(own[ep(v,x)] for v in e)):d for (e,x),d in roots.items()}
    assert len(loads)==len(roots) and sum(loads.values())==6*len(E)
    for (e,x),d in roots.items():assert d<=W[e]
    energy=sum(v*v for v in loads.values())
    upper=sum(len(adj[u]&adj[v])*q*q for (u,v),q in W.items())
    assert energy<=upper
    tails=[]
    for h in (1,2,4,8,16):
        high={T for T,d in loads.items() if d>h}
        bad=[e for e in E if any(T in high for T in combinations(e,2))]
        direct=sum(loads[T] for T in high)
        assert len(bad)<=direct<=energy//(h+1)
        tails.append(dict(h=h,high=len(high),lost=len(bad),mass=direct,upper=energy//(h+1)))
    blocks=pack(data,own)
    return dict(physical_degree=D,coordinate_cap=k,triangles=mass,raw_mass=sum(z["raw"] for z in mass),
                exact_mass=total,adjacent_loads=[[list(e),d] for e,d in sorted(loads.items())],
                adjacent_energy=energy,weighted_energy_upper=upper,adjacent_max=max(loads.values(),default=0),
                tails=tails,blocks=blocks,reuse=reuse(c,blocks,D))


def control(parent,mode,attempts=16):
    """Reassign actual induced flags from #958 to three DISJOINT wings."""
    from gio_local_clone_geometry import alphabet,injective_completion
    F=[tuple(z) for z in parent["flags"]]
    np,nl=len(parent["f"]),len(parent["g"]);ap,al=alphabet(np),alphabet(nl);a=min(ap,al)
    n=len(parent["owners"])
    m=min(n//6,(a-3)//3) if mode=="balanced" else min((n-2)//4,(a-4)//2)
    if m<2:return None
    sizes=[m]*3 if mode=="balanced" else [1,m,m]
    labels=[];leaf=3
    for (u,v),count in zip(combinations(range(3),2),sizes):
        for _ in range(count):
            labels.extend(((u,leaf),(v,leaf)));leaf+=1
    on,through=defaultdict(set),defaultdict(set)
    for p,l in F:on[p].add(l);through[l].add(p)
    for seed in range(attempts):
        I=list(parent["owners"]);random.Random(seed).shuffle(I);I=I[:len(labels)]
        fp={};gl={};bp=defaultdict(set);bl=defaultdict(set)
        for i,label in zip(I,labels):
            p,l=F[i];fp[p]=gl[l]=label
            for q in through[l]-{p}:bp[q].update(label)
            for h in on[p]-{l}:bl[h].update(label)
        f=injective_completion(np,ap,fp,bp);g=injective_completion(nl,al,gl,bl)
        if f is None or g is None:continue
        c=dict(kind=parent["kind"],s=parent["s"],t=parent["t"],flags=parent["flags"],f=f,g=g,
               parent_m=parent["m"],mode=mode,seed=seed,owners=I,sizes=sizes)
        # One chosen leaf in each wing, both incident owners.
        wing=[];j=0
        for count in sizes:
            wing.append([I[k:k+2] for k in range(j,j+2*count,2)]);j+=2*count
        E=sorted(tuple(sorted(sum((list(x) for x in z),[]))) for z in product(*wing))
        c["E"]=[list(e) for e in E]
        c["analysis"]=analyze(c,I,E)
        return c
    return None


@lru_cache(maxsize=1)
def certificate(parent_path=None,dense_path=None):
    from gio_weighted_triangles_verify import verify,verify_control
    if parent_path is None:
        from gio_local_clone_geometry import certificate as parent
        from gio_dense_neighborhood import certificate as dense
        p=parent();d=dense()
    else:
        p=json.loads(Path(parent_path).read_text());d=json.loads(Path(dense_path).read_text())
    cases=[]
    for c in d["cases"]:
        scopes=[dict(h=None,active=c["core"],remaining_D6=[e for k,e in c["edges"] if k=="D6"])]
        scopes.extend(z for z in c["receipts"] if z["tail"] is not None)
        for z in scopes:
            row=dict(kind=c["kind"],scheme=c["scheme"],mask=c["mask"],h=z["h"],
                     active=z["active"],E=z["remaining_D6"],analysis=analyze(c,z["active"],z["remaining_D6"]))
            verify(c,row["active"],row["E"],row["analysis"]);cases.append(row)
    controls=[];shortfalls=[]
    for old in p["records"]:
        for mode in ("balanced","thin"):
            c=control(old,mode)
            if c is None:
                shortfalls.append(dict(kind=old["kind"],parent_m=old["m"],mode=mode,status="NOT_FOUND_OR_INELIGIBLE"))
                continue
            verify_control(c,old);controls.append(c)
    return dict(schema="mathlab.gio002.weighted-triangles.v1",parent=PARENT,cases=cases,
                controls=controls,shortfalls=shortfalls,global_rank2_proved=False,
                K33_free_local_obstruction=True,global_cross_incidence_only=True)


if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--parent");ap.add_argument("--dense")
    ap.add_argument("--out",default="gio-weighted-triangles.json");a=ap.parse_args()
    c=certificate(a.parent,a.dense);Path(a.out).write_text(json.dumps(c,sort_keys=True,separators=(",",":"))+"\n")
    for row in c["cases"]:
        z=row["analysis"]
        print("TRI",row["kind"],row["scheme"],row["mask"],row["h"],len(z["triangles"]),z["exact_mass"],z["adjacent_max"],len(z["blocks"]),z["reuse"]["cross_incidence"])
    for row in c["controls"]:print("WING",row["kind"],row["parent_m"],row["mode"],row["sizes"],len(row["E"]))
    print("SHORTFALLS",c["shortfalls"])
