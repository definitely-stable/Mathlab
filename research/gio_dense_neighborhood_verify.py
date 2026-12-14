"""Independent literal owner/block/shortfall and rational ledger audit."""
from collections import Counter,defaultdict
from fractions import Fraction as Q
from itertools import combinations,product
from math import comb
import hashlib,json


def require(ok,msg):
    if not ok:raise ValueError(msg)


def verify(c):
    F=c["flags"];f=c["f"];g=c["g"];n=c["n"];core=set(c["core"])
    require(n==len(F) and core<=set(c["available"])<=set(range(n)) and len({tuple(z) for z in F})==n,"source domain")
    require(len({tuple(z) for z in f})==len(f) and len({tuple(z) for z in g})==len(g),"injective labels")
    raw=json.dumps([n,c["available"],c["edges"]],separators=(",",":"),ensure_ascii=True).encode("ascii")
    require(hashlib.sha256(raw).hexdigest()==c["graph_sha256"],"parent digest")
    E={tuple(e) for k,e in c["edges"] if k=="D6"}
    def ep(a,b):return tuple(sorted((a,b)))
    def clash(i,j):
        p,l=F[i];q,k=F[j]
        return bool(p==q and set(g[l])&set(g[k]) or l==k and set(f[p])&set(f[q]))
    def data(active):
        adj=defaultdict(dict);own={}
        for i in active:
            p,l=F[i];a,b=f[p];x,y=g[l]
            for u,v in (((a,x),(b,y)),((a,y),(b,x))):
                require(ep(u,v) not in own,"unique owner")
                own[ep(u,v)]=i;adj[u][v]=i;adj[v][u]=i
        P=defaultdict(list)
        for (x,y),i in own.items():
            for u,v in product(adj[x],adj[y]):
                if any(len({z[j] for z in (u,x,y,v)})!=4 for j in (0,1)):continue
                P[ep(u,v)].append((x,y))
        return adj,own,P
    def ranks(edges,J):
        return {str(j):max(Counter(t for e in edges for t in combinations(e,j)).values(),default=0) for j in J}
    def selection(edges,rec,cap,target):
        sel=rec["selected"]
        require(rec["cap"]==cap and rec["target"]==target and rec["deleted"]==[] and sel==sorted(set(sel))
                and all(type(i) is int and 0<=i<len(edges) for i in sel),"selection domain")
        loads=Counter(i for k in sel for i in edges[k]);sat={i for i in loads if loads[i]==cap}
        require(max(loads.values(),default=0)<=cap and rec["loads"]==[loads[i] for i in range(n)]
                and rec["saturated"]==sorted(sat),"selected loads")
        require(rec["status"]==("TARGET_REACHED" if len(sel)==target else "MAXIMAL_SHORTFALL"),"selection status")
        if len(sel)<target:require(all(k in sel or sat.intersection(e) for k,e in enumerate(edges)),"maximality")
        return sat
    require([z["h"] for z in c["receipts"]]==[1,2,4,8,16],"thresholds")
    for row in c["receipts"]:
        h,B,L,T=(row[k] for k in ("h","budget","cap","target"))
        require(B==max(1,(len(core)+7)//8) and L==min(c["s"],c["t"])**2 and T==max(1,len(E)//2),"finite profile")
        active=set(core);removed=set();all_selected=[]
        for z in row["blocks"]:
            require(len(removed)<B,"premature continuation")
            adj,own,P=data(active)
            high=[(len(v),e) for e,v in P.items() if len(v)>h]
            require(bool(high),"high path witness")
            count,ends=min(high,key=lambda v:(-v[0],v[1]))
            mid=Counter(P[ends]);eligible=sorted({own[e] for e in mid})
            require(z["endpoints"]==[list(u) for u in ends] and z["p"]==count and z["middle_edges"]==len(mid)
                    and z["eligible"]==eligible and max(mid.values())<=2,"middle-edge accounting")
            J=sum(clash(i,j) for i,j in combinations(eligible,2))
            ind=z["independent"];cut=z["cut"];bits=z["bits"]
            require(z["conflicts"]==J and ind==sorted(set(ind)) and set(ind)<=set(eligible)
                    and not any(clash(i,j) for i,j in combinations(ind,2))
                    and len(ind)*(len(eligible)+2*J)>=len(eligible)**2,"independent mass")
            expected=[]
            for i in ind:
                p,l=F[i]
                if all(bits[j][str(p0[0])]!=bits[j][str(p0[1])] for j,p0 in enumerate((f[p],g[l]))):expected.append(i)
            require(all(v in (0,1) for d in bits for v in d.values()) and cut==expected and 4*len(cut)>=len(ind),"coherent cut")
            require(bool(cut) and not set(cut)&removed and set(cut)<=active,"owner disjointness")
            picked={};verts=set()
            for u,v,i in z["edges"]:
                u=tuple(u);v=tuple(v);e=ep(u,v)
                require(e in mid and own[e]==i and i in cut and i not in picked.values()
                        and all(bits[j][str(u[j])]!=bits[j][str(v[j])] for j in (0,1)),"physical middle edge")
                picked[e]=i;verts|={u,v}
            require(set(picked.values())==set(cut) and z["m"]==len(cut) and z["v"]==len(verts)
                    and len(verts)<=2*max(map(len,adj.values()),default=0),"block sizes")
            # Bipartite triple join independent of producer DFS.
            U=sorted(u for u in verts if bits[0][str(u[0])]==0);V=set(verts)-set(U)
            nb={u:{v for v in V if ep(u,v) in picked} for u in U};cycles=set()
            for a,b,d in combinations(U,3):
                for x,y,w in product(nb[a]&nb[b],nb[b]&nb[d],nb[d]&nb[a]):
                    if len({x,y,w})!=3:continue
                    path=(a,x,b,y,d,w)
                    require(all(len({v[j] for v in path})==6 for j in (0,1)),"rainbow lift")
                    ids=tuple(sorted(picked[ep(v,u)] for v,u in zip(path,path[1:]+path[:1])))
                    require(len(set(ids))==6 and ids in E and ids not in cycles,"actual D6")
                    cycles.add(ids)
            S=sorted(cycles);M=len(S);rec=z["thinning"];d=ranks(S,range(1,5));target=M//2 if M>=2 else M
            caps={str(j):max(1,(8*comb(6,j)*target*d[str(j)]+M-1)//M) if M>=2 else max(1,d[str(j)]) for j in range(1,5)}
            sel=rec["selected"]
            require(z["cycles"]==[list(e) for e in S] and rec["target"]==target and rec["delta"]==d and rec["caps"]==caps
                    and rec["trivial"]==(M<2) and len(sel)==target and sel==sorted(set(sel))
                    and all(type(i) is int and 0<=i<M for i in sel),"block thinning")
            chosen=[S[i] for i in sel]
            require(all(v<=caps[j] for j,v in ranks(chosen,range(1,5)).items()),"block caps")
            all_selected.extend(chosen);removed.update(cut);active.difference_update(cut)
        adj,own,P=data(active);pmax=max(map(len,P.values()),default=0);D=max(map(len,adj.values()),default=0)
        left=sorted(e for e in E if set(e)<=active);rr=ranks(left,(3,4,5))
        require(row["removed"]==sorted(removed) and row["active"]==sorted(active) and len(all_selected)==len(set(all_selected))
                and row["block_selected"]==[list(e) for e in sorted(all_selected)] and row["remaining_pmax"]==pmax
                and row["remaining_degree"]==D and row["remaining_D6"]==[list(e) for e in left] and row["remaining_ranks"]==rr,"conservation")
        if len(removed)>=B:
            require(row["mode"]=="DENSE_MASS" and row["tail"] is None,"dense stop")
        else:
            require(pmax<=h and rr["3"]<=h+8*D+128 and rr["4"]<=max(D,18) and rr["5"]<=1,"sparse caps")
            t=row["tail"];rec=t["extraction"];sat=selection(left,rec,L,T)
            if rec["status"]=="TARGET_REACHED":
                require(row["mode"]=="SPARSE_D6" and t["after_saturation"] is None,"D6 success")
            else:
                rem=[list(e) for e in left if not sat.intersection(e)]
                require(row["mode"]=="SPARSE_SHORTFALL" and t["after_saturation"]==rem and len(rem)<T
                        and len(sat)*L<=6*len(rec["selected"]),"shortfall cover")
    return len(c["receipts"])


def verify_ledger(z):
    rho,delta,w,C,dm=map(Q,(z["rho"],z["delta"],z["w"],z["C_MS"],z["delta_MS"]))
    n,A,J,K,k0=(z[k] for k in ("n","A","J","K","k0"))
    c,beta,kd,alpha,ch,kap,kh,ah=map(Q,(z[k] for k in ("c","beta","kd","alpha","ch","kap","kh","ah")))
    r0=int(z["r0_hex"],16)
    require(z["r0_hex"]==hex(r0),"canonical exact threshold encoding")
    require(z["FORMAL_ONLY"] is True and z["external_numeric_constants_unknown"] is True
            and 0<rho<=Q(1,32) and 0<delta<=1 and w>0 and C>=1 and 0<dm<=1 and min(n,A,J,K,k0)>=1,"formal domain")
    require(K-1<64*J/rho<=K and Q(2*J,K+1)<=rho/32 and c==Q(1,16*(K+1))
            and beta==rho/32 and kd==c/4 and alpha==min(Q(1),dm*c**5/128),"dense constants")
    require(ch==(rho/16)**2/(8*(n+2*J)) and kap==ch/(6*A) and kh==kap/(8*n)
            and ah==min(Q(1),dm*kap**6/(2*n)),"heavy constants")
    require(r0>=int(z["base_r0"]) and kd**33*r0**8>=k0**33 and kh**33*r0**2>=k0**33
            and alpha*r0*r0>=2 and ah*ch*r0**3>=4*A,"density and target thresholds")
    require(Q(z["predeletion"])==rho/16 and Q(z["small_total"])==rho*(Q(1,16)+Q(1,4)+Q(1,32)+Q(1,32)+Q(1,16))==7*rho/16
            and Q(z["degree_cap_coefficient"])==96*(delta+1)/rho,"deletion budget")
    require(Q(z["count_lower"])==min(ah*ch/4,alpha*beta/2,delta,w/16),"count")
    require(z["powers"]==dict(density="8/33",heavy3="20/11",heavy4="19/11",dense2="18/11",dense3="14/11",
                               dense4="10/11",sparse3="20/11",sparse4="13/11",uniform3="20/11",uniform4="19/11"),"powers")
    return True
