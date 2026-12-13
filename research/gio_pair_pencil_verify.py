"""Standalone source-incidence and physical-path verifier."""
from collections import Counter,defaultdict
from fractions import Fraction as Q
from itertools import combinations
from math import isqrt
import hashlib,json


def require(ok,msg):
    if not ok:raise ValueError(msg)


def verify(c):
    F=c["flags"];f=c["f"];g=c["g"];A=set(c["available"]);C=set(c["core"]);n=c["n"];s,t=c["s"],c["t"]
    require(n==len(F) and C<=A<=set(range(n)) and len({tuple(z) for z in F})==n,"source domain")
    require(all(len(p)==2 and p[0]<p[1] for p in f+g) and len({tuple(z) for z in f})==len(f)
            and len({tuple(z) for z in g})==len(g),"injective labels")
    raw=json.dumps([n,c["available"],c["edges"]],separators=(",",":"),ensure_ascii=True).encode("ascii")
    require(hashlib.sha256(raw).hexdigest()==c["graph_sha256"],"parent digest")
    I={tuple(z):i for i,z in enumerate(F)};on=defaultdict(set);lines=defaultdict(set)
    for p,l in I:on[p].add(l);lines[l].add(p)
    X={(l,x):sum(x in f[p] for p in ps) for l,ps in lines.items() for x in {x for p in ps for x in f[p]}}
    Y={(p,y):sum(y in g[l] for l in ls) for p,ls in on.items() for y in {y for l in ls for y in g[l]}}
    def clash(i,j):
        p,l=F[i];q,r=F[j]
        return bool(p==q and set(g[l])&set(g[r]) or l==r and set(f[p])&set(f[q]))
    eJ=sum(clash(i,j) for i,j in combinations(range(n),2))
    K=max(Counter(i for i,j in combinations(sorted(C),2) if clash(i,j)).values(),default=0)
    loads=Counter()
    for i,j in combinations(sorted(C),2):
        if clash(i,j):loads[i]+=1;loads[j]+=1
    K=max(loads.values(),default=0)
    energy=sum(v*v for v in (*X.values(),*Y.values()))
    require(energy==4*n+2*eJ==c["energy"] and eJ==c["conflicts"] and K==c["core_conflict_degree"],"pencil energy")
    proj={}
    for q in on:
        for r in lines:
            if (q,r) in I:continue
            feet=[(p,l) for l in on[q] for p in lines[l]&lines[r]]
            require(len(feet)==1,"FULL projection")
            p,l=feet[0];anc=(I[q,l],I[p,l],I[p,r])
            proj[q,r]=(anc,max(*(X[l,x] for x in f[q]),*(Y[p,y] for y in g[r])))
    adj=defaultdict(dict)
    for i in C:
        p,l=F[i];a,b=f[p];x,y=g[l]
        for u,v in (((a,x),(b,y)),((a,y),(b,x))):
            require(v not in adj[u],"physical owner");adj[u][v]=i;adj[v][u]=i
    D=max(map(len,adj.values()),default=0)
    k=max((v for nb in adj.values() for j in (0,1) for v in Counter(w[j] for w in nb).values()),default=0)
    require(D==c["physical_degree"] and k==c["coordinate_cap"] and k<=K+1,"coordinate cap")
    fp={tuple(z):i for i,z in enumerate(f)};gp={tuple(z):i for i,z in enumerate(g)}
    found={};P=Counter();gamma={}
    for u,v in combinations(sorted(adj),2):
        if u[0]!=v[0] and u[1]!=v[1]:
            gamma[u,v]=len(adj[u].keys()&adj[v].keys())
    for u in adj:
        for v,i in adj[u].items():
            for w,j in adj[v].items():
                for x,k0 in adj[w].items():
                    if u>=x or len({i,j,k0})!=3:continue
                    path=(u,v,w,x)
                    if any(len({z[zj] for z in path})!=4 for zj in (0,1)):continue
                    P[u,x]+=1
                    q=fp.get(tuple(sorted((u[0],x[0]))));r=gp.get(tuple(sorted((u[1],x[1]))))
                    if (q,r) not in proj:continue
                    anc,H=proj[q,r];p,l=F[anc[1]]
                    if not set(anc)<=A or any({z[zj] for z in path}&set((f[p],g[l])[zj]) for zj in (0,1)):continue
                    e=tuple(sorted((*anc,i,j,k0)))
                    require(len(set(e))==6 and e not in found,"unique BBo path")
                    found[e]=dict(anchors=list(anc),residual=[i,j,k0],path=[list(z) for z in path],pencil_max=H)
    E=sorted(tuple(e) for kind,e in c["edges"] if kind=="BBo_produced")
    require(sorted(found)==E and c["records"]==[found[e] for e in E],"BBo literal census")
    anc=Counter(tuple(sorted(z["anchors"])) for z in found.values())
    ae=sum(v*v for v in anc.values())
    require(ae==c["anchor_squared"] and ae<=2*sum(v*v for v in P.values()),"anchor energy")
    R=max(s,t);roles=("AA","RR","middle_anchor_middle_residual","middle_anchor_outer_residual",
                    "outer_anchor_middle_residual","outer_anchor_outer_residual")
    require([z["H"] for z in c["receipts"]]==[1,2,4,8],"thresholds")
    for z in c["receipts"]:
        H=z["H"];a=z["a"];require(a==H,"finite profile")
        # Independent reconstruction of BOTH previous BAD filters.
        prior=[]
        for i,e in enumerate(E):
            row=found[e];path=list(map(tuple,row["path"]));T=tuple(sorted(row["anchors"]))
            if anc[T]>a:continue
            if any(gamma[tuple(sorted(ends))]>H for ends in ((path[1],path[3]),(path[0],path[2]))):continue
            prior.append(i)
        bad=[i for i,e in enumerate(E) if found[e]["pencil_max"]>H]
        massX=sum(v for v in X.values() if v>H);massY=sum(v for v in Y.values() if v>H)
        bp=sum(H0>H for anc0,H0 in proj.values())
        require(z["prior_retained"]==prior and z["bad"]==bad and z["high_point_mass"]==massX
                and z["high_line_mass"]==massY and z["bad_projections"]==bp,"fixed filters")
        require(bp<=s*t*(massX+massY) and (H+1)*(massX+massY)<=energy
                and len(bad)**2<=bp*ae and z["tail_upper"]==isqrt(bp*ae),"pencil tail")
        good=sorted(set(prior)-set(bad));require(z["retained"]==good,"fixed bad union")
        load={r:Counter() for r in roles};E0=[E[i] for i in good]
        for e in E0:
            row=found[e];anc0=row["anchors"];res=row["residual"]
            for i,j in combinations(e,2):
                if i in anc0 and j in anc0:role="AA"
                elif i in res and j in res:role="RR"
                else:
                    a0,r0=(i,j) if i in anc0 else (j,i)
                    role=("middle" if a0==anc0[1] else "outer")+"_anchor_"+("middle" if r0==res[1] else "outer")+"_residual"
                load[role][i,j]+=1
        bounds=dict(AA=2*R*a,RR=96*max(1,D),middle_anchor_middle_residual=8*D*H**2,
                    middle_anchor_outer_residual=8*H**2*a,outer_anchor_middle_residual=32*k*k,
                    outer_anchor_outer_residual=16*R*H*a)
        maxima={r:max(x.values(),default=0) for r,x in load.items()}
        require(z["role_caps"]==bounds and z["role_maxima"]==maxima and all(maxima[r]<=bounds[r] for r in roles),"pair role caps")
        require(z["role_mass"]=={r:sum(x.values()) for r,x in load.items()} and sum(z["role_mass"].values())==15*len(E0),"pair mass")
        def rank(j):return max(Counter(T for e in E0 for T in combinations(e,j)).values(),default=0)
        require(z["delta2"]==rank(2)<=sum(bounds.values()) and z["delta3"]==rank(3) and z["delta4"]==rank(4)
                and rank(5)<=1,"joint codegrees")
        rec=z["extraction"];sel=rec["selected"];L=max(1,R*R)
        require(rec["cap"]==L and rec["target"]==len(E0) and rec["deleted"]==[]
                and sel==sorted(set(sel)) and all(type(i) is int and 0<=i<len(E0) for i in sel),"selection domain")
        degree=Counter(v for i in sel for v in E0[i]);sat={i for i,v in degree.items() if v==L}
        require(max(degree.values(),default=0)<=L and rec["loads"]==[degree[i] for i in range(n)]
                and rec["saturated"]==sorted(sat),"selected loads")
        require(rec["status"]==("TARGET_REACHED" if len(sel)==len(E0) else "MAXIMAL_SHORTFALL")
                and all(i in sel or sat.intersection(e) for i,e in enumerate(E0)),"maximality")
    return len(E)


def verify_ledger(z):
    b=z["balance"];w,rho=Q(z["w"]),Q(z["rho"])
    B=b*b*(4*z["n"]+2*z["J0"])*int(z["anchor_coefficient"])
    H,a,T,K=map(int,(z["H"],z["a"],z["T"],z["K"]))
    require(z["FORMAL_ONLY"] is True and z["external_numeric_constants_unknown"] is True
            and w>0 and rho>0 and min(b,H,a,T,K)>=1,"formal domain")
    require(int(z["pencil_coefficient"])==B and Q(H-1)<256*Q(B)/(w*w)<=H
            and Q(B,H+1)<=w*w/256,"pencil threshold")
    require(Q(z["retained_coefficient"])==w/16 and Q(z["predeletion_coefficient"])==rho/2
            and Q(z["degree1_coefficient"])==12*(w/16+1)/rho+1,"resilient count")
    require(int(z["degree2_coefficient"])==2*b*a+96*T+8*T*H**2+8*H**2*a+32*(K+1)**2+16*b*H*a,"rank2 coefficient")
    return True
