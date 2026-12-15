"""Exact cross-block projection amplification; bounded-CORE LOW ledger."""
from collections import Counter,defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product,combinations
from math import isqrt
from pathlib import Path
import argparse,json

PARENT="337ba1a698dc074cd13a0afda311dd83a046e851"
KEYS=("kind","scheme","mask")


def ceil(x):
    return -(-x.numerator//x.denominator)


def sqrtceil(n):
    k=isqrt(n)
    return k+(k*k<n)


def ledger(base,Lambda):
    """Use a fixed D6_CORE<=Lambda*r^6 instead of small D6_A."""
    if type(Lambda) is not Q or Lambda<=0:raise ValueError("positive rational Lambda")
    b,n,J,K,T,q2,q3,Q0=(int(base[k]) for k in ("balance_upper","N_upper","combined_J_upper",
        "max_source_conflict_degree","T","q2","q3","Q0"))
    w=Q(base["walk_lower"]);err=w/8
    L6=max(int(base["L6"]),ceil(3*Lambda/128)+36*n*T*T)
    L4=q2*q2*sqrtceil(n*L6)+Q0*T
    E=q3*sqrtceil(base["endpoint_upper"]*L6)
    D=4*sqrtceil(int(base["book_sqrt_BK"])*T*L4)
    rho=min(Q(base["rho"]),err*err/Q(12*b*b*q3*q3*L6))
    r0=max(int(base["sufficient_integer_r0"]),ceil(Q(3*T*Q0)/err),
           ceil((Q(E)/err)**2),ceil((Q(D)/err)**8))
    B=T*q2*q2*sqrtceil(n*L6);A=q3*q3*L6
    h=ceil(16*Q(B)/w);a=ceil(16*Q(A)/w)
    pencil=b*b*(4*n+2*J)*A;H=ceil(256*Q(pencil)/(w*w))
    k=K+1
    C2=2*b*a+96*T+8*T*H*H+8*H*H*a+32*k*k+16*b*H*a
    return dict(Lambda=str(Lambda),FORMAL_ONLY=True,external_numeric_constants_unknown=True,
                base=base,L6=str(L6),L4=str(L4),E=str(E),D=str(D),rho=str(rho),r0_hex=hex(r0),
                common_coefficient=str(B),anchor_coefficient=str(A),pencil_coefficient=str(pencil),
                h=str(h),a=str(a),H=str(H),retained_coefficient=str(w/16),predeletion=str(rho/2),
                degree1_coefficient=str(12*(w/16+1)/rho+1),degree2_coefficient=str(C2),
                degree3_coefficient=str(max(1,a,2*b*h,1152*T+192*b)),
                degree4_coefficient=str(max(18,3*(b+1),h)))


def sep(path):
    return all(len({v[j] for v in path})==len(path) for j in (0,1))


def paths(c,active):
    adj=defaultdict(dict)
    for i in active:
        p,l=c["flags"][i];a,b=c["f"][p];x,y=c["g"][l]
        for u,v in (((a,x),(b,y)),((a,y),(b,x))):
            assert v not in adj[u]
            adj[u][v]=i;adj[v][u]=i
    out=defaultdict(list)
    for u in sorted(adj):
        for v,i in adj[u].items():
            for w,j in adj[v].items():
                if not sep((u,v,w)):continue
                for z,k in adj[w].items():
                    if z<=u or not sep((u,v,w,z)):continue
                    out[u,z].append(((u,v,w,z),(i,j,k)))
    return out


def rank_max(E):
    return {str(j):max(Counter(T for e in E for T in combinations(e,j)).values(),default=0)
            for j in range(1,7)}


def analyze(c,old):
    F=c["flags"];f=c["f"];g=c["g"];active=set(old["active"]);A=set(c["available"])
    strict=A-(set(c["core"])-active);P=paths(c,active)
    owner={};byP=defaultdict(list);byL=defaultdict(list)
    for k,b in enumerate(old["analysis"]["blocks"]):
        for i in b["owners"]:
            assert i in active and i not in owner
            owner[i]=k;p,l=F[i];byP[p].append(i);byL[l].append(i)
    I={tuple(z):i for i,z in enumerate(F)}
    allP=defaultdict(list);allL=defaultdict(list)
    for p,l in F:allP[p].append(l);allL[l].append(p)
    eP=sum(bool(set(f[p])&set(f[q])) for ps in allL.values() for p,q in combinations(ps,2))
    eL=sum(bool(set(g[l])&set(g[r])) for ls in allP.values() for l,r in combinations(ls,2))
    EP=sum(len(x)**2 for x in byP.values());EL=sum(len(x)**2 for x in byL.values())
    typed_upper=2*(c["t"]*eP+c["s"]*eL)
    rows=[];stats=Counter();projections=set();Mload=Counter();anchor_load=Counter();bbo=set();sbbo=set();available_middle=set()
    for mid,(p,l) in enumerate(F):
        for L,R in product(byL[l],byP[p]):
            if owner[L]==owner[R]:continue
            q,_=F[L];_,r=F[R]
            stats["cross"]+=1
            if q==p or l==r:
                stats["degenerate"]+=1;rows.append(dict(anchors=[L,mid,R],status="DEGENERATE"));continue
            if set(f[q])&set(f[p]) or set(g[l])&set(g[r]):
                stats["typed"]+=1;rows.append(dict(anchors=[L,mid,R],status="TYPED"));continue
            assert (q,r) not in I and (q,r) not in projections
            projections.add((q,r));Mload[mid]+=1;anchor_load.update((L,mid,R));stats["proper"]+=1
            if mid not in A:
                stats["unavailable"]+=1;rows.append(dict(anchors=[L,mid,R],status="UNAVAILABLE",projection=[q,r]));continue
            available_middle.add(mid);stats["available"]+=1;stats["strict_proj"]+=mid in strict
            a,b=f[q];x,y=g[r];ends=(((a,x),(b,y)),((a,y),(b,x)))
            raw=[];good=[]
            for e in ends:
                raw.extend(P[tuple(sorted(e))])
            for path,ids in raw:
                if any({v[j] for v in path}&set((f[p],g[l])[j]) for j in (0,1)):continue
                six=tuple(sorted((L,mid,R)+ids))
                if len(set(six))!=6:continue
                assert six not in bbo
                bbo.add(six);good.append(six)
                if mid in strict:sbbo.add(six)
            stats["rawpaths"]+=len(raw);stats["rawzero"]+=not raw;stats["positive"]+=bool(good)
            rows.append(dict(anchors=[L,mid,R],status="AVAILABLE",projection=[q,r],
                             strict=mid in strict,raw=len(raw),motifs=[list(e) for e in sorted(good)]))
    rows.sort(key=lambda z:z["anchors"])
    known={tuple(e) for k,e in c["edges"] if k=="BBo_produced"}
    assert bbo<=known and sbbo<=bbo
    assert stats["cross"]==old["analysis"]["reuse"]["cross_incidence"]
    assert stats["cross"]==stats["degenerate"]+stats["typed"]+stats["proper"]
    assert stats["degenerate"]==EP+EL-2*len(owner) and stats["typed"]<=typed_upper
    assert max(Mload.values(),default=0)<=c["s"]*c["t"]
    assert sum(anchor_load.values())==3*stats["proper"] and max(anchor_load.values(),default=0)<=3*c["s"]*c["t"]
    S3=sum(len(x)**2 for x in P.values())
    assert len(bbo)**2<=2*stats["available"]*S3
    assert stats["rawpaths"]**2<=2*stats["available"]*S3
    stats.update(bbo=len(bbo),strict_bbo=len(sbbo),middle=len(Mload),
                 available_middle=len(available_middle),max_middle=max(Mload.values(),default=0))
    keys=("cross","degenerate","typed","proper","unavailable","available","strict_proj",
          "rawpaths","rawzero","positive","bbo","strict_bbo","middle","available_middle","max_middle")
    return dict(rows=rows,counts={k:stats[k] for k in keys},middle_loads=sorted(Mload.items()),
                point_conflicts=eP,line_conflicts=eL,degenerate_exact=EP+EL-2*len(owner),typed_upper=typed_upper,
                anchor_loads=sorted(anchor_load.items()),max_anchor=max(anchor_load.values(),default=0),
                path3_squared=S3,ranks=rank_max(bbo),strict_ranks=rank_max(sbbo),
                BBo=[list(e) for e in sorted(bbo)],strict_BBo=[list(e) for e in sorted(sbbo)])


@lru_cache(maxsize=1)
def certificate(parent_path=None,dense_path=None):
    from gio_cross_projection_verify import verify,verify_ledger
    if parent_path is None:
        from gio_weighted_triangles import certificate as parent
        from gio_dense_neighborhood import certificate as dense
        p=parent();d=dense()
    else:
        p=json.loads(Path(parent_path).read_text());d=json.loads(Path(dense_path).read_text())
    index={tuple(c[k] for k in KEYS):c for c in d["cases"]}
    cases=[]
    for row in p["cases"]:
        c=index[tuple(row[k] for k in KEYS)];z=analyze(c,row)
        z=json.loads(json.dumps(z));verify(c,row,z)
        cases.append(dict(**{k:row[k] for k in (*KEYS,"h")},analysis=z))
    from gio_generalized_gq import balanced_ledger
    ledgers=[ledger(balanced_ledger(b),Q(L)) for b in (1,2,3) for L in (1,8,64)]
    for z in ledgers:verify_ledger(z)
    return dict(schema="mathlab.gio002.cross-projection.v1",parent=PARENT,cases=cases,ledgers=ledgers,
                bounded_CORE_LOW_extension=True,global_rank2_proved=False,
                cross_projection_supply_implies_motif_mass=False,finite_checks_not_asymptotic=True)


if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--parent");ap.add_argument("--dense")
    ap.add_argument("--out",default="gio-cross-projection.json");a=ap.parse_args()
    c=certificate(a.parent,a.dense);Path(a.out).write_text(json.dumps(c,sort_keys=True,separators=(",",":"))+"\n")
    for x in c["cases"]:print("CROSS",*(x[k] for k in (*KEYS,"h")),x["analysis"]["counts"])
