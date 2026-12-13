"""Threshold dichotomy for uniform rank-four balance; exact finite witnesses."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations
from math import comb
from pathlib import Path
import argparse
import json

PARENT="5b9b9ebfdcd60987e7e9a41a65eaedac4a73accb"
ETA=Q(2,5)


def ceil(x):
    return -(-x.numerator//x.denominator)


def exponents(eta):
    if type(eta) is not Q or not 0<eta<=1:
        raise ValueError("eta must be an exact rational in (0,1]")
    return dict(low4=1+eta,high2=2-eta/2,high3=2-eta,
                high4=2-3*eta/2,uniform4=max(1+eta,2-3*eta/2))


def formal_ledger(balance=1,C0=Q(1),c0=Q(1),C_MS=Q(1),delta_MS=Q(1),k0=1):
    """Formal existential constants, never numerical external qualifications."""
    from gio_generalized_gq import balanced_ledger
    if (type(C_MS) is not Q or C_MS<1 or type(delta_MS) is not Q
            or not 0<delta_MS<=1 or type(k0) is not int or k0<1):
        raise ValueError("invalid external MS constants")
    base=balanced_ledger(balance,C0,c0)
    rho,delta=Q(base["rho"]),Q(base["delta"])
    n,A0,J0=(base[k] for k in ("N_upper","physical_vertex_upper","combined_J_upper"))
    lam=rho/4;zcap=rho/16;remaining=rho-zcap-lam
    a=lam/2-zcap
    c=a*a/(8*(n+2*J0))
    kappa=c/(6*A0)
    K=kappa/(8*n) # <= kappa/(8*n)^(1/3)
    alpha=min(Q(1),delta_MS*kappa**6/(2*n))
    r0=max(int(base["sufficient_integer_r0"]),ceil(Q(k0)/K)**8,
           ceil(4*A0/(alpha*c)))
    assert remaining==11*rho/16 and a==rho/16
    assert 0<K<=1 and alpha*n<=delta_MS*kappa**6/2
    assert K**15*r0**2>=k0**15
    assert alpha*c*r0**3>=4*A0
    return dict(balance=balance,C0=str(C0),c0=str(c0),C_MS=str(C_MS),
                delta_MS=str(delta_MS),k0=k0,rho=str(rho),delta=str(delta),
                n=n,A0=A0,J0=J0,heavy_mass=str(lam),predeletion=str(zcap),
                low_remaining=str(remaining),high_owner_lower=str(a),
                F0_edge_lower=str(c),kappa=str(kappa),density_lower=str(K),
                alpha=str(alpha),count_lower=str(min(delta,alpha*c/4)),
                count_upper=str(max(delta+1,alpha*n)),
                low_degree_coefficient=str(6*(delta+1)/remaining+1),
                low4_coefficient=18+3*(balance+1)+1,
                high_coefficients={str(j):str(1+8*comb(6,j)*alpha*C_MS/delta_MS/K**(2*(j-1)))
                                   for j in range(1,5)},
                r0=str(r0),base_r0=base["sufficient_integer_r0"],
                exponent={k:str(v) for k,v in exponents(ETA).items()},
                FORMAL_ONLY=True,external_numeric_constants_unknown=True)


def floor_power(r,num=7,den=5):
    if any(type(x) is not int or x<1 for x in (r,num,den)):
        raise ValueError("positive exact integer parameters required")
    lo,hi=0,r**num+1
    while lo+1<hi:
        mid=(lo+hi)//2
        if mid**den<=r**num:lo=mid
        else:hi=mid
    return lo


def full_graph(case):
    adj=defaultdict(set);owners={}
    for i,(p,l) in enumerate(case["flags"]):
        a,b=case["f"][p];c,d=case["g"][l]
        for u,v in (((a,c),(b,d)),((a,d),(b,c))):
            e=tuple(sorted((u,v)))
            assert e not in owners
            owners[e]=i;adj[u].add(v);adj[v].add(u)
    return adj,owners


def conflict(case,i,j):
    p,l=case["flags"][i];q,k=case["flags"][j]
    return (p==q and bool(set(case["g"][l])&set(case["g"][k]))) or (
            l==k and bool(set(case["f"][p])&set(case["f"][q])))


def independent_owners(case,eligible):
    graph={i:set() for i in eligible}
    for i,j in combinations(sorted(eligible),2):
        if conflict(case,i,j):graph[i].add(j);graph[j].add(i)
    e=sum(map(len,graph.values()))//2;remaining=set(eligible);chosen=[]
    while remaining:
        i=min(remaining,key=lambda j:(len(graph[j]&remaining),j))
        chosen.append(i);remaining-=(graph[i]|{i})
    assert len(chosen)*(len(eligible)+2*e)>=len(eligible)**2
    return sorted(chosen),e


def coherent_cut(case,independent):
    pairs=[(tuple(case["f"][case["flags"][i][0]]),
            tuple(case["g"][case["flags"][i][1]])) for i in independent]
    bits=[{},{}]
    def probability(pair,j):
        a,b=pair;d=bits[j]
        return Q(int(d[a]!=d[b])) if a in d and b in d else Q(1,2)
    def value():
        return sum((probability(p[0],0)*probability(p[1],1) for p in pairs),Q(0))
    for j in (0,1):
        for x in sorted({x for p in pairs for x in p[j]}):
            bits[j][x]=0;a=value()
            bits[j][x]=1;b=value()
            bits[j][x]=int(b>a)
    chosen=[i for i,p in zip(independent,pairs) if all(bits[j][p[j][0]]!=bits[j][p[j][1]] for j in (0,1))]
    assert 4*len(chosen)>=len(independent)
    return chosen,bits


def high_witness(case,heavy_edges,Qset):
    """Finite mechanics only: core eligibility can be stricter than theorem A."""
    from gio_d6_balance import partition_right,ordinary_cycles
    by_owner=defaultdict(list)
    for (u,v),i in heavy_edges.items():
        if i in case["core"]:by_owner[i].append((u,v))
    eligible=sorted(by_owner)
    independent,J=independent_owners(case,eligible)
    cut,bits=coherent_cut(case,independent)
    choices=[]
    for i in cut:
        u,v=min(by_owner[i])
        if u not in Qset:u,v=v,u
        assert u in Qset
        choices.append((u,v,i))
    majority=int(sum(bits[0][u[0]]==1 for u,v,i in choices)>len(choices)/2)
    picked=[(u,v,i) for u,v,i in choices if bits[0][u[0]]==majority]
    assert 2*len(picked)>=len(choices)
    U=sorted({u for u,v,i in picked});Y=sorted({v for u,v,i in picked})
    blocks=[];all_cycles=[]
    known={tuple(e) for k,e in case["edges"] if k=="D6"}
    for right in partition_right(U,Y) if U else []:
        R=set(right);part=[(u,v,i) for u,v,i in picked if v in R]
        cycles=ordinary_cycles(part)
        assert set(cycles)<=known
        blocks.append(dict(right=[list(y) for y in right],m=len(part),v=len(U)+len(right),
                           cycles=[list(e) for e in sorted(cycles)]))
        all_cycles.extend(cycles)
    assert len(all_cycles)==len(set(all_cycles))
    assert sum(x["m"] for x in blocks)==len(picked)
    assert sum(x["v"] for x in blocks)<=len(U)+2*len(Y)
    return dict(eligible=eligible,conflicts=J,independent=independent,cut=cut,
                bits=[{str(k):v for k,v in z.items()} for z in bits],
                majority=majority,edges=[[list(u),list(v),i] for u,v,i in picked],
                left=[list(u) for u in U],right=[list(v) for v in Y],blocks=blocks,
                cycles_total=len(all_cycles))


def split(case,threshold,mass_cut):
    from gio_rooted_codegrees import degree_cap_extract
    from gio_d6_balance import rank_max
    if any(type(x) is not int or x<1 for x in (threshold,mass_cut)):
        raise ValueError("positive integer threshold and mass required")
    adj,owner=full_graph(case)
    Qset={u for u,v in adj.items() if len(v)>threshold}
    heavy={e:i for e,i in owner.items() if set(e)&Qset}
    hit=set(heavy.values())
    assert len(heavy)<=2*len(hit) and len(hit)<=len(heavy)
    assert (threshold+1)*len(Qset)<=4*case["n"]
    row=dict(threshold=threshold,mass_cut=mass_cut,heavy_corners=[list(x) for x in sorted(Qset)],
             heavy_edges=len(heavy),hit_owners=sorted(hit),
             mode="HIGH" if len(heavy)>=mass_cut else "LOW")
    if row["mode"]=="HIGH":
        row["high"]=high_witness(case,heavy,Qset)
        return row
    A=sorted(set(case["available"])-hit);C=sorted(set(case["core"])-hit)
    edges=[e for k,e in case["edges"] if not hit.intersection(e)]
    degree=Counter(x for e,i in owner.items() if i in C for x in e)
    D=max(degree.values(),default=0)
    assert D<=threshold
    caps=rank_max(edges)
    upper=max(18,3*(case["s"]+1),3*(case["t"]+1),D)
    assert caps[4]<=upper
    rec=degree_cap_extract(case["n"],edges,min(case["s"],case["t"])**2,len(edges))
    row["low"]=dict(available=A,core=C,edges=edges,physical_degree=D,
                    rank4_upper=upper,rank4_actual=caps[4],extraction=rec)
    return row


@lru_cache(maxsize=1)
def certificate():
    from gio_d6_balance import certificate as parent
    from gio_uniform_four_codegree_verify import verify
    from gio_resilience import model as original_model,source_first_d6,source_first_bbo,physical_d6,physical_bbo
    from gio_generalized_gq import model
    cases=[]
    for p in parent()["cases"]:
        kind,scheme=p["kind"],p["scheme"]
        m=dict(original_model(2,scheme,"full"),t=2) if kind=="original-W32" else model(kind,scheme)
        case={k:p[k] for k in ("kind","scheme","mask","n","available","core","flags","f","g","edges","graph_sha256")}
        case.update(s=m["s"],t=m["t"])
        adj,_=full_graph(case);D=max(map(len,adj.values()))
        r=min(m["s"],m["t"])
        thresholds=sorted({1,max(1,floor_power(r)),max(1,D-1),D})
        # Deliberately finite illustrative mass cut, not rho_b or an external constant.
        case["receipts"]=[split(case,h,(case["n"]+1)//2) for h in thresholds]
        for row in case["receipts"]:
            if row["mode"]!="LOW":continue
            low=row["low"];A=frozenset(low["available"]);C=frozenset(low["core"])
            d=source_first_d6(m,C);b=source_first_bbo(m,A,C)
            assert d==physical_d6(m,C) and b==physical_bbo(m,A,C)
            assert set(d).isdisjoint(b) and sorted(set(d)|set(b))==[tuple(e) for e in low["edges"]]
        verify(case)
        cases.append(case)
    return dict(schema="mathlab.gio002.uniform-four-codegree.v1",parent=PARENT,cases=cases,
                claim="UNIFORM_RANK4_BALANCE_PROOF_CANDIDATE",
                formal_ledgers=[formal_ledger(b) for b in (1,2,3)],
                finite_mass_cut_is_not_asymptotic=True,finite_checks_not_all_order_proof=True,
                general_ASET_exponent=False,container_theorem=False)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",default="gio-uniform-four-codegree.json")
    args=ap.parse_args()
    c=certificate()
    Path(args.out).write_text(json.dumps(c,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    for x in c["cases"]:
        print("UNIFORM4",x["kind"],x["scheme"],x["mask"],"motifs",len(x["edges"]),
              "branches",[(z["threshold"],z["mode"],z["heavy_edges"],
                 len(z["low"]["edges"]) if z["mode"]=="LOW" else len(z["high"]["edges"]),
                 len(z["low"]["extraction"]["selected"]) if z["mode"]=="LOW" else z["high"]["cycles_total"])
                 for z in x["receipts"]])
