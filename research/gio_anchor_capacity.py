"""Anchor-only capacitated extraction and one-projection rank-one recovery."""
from collections import Counter,defaultdict
from functools import lru_cache
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
import argparse,json

PARENT="a1f488008fc44a61e07a8d628425596f7436d753"
KEYS=("kind","scheme","mask")
PROFILES=((2,1),(4,4),(8,None))


def floor_root12(r):
    if type(r) is not int or r<1:raise ValueError("positive integral order")
    lo,hi=0,1
    while hi**12<=r:hi*=2
    while hi-lo>1:
        m=(hi+lo)//2
        if m**12<=r:lo=m
        else:hi=m
    return lo


def roles(c,e):
    F=c["flags"];p=Counter(F[i][0] for i in e);l=Counter(F[i][1] for i in e)
    A=tuple(i for i in e if p[F[i][0]]>1 or l[F[i][1]]>1)
    if len(A)!=3:raise ValueError("BBo roles")
    return A,tuple(i for i in e if i not in A)


def ranks(E):
    return [max(Counter(T for e in E for T in combinations(e,j)).values(),default=0) for j in range(1,7)]


def allocate(groups,cap,projection_cap=None):
    """Integer maximal allocation and a <=3 approximation certificate.
    Each key is a distinct canonical anchor triple; values are distinct sixsets.
    """
    if type(cap) is not int or cap<1 or (projection_cap is not None and
        (type(projection_cap) is not int or projection_cap<1)):raise ValueError("caps")
    seen=set()
    for a,E in groups.items():
        if len(a)!=3 or tuple(sorted(set(a)))!=a or not E:raise ValueError("anchor triple")
        for e in E:
            if len(e)!=6 or tuple(sorted(set(e)))!=e or not set(a)<=set(e) or e in seen:
                raise ValueError("sixset/anchor identity")
            seen.add(e)
    q={a:len(E) if projection_cap is None else min(len(E),projection_cap) for a,E in groups.items()}
    load=Counter();chosen=[];rows=[]
    for a in sorted(groups):
        k=min(q[a],*(cap-load[i] for i in a))
        load.update({i:k for i in a});chosen.extend(sorted(groups[a])[:k])
        rows.append(dict(anchors=list(a),multiplicity=len(groups[a]),capacity=q[a],allocated=k))
    S={i for i,v in load.items() if v==cap}
    outside=sum(v for a,v in q.items() if not S.intersection(a))
    upper=cap*len(S)+outside
    assert len(chosen)<=upper<=3*len(chosen)
    assert all(x["allocated"]==x["capacity"] or S.intersection(x["anchors"]) for x in rows)
    return dict(cap=cap,projection_cap=projection_cap,groups=rows,selected=[list(e) for e in sorted(chosen)],
                saturated=sorted(S),outside_capacity=outside,dual_upper=upper,
                total_capacity=sum(q.values()),support=len(q))


def analyze(c,z):
    F=c["flags"];f=c["f"];g=c["g"];X=Counter((l,x) for p,l in F for x in f[p])
    Y=Counter((p,y) for p,l in F for y in g[l]);r=min(c["s"],c["t"])
    E=list(map(tuple,z["relaxed"]));A=set(z["available"]);R=set(z["residual"])
    adj=defaultdict(set)
    for i in R:
        p,l=F[i];a,b=f[p];x,y=g[l]
        for u,v in (((a,x),(b,y)),((a,y),(b,x))):adj[u].add(v);adj[v].add(u)
    D=max(map(len,adj.values()),default=0)
    k=max((v for N in adj.values() for j in (0,1) for v in Counter(x[j] for x in N).values()),default=0)
    allgroups=defaultdict(list);pencils={};residual_load=Counter()
    for e in E:
        a,p=roles(c,e);assert set(a)<=A and set(p)<=R
        P=Counter(F[i][0] for i in a);L=Counter(F[i][1] for i in a)
        mid=next(i for i in a if P[F[i][0]]==2 and L[F[i][1]]==2)
        q,l=next(F[i] for i in a if i!=mid and F[i][1]==F[mid][1])
        p0,r0=next(F[i] for i in a if i!=mid and F[i][0]==F[mid][0])
        pencils[a]=max(*(X[l,x] for x in f[q]),*(Y[p0,y] for y in g[r0]))
        allgroups[a].append(e);residual_load.update(p)
    assert max(residual_load.values(),default=0)<=12*D*D
    rec=[]
    for H,a in PROFILES:
        groups={T:v for T,v in allgroups.items() if pencils[T]<=H}
        row=allocate(groups,r,a);selected=list(map(tuple,row["selected"]))
        one=[min(v) for v in groups.values()]
        anchor=Counter(i for T in groups for i in T)
        assert max(anchor.values(),default=0)<=3*c["s"]*c["t"]
        ar=max((x["capacity"] for x in row["groups"]),default=1)
        R0=max(c["s"],c["t"])
        bound=2*R0*ar+96*max(1,D)+8*D*H**2+8*H**2*ar+32*k*k+16*R0*H*ar
        d=ranks(selected)
        assert d[0]<=r+12*D*D and d[1]<=bound
        d1=ranks(one)
        assert d1[0]<=3*c["s"]*c["t"]+12*D*D
        assert d1[1]<=2*R0+96*max(1,D)+8*D*H**2+8*H**2+32*k*k+16*R0*H
        assert d1[2]<=max(1,2*R0,1152*max(1,D)+192*R0)
        assert d1[3]<=max(18,3*(c["s"]+1),3*(c["t"]+1),1)
        rec.append(dict(H=H,good=sum(map(len,groups.values())),allocation=row,
                        ranks=d,one_per_projection=[list(e) for e in sorted(one)],one_ranks=d1))
    return dict(H=z["H"],status=z["status"],parent_count=len(E),physical_degree=D,coordinate_cap=k,
                residual_max=max(residual_load.values(),default=0),profiles=rec)


def formal(base):
    from gio_role_separated_low import ledger
    z=ledger(base,1);ref=z["reference"];w=Q(base["walk_lower"])
    b,T,K=int(base["balance_upper"]),int(base["T"]),int(base["max_source_conflict_degree"])
    H=int(ref["H"]);A=int(ref["anchor_coefficient"])
    gamma=w/16;mass=(3*w/16)**2/A
    C1=3*b*b+12*T*T
    C2=2*b+96*T+8*T*H*H+8*H*H+32*(K+1)**2+16*b*H
    C3=max(1,2*b,1152*T+192*b);C4=max(18,3*(b+1))
    profiles={
        "D6":dict(mass="6",rank1="2",rank2="23/12",rank3="23/12",rank4="1",rank5="0",rank6="0",tau="1/36",eps="1/72"),
        "BBo":dict(mass="35/6",rank1="2",rank2="4/3",rank3="1",rank4="1",rank5="0",rank6="0",tau="1/4",eps="1/24")}
    for p in profiles.values():
        d=Q(p["mass"])-4;t=Q(p["tau"]);eps=Q(p["eps"])
        ratios=[Q(p["rank"+str(j)])-d+(j-1)*t for j in range(2,7)]
        assert all(v < -eps for v in ratios)
        p.update(ratios=list(map(str,ratios)),log_count=str(4-t),deficit=str(Q(p["mass"])-Q(p["rank1"])))
        assert Q(p["log_count"])<Q(p["deficit"])
    return dict(base=base,reference=z,mass_coefficient=str(mass),D6_target=str(gamma),
                rank1_coefficient=str(C1),rank2_coefficient=str(C2),rank3_coefficient=str(C3),
                rank4_coefficient=str(C4),profiles=profiles,u_power="1/12",true_predelete_power="23/6",
                FORMAL_ONLY=True)


@lru_cache(maxsize=1)
def certificate(parent_path=None,dense_path=None):
    from gio_anchor_capacity_verify import verify,verify_formal
    if parent_path is None:
        from gio_role_separated_low import certificate as parent
        from gio_dense_neighborhood import certificate as dense
        p,d=parent(),dense()
    else:p,d=(json.loads(Path(x).read_text()) for x in (parent_path,dense_path))
    idx={tuple(c[k] for k in KEYS):c for c in d["cases"]};cases=[]
    for old in p["cases"]:
        c=idx[tuple(old[k] for k in KEYS)]
        rows=[analyze(c,z) for z in old["receipts"]]
        row=json.loads(json.dumps(dict(**{k:old[k] for k in (*KEYS,"h")},receipts=rows)))
        verify(c,old,row);cases.append(row)
    from gio_generalized_gq import balanced_ledger
    ledgers=[formal(balanced_ledger(b)) for b in (1,2,3)]
    for z in ledgers:verify_formal(z)
    return dict(schema="mathlab.gio002.anchor-capacity.v1",parent=PARENT,cases=cases,ledgers=ledgers,
                full_mass_quadratic_rank1_conditional=True,reduced_mass_uniform_original_LOW_candidate=True,
                global_all_regimes_proved=False,finite_checks_not_asymptotic=True)


if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--parent");ap.add_argument("--dense")
    ap.add_argument("--out",default="gio-anchor-capacity.json");a=ap.parse_args()
    c=certificate(a.parent,a.dense);Path(a.out).write_text(json.dumps(c,sort_keys=True,separators=(",",":"))+"\n")
    for x in c["cases"]:print("ANCHOR",*(x[k] for k in (*KEYS,"h")),[(z["H"],[(p["allocation"]["support"],len(p["allocation"]["selected"])) for p in z["profiles"]]) for z in x["receipts"]])
