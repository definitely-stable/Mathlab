"""Separate residual-owner suppression from true deletion of available anchors."""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import argparse,json

PARENT="f32d0a5b9f6d2f317f89cf7412c3dac5575b6b35"
KEYS=("kind","scheme","mask")


def ceil(x):return -(-x.numerator//x.denominator)


def fifth_root(r):
    if type(r) is not int or r<1:raise ValueError("positive integral order")
    lo,hi=0,1
    while hi**5<=r:hi*=2
    while hi-lo>1:
        k=(hi+lo)//2
        if k**5<=r:lo=k
        else:hi=k
    return lo


def ledger(base,u):
    from gio_cross_projection import ledger as low
    if type(u) is not int or u<1:raise ValueError("positive integer u")
    n,d,K,J=(int(base[k]) for k in ("N_upper","T","max_source_conflict_degree","combined_J_upper"))
    w=Q(base["walk_lower"]);beta=Q(1,16);gamma=w/16
    ell=ceil(6*(gamma+1)/beta);c=Q(1,65536*(K+1)**6)
    L=Q(2*(gamma+1)+n*d*d*(36*5*ell+48*(5*ell)**2))/c
    ref=low(base,L);cur=low(base,L*u*u)
    r0=256*int(ref["r0_hex"],16)
    assert Q(7,8)-Q(base["rho_cap"])-Q(2*J,K+1)-beta>Q(1,2)
    assert int(cur["r0_hex"],16)<=r0*u**4
    assert Q(cur["rho"])>=Q(ref["rho"])/u**2
    for k,j in (("L6",2),("h",1),("a",2),("H",2)):
        assert int(cur[k])<=int(ref[k])*u**j
    # Uniform coefficients split the actual rank-two terms BEFORE bounding powers.
    b=int(base["balance_upper"]);a=int(ref["a"]);H=int(ref["H"]);h=int(ref["h"])
    C2=2*b*a+96*d+8*d*H*H+8*H*H*a+32*(K+1)**2+16*b*H*a
    C3=max(1,a,2*b*h,1152*d+192*b)
    C4=max(18,3*(b+1),h,d)
    return dict(base=base,u=u,beta=str(beta),gamma=str(gamma),ell=ell,c=str(c),Lambda_unit=str(L),
                reference=ref,current=cur,r0_coefficient_hex=hex(r0),
                sufficient_order_hex=hex(r0**5),true_predelete_coefficient=str(Q(ref["rho"])/2),
                rank1_coefficient=str(max(Q(ell),Q(ref["degree1_coefficient"]))),
                rank2_coefficient=str(max(2,C2)),rank3_coefficient=str(max(2,C3)),
                rank4_coefficient=str(max(18,3*(b+1),C4)),FORMAL_ONLY=True,
                powers=dict(rank1="12/5",rank2="9/5",rank3="9/5",rank4="1",
                            true_predelete="18/5",tau="-1/12",epsilon="-1/60",log_containers="47/12",
                            restricted_columns="18/5"))


def roles(c,e):
    F=c["flags"];p=Counter(F[i][0] for i in e);l=Counter(F[i][1] for i in e)
    A=tuple(i for i in e if p[F[i][0]]>1 or l[F[i][1]]>1)
    assert len(A)==3
    return A,tuple(i for i in e if i not in A)


def counts(E):
    return [max(Counter(T for e in E for T in combinations(e,j)).values(),default=0) for j in range(1,7)]


def analyze(c,old,sat):
    A=set(c["available"]);C=set(old["active"])
    B=[(tuple(e),*roles(c,e)) for k,e in c["edges"] if k=="BBo_produced"]
    B=[(e,a,p) for e,a,p in B if set(a)<=A and set(p)<=C]
    out=[]
    for z in sat["receipts"]:
        rec=z["extraction"];W=set(rec["saturated_vertices"]);R=C-W
        assert W<=C
        G=[(e,a,p) for e,a,p in B if set(p)<=R]
        strict=[e for e,a,p in G if not W.intersection(a)]
        relaxed=[e for e,a,p in G];gain=[e for e,a,p in G if W.intersection(a)]
        H=Counter(i for e,a,p in G for i in a if i in W)
        assert set(strict).isdisjoint(gain) and sorted(strict+gain)==sorted(relaxed)
        # One real deletion removes an owner in ALL roles, unlike residual suppression.
        Z=min(A) if A else None
        after=[e for e in relaxed if Z not in e]
        out.append(dict(H=z["H"],status=rec["status"],W=sorted(W),available=sorted(A),
                        residual=sorted(R),base_count=len(B),relaxed=[list(e) for e in sorted(relaxed)],
                        strict=[list(e) for e in sorted(strict)],gain=[list(e) for e in sorted(gain)],
                        suppressed_anchor_loads=sorted(H.items()),ranks=counts(relaxed),
                        true_deletion=Z,after_true_deletion=[list(e) for e in sorted(after)]))
    return dict(**{k:old[k] for k in (*KEYS,"h")},receipts=out)


@lru_cache(maxsize=1)
def certificate(sat_path=None,parent_path=None,dense_path=None):
    from gio_role_separated_low_verify import verify,verify_ledger
    if sat_path is None:
        from gio_saturated_pair_spectrum import certificate as sat
        from gio_weighted_triangles import certificate as parent
        from gio_dense_neighborhood import certificate as dense
        s,p,d=sat(),parent(),dense()
    else:s,p,d=(json.loads(Path(x).read_text()) for x in (sat_path,parent_path,dense_path))
    idx={tuple(c[k] for k in KEYS):c for c in d["cases"]};cases=[]
    for old,row in zip(p["cases"],s["cases"],strict=True):
        assert all(old[k]==row[k] for k in (*KEYS,"h"))
        c=idx[tuple(old[k] for k in KEYS)]
        z=json.loads(json.dumps(analyze(c,old,row)));verify(c,old,row,z);cases.append(z)
    from gio_generalized_gq import balanced_ledger
    ledgers=[ledger(balanced_ledger(b),u) for b in (1,2,3) for u in (1,8,64)]
    for z in ledgers:verify_ledger(z)
    return dict(schema="mathlab.gio002.role-separated-low.v1",parent=PARENT,cases=cases,ledgers=ledgers,
                original_FULL_LOW_only=True,rank1_quadratic_proved=False,
                uniform_LOW_subquadratic_rank2_candidate=True,global_all_regimes_proved=False,
                finite_checks_not_asymptotic=True)


if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--sat");ap.add_argument("--parent");ap.add_argument("--dense")
    ap.add_argument("--out",default="gio-role-separated-low.json");a=ap.parse_args()
    c=certificate(a.sat,a.parent,a.dense);Path(a.out).write_text(json.dumps(c,sort_keys=True,separators=(",",":"))+"\n")
    for x in c["cases"]:print("ROLE",*(x[k] for k in (*KEYS,"h")),[(z["H"],len(z["relaxed"]),len(z["strict"]),len(z["gain"])) for z in x["receipts"]])
