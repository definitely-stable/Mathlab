"""Owner-disjoint dense neighborhoods and a rank-three balancing dichotomy."""
from collections import Counter,defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations,permutations,product
from pathlib import Path
import argparse,hashlib,json

PARENT="9a7b9bf2ed740b6ed0a9a5bc4c2947b6130a82fd"
ETA=EPS=Q(2,11)


def ceil(x):return -(-x.numerator//x.denominator)


def exponents(eta,eps):
    if any(type(x) is not Q or x<=0 or x>=1 for x in (eta,eps)) or 5*eps+6*eta>2:
        raise ValueError("outside proportional-target feasible domain")
    k=Q(2,3)-eps-Q(4,3)*eta
    return dict(density=k,heavy3=2-eta,heavy4=2-Q(3,2)*eta,
                dense2=max(0,2-Q(3,2)*k),dense3=max(0,2-3*k),dense4=max(0,2-Q(9,2)*k),
                sparse3=max(2-eps,1+eta),sparse4=1+eta,
                uniform3=max(2-eta,2-3*k,2-eps,1+eta,1),
                uniform4=max(2-Q(3,2)*eta,2-Q(9,2)*k,1+eta,1))


def formal_ledger(balance=1,C0=Q(1),c0=Q(1),C_MS=Q(1),delta_MS=Q(1),k0=1):
    from gio_generalized_gq import balanced_ledger
    if type(C_MS) is not Q or C_MS<1 or type(delta_MS) is not Q or not 0<delta_MS<=1 or type(k0) is not int or k0<1:
        raise ValueError("external constants")
    base=balanced_ledger(balance,C0,c0)
    rho,delta,w=map(Q,(base["rho"],base["delta"],base["walk_lower"]))
    n,A,J=(base[k] for k in ("N_upper","physical_vertex_upper","combined_J_upper"))
    K=ceil(64*J/rho);c=Q(1,16*(K+1));beta=rho/32;kd=c/4
    alpha=min(Q(1),delta_MS*c**5/128)
    ch=(rho/16)**2/(8*(n+2*J));kap=ch/(6*A);kh=kap/(8*n)
    ah=min(Q(1),delta_MS*kap**6/(2*n))
    L=96*(delta+1)/rho
    r0=max(int(base["sufficient_integer_r0"]),ceil(Q(k0)/kd)**5,
           ceil(Q(k0)/kh)**17,ceil(2/alpha),ceil(4*A/(ah*ch)))
    assert kd**33*r0**8>=k0**33 and kh**33*r0**2>=k0**33
    assert 2*J/(Q(K+1))<=rho/32 and alpha<=delta_MS*c**5/128
    return dict(balance=balance,C0=str(C0),c0=str(c0),C_MS=str(C_MS),delta_MS=str(delta_MS),k0=k0,
                rho=str(rho),delta=str(delta),w=str(w),n=n,A=A,J=J,K=K,c=str(c),beta=str(beta),
                kd=str(kd),alpha=str(alpha),ch=str(ch),kap=str(kap),kh=str(kh),ah=str(ah),
                degree_cap_coefficient=str(L),predeletion=str(rho/16),small_total=str(7*rho/16),
                count_lower=str(min(ah*ch/4,alpha*beta/2,delta,w/16)),
                base_r0=base["sufficient_integer_r0"],r0_hex=hex(r0),
                powers={k:str(v) for k,v in exponents(ETA,EPS).items()},
                FORMAL_ONLY=True,external_numeric_constants_unknown=True)


def graph(case,active):
    adj=defaultdict(set);own={}
    for i in active:
        p,l=case["flags"][i];a,b=case["f"][p];x,y=case["g"][l]
        for u,v in (((a,x),(b,y)),((a,y),(b,x))):
            e=tuple(sorted((u,v)));assert e not in own
            own[e]=i;adj[u].add(v);adj[v].add(u)
    return adj,own


def paths(adj):
    """Proper three paths indexed by unordered endpoints and literal middle edges."""
    out=defaultdict(Counter)
    for x in sorted(adj):
        for y in sorted(adj[x]):
            for u,v in product(adj[x],adj[y]):
                if u>=v:continue
                P=(u,x,y,v)
                if any(len({z[j] for z in P})!=4 for j in (0,1)):continue
                out[u,v][tuple(sorted((x,y)))]+=1
    assert all(1<=n<=2 for row in out.values() for n in row.values())
    return out


def block(case,row,ends,own):
    from gio_uniform_four_codegree import independent_owners,coherent_cut
    from gio_d6_balance import ordinary_cycles,thin
    by=defaultdict(list)
    for e in row:by[own[e]].append(e)
    independent,J=independent_owners(case,sorted(by))
    cut,bits=coherent_cut(case,independent)
    picked=[(*min(by[i]),i) for i in cut]
    assert picked
    P=sum(row.values());m=len(picked);v=len({x for u,w,i in picked for x in (u,w)})
    assert 2*len(row)>=P and 2*len(by)>=len(row)
    found=ordinary_cycles(picked);E=sorted(found)
    T=len(E)//2 if len(E)>=2 else len(E)
    rec=thin(case["n"],E,T)
    return dict(endpoints=[list(x) for x in ends],p=P,middle_edges=len(row),eligible=sorted(by),
                conflicts=J,independent=independent,cut=cut,
                bits=[{str(k):v for k,v in d.items()} for d in bits],
                edges=[[list(u),list(v),i] for u,v,i in picked],m=m,v=v,
                cycles=[list(e) for e in E],thinning=rec)


def finish(n,E,cap,target):
    from gio_rooted_codegrees import degree_cap_extract
    rec=degree_cap_extract(n,E,cap,target)
    sat=set(rec["saturated"])
    left=[list(e) for e in E if not sat.intersection(e)] if rec["status"]=="MAXIMAL_SHORTFALL" else None
    if left is not None:
        assert len(left)<target and len(sat)*cap<=6*len(rec["selected"])
    return dict(extraction=rec,after_saturation=left)


def run(case,h,budget,cap,target):
    if any(type(x) is not int or x<1 for x in (h,budget,cap,target)):raise ValueError("positive integers")
    active=set(case["core"]);removed=set();blocks=[];chosen=[]
    E={tuple(e) for k,e in case["edges"] if k=="D6"}
    while len(removed)<budget:
        adj,own=graph(case,active);P=paths(adj)
        high=[(sum(row.values()),ends) for ends,row in P.items() if sum(row.values())>h]
        if not high:break
        count,ends=min(high,key=lambda z:(-z[0],z[1]))
        z=block(case,P[ends],ends,own);take=set(z["cut"])
        assert take<=active and not take&removed
        assert set(map(tuple,z["cycles"]))<=E
        chosen.extend(tuple(z["cycles"][i]) for i in z["thinning"]["selected"])
        removed|=take;active-=take;blocks.append(z)
    assert len(set(chosen))==len(chosen)
    adj,own=graph(case,active);P=paths(adj);pmax=max((sum(v.values()) for v in P.values()),default=0)
    D=max(map(len,adj.values()),default=0)
    remainder=sorted(e for e in E if set(e)<=active)
    ranks={str(j):max(Counter(z for e in remainder for z in combinations(e,j)).values(),default=0) for j in (3,4,5)}
    if len(removed)>=budget:
        mode="DENSE_MASS";tail=None
    else:
        assert pmax<=h and ranks["3"]<=h+8*D+128 and ranks["4"]<=max(D,18) and ranks["5"]<=1
        tail=finish(case["n"],remainder,cap,target)
        mode="SPARSE_D6" if tail["after_saturation"] is None else "SPARSE_SHORTFALL"
    return dict(h=h,budget=budget,cap=cap,target=target,mode=mode,blocks=blocks,
                removed=sorted(removed),active=sorted(active),block_selected=[list(e) for e in sorted(chosen)],
                remaining_pmax=pmax,remaining_degree=D,remaining_ranks=ranks,
                remaining_D6=[list(e) for e in remainder],tail=tail)


def analyze(case):
    keys=("kind","scheme","mask","n","s","t","available","core","flags","f","g","edges","graph_sha256")
    c={k:case[k] for k in keys};r=min(c["s"],c["t"])
    T=max(1,sum(k=="D6" for k,e in c["edges"])//2)
    B=max(1,(len(c["core"])+7)//8)
    c["receipts"]=[run(c,h,B,r*r,T) for h in (1,2,4,8,16)]
    return c


def synthetic_control():
    """Positive dense-block mechanics on a paired K4,4, NOT a GQ."""
    labels=[list(e) for e in product(range(4),range(4,8))]
    flags=[[i,i] for i in range(16)];E=[]
    for L,R in product(combinations(range(4),3),combinations(range(4,8),3)):
        for omitted in permutations(R):
            E.append(sorted(4*a+b-4 for a,b in product(L,R) if b!=omitted[L.index(a)]))
    E.sort();assert len(E)==96 and len({tuple(e) for e in E})==96
    A=list(range(16));edges=[["D6",e] for e in E]
    raw=json.dumps([16,A,edges],separators=(",",":"),ensure_ascii=True).encode("ascii")
    c=dict(kind="synthetic-K44",scheme="paired-diagonal",mask="full",n=16,s=3,t=3,
           available=A,core=A,flags=flags,f=labels,g=labels,edges=edges,
           graph_sha256=hashlib.sha256(raw).hexdigest())
    out=analyze(c)
    assert all(len(z["blocks"])==1 and len(z["blocks"][0]["cycles"])==6
               and len(z["block_selected"])==3 for z in out["receipts"][:4])
    return out


@lru_cache(maxsize=1)
def certificate():
    from gio_d6_pair_concentration import certificate as parent
    from gio_dense_neighborhood_verify import verify,verify_ledger
    p=parent();cases=[]
    for row in p["cases"]:
        c=analyze(json.loads(json.dumps(row)));verify(c);cases.append(c)
    control=synthetic_control();verify(control)
    ledgers=[formal_ledger(b) for b in (1,2,3)]
    for z in ledgers:verify_ledger(z)
    return dict(schema="mathlab.gio002.dense-neighborhood.v1",parent=PARENT,cases=cases,synthetic_control=control,formal_ledgers=ledgers,
                claim="UNIFORM_SUBQUADRATIC_RANK3_PROOF_CANDIDATE",
                uniform_subquadratic_rank2=False,joint_rank4_7_5=False,
                finite_profiles_not_asymptotic=True,container_theorem=False,general_ASET_exponent=False)


if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--out",default="gio-dense-neighborhood.json")
    c=certificate();Path(ap.parse_args().out).write_text(json.dumps(c,sort_keys=True,separators=(",",":"))+"\n")
    for x in c["cases"]:
        print("DENSE",x["kind"],x["scheme"],x["mask"],[(z["h"],z["mode"],len(z["blocks"]),len(z["removed"]),
            len(z["block_selected"]),z["remaining_pmax"],len(z["remaining_D6"])) for z in x["receipts"]])
