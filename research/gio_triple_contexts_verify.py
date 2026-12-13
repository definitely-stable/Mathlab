"""Independent typed role census and direct path oracle from literal original data."""
from collections import Counter,defaultdict
from itertools import combinations,product
import json,hashlib


def require(ok,msg):
    if not ok:raise ValueError(msg)


def verify(case):
    n=case["n"];F=case["flags"];f=case["f"];g=case["g"]
    A=set(case["available"]);C=set(case["core"])
    require(n==len(F) and C<=A<=set(range(n)) and len({tuple(x) for x in F})==n,"source domain")
    require(all(p[0]<p[1] for p in f+g) and len({tuple(p) for p in f})==len(f)
            and len({tuple(p) for p in g})==len(g),"typed maps")
    def lab(i,j):return set((f,g)[j][F[i][j]])
    def syn(T):
        return tuple(sum(v%2 for v in Counter(x for i in T for x in lab(i,j)).values()) for j in (0,1))
    adj=defaultdict(dict)
    for i in C:
        p,l=F[i];a,b=f[p];c,d=g[l]
        for u,v in (((a,c),(b,d)),((a,d),(b,c))):
            require(v not in adj[u],"physical owner");adj[u][v]=i;adj[v][u]=i
    D=max(map(len,adj.values()),default=0);R=max(case["s"],case["t"]);z=max(1,D)
    bounds=dict(D6_path3=z*z,D6_path2_edge=8*z,D6_matching=128,
                BBo_residual3=1,BBo_anchor3=2*z*z,BBo_anchor1=864*z,
                BBo_outer_anchors=288*z,BBo_adjacent_middle=192*R,BBo_adjacent_outer=384*R*z)
    require(D==case["physical_degree"] and case["bounds"]==bounds,"bounds")
    raw=json.dumps([n,case["available"],case["edges"]],separators=(",",":"),ensure_ascii=True).encode("ascii")
    require(hashlib.sha256(raw).hexdigest()==case["graph_sha256"],"parent digest")
    expected=defaultdict(set);mass=Counter();motifs={}
    for kind,e in case["edges"]:
        E=tuple(e)
        require(len(E)==6 and e==sorted(set(e)) and set(e)<=A and E not in motifs,"motif IDs")
        motifs[E]=kind
        if kind=="BBo_produced":
            cp=Counter(F[i][0] for i in E);cl=Counter(F[i][1] for i in E)
            p,=[v for v,k in cp.items() if k==2];l,=[v for v,k in cl.items() if k==2]
            M,=[i for i in E if F[i]==[p,l]]
            L,=[i for i in E if F[i][1]==l and i!=M]
            R0,=[i for i in E if F[i][0]==p and i!=M]
            anchors={L,M,R0};res=set(E)-anchors
            middle,=[i for i in res if not lab(i,0)&lab(L,0)]
            require(not lab(middle,1)&lab(R0,1),"residual middle")
        else:require(kind=="D6","class")
        for T in combinations(E,3):
            if kind=="D6":
                links=sum(bool(lab(i,0)&lab(j,0)) for i,j in combinations(T,2))
                require(links==sum(bool(lab(i,1)&lab(j,1)) for i,j in combinations(T,2)),"aligned links")
                k=("D6_matching","D6_path2_edge","D6_path3")[links]
            else:
                a=set(T)&anchors
                if len(a)==0:k="BBo_residual3"
                elif len(a)==1:k="BBo_anchor1"
                elif len(a)==3:k="BBo_anchor3"
                elif a=={L,R0}:k="BBo_outer_anchors"
                elif middle in T:k="BBo_adjacent_middle"
                else:k="BBo_adjacent_outer"
            expected[T].add((k,E));mass[k]+=1
    # Independent exhaustive three-walk index; then directly join each
    # hard triple against complete genuine path candidates.
    paths=defaultdict(list)
    for u in adj:
        for v,i in adj[u].items():
            for w,j in adj[v].items():
                for x,k in adj[w].items():
                    if u>=x or len({i,j,k})!=3:continue
                    p=(u,v,w,x)
                    if any(len({z[t] for z in p})!=4 for t in (0,1)):continue
                    paths[u,x].append((p,tuple(sorted((i,j,k)))))
    # FULL unique projection recovered from literal incidence only.
    incidence=set(map(tuple,F));lookup={tuple(z):i for i,z in enumerate(F)}
    pf={tuple(p):i for i,p in enumerate(f)};lf={tuple(p):i for i,p in enumerate(g)}
    on=defaultdict(set);lines=defaultdict(set)
    for p,l in incidence:on[p].add(l);lines[l].add(p)
    bbo_by_res=defaultdict(set);bbo_by_anchor=defaultdict(set);bbo_by_pencil=defaultdict(set)
    anchor_raw=Counter();pencil_raw=Counter()
    for (u,x),records in paths.items():
        q=pf.get(tuple(sorted((u[0],x[0]))));r=lf.get(tuple(sorted((u[1],x[1]))))
        if q is None or r is None or (q,r) in incidence:continue
        feet=[(p,l) for l in on[q] for p in lines[l]&lines[r]]
        require(len(feet)==1,"full projection")
        p,l=feet[0];L,M,R0=lookup[q,l],lookup[p,l],lookup[p,r]
        anc=tuple(sorted((L,M,R0)))
        if not set(anc)<=A:continue
        anchor_raw[anc]+=len(records)
        for path,ids in records:
            if any(set(z[j] for z in path)&set((f[p],g[l])[j]) for j in (0,1)):continue
            E=tuple(sorted((*anc,*ids)))
            require(len(set(E))==6 and motifs.get(E)=="BBo_produced","BBo independent path")
            bbo_by_res[ids].add(("BBo_residual3",E));bbo_by_anchor[anc].add(("BBo_anchor3",E))
            for outer in (adj[path[0]][path[1]],adj[path[2]][path[3]]):
                for pair in ((L,M),(M,R0)):
                    T=tuple(sorted((*pair,outer)));bbo_by_pencil[T].add(("BBo_adjacent_outer",E))
    strata=defaultdict(Counter);hard=Counter();seen=set()
    for row in case["rows"]:
        T=tuple(row["triple"]);sy=syn(T);E=expected[T]
        require(T not in seen and row["syndrome"]==list(sy),"triple/syndrome");seen.add(T)
        require(row["completions"]==[[k,list(e)] for k,e in sorted(E)],"completion list")
        counts=Counter(k for k,e in E)
        require(row["classes"]==dict(counts) and all(v<=bounds[k] for k,v in counts.items()),"role counts")
        cp=len({F[i][0] for i in T});cl=len({F[i][1] for i in T})
        context="none"
        if sy==(2,2) and cp==cl==3:
            context="residual_path3"
            match=[(ends,path) for ends,records in paths.items() for path,ids in records if ids==T]
            require(len(match)==1,"unique residual path")
            ends,base=match[0];out=set(bbo_by_res[T])
            for path,ids in paths[ends]:
                if not set(ids)&set(T) and all(not {z[j] for z in path[1:3]}&{z[j] for z in base} for j in (0,1)):
                    out.add(("D6_path3",tuple(sorted((*T,*ids)))))
            require(out==E and row["raw_candidates"]==len(paths[ends]),"exact residual join")
        elif sy==(2,2) and cp==cl==2:
            context="anchor3"
            require(bbo_by_anchor[T]==E and row["raw_candidates"]==anchor_raw[T],"exact anchor join")
        elif sy in ((2,4),(4,2)) and (cp==2 or cl==2):
            context="adjacent_anchor_outer"
            require(bbo_by_pencil[T]==E and row["raw_candidates"]>=len(E),"exact pencil join")
        else:
            require(row["raw_candidates"]==0 and not set(counts)&{"D6_path3","BBo_anchor3","BBo_adjacent_outer"},"easy class")
        require(row["context"]==context,"context kind")
        if context!="none":hard[context]+=1
        q=strata[",".join(map(str,sy))];q["triples"]+=1;q["incidences"]+=len(E);q["maximum"]=max(q["maximum"],len(E))
    require(seen==set(expected) and dict(mass)==case["mass"] and sum(mass.values())==20*len(motifs),"census mass")
    require(case["strata"]=={k:dict(v) for k,v in strata.items()} and case["hard_contexts"]==dict(hard),"strata")
    return len(seen)
