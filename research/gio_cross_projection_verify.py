"""Independent ordered owner-pair enumeration and rational LOW gates."""
from collections import Counter,defaultdict
from fractions import Fraction as Q
from itertools import combinations,product
from math import isqrt


def require(ok,msg):
    if not ok:raise ValueError(msg)


def verify(c,old,z):
    F=c["flags"];f=c["f"];g=c["g"];active=set(old["active"]);A=set(c["available"])
    strict=A-(set(c["core"])-active)
    I={tuple(x):i for i,x in enumerate(F)}
    on=defaultdict(set);through=defaultdict(set)
    for p,l in F:on[p].add(l);through[l].add(p)
    block={}
    for j,b in enumerate(old["analysis"]["blocks"]):
        require(all(len({F[i][k] for i in b["owners"]})==len(b["owners"]) for k in (0,1)),"factor matching")
        for i in b["owners"]:
            require(i not in block and i in active,"block owner");block[i]=j
    pn=Counter(F[i][0] for i in block);ln=Counter(F[i][1] for i in block)
    eP=eL=0
    for i,j in combinations(range(len(F)),2):
        p,l=F[i];q,r=F[j]
        eP+=l==r and bool(set(f[p])&set(f[q]))
        eL+=p==q and bool(set(g[l])&set(g[r]))
    deg=sum(v*v for v in (*pn.values(),*ln.values()))-2*len(block);typed=2*(c["t"]*eP+c["s"]*eL)
    adj=defaultdict(dict);edges={}
    for i in active:
        p,l=F[i];a,b=f[p];x,y=g[l]
        for u,v in (((a,x),(b,y)),((a,y),(b,x))):
            require(v not in adj[u],"physical owner");adj[u][v]=i;adj[v][u]=i;edges[tuple(sorted((u,v)))]=i
    P=defaultdict(list)
    for (x,y),j in edges.items():
        for u,v in product(adj[x],adj[y]):
            path=(u,x,y,v)
            if all(len({w[k] for w in path})==4 for k in (0,1)):
                P[tuple(sorted((u,v)))].append((path,(adj[u][x],j,adj[y][v])))
    rows=[];cnt=Counter();seen=set();M=Counter();anchor_load=Counter();available_middle=set();B=set();SB=set()
    for L,R in product(block,repeat=2):
        if block[L]==block[R]:continue
        q,l=F[L];p,r=F[R];mid=I.get((p,l))
        if mid is None:continue
        cnt["cross"]+=1;row=dict(anchors=[L,mid,R])
        if q==p or l==r:row["status"]="DEGENERATE";cnt["degenerate"]+=1
        elif set(f[q])&set(f[p]) or set(g[l])&set(g[r]):row["status"]="TYPED";cnt["typed"]+=1
        else:
            require((q,r) not in seen and (q,r) not in I,"unique nonincident projection")
            feet=[(x,y) for y in on[q] for x in through[y]&through[r]]
            require(feet==[(p,l)],"FULL projection inverse")
            seen.add((q,r));M[mid]+=1;anchor_load.update((L,mid,R));cnt["proper"]+=1;row["projection"]=[q,r]
            if mid not in A:row["status"]="UNAVAILABLE";cnt["unavailable"]+=1
            else:
                available_middle.add(mid);cnt["available"]+=1;cnt["strict_proj"]+=mid in strict
                a,b=f[q];x,y=g[r]
                raw=P[tuple(sorted(((a,x),(b,y))))]+P[tuple(sorted(((a,y),(b,x))))]
                good=[]
                for path,ids in raw:
                    # Literal source signature: repeated point/line are precisely the middle anchors,
                    # and the isolated doubled pairs must avoid all four residual symbols.
                    if any(set((f[p],g[l])[k])&{w[k] for w in path} for k in (0,1)):continue
                    e=tuple(sorted((L,mid,R)+ids))
                    if len(set(e))!=6:continue
                    require(e not in B,"unique produced BBo")
                    B.add(e);good.append(e)
                    if mid in strict:SB.add(e)
                cnt["rawpaths"]+=len(raw);cnt["rawzero"]+=not raw;cnt["positive"]+=bool(good)
                row.update(status="AVAILABLE",strict=mid in strict,raw=len(raw),motifs=[list(e) for e in sorted(good)])
        rows.append(row)
    cnt.update(bbo=len(B),strict_bbo=len(SB),middle=len(M),available_middle=len(available_middle),max_middle=max(M.values(),default=0))
    s3=sum(len(v)**2 for v in P.values())
    require(z["rows"]==sorted(rows,key=lambda a:a["anchors"]) and all(cnt[k]==v for k,v in z["counts"].items())
            and set(cnt)<=set(z["counts"]),"cross census")
    require(cnt["cross"]==old["analysis"]["reuse"]["cross_incidence"]==cnt["degenerate"]+cnt["typed"]+cnt["proper"]
            and cnt["proper"]==cnt["available"]+cnt["unavailable"],"cross conservation")
    require((z["point_conflicts"],z["line_conflicts"],z["degenerate_exact"],z["typed_upper"])==(eP,eL,deg,typed)
            and cnt["degenerate"]==deg and cnt["typed"]<=typed,"bad-context budgets")
    require(z["middle_loads"]==[list(x) for x in sorted(M.items())] and max(M.values(),default=0)<=c["s"]*c["t"],"middle capacity")
    require(z["anchor_loads"]==[list(x) for x in sorted(anchor_load.items())] and z["max_anchor"]==max(anchor_load.values(),default=0)
            and sum(anchor_load.values())==3*cnt["proper"] and z["max_anchor"]<=3*c["s"]*c["t"],"all-role deletion capacity")
    require(z["path3_squared"]==s3 and cnt["rawpaths"]**2<=2*cnt["available"]*s3,"path moment")
    require(B<={tuple(e) for k,e in c["edges"] if k=="BBo_produced"} and SB<=B,"parent motif membership")
    def ranks(E):return {str(j):max(Counter(T for e in E for T in combinations(e,j)).values(),default=0) for j in range(1,7)}
    require(z["BBo"]==[list(e) for e in sorted(B)] and z["strict_BBo"]==[list(e) for e in sorted(SB)]
            and z["ranks"]==ranks(B) and z["strict_ranks"]==ranks(SB),"motif ranks")
    return len(B)


def verify_ledger(z):
    x=z["base"];lam=Q(z["Lambda"]);w=Q(x["walk_lower"]);err=w/8
    b,n,J,K,T,q2,q3,Q0=(int(x[k]) for k in ("balance_upper","N_upper","combined_J_upper",
        "max_source_conflict_degree","T","q2","q3","Q0"))
    L6,L4,E,D,B,A,F,h,a,H=map(int,(z[k] for k in ("L6","L4","E","D","common_coefficient",
        "anchor_coefficient","pencil_coefficient","h","a","H")))
    rho=Q(z["rho"]);r0=int(z["r0_hex"],16)
    require(z["FORMAL_ONLY"] is True and z["external_numeric_constants_unknown"] is True and lam>0,"formal domain")
    target=3*lam/128+36*n*T*T
    require(L6>=int(x["L6"]) and L6>=target and (L6==int(x["L6"]) or L6-1<target),"sixth moment")
    u=L4-Q0*T
    require(u% (q2*q2)==0 and (u//(q2*q2)-1)**2<n*L6<=(u//(q2*q2))**2,"fourth moment")
    require(E%q3==0 and (E//q3-1)**2<x["endpoint_upper"]*L6<=(E//q3)**2,"endpoint coefficient")
    require(D%4==0 and (D//4-1)**2<int(x["book_sqrt_BK"])*T*L4<=(D//4)**2,"inner blocker coefficient")
    require(rho==min(Q(x["rho"]),err*err/Q(12*b*b*q3*q3*L6)) and 0<rho<=Q(x["rho"]),"deletion budget")
    require(z["r0_hex"]==hex(r0) and r0>=int(x["sufficient_integer_r0"]) and 3*T*Q0<=err*r0
            and E*E<=err*err*r0 and D**8<=err**8*r0,"threshold")
    require(B==T*u and A==q3*q3*L6 and F==b*b*(4*n+2*J)*A,"tail coefficients")
    require(h-1<16*Q(B)/w<=h and a-1<16*Q(A)/w<=a and H-1<256*Q(F)/(w*w)<=H,"tail thresholds")
    require(Q(B,h+1)<=w/16 and Q(A,a+1)<=w/16 and Q(F,H+1)<=w*w/256,"fixed BAD budget")
    require(Q(z["retained_coefficient"])==w/16 and Q(z["predeletion"])==rho/2
            and Q(z["degree1_coefficient"])==12*(w/16+1)/rho+1,"resilient degree1")
    require(int(z["degree2_coefficient"])==2*b*a+96*T+8*T*H*H+8*H*H*a+32*(K+1)**2+16*b*H*a
            and int(z["degree3_coefficient"])==max(1,a,2*b*h,1152*T+192*b)
            and int(z["degree4_coefficient"])==max(18,3*(b+1),h),"rank coefficients")
    return True
