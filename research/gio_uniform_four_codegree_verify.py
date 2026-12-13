"""Independent literal threshold / deletion / coherent-block certificate checker."""
from collections import Counter,defaultdict
from itertools import combinations,product
from fractions import Fraction as Q
import hashlib
import json


def require(ok,msg):
    if not ok:raise ValueError(msg)


def verify(case):
    n=case["n"];flags=case["flags"];f=case["f"];g=case["g"]
    A=case["available"];C=case["core"]
    require(type(n) is int and n==len(flags) and A==sorted(set(A)) and C==sorted(set(C))
            and set(C)<=set(A)<=set(range(n)),"source domain")
    require(len({tuple(z) for z in flags})==n and len({tuple(z) for z in f})==len(f)
            and len({tuple(z) for z in g})==len(g),"injective identities")
    owners={};adj=defaultdict(dict)
    for i,(p,l) in enumerate(flags):
        a,b=f[p];c,d=g[l]
        for u,v in (((a,c),(b,d)),((a,d),(b,c))):
            key=frozenset((u,v))
            require(key not in owners,"physical ownership")
            owners[key]=i;adj[u][v]=i;adj[v][u]=i
    E={}
    for k,e in case["edges"]:
        require(k in ("D6","BBo_produced") and len(e)==6 and e==sorted(set(e))
                and set(e)<=set(A) and tuple(e) not in E,"literal motif")
        E[tuple(e)]=k
    require(list(E)==sorted(E),"canonical motif order")
    raw=json.dumps([n,A,case["edges"]],separators=(",",":"),ensure_ascii=True).encode("ascii")
    require(hashlib.sha256(raw).hexdigest()==case["graph_sha256"],"parent hash")
    s,t=case["s"],case["t"]
    require(len(f)==(s+1)*(s*t+1) and len(g)==(t+1)*(s*t+1)
            and n==(s+1)*(t+1)*(s*t+1),"geometry sizes")
    def clash(i,j):
        p,l=flags[i];q,k=flags[j]
        return bool(p==q and set(g[l])&set(g[k]) or l==k and set(f[p])&set(f[q]))
    def rank4(edges):
        return max(Counter(z for e in edges for z in combinations(e,4)).values(),default=0)
    for row in case["receipts"]:
        h,L=row["threshold"],row["mass_cut"]
        require(type(h) is int and h>=1 and type(L) is int and L>=1,"threshold domain")
        Qset={u for u,nb in adj.items() if len(nb)>h}
        heavy={e:i for e,i in owners.items() if e&Qset}
        hit=set(heavy.values())
        require(row["heavy_corners"]==[list(x) for x in sorted(Qset)] and row["heavy_edges"]==len(heavy)
                and row["hit_owners"]==sorted(hit),"heavy classification")
        require(len(hit)<=len(heavy)<=2*len(hit) and (h+1)*len(Qset)<=4*n,"mass accounting")
        mode="HIGH" if len(heavy)>=L else "LOW"
        require(row["mode"]==mode and set(row)&{"high","low"}=={mode.lower()},"branch")
        if mode=="LOW":
            z=row["low"]
            a=set(A)-hit;c=set(C)-hit
            E0=[e for e in E if not set(e)&hit]
            require(z["available"]==sorted(a) and z["core"]==sorted(c) and z["edges"]==[list(e) for e in E0],
                    "literal two-owner-edge deletion")
            d=max((sum(i in c for i in nb.values()) for nb in adj.values()),default=0)
            upper=max(18,3*(s+1),3*(t+1),d)
            require(d<=h and z["physical_degree"]==d and z["rank4_upper"]==upper
                    and z["rank4_actual"]==rank4(E0)<=upper,"low rank-four bound")
            rec=z["extraction"];selected=rec["selected"]
            require(rec["cap"]==min(s,t)**2 and rec["target"]==len(E0) and rec["deleted"]==[]
                    and selected==sorted(set(selected)) and all(type(i) is int and 0<=i<len(E0) for i in selected),
                    "extraction metadata")
            degree=Counter(i for j in selected for i in E0[j]);sat={i for i in degree if degree[i]==rec["cap"]}
            require(max(degree.values(),default=0)<=rec["cap"] and rec["loads"]==[degree[i] for i in range(n)]
                    and rec["saturated"]==sorted(sat),"selected loads")
            require(rec["status"]==("TARGET_REACHED" if len(selected)==len(E0) else "MAXIMAL_SHORTFALL"),
                    "extraction status")
            require(all(j in selected or sat.intersection(e) for j,e in enumerate(E0)),"maximal extraction")
            require(rank4([E0[j] for j in selected])<=upper,"selected rank four")
        else:
            z=row["high"];eligible=sorted(set(heavy.values())&set(C))
            require(z["eligible"]==eligible,"eligible owners")
            J=sum(clash(i,j) for i,j in combinations(eligible,2))
            ind=z["independent"];cut=z["cut"];bits=z["bits"]
            require(z["conflicts"]==J and ind==sorted(set(ind)) and set(ind)<=set(eligible)
                    and all(not clash(i,j) for i,j in combinations(ind,2)),"independent owners")
            require(len(ind)*(len(eligible)+2*J)>=len(eligible)**2,"Caro-Wei lower bound")
            require(len(bits)==2 and all(v in (0,1) for a in bits for v in a.values()),"coherent bits")
            expected=[]
            for i in ind:
                p,l=flags[i]
                if all(bits[j][str(pair[0])]!=bits[j][str(pair[1])]
                       for j,pair in enumerate((f[p],g[l]))):expected.append(i)
            require(cut==expected and 4*len(cut)>=len(ind),"coherent cut mass")
            U=list(map(tuple,z["left"]));Y=list(map(tuple,z["right"]))
            require(U==sorted(set(U)) and Y==sorted(set(Y)) and set(U)<=Qset and not set(U)&set(Y),
                    "bipartition")
            P={};seen=set()
            for u,v,i in z["edges"]:
                u=tuple(u);v=tuple(v)
                require(u in U and v in Y and i in cut and i not in seen and heavy.get(frozenset((u,v)))==i,
                        "one heavy physical edge per owner")
                require(bits[0][str(u[0])]==z["majority"] and all(bits[j][str(u[j])]!=bits[j][str(v[j])] for j in (0,1)),
                        "majority cut orientation")
                P[u,v]=i;seen.add(i)
            require(2*len(seen)>=len(cut) and set(U)=={u for u,v in P} and set(Y)=={v for u,v in P},
                    "majority mass")
            flat=[tuple(v) for b in z["blocks"] for v in b["right"]]
            require(flat==Y and all(0<len(b["right"])<=len(U) for b in z["blocks"]),"partition")
            all_cycles=[];m=vtotal=0
            for b in z["blocks"]:
                R=set(map(tuple,b["right"]))
                nb={u:{v for v in R if (u,v) in P} for u in U}
                m0=sum(map(len,nb.values()));v0=len(U)+len(R)
                require((b["m"],b["v"])==(m0,v0),"block mass")
                m+=m0;vtotal+=v0
                found=set()
                for a,c,d in combinations(U,3):
                    for x,y,w in product(nb[a]&nb[c],nb[c]&nb[d],nb[d]&nb[a]):
                        if len({x,y,w})!=3:continue
                        ids=tuple(sorted((P[a,x],P[c,x],P[c,y],P[d,y],P[d,w],P[a,w])))
                        require(len(set(ids))==6 and E.get(ids)=="D6" and ids not in found,"rainbow owner lift")
                        found.add(ids)
                require(b["cycles"]==[list(e) for e in sorted(found)],"block cycles")
                all_cycles.extend(found)
            require(m==len(P) and vtotal<=len(U)+2*len(Y) and len(all_cycles)==len(set(all_cycles))
                    and z["cycles_total"]==len(all_cycles),"partition conservation")
    return len(case["receipts"])


def verify_ledger(z):
    rho,delta=Q(z["rho"]),Q(z["delta"])
    n,A,J=z["n"],z["A0"],z["J0"]
    lam,pre=Q(z["heavy_mass"]),Q(z["predeletion"])
    a,c=Q(z["high_owner_lower"]),Q(z["F0_edge_lower"])
    kap,K,alpha=Q(z["kappa"]),Q(z["density_lower"]),Q(z["alpha"])
    C,dm=Q(z["C_MS"]),Q(z["delta_MS"]);r0=int(z["r0"]);k0=z["k0"]
    require(z["FORMAL_ONLY"] is True and z["external_numeric_constants_unknown"] is True
            and 0<rho<=Q(1,32) and 0<delta<=1 and C>=1 and 0<dm<=1,"formal domain")
    require(lam==rho/4 and pre==rho/16 and Q(z["low_remaining"])==rho-lam-pre==11*rho/16,
            "low deletion budget")
    require(a==lam/2-pre==rho/16 and c==a*a/(8*(n+2*J)) and kap==c/(6*A)
            and K==kap/(8*n) and 0<K<=1,"high mass constants")
    require(alpha==min(Q(1),dm*kap**6/(2*n)) and alpha*n<=dm*kap**6/2,"target cap")
    require(r0>=int(z["base_r0"]) and K**15*r0**2>=k0**15 and alpha*c*r0**3>=4*A,"threshold inequalities")
    require(Q(z["count_lower"])==min(delta,alpha*c/4) and Q(z["count_upper"])==max(delta+1,alpha*n),
            "count constants")
    require(Q(z["low_degree_coefficient"])==6*(delta+1)/(11*rho/16)+1
            and z["low4_coefficient"]==18+3*(z["balance"]+1)+1,"low constants")
    require(z["exponent"]=={"low4":"7/5","high2":"9/5","high3":"8/5","high4":"7/5","uniform4":"7/5"},
            "exponent identity")
    from math import comb
    for j in range(1,5):
        require(Q(z["high_coefficients"][str(j)])==1+8*comb(6,j)*alpha*C/dm/K**(2*(j-1)),
                "high codegree constants")
    return True
