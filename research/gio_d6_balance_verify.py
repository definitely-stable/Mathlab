"""Independent exact checker, no geometry or producer imports."""
from collections import Counter,defaultdict
from itertools import combinations,product
from math import comb
import hashlib
import json


def require(ok,msg):
    if not ok:
        raise ValueError(msg)


def ekey(u,v):
    return frozenset((u,v))


def rank_max(edges,j):
    return max(Counter(t for e in edges for t in combinations(sorted(e),j)).values(),default=0)


def verify_thinning(edges,row):
    M=len(edges);T=row["target"];selected=row["selected"]
    require(type(T) is int and T>=0 and selected==sorted(set(selected))
            and all(type(i) is int and 0<=i<M for i in selected) and len(selected)==T,"thinning indices")
    require(row["trivial"] is (M<2),"thinning trivial flag")
    if M<2:
        require(T==M,"trivial target")
    else:
        require(1<=T<=M//2,"target domain")
    for j in range(1,5):
        d=rank_max(edges,j);cap=row["caps"][str(j)]
        expect=max(1,d) if M<2 else max(1,(8*comb(6,j)*T*d+M-1)//M)
        require(row["delta"][str(j)]==d and type(cap) is int and cap==expect,"proportional cap")
        require(rank_max([edges[i] for i in selected],j)<=cap,"selected codegree")
    return [edges[i] for i in selected]


def verify(case):
    flags=case["flags"];f=case["f"];g=case["g"];n=case["n"]
    A=case["available"];C=case["core"]
    require(type(n) is int and n==len(flags) and A==sorted(set(A)) and C==sorted(set(C))
            and set(C)<=set(A)<=set(range(n)),"source domain")
    require(len({tuple(z) for z in flags})==n and len({tuple(z) for z in f})==len(f)
            and len({tuple(z) for z in g})==len(g),"injective identities")
    require(all(len(p)==2 and p[0]<p[1] for p in f+g),"typed pairs")
    adj=defaultdict(dict)
    for i in C:
        p,l=flags[i];a,b=f[p];c,d=g[l]
        for u,v in (((a,c),(b,d)),((a,d),(b,c))):
            require(v not in adj[u],"duplicate physical owner")
            adj[u][v]=i;adj[v][u]=i
    E={}
    for k,e in case["edges"]:
        require(k in ("D6","BBo_produced") and len(e)==6 and e==sorted(set(e))
                and set(e)<=set(A) and tuple(e) not in E,"literal motif")
        E[tuple(e)]=k
    require(list(E)==sorted(E),"canonical motif order")
    raw=json.dumps([n,A,case["edges"]],separators=(",",":"),ensure_ascii=True).encode("ascii")
    require(hashlib.sha256(raw).hexdigest()==case["graph_sha256"],"parent graph hash")
    cycles={};contexts={};inc=Counter();bad=defaultdict(set)
    for e,path in case["d6_cycles"]:
        ids=tuple(e);path=tuple(map(tuple,path))
        require(ids not in cycles and E.get(ids)=="D6" and len(path)==6
                and all(len({u[j] for u in path})==6 for j in (0,1)),"cycle identity")
        actual=[adj[u][v] for u,v in zip(path,path[1:]+path[:1])]
        require(tuple(sorted(actual))==ids,"cycle owners")
        require(path[0]==min(path) and path[1]<path[-1],"cycle canonical")
        cycles[ids]=path
        for i in range(6):
            p=tuple(path[(i+j)%6] for j in range(5))
            T=tuple(sorted(actual[(i+j)%6] for j in range(4)))
            ep=tuple(sorted((p[0],p[-1])))
            if T in contexts:
                require(contexts[T][0]==ep,"context endpoints")
            else:
                contexts[T]=(ep,p,set())
            contexts[T][2].add(ids)
            inc[ep]+=1
            c=len(adj[ep[0]].keys()&adj[ep[1]].keys())
            for h in (1,2,4,8):
                if c>h:bad[h].add(ids)
    require(set(cycles)=={e for e,k in E.items() if k=="D6"},"D6 coverage")
    kcounts=Counter()
    for T,(ep,path,expected) in contexts.items():
        u,v=ep;found=set()
        for z in adj[u].keys()&adj[v].keys():
            pair={adj[u][z],adj[v][z]}
            if pair&set(T) or any(z[j] in {w[j] for w in path} for j in (0,1)):
                continue
            found.add(tuple(sorted(set(T)|pair)))
        require(found==expected,"exact filtered continuation")
        kcounts[ep]+=1
    # Dynamic walk extension independent of producer's split A^2 multiplication.
    by_ep={}
    for u in sorted(adj):
        gamma={v:len(adj[u].keys()&adj[v].keys()) for v in adj
               if u<v and u[0]!=v[0] and u[1]!=v[1]}
        gamma={v:c for v,c in gamma.items() if c}
        if not gamma:continue
        walks=Counter({u:1})
        for _ in range(4):
            nxt=Counter()
            for v,c in walks.items():
                for w in adj[v]:nxt[w]+=c
            walks=nxt
        for v,c in gamma.items():
            ep=(u,v)
            by_ep[ep]=dict(endpoints=[list(u),list(v)],gamma=c,walk4=walks[v],
                           contexts=kcounts[ep],incidences=inc[ep])
    m=case["moments"];rows=list(by_ep.values())
    require(len(m["rows"])==len(rows) and {tuple(map(tuple,z["endpoints"])):z for z in m["rows"]}==by_ep,
            "walk4 ledger")
    E2=sum(z["gamma"]**2 for z in rows);E3=sum(z["gamma"]**3 for z in rows)
    E4=sum(z["walk4"]**2 for z in rows)
    require((m["E2"],m["E3"],m["E4"])==(E2,E3,E4),"moments")
    require(sum(inc.values())==6*len(cycles) and all(z["contexts"]<=z["walk4"]
            and z["incidences"]<=z["gamma"]*z["contexts"] for z in rows),"context mass")
    require([z["h"] for z in m["tails"]]==[1,2,4,8],"thresholds")
    for row in m["tails"]:
        h=row["h"];high=[z for z in rows if z["gamma"]>h]
        mass=sum(z["incidences"] for z in high);raw=sum(z["gamma"]*z["walk4"] for z in high)
        a=sum(z["gamma"]**2 for z in high);b=sum(z["walk4"]**2 for z in high)
        require(row==dict(h=h,removed=len(bad[h]),incidences=mass,raw_upper=raw,
                          tail_gamma2=a,tail_walk4_squared=b,
                          global_squared_numerator=E3*E4,global_squared_denominator=h+1),"tail receipt")
        require(len(bad[h])<=mass<=raw and raw*raw<=a*b and (h+1)*raw*raw<=E3*E4,"tail bounds")
    verify_thinning(sorted(cycles),case["full_family_thinning"])
    part=case["partition"]
    require((part is None)==(not cycles),"partition domain")
    if part is None:return len(cycles)
    U=list(map(tuple,part["left"]));Y=list(map(tuple,part["right"]))
    require(U and Y and len(set(U))==len(U) and len(set(Y))==len(Y) and not set(U)&set(Y),"partition sides")
    bits=part["bits"]
    require(len(bits)==2 and all(v in (0,1) for z in bits for v in z.values()),"cut bits")
    P={};seen=set()
    for u,v,i in part["edges"]:
        u=tuple(u);v=tuple(v)
        require(u in U and v in Y and i in C and adj[u].get(v)==i and i not in seen,
                "selected one physical edge per owner")
        require(bits[0][str(u[0])]==0 and all(bits[j][str(u[j])]!=bits[j][str(v[j])] for j in (0,1)),
                "coherent cut")
        seen.add(i);P[u,v]=i
    for i,j in combinations(seen,2):
        p,l=flags[i];q,k=flags[j]
        require(not (p==q and set(g[l])&set(g[k]) or l==k and set(f[p])&set(f[q])),"owner conflict")
    blocks=part["blocks"];flat=[tuple(y) for row in blocks for y in row["right"]]
    require(flat==Y and all(0<len(row["right"])<=len(U) for row in blocks),"right partition")
    total_m=total_v=0;all_cycles=[];selected=[]
    for row in blocks:
        R=set(map(tuple,row["right"]))
        Rnb={u:{v for v in R if (u,v) in P} for u in U}
        m0=sum(map(len,Rnb.values()));v0=len(U)+len(R)
        require((row["m"],row["v"])==(m0,v0),"block mass")
        total_m+=m0;total_v+=v0
        # Independent bipartite triple join: choose the three left vertices
        # and a distinct shared right vertex for each of their three pairs.
        found=set()
        for a,b,c in combinations(U,3):
            for x,y,z in product(Rnb[a]&Rnb[b],Rnb[b]&Rnb[c],Rnb[c]&Rnb[a]):
                if len({x,y,z})!=3:continue
                ids=tuple(sorted((P[a,x],P[b,x],P[b,y],P[c,y],P[c,z],P[a,z])))
                require(len(set(ids))==6 and ids in cycles and ids not in found,"rainbow source lift")
                found.add(ids)
        require(row["cycles"]==[list(e) for e in sorted(found)],"block C6 census")
        all_cycles.extend(found)
        selected.extend(verify_thinning(sorted(found),row["thinning"]))
    require(total_m==len(P) and total_v<=len(U)+2*len(Y),"partition conservation")
    require(all_cycles and len(all_cycles)==len(set(all_cycles)) and len(selected)==len(set(selected)),
            "block source disjointness")
    require(part["cycles_total"]==len(all_cycles) and part["selected_total"]==len(selected),"block totals")
    for j in range(1,5):
        d=rank_max(selected,j)
        require(part["selected_delta"][str(j)]==d and d<=max(row["thinning"]["caps"][str(j)] for row in blocks),
                "global codegree lift")
    return len(cycles)
