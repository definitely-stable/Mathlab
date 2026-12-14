"""Independent proper-path traversal and literal source cycle checker."""
from collections import Counter,defaultdict
from itertools import combinations,product
import hashlib,json


def require(ok,msg):
    if not ok:raise ValueError(msg)


def verify(c):
    F=c["flags"];f=c["f"];g=c["g"];n=c["n"];C=set(c["core"]);A=set(c["available"])
    require(n==len(F) and C<=A<=set(range(n)) and len({tuple(z) for z in F})==n,"source domain")
    require(len({tuple(z) for z in f})==len(f) and len({tuple(z) for z in g})==len(g),"injective labels")
    raw=json.dumps([n,c["available"],c["edges"]],separators=(",",":")).encode("ascii")
    require(hashlib.sha256(raw).hexdigest()==c["graph_sha256"],"parent digest")
    adj=defaultdict(dict)
    for i in C:
        p,l=F[i];a,b=f[p];x,y=g[l]
        for u,v in (((a,x),(b,y)),((a,y),(b,x))):
            require(v not in adj[u],"physical owner");adj[u][v]=i;adj[v][u]=i
    def ep(u,v):return tuple(sorted((u,v)))
    # Independent middle-edge enumeration for 3paths, common-neighbor
    # intersections for 2paths, and direct walk extension for 4paths.
    common={}
    for u,v in combinations(sorted(adj),2):
        if u[0]!=v[0] and u[1]!=v[1]:
            z=adj[u].keys()&adj[v].keys()
            if z:common[u,v]=len(z)
    P=defaultdict(list)
    for x,y in combinations(sorted(adj),2):
        if y not in adj[x]:continue
        for u,v in product(adj[x],adj[y]):
            path=(u,x,y,v)
            if any(len({z[j] for z in path})!=4 for j in (0,1)):continue
            if u>v:path=path[::-1]
            P[path[0],path[-1]].append(path)
    Q4=Counter()
    for u in sorted(adj):
        def visit(path):
            if len(path)==5:
                if (u,path[-1]) in common:Q4[u,path[-1]]+=1
                return
            for v in adj[path[-1]]:
                if all(v[j] not in {x[j] for x in path} for j in (0,1)):visit(path+(v,))
        visit((u,))
    rows=[dict(endpoints=[list(z) for z in key],c=common.get(key,0),p=len(P.get(key,())),q=Q4[key])
          for key in sorted(set(common)|set(P))]
    energy=dict(A2=sum(z["c"]**2*z["q"] for z in rows),A4=sum(z["c"]*z["q"]**2 for z in rows),
                U3=sum(z["p"]**3 for z in rows))
    require(rows==c["endpoints"] and energy==c["energy"],"proper path ledger")
    cycles={}
    for ends,paths in P.items():
        for a,b in combinations(paths,2):
            if any({v[j] for v in a[1:3]}&{v[j] for v in b[1:3]} for j in (0,1)):continue
            path=a+b[-2:0:-1];ids=tuple(sorted(adj[u][v] for u,v in zip(path,path[1:]+path[:1])))
            require(len(set(ids))==6,"cycle owners")
            i=path.index(min(path));path=path[i:]+path[:i];path=min(path,path[:1]+path[:0:-1])
            require(ids not in cycles or cycles[ids]==path,"unique cycle")
            cycles[ids]=path
    require(sorted(cycles)==[tuple(e) for k,e in c["edges"] if k=="D6"],"D6 exact census")
    roles=("adjacent","distance2","opposite");pairs=defaultdict(lambda:defaultdict(set));mass=Counter()
    for e,path in cycles.items():
        order=[adj[u][v] for u,v in zip(path,path[1:]+path[:1])]
        for i,j in combinations(range(6),2):
            role=roles[min(j-i,6-j+i)-1];pairs[tuple(sorted((order[i],order[j])))][role].add(e);mass[role]+=1
    require(c["pairs"]==[dict(pair=list(T),roles={k:len(v.get(k,())) for k in roles},
                             completions={k:[list(e) for e in sorted(v.get(k,()))] for k in roles})
                         for T,v in sorted(pairs.items())],"pair roles")
    require(c["role_mass"]==dict(mass) and all(mass[k]==v*len(cycles) for k,v in zip(roles,(6,6,3))),"role mass")
    D=max(map(len,adj.values()),default=0);require(D==c["physical_degree"],"degree")
    def rank(E,j):return max(Counter(T for e in E for T in combinations(e,j)).values(),default=0)
    require([z["h"] for z in c["receipts"]]==[1,2,4,8],"thresholds")
    for z in c["receipts"]:
        h=z["h"];bad={j:set() for j in (2,3,4)}
        for e,path in cycles.items():
            for j,lookup in ((2,common),(3,{k:len(v) for k,v in P.items()}),(4,Q4)):
                if any(lookup.get(ep(path[i],path[(i+j)%6]),0)>h for i in range(6)):bad[j].add(e)
        E=sorted(set(cycles)-set.union(*bad.values()))
        limits={2:energy["A2"]//(h+1),3:energy["U3"]//(h+1),4:energy["A4"]//(h+1)}
        direct={2:sum(x["c"]*x["q"] for x in rows if x["c"]>h),3:sum(x["p"]**2 for x in rows if x["p"]>h),
                4:sum(x["c"]*x["q"] for x in rows if x["q"]>h)}
        require(z["bad"]=={str(j):len(v) for j,v in bad.items()} and z["limits"]=={str(j):v for j,v in limits.items()}
                and z["direct"]=={str(j):v for j,v in direct.items()} and all(len(bad[j])<=direct[j]<=limits[j] for j in bad)
                and z["retained"]==[list(e) for e in E],"tail receipt")
        good=set(E);maxima={k:max((len(v.get(k,set())&good) for v in pairs.values()),default=0) for k in roles}
        caps=dict(adjacent=h,distance2=32*h,opposite=16*h*h,rank3=h+8*D+128,rank4=max(h,18),rank5=1)
        ranks={str(j):rank(E,j) for j in range(1,7)}
        require(z["role_maxima"]==maxima and z["caps"]==caps and all(maxima[k]<=caps[k] for k in roles)
                and z["ranks"]==ranks and ranks["2"]<=sum(caps[k] for k in roles)
                and ranks["3"]<=caps["rank3"] and ranks["4"]<=caps["rank4"] and ranks["5"]<=1,"rank bounds")
        rec=z["extraction"];sel=rec["selected"];L=max(1,min(c["s"],c["t"])**2)
        require(rec["cap"]==L and rec["target"]==len(E) and rec["deleted"]==[] and sel==sorted(set(sel))
                and all(type(i) is int and 0<=i<len(E) for i in sel),"extraction domain")
        loads=Counter(i for k in sel for i in E[k]);sat={i for i in loads if loads[i]==L}
        require(max(loads.values(),default=0)<=L and rec["loads"]==[loads[i] for i in range(n)]
                and rec["saturated"]==sorted(sat) and rec["status"]==("TARGET_REACHED" if len(sel)==len(E) else "MAXIMAL_SHORTFALL")
                and all(k in sel or sat.intersection(e) for k,e in enumerate(E)),"extraction")
    return len(cycles)


def verify_clone(c):
    F=c["base_flags"];N=len(F);nb=defaultdict(set);idx={}
    for i,(p,l) in enumerate(F):
        require((p,l) not in idx,"base flag");idx[p,l]=i
        for a in range(3):nb[p,a].add(l)
    d=c["degree"]
    require(all(len(z)==d for z in nb.values()),"base degrees")
    # Independent bipartite triple join. This also falsifies a base with a
    # C4/C6 capable of producing extra clone cycles.
    E=set()
    for a,b,z in combinations(sorted(nb),3):
        for x,y,w in product(nb[a]&nb[b],nb[b]&nb[z],nb[z]&nb[a]):
            if len({x,y,w})!=3:continue
            require(a[0]==b[0]==z[0],"unexpected mixed-base cycle")
            ids=tuple(sorted(3*idx[p,l]+j for (p,j),l in ((a,x),(b,x),(b,y),(z,y),(z,w),(a,w))))
            require(len(set(ids))==6 and ids not in E,"clone cycle");E.add(ids)
    ranks={str(j):max(Counter(T for e in E for T in combinations(e,j)).values(),default=0) for j in range(1,7)}
    require(len(E)==N*(d-1)*(d-2)==c["cycles"] and c["edges"]==3*N and c["blocker_pairs"]==3*N
            and c["vertices"]==len(nb)+len({l for p,l in F}) and c["rank_max"]==ranks,"clone census")
    require(ranks["1"]==2*(d-1)*(d-2) and ranks["2"]==max(d-1,3)*(d-2) and ranks["3"]<=6*d
            and ranks["4"]<=6*d and ranks["5"]==1,"clone ranks")
    require(all(sum(a//3==b//3 for a,b in combinations(e,2))==3 for e in E),"clone pair cover")
    require(c["deletion_budget"]==N//4 and c["retained_lower"]==len(E)-(N//4)*ranks["1"]
            and 2*c["retained_lower"]>=len(E),"clone resilience")
    return len(E)
