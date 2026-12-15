"""Independent FULL projection/path join; uniform parameter envelope."""
from collections import Counter,defaultdict
from itertools import product,combinations
from fractions import Fraction as Q


def require(ok,msg):
    if not ok:raise ValueError(msg)


def reconstruct(c,A,R):
    F=c["flags"];f=c["f"];g=c["g"];on=defaultdict(set);through=defaultdict(set)
    I={tuple(x):i for i,x in enumerate(F)}
    for p,l in F:on[p].add(l);through[l].add(p)
    ff={tuple(x):i for i,x in enumerate(f)};gg={tuple(x):i for i,x in enumerate(g)}
    adj=defaultdict(dict);edges={}
    for i in R:
        p,l=F[i];a,b=f[p];x,y=g[l]
        for u,v in (((a,x),(b,y)),((a,y),(b,x))):
            require(v not in adj[u],"physical owner");adj[u][v]=i;adj[v][u]=i
            edges[tuple(sorted((u,v)))]=i
    out={}
    for (x,y),j in edges.items():
        for u,v in product(adj[x],adj[y]):
            path=(u,x,y,v)
            if any(len({z[k] for z in path})!=4 for k in (0,1)):continue
            q=ff.get(tuple(sorted((u[0],v[0]))));l=gg.get(tuple(sorted((u[1],v[1]))))
            if q is None or l is None or (q,l) in I:continue
            foot=[(p,h) for h in on[q] for p in through[h]&through[l]]
            require(len(foot)==1,"FULL projection")
            p,h=foot[0]
            a={I[q,h],I[p,h],I[p,l]}
            if not a<=A:continue
            if set(f[p])&{z[0] for z in path} or set(g[h])&{z[1] for z in path}:continue
            ids=a|{adj[u][x],j,adj[y][v]}
            if len(ids)!=6:continue
            e=tuple(sorted(ids))
            require(e not in out,"unique path and projection")
            out[e]=a
    return out


def verify(c,old,sat,z):
    require(all(old[k]==sat[k]==z[k] for k in ("kind","scheme","mask","h")),"profile")
    A=set(c["available"]);C=set(old["active"]);base=reconstruct(c,A,C)
    require(set(base)<={tuple(e) for k,e in c["edges"] if k=="BBo_produced"},"parent BBo")
    for a,r in zip(sat["receipts"],z["receipts"],strict=True):
        W=set(a["extraction"]["saturated_vertices"]);R=C-W
        require(W<=C and r["H"]==a["H"] and r["status"]==a["extraction"]["status"]
                and r["W"]==sorted(W) and r["available"]==sorted(A) and r["residual"]==sorted(R),"role masks")
        expected={e:S for e,S in base.items() if not W.intersection(set(e)-S)}
        # Reconstruct each of the two regimes, not just delete motifs from the output.
        B=reconstruct(c,A,R);strict=reconstruct(c,A-W,R)
        require(B==expected and strict=={e:S for e,S in B.items() if not W.intersection(S)},"monotone suppression")
        gain=set(B)-set(strict);H=Counter(i for S in B.values() for i in S if i in W)
        ranks=[max(Counter(T for e in B for T in combinations(e,j)).values(),default=0) for j in range(1,7)]
        Z=min(A) if A else None;after=reconstruct(c,A-{Z},R-{Z})
        require(after=={e:S for e,S in B.items() if Z not in e},"true deletion")
        require(r["base_count"]==len(base) and r["relaxed"]==[list(e) for e in sorted(B)]
                and r["strict"]==[list(e) for e in sorted(strict)] and r["gain"]==[list(e) for e in sorted(gain)]
                and r["suppressed_anchor_loads"]==[list(x) for x in sorted(H.items())]
                and r["ranks"]==ranks and r["true_deletion"]==Z
                and r["after_true_deletion"]==[list(e) for e in sorted(after)],"exact receipt")
    return len(z["receipts"])


def verify_ledger(z):
    from gio_cross_projection_verify import verify_ledger as check
    base=z["base"];u=z["u"];beta=Q(z["beta"]);gamma=Q(z["gamma"])
    n,d,K,J=(int(base[k]) for k in ("N_upper","T","max_source_conflict_degree","combined_J_upper"))
    ell=z["ell"];c=Q(z["c"]);L=Q(z["Lambda_unit"]);ref=z["reference"];cur=z["current"]
    require(z["FORMAL_ONLY"] is True and type(u) is int and u>=1 and beta==Q(1,16)
            and gamma==Q(base["walk_lower"])/16,"parameters")
    require(Q(7,8)-Q(base["rho_cap"])-Q(2*J,K+1)-beta>Q(1,2),"core mass")
    require(ell-1<6*(gamma+1)/beta<=ell and c==Q(1,65536*(K+1)**6),"saturation parameters")
    require(c*L==2*(gamma+1)+n*d*d*(36*5*ell+48*(5*ell)**2),"moment envelope")
    require(ref["base"]==cur["base"]==base and Q(ref["Lambda"])==L and Q(cur["Lambda"])==L*u*u
            and check(ref) and check(cur),"LOW ledgers")
    r0=int(z["r0_coefficient_hex"],16)
    require(r0==256*int(ref["r0_hex"],16) and int(z["sufficient_order_hex"],16)==r0**5
            and int(cur["r0_hex"],16)<=r0*u**4,"threshold scaling")
    require(Q(z["true_predelete_coefficient"])==Q(ref["rho"])/2 and Q(cur["rho"])>=Q(ref["rho"])/u**2,"true deletion scaling")
    require(all(int(cur[k])<=int(ref[k])*u**j for k,j in (("L6",2),("h",1),("a",2),("H",2))),"filter scaling")
    b=int(base["balance_upper"]);a=int(ref["a"]);H=int(ref["H"]);h=int(ref["h"])
    require(Q(z["rank1_coefficient"])==max(Q(ell),Q(ref["degree1_coefficient"])),"rank1")
    require(int(z["rank2_coefficient"])==max(2,2*b*a+96*d+8*d*H*H+8*H*H*a+32*(K+1)**2+16*b*H*a),"rank2")
    require(int(z["rank3_coefficient"])==max(2,1,a,2*b*h,1152*d+192*b),"rank3")
    require(int(z["rank4_coefficient"])==max(18,3*(b+1),h,d),"rank4")
    require(z["powers"]==dict(rank1="12/5",rank2="9/5",rank3="9/5",rank4="1",true_predelete="18/5",
            tau="-1/12",epsilon="-1/60",log_containers="47/12",restricted_columns="18/5"),"powers")
    return True
