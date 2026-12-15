"""Independent saturation and literal bipartite spectral certificate checker."""
from collections import Counter,defaultdict
from fractions import Fraction as Q
from itertools import combinations,product
from math import ceil


def require(ok,msg):
    if not ok:raise ValueError(msg)


def graph_audit(picked,F,selected):
    adj=defaultdict(dict);phys={}
    for u,v,i in picked:
        u,v=tuple(u),tuple(v)
        require(u!=v and i not in phys and v not in adj[u],"simple distinct owners")
        adj[u][v]=i;adj[v][u]=i;phys[i]=(u,v)
    color={}
    for u in sorted(adj):
        if u in color:continue
        color[u]=0;todo=[u]
        for x in todo:
            for y in adj[x]:
                if y not in color:color[y]=1-color[x];todo.append(y)
                require(color[y]!=color[x],"bipartite")
    U=sorted(u for u in adj if color[u]==0);C=set()
    for a,b,c in combinations(U,3):
        for x,y,z in product(adj[a].keys()&adj[b].keys(),adj[b].keys()&adj[c].keys(),adj[c].keys()&adj[a].keys()):
            if len({x,y,z})<3:continue
            e=tuple(sorted((adj[a][x],adj[b][x],adj[b][y],adj[c][y],adj[c][z],adj[a][z])))
            require(e not in C,"cycle injectivity");C.add(e)
    # Independent middle-edge path count: A^2 from neighborhood intersections,
    # A^3 from edges between neighborhoods.
    A2=Counter()
    for v in adj:
        A2.update(product(adj[v],repeat=2))
    A3=Counter()
    for x in adj:
        for y in adj[x]:
            A3.update(product(adj[x],adj[y]))
    T4=sum(x*x for x in A2.values());T6=sum(x*x for x in A3.values())
    m=len(phys);D=max(map(len,adj.values()),default=0);F={tuple(p) for p in F if set(p)<=set(phys)}
    h=max(Counter(i for p in F for i in p).values(),default=0)
    adj_bad={e for e in C if any(p in F and set(phys[p[0]])&set(phys[p[1]]) for p in combinations(e,2))}
    non_bad={e for e in C if any(p in F and not set(phys[p[0]])&set(phys[p[1]]) for p in combinations(e,2))}
    free=C-adj_bad-non_bad;bound=2*len(selected)+(36*h+48*h*h)*m*D*D
    require(T4*T4<=2*m*T6 and T6<=24*len(C)+72*m*D*D,"trace reversal")
    require(len(adj_bad)<=h*D*T4 and len(non_bad)<=6*h*m*D*D,"pair spectral terms")
    qualified=free<=selected
    require(not qualified or len(C)<=bound,"spectral cover bound")
    return C,dict(m=m,D=D,h=h,trace4=T4,trace6=T6,cycle_count=len(C),bad_adjacent=len(adj_bad),
                  bad_nonadjacent=len(non_bad),covered=len(adj_bad|non_bad),free=[list(e) for e in sorted(free)],
                  exception_count=len(selected),bound=bound,cover_qualified=qualified)


def verify(c,old,z):
    F=c["flags"];f=c["f"];g=c["g"];active=set(old["active"]);E=sorted(map(tuple,old["E"]))
    require(all(z[k]==old[k] for k in ("kind","scheme","mask","h")),"profile identity")
    r=min(c["s"],c["t"]);require([x["H"] for x in z["receipts"]]==[1,2,4,8],"thresholds")
    for row in z["receipts"]:
        rec=row["extraction"];L1=r*r;L2=max(1,ceil(Q(L1,row["H"])));T=max(1,len(E)//2)
        require((rec["cap1"],rec["cap2"],rec["target"])==(L1,L2,T),"parameters")
        chosen=rec["selected"]
        require(chosen==sorted(set(chosen)) and all(type(i) is int and 0<=i<len(E) for i in chosen) and len(chosen)<=T,"selection")
        V=Counter(v for i in chosen for v in E[i]);P=Counter(p for i in chosen for p in combinations(E[i],2))
        require(max(V.values(),default=0)<=L1 and max(P.values(),default=0)<=L2,"caps")
        W={v for v,k in V.items() if k==L1};S={p for p,k in P.items() if k==L2}
        R=[i for i,e in enumerate(E) if not W.intersection(e)];B={p for p in S if not W.intersection(p)}
        h=max(Counter(v for p in B for v in p).values(),default=0)
        free=[i for i in R if not any(p in B for p in combinations(E[i],2))]
        success=len(chosen)==T
        require(rec["status"]==("TARGET_REACHED" if success else "MAXIMAL_SHORTFALL")
                and rec["saturated_vertices"]==sorted(W) and rec["saturated_pairs"]==[list(p) for p in sorted(S)]
                and rec["residual"]==R and rec["forbidden"]==[list(p) for p in sorted(B)]
                and rec["forbidden_degree"]==h and rec["exceptions"]==free,"saturation")
        require(len(W)*L1<=6*len(chosen) and len(S)*L2<=15*len(chosen) and h*L2<=5*(L1-1)
                and (success or set(free)<=set(chosen)),"cover and residual degree")
        q=row["selector"];ind=q["independent"];remaining=active-W
        require(ind==sorted(set(ind)) and set(ind)<=remaining,"selector domain")
        for i,j in combinations(ind,2):
            p,l=F[i];u,v=F[j]
            require(not (p==u and set(g[l])&set(g[v]) or l==v and set(f[p])&set(f[u])),"J independence")
        bits=[dict(a) for a in q["bits"]]
        require(all(v in (0,1) for d in bits for v in d.values()),"bits")
        actual=set()
        for u,v,i in q["edges"]:
            require(i in ind and i not in actual,"owner uniqueness");actual.add(i)
            p,l=F[i]
            require(set((u[0],v[0]))==set(f[p]) and set((u[1],v[1]))==set(g[l]),"physical diagonal")
            require(all(bits[k].get(u[k],u[k]%2)!=bits[k].get(v[k],v[k]%2) for k in (0,1)),"coherent cut")
        cycles,spec=graph_audit(q["edges"],B,{E[i] for i in chosen})
        require(cycles<={E[i] for i in R} and q["cycles"]==[list(e) for e in sorted(cycles)],"actual D6 selector")
        seed=tuple(q["seed"])
        require(seed==min((E[i] for i in R),default=()) and (not seed or seed in cycles),"seed survives")
        require(q["spectral"]==spec and (success or spec["cover_qualified"]),"spectral receipt")
    return len(z["receipts"])


def verify_formal(z):
    n,d,K,u=(z[k] for k in ("n","d","K","u"));t,ell=Q(z["t"]),Q(z["ell"])
    require(z["FORMAL_ONLY"] is True and min(n,d,u)>=1 and K>=0 and t>0 and ell>0,"formal domain")
    c=Q(z["selector_probability"]);h=z["h"];A=Q(z["quadratic_coefficient"])
    require(c==Q(1,65536*(K+1)**6) and h-1<5*ell*u<=h,"probability and degree")
    require(Q(z["excess_bound"])*c==2*t+n*d*d*(36*h+48*h*h),"exact excess")
    require(A*c==2*t+n*d*d*(36*(5*ell+1)+48*(5*ell+1)**2)
            and Q(z["excess_bound"])<=A*u*u==Q(z["robust_sufficient_strict"]),"quadratic envelope")
    return True
