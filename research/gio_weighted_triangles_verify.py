"""Independent literal D6 join, root marginal and weighted incidence audit."""
from collections import Counter,defaultdict
from fractions import Fraction as Q
from itertools import combinations,product
from math import prod


def require(ok,msg):
    if not ok:raise ValueError(msg)


def verify(c,active,E,z):
    F=c["flags"];f=c["f"];g=c["g"];adj=defaultdict(dict)
    for i in active:
        p,l=F[i];a,b=f[p];x,y=g[l]
        for u,v in (((a,x),(b,y)),((a,y),(b,x))):
            require(v not in adj[u],"physical owner")
            adj[u][v]=i;adj[v][u]=i
    def sep(seq):return all(len({u[j] for u in seq})==len(seq) for j in (0,1))
    # Independent undirected middle-edge 3path join, not triangle enumeration.
    P=defaultdict(list)
    for u in sorted(adj):
        for v in adj[u]:
            if u>=v:continue
            for x,y in product(adj[u],adj[v]):
                path=(x,u,v,y)
                if sep(path):
                    if x>y:path=path[::-1]
                    P[path[0],path[-1]].append(path)
    cycles={}
    for paths in P.values():
        for a,b in combinations(paths,2):
            path=a+b[-2:0:-1]
            if not sep(path):continue
            ids=tuple(sorted(adj[u][v] for u,v in zip(path,path[1:]+path[:1])))
            require(len(set(ids))==6,"cycle owners")
            i=path.index(min(path));path=path[i:]+path[:i];path=min(path,path[:1]+path[:0:-1])
            require(ids not in cycles or cycles[ids]==path,"unique D6");cycles[ids]=path
    require(sorted(cycles)==sorted(map(tuple,E)),"independent D6 census")
    counts=Counter();load=Counter()
    for ids,path in cycles.items():
        for offset in (0,1):counts[tuple(sorted(path[offset::2]))]+=1
        for j in range(6):
            a,b,d=path[j],path[(j+1)%6],path[(j+2)%6]
            load[tuple(sorted((adj[a][b],adj[b][d])))]+=1
    D=max(map(len,adj.values()),default=0)
    k=max((v for N in adj.values() for j in (0,1) for v in Counter(x[j] for x in N).values()),default=1)
    require(z["physical_degree"]==D and z["coordinate_cap"]==max(1,k),"degree")
    # Literal pair-intersection index for all nonempty raw triangles.
    nb=defaultdict(set);common={}
    for u,v in combinations(sorted(adj),2):
        if sep((u,v)):
            L=set(adj[u])&set(adj[v])
            if L:common[u,v]=L;nb[u].add(v);nb[v].add(u)
    tri=[];W=Counter();data={}
    for u,v in sorted(common):
        for w in sorted(nb[u]&nb[v]):
            T=(u,v,w)
            if w<=v or not sep(T):continue
            pairs=list(combinations(T,2))
            L=[{x for x in common[e] if sep((*T,x))} for e in pairs]
            if not all(L):continue
            sizes=list(map(len,L));raw=prod(sizes);exact=counts[T];med=sorted(sizes)[1]
            require(0<=exact<=raw and med*(raw-exact)<=6*max(1,k)*raw,"median lower bound")
            for i,e in enumerate(pairs):W[e]+=prod(sizes[j] for j in range(3) if j!=i)
            data[T]=L;tri.append(dict(centers=[list(x) for x in T],sizes=sizes,raw=raw,exact=exact))
    require(all(T in data for T in counts),"triangle coverage")
    en=sum(v*v for v in load.values());upper=sum(len(common[e])*q*q for e,q in W.items())
    require(z["triangles"]==tri and z["raw_mass"]==sum(x["raw"] for x in tri)
            and z["exact_mass"]==sum(counts.values())==2*len(E),"triangle census")
    require(z["adjacent_loads"]==[[list(e),v] for e,v in sorted(load.items())]
            and z["adjacent_energy"]==en<=upper==z["weighted_energy_upper"]
            and z["adjacent_max"]==max(load.values(),default=0)
            and sum(load.values())==6*len(E),"root marginals")
    require([a["h"] for a in z["tails"]]==[1,2,4,8,16],"thresholds")
    for a in z["tails"]:
        h=a["h"];high={T for T,d in load.items() if d>h}
        bad=sum(any(T in high for T in combinations(e,2)) for e in cycles);mass=sum(load[T] for T in high)
        require(a==dict(h=h,high=len(high),lost=bad,mass=mass,upper=en//(h+1)) and bad<=mass<=en//(h+1),"tail")
    used=set();P=Counter();L=Counter();self_mass=total=0
    for row in z["blocks"]:
        T=tuple(map(tuple,row["centers"]));wings=[list(map(tuple,x)) for x in row["wings"]]
        require(T in data and len(wings)==3 and all(wings),"block domain")
        leaves=sum(wings,[]);require(sep((*T,*leaves)),"rainbow block")
        I=[];owner_wings=[]
        for j,(u,v) in enumerate(combinations(T,2)):
            require(wings[j]==sorted(set(wings[j])) and set(wings[j])<=data[T][j],"wing support")
            pairs=[(adj[u][x],adj[v][x]) for x in wings[j]];owner_wings.append(pairs)
            I.extend(i for p in pairs for i in p)
        require(len(I)==len(set(I)) and not used.intersection(I) and sorted(I)==row["owners"],"owner disjointness")
        used.update(I);ps={F[i][0] for i in I};ls={F[i][1] for i in I};n=len(I)
        require(len(ps)==len(ls)==n,"factor matching")
        for a,b,d in product(*owner_wings):require(tuple(sorted((*a,*b,*d))) in cycles,"block D6")
        mass=prod(map(len,wings));require(row["cycles"]==mass,"block mass");total+=mass
        P.update(ps);L.update(ls);local=sum(p in ps and l in ls for p,l in F);self_mass+=local
        require(local>=n and (local-n)**2<=n**3,"C4-free self bound")
    M=len(used);eP=sum(v*v for v in P.values());eL=sum(v*v for v in L.values())
    I=sum(P[p]*L[l] for p,l in F);np,nl=len(f),len(g)
    mean=Q((c["t"]+1)*M*M,nl)
    bound=(c["s"]+c["t"])*(eP-Q(M*M,np))*(eL-Q(M*M,nl))
    require((I-mean)**2<=bound and I>=self_mass and 24*total<=D*D*M,"reuse mixing and cycle bound")
    require(all(v<=c["t"]+1 for v in P.values()) and all(v<=c["s"]+1 for v in L.values()),"factor degree")
    expected=dict(owners=M,cycles=total,point_energy=eP,line_energy=eL,
        point_reuse=sorted(P.items()),line_reuse=sorted(L.items()),point_overlap=(eP-M)//2,line_overlap=(eL-M)//2,
        weighted_incidence=I,self_incidence=self_mass,cross_incidence=I-self_mass,mean=str(mean),mixing_bound=str(bound))
    require(z["reuse"]==expected,"reuse ledger")
    return len(cycles)


def verify_control(c,old):
    from gio_local_clone_geometry_verify import verify_geometry
    require(c["flags"]==old["flags"] and c["kind"]==old["kind"] and (c["s"],c["t"])==(old["s"],old["t"])
            and c["parent_m"]==old["m"],"parent geometry")
    verify_geometry(c)
    F=c["flags"];f=c["f"];g=c["g"];I=c["owners"];sizes=c["sizes"];S=set(I)
    require(len(sizes)==3 and all(type(v) is int and v>=1 for v in sizes) and min(sizes[1:])>=2
            and ((sizes[0]==sizes[1]==sizes[2] and c["mode"]=="balanced") or
                 (sizes[0]==1 and sizes[1]==sizes[2] and c["mode"]=="thin")),"wing sizes")
    require(len(I)==len(S)==2*sum(sizes) and S<=set(old["owners"]),"induced parent owners")
    for labels in (f,g):
        a=1+max(max(x) for x in labels)
        require(len({tuple(x) for x in labels})==len(labels) and all(0<=x<y for x,y in labels)
                and a*(a-1)//2>=len(labels)>(a-1)*(a-2)//2,"minimal typed labels")
    expected=[];leaf=3
    for (u,v),count in zip(combinations(range(3),2),sizes):
        for _ in range(count):expected.extend(([u,leaf],[v,leaf]));leaf+=1
    pts,lns=({F[i][j] for i in I} for j in (0,1))
    require(len(pts)==len(lns)==len(I) and {(p,l) for p,l in F if p in pts and l in lns}=={tuple(F[i]) for i in I},"induced matching")
    adj=defaultdict(set)
    for i,label in zip(I,expected):
        p,l=F[i];require(f[p]==g[l]==label,"wing labels")
        require(all(i==j or not ((p==q and set(g[l])&set(g[h])) or (l==h and set(f[p])&set(f[q]))) for j,(q,h) in enumerate(F)),"FULL J isolation")
        a,b=label
        for u,v in (((a,a),(b,b)),((a,b),(b,a))):adj[u].add(v);adj[v].add(u)
    # No K3,3 since only the three center vertices can have degree >=3;
    # explicitly check every triple of possible high-degree vertices.
    high=[u for u in adj if len(adj[u])>=3]
    require(all(len(set.intersection(*(adj[u] for u in T)))<=2 for T in combinations(high,3)),"K33-free")
    require(len(c["E"])==prod(sizes)==verify(c,I,c["E"],c["analysis"]),"wing cycle count")
    E=list(map(tuple,c["E"]));ranks={j:max(Counter(T for e in E for T in combinations(e,j)).values()) for j in range(1,7)}
    m=max(sizes)
    require(ranks[1]==ranks[2]==m*m and ranks[3]<=m and ranks[4]<=m and ranks[5]==ranks[6]==1
            and c["analysis"]["adjacent_max"]==m*m and c["analysis"]["physical_degree"]==2*m,"wing concentration")
    return ranks
