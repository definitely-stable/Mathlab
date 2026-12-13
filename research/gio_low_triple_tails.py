"""Rank-three concentration, LOW BBo filtering and resilient extraction ledger."""
from collections import Counter,defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import argparse
import json

PARENT="77d3cc7b7b89b01726e26af1f1a2a21aafed4d66"
THRESHOLDS=(1,2,4,8)


def edge(u,v):
    return tuple(sorted((u,v)))


def proper3_counts(adj):
    """Unordered endpoint counts by oriented middle edge, canonical ends."""
    out=Counter()
    for x in adj:
        for y in adj[x]:
            for u in adj[x]:
                for v in adj[y]:
                    if u>=v:continue
                    p=(u,x,y,v)
                    if any(len({z[j] for z in p})!=4 for j in (0,1)):continue
                    out[u,v]+=1
    return out


def role_tables(case,m,adj,own):
    from gio_resilience import source_first_bbo,anchor_ids
    from gio_double_path import retained_context,common_pair_index
    from gio_triple_contexts import path3
    A=frozenset(case["available"]);C=frozenset(case["core"])
    bbo=source_first_bbo(m,A,C)
    E=[tuple(e) for k,e in case["edges"] if k=="BBo_produced"]
    assert sorted(bbo)==E
    P=proper3_counts(adj);gamma=common_pair_index(adj)
    anchors=defaultdict(set);four=defaultdict(set);four_ep={};pencil=defaultdict(set)
    d6_paths=defaultdict(set);d6_ep={}
    for i,e in enumerate(E):
        path=min(bbo[e]);q=m["point_by_pair"][tuple(sorted((path[0][0],path[-1][0])))]
        r=m["line_by_pair"][tuple(sorted((path[0][1],path[-1][1])))]
        L,M,R=anchor_ids(m,q,r);T=tuple(sorted((L,M,R)))
        anchors[T].add(i)
        for u,v in ((path[0],path[1]),(path[-2],path[-1])):
            outer=own[edge(u,v)];F=tuple(sorted((*T,outer)))
            kind,_,ep,_=retained_context(m,F,own)
            assert kind=="BBo_produced"
            four[F].add(i)
            if F in four_ep:assert four_ep[F]==ep
            four_ep[F]=ep
            for pair in ((L,M),(M,R)):
                pencil[tuple(sorted((*pair,outer)))].add(F)
    ar=[]
    for T,ids in sorted(anchors.items()):
        cp=Counter(m["flags"][i][0] for i in T);cl=Counter(m["flags"][i][1] for i in T)
        q=next(x for x,n in cp.items() if n==1);r=next(x for x,n in cl.items() if n==1)
        a,b=m["f"][q];c,d=m["g"][r]
        raw=P[edge((a,c),(b,d))]+P[edge((a,d),(b,c))]
        assert len(ids)<=raw
        ar.append(dict(triple=list(T),raw=raw,degree=len(ids)))
    fr=[];contexts=Counter()
    for F,ids in sorted(four.items()):
        ep=four_ep[F];c=gamma[ep];assert len(ids)<=c
        contexts[ep]+=1
        fr.append(dict(four=list(F),endpoints=[list(x) for x in ep],gamma=c,degree=len(ids)))
    assert all(k<=len(adj[u])+len(adj[v]) for (u,v),k in contexts.items())
    R=max(case["s"],case["t"]);pr=[]
    for T,Fs in sorted(pencil.items()):
        ids=set().union(*(four[F] for F in Fs))
        assert len(Fs)<=2*R and len(ids)==sum(len(four[F]) for F in Fs)
        pr.append(dict(triple=list(T),four_count=len(Fs),degree=len(ids)))
    for row in case["rows"]:
        T=tuple(row["triple"]);k=row["context"]
        if k=="anchor3":assert len(anchors[T])==row["classes"]["BBo_anchor3"]
        elif k=="adjacent_anchor_outer":
            assert sum(len(four[F]) for F in pencil[T])==row["classes"]["BBo_adjacent_outer"]
        elif k=="residual_path3" and row["classes"].get("D6_path3",0):
            path,_=path3(m,T,own);ep=edge(path[0],path[-1]);d6_ep[T]=ep
            assert row["raw_candidates"]==P[ep]
            d6_paths[T]={tuple(e) for role,e in row["completions"] if role=="D6_path3"}
    assert sum(map(len,anchors.values()))==len(E)
    assert sum(map(len,four.values()))==2*len(E)
    assert sum(x["degree"] for x in pr)==4*len(E)
    assert sum(map(len,pencil.values()))==2*len(four)
    energy2=sum(c*c for c in gamma.values())
    energy3=sum(c*c for c in P.values())
    cubic3=sum(c**3 for c in P.values())
    D=max(map(len,adj.values()),default=0)
    ae=sum(x["degree"]**2 for x in ar);fe=sum(x["degree"]**2 for x in fr)
    pe=sum(x["degree"]**2 for x in pr)
    assert ae<=2*energy3 and fe<=2*D*energy2 and pe<=4*R*fe<=8*R*D*energy2
    return dict(E=E,anchors=anchors,four=four,four_ep=four_ep,pencil=pencil,
                d6_paths=d6_paths,d6_ep=d6_ep,P=P,gamma=gamma,D=D,R=R,
                output=dict(anchors=ar,four=fr,pencil=pr,
                            moments=dict(gamma2=energy2,path3_squared=energy3,path3_cubed=cubic3,
                                         anchor_squared=ae,four_squared=fe,pencil_squared=pe)))


def rank_max(edges,j):
    return max(Counter(t for e in edges for t in combinations(e,j)).values(),default=0)


def filter_receipt(n,tables,h,a,p):
    from gio_rooted_codegrees import degree_cap_extract
    from gio_rooted_codegree_verify import verify_extraction
    E=tables["E"];four=tables["four"];P=tables["P"];gamma=tables["gamma"]
    D=tables["D"];R=tables["R"];mom=tables["output"]["moments"]
    common_bad=set().union(*(ids for F,ids in four.items() if gamma[tables["four_ep"][F]]>h))
    anchor_bad=set().union(*(ids for T,ids in tables["anchors"].items() if len(ids)>a))
    pencil_bad=set().union(*(set().union(*(four[F] for F in Fs)) for Fs in tables["pencil"].values()
                             if sum(len(four[F]) for F in Fs)>p))
    bad_d6=set().union(*(ids for T,ids in tables["d6_paths"].items() if P[tables["d6_ep"][T]]>h))
    limits=dict(common=2*D*mom["gamma2"]//(h+1),anchor=2*mom["path3_squared"]//(a+1),
                pencil=8*R*D*mom["gamma2"]//(p+1),D6=mom["path3_cubed"]//(h+1))
    assert len(common_bad)<=limits["common"] and len(anchor_bad)<=limits["anchor"]
    assert len(pencil_bad)<=limits["pencil"] and len(bad_d6)<=limits["D6"]
    good=[i for i in range(len(E)) if i not in common_bad|anchor_bad]
    edges=[E[i] for i in good];load=Counter(t for e in edges for t in combinations(e,3))
    anchor_max=max((load[T] for T in tables["anchors"]),default=0)
    pencil_max=max((load[T] for T in tables["pencil"]),default=0)
    assert anchor_max<=a and pencil_max<=2*R*h
    d3=rank_max(edges,3);d4=rank_max(edges,4)
    assert d3<=max(1,a,2*R*h,1152*max(1,D)+192*R)
    assert rank_max(edges,5)<=1 and d4<=max(18,3*(R+1),h)
    # Finite illustration, not the asymptotic resilience-derived cap.
    rec=degree_cap_extract(n,edges,max(1,R*R),len(edges))
    verify_extraction(n,edges,rec)
    return dict(h=h,a=a,p=p,removed_common=len(common_bad),removed_anchor=len(anchor_bad),
                removed_pencil=len(pencil_bad),removed_D6=len(bad_d6),limits=limits,
                retained=good,anchor_max=anchor_max,pencil_max=pencil_max,
                delta3=d3,delta4=d4,extraction=rec)


def resilient_target(base_target,bad_upper,budget):
    """A fixed bad set loses at most bad_upper in EVERY surviving mask."""
    if any(type(x) is not int or x<0 for x in (base_target,bad_upper,budget)):
        raise ValueError("nonnegative integral parameters")
    T=max(0,base_target-bad_upper)
    return dict(target=T,cap=max(1,(6*T+budget)//(budget+1)))


def ceil(x):
    return -(-x.numerator//x.denominator)


def formal_ledger(balance=1,C0=Q(1),c0=Q(1)):
    from gio_generalized_gq import balanced_ledger,sqrtceil
    base=balanced_ledger(balance,C0,c0)
    w=Q(base["walk_lower"]);rho=Q(base["rho"])
    T=int(base["T"]);n=base["N_upper"];L6=int(base["L6"]);q2=base["q2"];q3=base["q3"]
    B=T*q2*q2*sqrtceil(n*L6);A=q3*q3*L6
    h=ceil(16*Q(B)/w);a=ceil(16*Q(A)/w)
    assert Q(B,h+1)<=w/16 and Q(A,a+1)<=w/16
    return dict(balance=balance,C0=str(C0),c0=str(c0),FORMAL_ONLY=True,
                external_numeric_constants_unknown=True,base_r0=base["sufficient_integer_r0"],
                w=str(w),rho=str(rho),T=str(T),n=n,L6=str(L6),q2=q2,q3=q3,
                common_coefficient=str(B),anchor_coefficient=str(A),h=str(h),a=str(a),
                retained_coefficient=str(w/8),predeletion_coefficient=str(rho/2),
                degree1_coefficient=str(12*(w/8+1)/rho+1),
                degree3_coefficient=str(max(1,a,2*balance*h,1152*T+192*balance)),
                degree4_coefficient=str(max(18,3*(balance+1),h)))


def analyze(case,m):
    from hyp105_aa4_branch_a_integrated_referee import actual_edges
    adj,own=actual_edges(m,frozenset(case["core"]))
    tab=role_tables(case,m,adj,own)
    result={k:case[k] for k in ("kind","scheme","mask","n","s","t","available","core","flags","f","g","edges","graph_sha256")}
    result.update(tab["output"],physical_degree=tab["D"],
                  receipts=[filter_receipt(case["n"],tab,h,h,h) for h in THRESHOLDS])
    return result


@lru_cache(maxsize=1)
def certificate():
    from gio_triple_contexts import certificate as parent
    from gio_resilience import model as old
    from gio_generalized_gq import model
    from gio_low_triple_tails_verify import verify,verify_ledger
    cases=[]
    for p in parent()["cases"]:
        m=dict(old(2,p["scheme"],"full"),t=2) if p["kind"]=="original-W32" else model(p["kind"],p["scheme"])
        c=analyze(p,m);verify(c);cases.append(c)
    ledgers=[formal_ledger(b) for b in (1,2,3)]
    for x in ledgers:verify_ledger(x)
    return dict(schema="mathlab.gio002.low-triple-tails.v1",parent=PARENT,cases=cases,formal_ledgers=ledgers,
                claim="CONDITIONAL_RESILIENT_LOW_BBO_LINEAR_RANK3_PROOF_CANDIDATE",
                finite_checks_not_all_order_proof=True,uniform_subquadratic_rank3=False,
                general_ASET_exponent=False,container_theorem=False)


if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--out",default="gio-low-triple-tails.json")
    c=certificate();Path(ap.parse_args().out).write_text(json.dumps(c,indent=2,sort_keys=True)+"\n")
    for x in c["cases"]:
        print("LOW3",x["kind"],x["scheme"],x["mask"],"moments",x["moments"],
              "contexts",tuple(len(x[k]) for k in ("anchors","four","pencil")),
              "retained",[(z["h"],len(z["retained"]),z["delta3"],z["delta4"],len(z["extraction"]["selected"]),z["removed_D6"]) for z in x["receipts"]])
