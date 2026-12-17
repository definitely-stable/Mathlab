"""Independent anchor allocation dual, literal projection/path and exponent checks."""
from collections import Counter,defaultdict
from fractions import Fraction as Q
from itertools import combinations


def require(ok,msg):
    if not ok:raise ValueError(msg)


def verify_allocation(groups,z):
    cap=z["cap"];a=z["projection_cap"]
    require(type(cap) is int and cap>=1 and (a is None or type(a) is int and a>=1),"caps")
    lookup={e:T for T,E in groups.items() for e in E}
    require(len(lookup)==sum(map(len,groups.values())) and all(len(T)==3 and tuple(sorted(set(T)))==T and groups[T] for T in groups)
            and all(len(e)==6 and tuple(sorted(set(e)))==e and set(T)<=set(e) for e,T in lookup.items()),"group identity")
    q={T:len(E) if a is None else min(len(E),a) for T,E in groups.items()}
    chosen=list(map(tuple,z["selected"]))
    require(chosen==sorted(set(chosen)) and set(chosen)<=set(lookup),"selected membership")
    use=Counter(lookup[e] for e in chosen)
    load=Counter(i for e in chosen for i in lookup[e])
    require(all(v<=cap for v in load.values()) and all(use[T]<=v for T,v in q.items()),"feasibility")
    S={i for i,v in load.items() if v==cap}
    require(all(use[T]==v or S.intersection(T) for T,v in q.items()),"maximal")
    outside=sum(v for T,v in q.items() if not S.intersection(T));upper=cap*len(S)+outside
    require(len(chosen)<=upper<=3*len(chosen),"dual upper")
    expected=[dict(anchors=list(T),multiplicity=len(groups[T]),capacity=q[T],allocated=use[T]) for T in sorted(q)]
    require(z["groups"]==expected and z["saturated"]==sorted(S) and z["outside_capacity"]==outside
            and z["dual_upper"]==upper and z["total_capacity"]==sum(q.values()) and z["support"]==len(q),"dual receipt")
    return len(chosen)


def verify(c,old,row):
    from gio_role_separated_low_verify import reconstruct
    require(all(old[k]==row[k] for k in ("kind","scheme","mask","h")),"case")
    F=c["flags"];f=c["f"];g=c["g"];on=defaultdict(set);through=defaultdict(set)
    for p,l in F:on[p].add(l);through[l].add(p)
    def ranks(E):return [max(Counter(T for e in E for T in combinations(e,j)).values(),default=0) for j in range(1,7)]
    for z,out in zip(old["receipts"],row["receipts"],strict=True):
        require(out["H"]==z["H"] and out["status"]==z["status"],"profile")
        A=set(z["available"]);R=set(z["residual"]);B=reconstruct(c,A,R)
        require(sorted(B)==list(map(tuple,z["relaxed"])),"parent path identity")
        adj=defaultdict(set)
        for i in R:
            p,l=F[i];a,b=f[p];x,y=g[l]
            for u,v in (((a,x),(b,y)),((a,y),(b,x))):adj[u].add(v);adj[v].add(u)
        D=max(map(len,adj.values()),default=0)
        k=max((v for N in adj.values() for j in (0,1) for v in Counter(x[j] for x in N).values()),default=0)
        load=Counter(i for e,T in B.items() for i in e if i not in T)
        require(out["parent_count"]==len(B) and out["physical_degree"]==D and out["coordinate_cap"]==k
                and out["residual_max"]==max(load.values(),default=0)<=12*D*D,"residual cap")
        require([(v["H"],v["allocation"]["projection_cap"]) for v in out["profiles"]]==[(2,1),(4,4),(8,None)],"profile caps")
        for p in out["profiles"]:
            H=p["H"];groups=defaultdict(list)
            for e,S in B.items():
                T=tuple(sorted(S));ps=Counter(F[i][0] for i in T);ls=Counter(F[i][1] for i in T)
                mid=[i for i in T if ps[F[i][0]]==2 and ls[F[i][1]]==2]
                require(len(mid)==1,"middle anchor")
                v,l=F[mid[0]];q=next(F[i][0] for i in T if F[i][1]==l and F[i][0]!=v)
                r=next(F[i][1] for i in T if F[i][0]==v and F[i][1]!=l)
                h=max(*(sum(x in f[j] for j in through[l]) for x in f[q]),
                      *(sum(y in g[j] for j in on[v]) for y in g[r]))
                if h<=H:groups[T].append(e)
            allocation=p["allocation"];require(allocation["cap"]==min(c["s"],c["t"]),"finite cap")
            verify_allocation(groups,allocation)
            E=list(map(tuple,allocation["selected"]));one=[min(v) for v in groups.values()]
            require(p["good"]==sum(map(len,groups.values())) and p["ranks"]==ranks(E)
                    and p["one_per_projection"]==[list(e) for e in sorted(one)] and p["one_ranks"]==ranks(one),"exact selection")
            R0=max(c["s"],c["t"]);a=max((x["capacity"] for x in allocation["groups"]),default=1)
            require(p["ranks"][0]<=allocation["cap"]+12*D*D
                    and p["ranks"][1]<=2*R0*a+96*max(1,D)+8*D*H**2+8*H**2*a+32*k*k+16*R0*H*a,"selected caps")
            require(p["one_ranks"][0]<=3*c["s"]*c["t"]+12*D*D
                    and p["one_ranks"][1]<=2*R0+96*max(1,D)+8*D*H**2+8*H**2+32*k*k+16*R0*H
                    and p["one_ranks"][2]<=max(1,2*R0,1152*max(1,D)+192*R0)
                    and p["one_ranks"][3]<=max(18,3*(c["s"]+1),3*(c["t"]+1),1),"one projection caps")
    return len(row["receipts"])


def verify_formal(z):
    from gio_role_separated_low_verify import verify_ledger
    base=z["base"];x=z["reference"];require(x["base"]==base and x["u"]==1 and verify_ledger(x),"parent ledger")
    ref=x["reference"];b,T,K=int(base["balance_upper"]),int(base["T"]),int(base["max_source_conflict_degree"])
    H=int(ref["H"]);w=Q(base["walk_lower"]);A=int(ref["anchor_coefficient"])
    require(z["FORMAL_ONLY"] is True and Q(z["mass_coefficient"])*A==(3*w/16)**2 and Q(z["D6_target"])==w/16,"mass")
    require(int(z["rank1_coefficient"])==3*b*b+12*T*T
            and int(z["rank2_coefficient"])==2*b+96*T+8*T*H*H+8*H*H+32*(K+1)**2+16*b*H
            and int(z["rank3_coefficient"])==max(1,2*b,1152*T+192*b)
            and int(z["rank4_coefficient"])==max(18,3*(b+1)),"rank coefficients")
    u=Q(z["u_power"]);require(u==Q(1,12) and Q(z["true_predelete_power"])==4-2*u,"u")
    for branch in ("D6","BBo"):
        p=z["profiles"][branch]
        want=(Q(6),Q(2)-u,Q(2)-u,Q(1),Q(1,36),Q(1,72)) if branch=="D6" else (6-2*u,1+4*u,Q(1),Q(1),Q(1,4),Q(1,24))
        require(tuple(Q(p[k]) for k in ("mass","rank2","rank3","rank4","tau","eps"))==want
                and Q(p["rank1"])==2 and Q(p["rank5"])==Q(p["rank6"])==0,"profile powers")
        mass=Q(p["mass"]);t=Q(p["tau"]);eps=Q(p["eps"])
        ratios=[Q(p["rank"+str(j)])-(mass-4)+(j-1)*t for j in range(2,7)]
        require(list(map(str,ratios))==p["ratios"] and all(v < -eps for v in ratios)
                and Q(p["log_count"])==4-t<Q(p["deficit"])==mass-2,"container deficit")
    return True
