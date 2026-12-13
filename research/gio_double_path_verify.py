"""Standalone literal checker: no imports of geometry enumerators or producer."""
from collections import Counter,defaultdict
from itertools import combinations
from fractions import Fraction
import hashlib
import json


def require(ok,msg):
    if not ok:
        raise ValueError(msg)


def verify(case):
    n=case["n"];flags=case["flags"];f=case["f"];g=case["g"]
    A=case["available"];C=case["core"]
    require(type(n) is int and n==len(flags) and A==sorted(set(A)) and
            C==sorted(set(C)) and set(C)<=set(A)<=set(range(n)),"source domain")
    require(len({tuple(z) for z in flags})==n and len({tuple(z) for z in f})==len(f)
            and len({tuple(z) for z in g})==len(g),"injective identities")
    require(all(len(p)==2 and p[0]<p[1] for p in f+g),"typed labels")
    adj=defaultdict(dict)
    for i in C:
        p,l=flags[i];a,b=f[p];c,d=g[l]
        for u,v in (((a,c),(b,d)),((a,d),(b,c))):
            require(v not in adj[u] and u not in adj[v],"duplicate physical owner")
            adj[u][v]=i;adj[v][u]=i
    def parity(ids,j):
        count=Counter(x for i in ids for x in (f if j==0 else g)[flags[i][j]])
        return tuple(sorted(x for x,v in count.items() if v%2))
    E={}
    for k,ids in case["edges"]:
        e=tuple(ids)
        require(k in ("D6","BBo_produced") and len(e)==6 and list(e)==sorted(set(e))
                and set(e)<=set(A) and e not in E,"literal motif")
        E[e]=k
    require(list(E)==sorted(E),"canonical motif order")
    raw=json.dumps([n,A,case["edges"]],separators=(",",":"),ensure_ascii=True).encode("ascii")
    require(hashlib.sha256(raw).hexdigest()==case["graph_sha256"],"graph digest")
    expected=defaultdict(set)
    for e,k in E.items():
        for T in combinations(e,4):
            if len(parity(T,0))==len(parity(T,1))==2:
                expected[T].add((k,tuple(sorted(set(e)-set(T)))))
    counts=Counter()
    context=Counter()
    # Independent endpoint-pair loop, rather than posting accumulation.
    common={}
    for u,v in combinations(sorted(adj),2):
        if u[0]==v[0] or u[1]==v[1]:
            continue
        c=len(adj[u].keys()&adj[v].keys())
        if c: common[u,v]=c
    row_keys=set()
    for row in case["rows"]:
        T=tuple(row["four"]);k=row["kind"]
        require(T in expected and T not in row_keys,"fourset identity")
        row_keys.add(T)
        path=tuple(map(tuple,row["path"]));ep=tuple(map(tuple,row["endpoints"]))
        require(ep==tuple(sorted((path[0],path[-1] if k=="D6" else path[1]))),"endpoint binding")
        require(tuple(sorted((ep[0][0],ep[1][0])))==parity(T,0) and
                tuple(sorted((ep[0][1],ep[1][1])))==parity(T,1),"syndrome endpoint binding")
        require(all(len({z[j] for z in path})==len(path) for j in (0,1)),"retained rainbow")
        if k=="D6":
            require(len(path)==5 and {adj[u][v] for u,v in zip(path,path[1:])}==set(T),"D6 retained path")
        else:
            require(len(path)==3 and adj[path[1]][path[2]] in T,"BBo retained outer")
            fp=Counter(flags[i][0] for i in T);fl=Counter(flags[i][1] for i in T)
            p=next(x for x,v in fp.items() if v==2);l=next(x for x,v in fl.items() if v==2)
            require(all(not set((f[p],g[l])[j])&{z[j] for z in path} for j in (0,1)),"anchor disjointness")
            anchors={i for i in T if flags[i][0]==p or flags[i][1]==l}
            require(len(anchors)==3 and set(T)-anchors=={adj[path[1]][path[2]]},"BBo anchor identity")
            context[ep]+=1
        require(ep in common and common[ep]==row["common"],"raw common-neighbor count")
        pairs={tuple(z) for z in row["completions"]}
        require(len(pairs)==len(row["completions"]) and {(k,p) for p in pairs}==expected[T],"completion equality")
        for a,b in pairs:
            require(a<b and any({adj[ep[0]][z],adj[ep[1]][z]}=={a,b}
                    for z in adj[ep[0]].keys()&adj[ep[1]].keys()),"missing common-neighbor witness")
        counts[k]+=len(pairs)
    require(row_keys==set(expected),"missing foursets")
    ec=Counter(E.values())
    require(dict(counts)==case["incidences"] and dict(ec)==case["counts"] and
            counts["D6"]==6*ec["D6"] and counts["BBo_produced"]==2*ec["BBo_produced"],"role mass")
    require(all(k<=len(adj[u])+len(adj[v]) for (u,v),k in context.items()),"context cap")
    energy=sum(c*c for c in common.values());D=max(map(len,adj.values()),default=0)
    require(case["energy"]==energy and case["off_coordinate_pairs"]==len(common)
            and case["physical_max_degree"]==D and case["parity_pair_count"]==sum(common.values()),"moment identity")
    # Independent exact incidence mixing checks for all physical corner fibres.
    m=case["mixing"];s,t=m["s"],m["t"]
    pf=Counter(x for p in f for x in p);lf=Counter(x for p in g for x in p)
    require({str(k):v for k,v in pf.items()}=={str(k):v for k,v in m["point_fibres"].items()}
            and {str(k):v for k,v in lf.items()}=={str(k):v for k,v in m["line_fibres"].items()},"fibre counts")
    require(m["Vp"]==len(f)==(s+1)*(s*t+1) and m["Vl"]==len(g)==(t+1)*(s*t+1),"geometry sizes")
    for (x,y),nb in adj.items():
        X,Y=pf[x],lf[y];mean=Fraction((t+1)*X*Y,len(g))
        require(max(Fraction(0),len(nb)-mean)**2<=(s+t)*X*Y,"mixing bound")
    for tail in case["tails"]:
        h=tail["h"]
        require(type(h) is int and h>=0,"threshold")
        bad={"D6":set(),"BBo_produced":set()};inc=Counter()
        for row in case["rows"]:
            if row["common"]>h:
                k=row["kind"]
                for p in row["completions"]:
                    bad[k].add(tuple(sorted(row["four"]+p)));inc[k]+=1
        local=sum(c*(len(adj[u])+len(adj[v])) for (u,v),c in common.items() if c>h)
        moment=2*D*energy//(h+1)
        require(tail==dict(h=h,D6_removed=len(bad["D6"]),BBo_removed=len(bad["BBo_produced"]),
                          D6_incidences=inc["D6"],BBo_incidences=inc["BBo_produced"],
                          BBo_local_upper=local,BBo_moment_upper=moment),"tail receipt")
        require(len(bad["BBo_produced"])<=inc["BBo_produced"]<=local<=moment,"tail inequalities")
    return len(row_keys)
