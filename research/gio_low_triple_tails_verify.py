"""Independent literal path/projection oracle and exact tail receipt checker."""
from collections import Counter,defaultdict
from fractions import Fraction as Q
from itertools import combinations
from math import isqrt
import hashlib
import json


def require(ok,msg):
    if not ok:raise ValueError(msg)


def verify(case):
    n=case["n"];F=case["flags"];f=case["f"];g=case["g"]
    A=set(case["available"]);C=set(case["core"])
    require(n==len(F) and C<=A<=set(range(n)) and len({tuple(z) for z in F})==n,"source domain")
    require(all(len(p)==2 and p[0]<p[1] for p in f+g) and len({tuple(z) for z in f})==len(f)
            and len({tuple(z) for z in g})==len(g),"injective typed maps")
    def ep(u,v):return tuple(sorted((u,v)))
    adj=defaultdict(dict)
    for i in C:
        p,l=F[i];a,b=f[p];c,d=g[l]
        for u,v in (((a,c),(b,d)),((a,d),(b,c))):
            require(v not in adj[u],"physical owner");adj[u][v]=i;adj[v][u]=i
    D=max(map(len,adj.values()),default=0);R=max(case["s"],case["t"])
    require(D==case["physical_degree"],"physical degree")
    raw=json.dumps([n,case["available"],case["edges"]],separators=(",",":"),ensure_ascii=True).encode("ascii")
    require(hashlib.sha256(raw).hexdigest()==case["graph_sha256"],"parent digest")
    motifs={}
    for k,e in case["edges"]:
        require(k in ("D6","BBo_produced") and len(e)==6 and e==sorted(set(e))
                and set(e)<=A and tuple(e) not in motifs,"motif IDs")
        motifs[tuple(e)]=k
    E=sorted(e for e,k in motifs.items() if k=="BBo_produced");index={e:i for i,e in enumerate(E)}
    P=defaultdict(list)
    for u in adj:
        for x,i in adj[u].items():
            for y,j in adj[x].items():
                for v,k in adj[y].items():
                    if u>=v or len({i,j,k})!=3:continue
                    path=(u,x,y,v)
                    if any(len({z[t] for z in path})!=4 for t in (0,1)):continue
                    P[u,v].append((path,(i,j,k)))
    gamma={}
    for u,v in combinations(sorted(adj),2):
        if u[0]!=v[0] and u[1]!=v[1]:
            c=len(adj[u].keys()&adj[v].keys())
            if c:gamma[u,v]=c
    incidence=set(map(tuple,F));lookup={tuple(z):i for i,z in enumerate(F)}
    pf={tuple(p):i for i,p in enumerate(f)};lf={tuple(p):i for i,p in enumerate(g)}
    on=defaultdict(set);lines=defaultdict(set)
    for p,l in incidence:on[p].add(l);lines[l].add(p)
    anchors=defaultdict(set);araw=Counter();four=defaultdict(set);fep={};pencil=defaultdict(set)
    found=set();d6=defaultdict(set)
    for (u,v),records in P.items():
        # D6 path joins: internal typed symbols of the two proper paths disjoint.
        for (path,ids),(other,js) in combinations(records,2):
            if set(ids)&set(js) or any({z[t] for z in path[1:3]}&{z[t] for z in other[1:3]} for t in (0,1)):
                continue
            e=tuple(sorted((*ids,*js)))
            require(motifs.get(e)=="D6","D6 proper path lift")
            d6[u,v].add(e)
        q=pf.get(ep(u[0],v[0]));r=lf.get(ep(u[1],v[1]))
        if q is None or r is None or (q,r) in incidence:continue
        feet=[(p,l) for l in on[q] for p in lines[l]&lines[r]]
        require(len(feet)==1,"FULL projection")
        p,l=feet[0];L,M,R0=lookup[q,l],lookup[p,l],lookup[p,r]
        T=tuple(sorted((L,M,R0)))
        if not set(T)<=A:continue
        araw[T]+=len(records)
        for path,ids in records:
            if any({z[t] for z in path}&set((f[p],g[l])[t]) for t in (0,1)):continue
            e=tuple(sorted((*T,*ids)))
            require(len(set(e))==6 and e in index and e not in found,"BBo inverse")
            found.add(e);i=index[e];anchors[T].add(i)
            for outer,ends in ((ids[0],ep(path[1],path[3])),(ids[2],ep(path[0],path[2]))):
                H=tuple(sorted((*T,outer)));four[H].add(i)
                require(H not in fep or fep[H]==ends,"unique four context");fep[H]=ends
                for pair in ((L,M),(M,R0)):
                    pencil[tuple(sorted((*pair,outer)))].add(H)
    require(found==set(E),"BBo census")
    require(set().union(*d6.values())=={e for e,k in motifs.items() if k=="D6"}
            and sum(map(len,d6.values()))==3*sum(k=="D6" for k in motifs.values()),"D6 census / opposite path pairs")
    ar=[dict(triple=list(T),raw=araw[T],degree=len(ids)) for T,ids in sorted(anchors.items())]
    fr=[dict(four=list(H),endpoints=[list(u) for u in fep[H]],gamma=gamma[fep[H]],degree=len(ids))
        for H,ids in sorted(four.items())]
    pr=[dict(triple=list(T),four_count=len(Hs),degree=sum(len(four[H]) for H in Hs)) for T,Hs in sorted(pencil.items())]
    require(case["anchors"]==ar and case["four"]==fr and case["pencil"]==pr,"literal role tables")
    require(all(z["degree"]<=z["raw"] for z in ar) and all(z["degree"]<=z["gamma"] for z in fr)
            and all(z["four_count"]<=2*R for z in pr),"context bounds")
    require(all(len(set().union(*(four[H] for H in Hs)))==sum(len(four[H]) for H in Hs) for Hs in pencil.values()),"pencil disjointness")
    K=Counter(fep.values())
    require(all(k<=len(adj[u])+len(adj[v]) for (u,v),k in K.items()),"four context count")
    require(sum(z["degree"] for z in ar)==len(E) and sum(z["degree"] for z in fr)==2*len(E)
            and sum(z["degree"] for z in pr)==4*len(E) and sum(map(len,pencil.values()))==2*len(four),"role mass")
    E2=sum(c*c for c in gamma.values());S3=sum(len(x)**2 for x in P.values());U3=sum(len(x)**3 for x in P.values())
    ae=sum(z["degree"]**2 for z in ar);fe=sum(z["degree"]**2 for z in fr);pe=sum(z["degree"]**2 for z in pr)
    require(case["moments"]==dict(gamma2=E2,path3_squared=S3,path3_cubed=U3,anchor_squared=ae,
                                 four_squared=fe,pencil_squared=pe),"moment ledger")
    require(ae<=2*S3 and fe<=2*D*E2 and pe<=4*R*fe<=8*R*D*E2,"moment inequalities")
    require([(z["h"],z["a"],z["p"]) for z in case["receipts"]]==[(h,h,h) for h in (1,2,4,8)],"thresholds")
    def maxrank(edges,j):return max(Counter(t for e in edges for t in combinations(e,j)).values(),default=0)
    for z in case["receipts"]:
        h,a,p=z["h"],z["a"],z["p"]
        common_bad=set().union(*(ids for H,ids in four.items() if gamma[fep[H]]>h))
        anchor_bad=set().union(*(ids for ids in anchors.values() if len(ids)>a))
        pencil_bad=set().union(*(set().union(*(four[H] for H in Hs)) for Hs in pencil.values()
                                  if sum(len(four[H]) for H in Hs)>p))
        bad_d6=set().union(*(ids for ends,ids in d6.items() if len(P[ends])>h))
        limits=dict(common=2*D*E2//(h+1),anchor=2*S3//(a+1),pencil=8*R*D*E2//(p+1),D6=U3//(h+1))
        require(z["limits"]==limits and (z["removed_common"],z["removed_anchor"],z["removed_pencil"],z["removed_D6"])==
                (len(common_bad),len(anchor_bad),len(pencil_bad),len(bad_d6)),"tail removal")
        require(all(v<=limits[k] for k,v in (("common",len(common_bad)),("anchor",len(anchor_bad)),
                    ("pencil",len(pencil_bad)),("D6",len(bad_d6)))),"tail bounds")
        good=sorted(set(range(len(E)))-common_bad-anchor_bad)
        require(z["retained"]==good,"fixed bad union")
        edges=[E[i] for i in good];load=Counter(t for e in edges for t in combinations(e,3))
        am=max((load[T] for T in anchors),default=0);pm=max((load[T] for T in pencil),default=0)
        d3=maxrank(edges,3);d4=maxrank(edges,4)
        require(z["anchor_max"]==am<=a and z["pencil_max"]==pm<=2*R*h and z["delta3"]==d3
                and z["delta4"]==d4,"selected context caps")
        require(d3<=max(1,a,2*R*h,1152*max(1,D)+192*R) and d4<=max(18,3*(R+1),h)
                and maxrank(edges,5)<=1,"selected rank caps")
        rec=z["extraction"];sel=rec["selected"];L=max(1,R*R)
        require(rec["cap"]==L and rec["target"]==len(edges) and rec["deleted"]==[]
                and sel==sorted(set(sel)) and all(type(i) is int and 0<=i<len(edges) for i in sel),"selection domain")
        loads=Counter(i for j in sel for i in edges[j]);sat={i for i,v in loads.items() if v==L}
        require(max(loads.values(),default=0)<=L and rec["loads"]==[loads[i] for i in range(n)]
                and rec["saturated"]==sorted(sat),"selected loads")
        require(rec["status"]==("TARGET_REACHED" if len(sel)==len(edges) else "MAXIMAL_SHORTFALL")
                and all(j in sel or sat.intersection(e) for j,e in enumerate(edges)),"maximality")
    return len(E)


def verify_ledger(z):
    w,rho=Q(z["w"]),Q(z["rho"])
    T,n,L6,q2,q3=int(z["T"]),z["n"],int(z["L6"]),z["q2"],z["q3"]
    h,a=int(z["h"]),int(z["a"]);b=z["balance"]
    v=isqrt(n*L6);v+=v*v<n*L6
    B=T*q2*q2*v;A=q3*q3*L6
    require(z["FORMAL_ONLY"] is True and z["external_numeric_constants_unknown"] is True
            and 0<w and 0<rho<=Q(1,32) and min(T,n,L6,q2,q3,b)>=1,"formal domain")
    require(int(z["common_coefficient"])==B and int(z["anchor_coefficient"])==A and
            Q(B,h+1)<=w/16 and Q(A,a+1)<=w/16,"tail budget")
    require(h>=1 and a>=1 and Q(h-1)<16*Q(B)/w<=h and Q(a-1)<16*Q(A)/w<=a,"threshold ceiling")
    require(Q(z["retained_coefficient"])==w/8 and Q(z["predeletion_coefficient"])==rho/2
            and Q(z["degree1_coefficient"])==12*(w/8+1)/rho+1,"resilient count")
    require(int(z["degree3_coefficient"])==max(1,a,2*b*h,1152*T+192*b)
            and int(z["degree4_coefficient"])==max(18,3*(b+1),h),"rank coefficients")
    return True
