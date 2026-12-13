"""FULL pencil energy and conditional LOW pair balancing."""
from collections import Counter,defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations
from math import isqrt
from pathlib import Path
import argparse
import json

PARENT="9ec970b28c0be0187603afecee75125772309aa4"
ROLES=("AA","RR","middle_anchor_middle_residual","middle_anchor_outer_residual",
       "outer_anchor_middle_residual","outer_anchor_outer_residual")


def pencil_counts(flags,f,g):
    X=Counter((l,x) for p,l in flags for x in f[p])
    Y=Counter((p,y) for p,l in flags for y in g[l])
    return X,Y


def coordinate_cap(adj):
    return max((n for u,nb in adj.items() for j in (0,1)
                for n in Counter(v[j] for v in nb).values()),default=0)


def caps(R,D,H,a,k):
    """Role-specific bounds for fixed unordered original pair after filters."""
    return dict(AA=2*R*a,RR=96*max(1,D),
                middle_anchor_middle_residual=8*D*H**2,
                middle_anchor_outer_residual=8*H**2*a,
                outer_anchor_middle_residual=32*k*k,
                outer_anchor_outer_residual=16*R*H*a)


def pair_roles(anchors,res):
    L,M,R=anchors
    for pair in combinations(anchors,2):yield tuple(sorted(pair)),"AA"
    for pair in combinations(res,2):yield tuple(sorted(pair)),"RR"
    for i,a in enumerate(anchors):
        for j,e in enumerate(res):
            k=("middle" if i==1 else "outer")+"_anchor_"+("middle" if j==1 else "outer")+"_residual"
            yield tuple(sorted((a,e))),k


def analyze(p,m):
    from gio_resilience import source_first_bbo,anchor_ids
    from hyp105_aa4_branch_a_integrated_referee import actual_edges
    from gio_rooted_codegrees import degree_cap_extract
    from gio_rooted_codegree_verify import verify_extraction
    from gio_low_triple_tails import rank_max
    A=frozenset(p["available"]);C=frozenset(p["core"]);adj,own=actual_edges(m,C)
    E=[tuple(e) for k,e in p["edges"] if k=="BBo_produced"]
    B=source_first_bbo(m,A,C);assert sorted(B)==E
    X,Y=pencil_counts(p["flags"],p["f"],p["g"])
    flags=p["flags"];f=p["f"];g=p["g"];s,t=p["s"],p["t"]
    # Independent conflict count from FULL pencil pair collisions.
    eJ=sum(v*(v-1)//2 for v in (*X.values(),*Y.values()))
    energy=sum(v*v for v in (*X.values(),*Y.values()))
    assert energy==4*len(flags)+2*eJ
    D=max(map(len,adj.values()),default=0);k=coordinate_cap(adj)
    K=max((sum(i!=j and (flags[i][0]==flags[j][0] and bool(set(g[flags[i][1]])&set(g[flags[j][1]]))
                   or flags[i][1]==flags[j][1] and bool(set(f[flags[i][0]])&set(f[flags[j][0]]))) for j in C)
           for i in C),default=0)
    assert k<=K+1
    def multiplicity(q,r,p0,l):
        return max(*(X[l,x] for x in f[q]),*(Y[p0,y] for y in g[r]))
    proj={tuple(sorted(anchor_ids(m,q,r))):multiplicity(q,r,p0,l)
          for (q,r),(p0,l) in m["projection"].items()}
    assert len(proj)==len(m["projection"])
    records=[]
    for e in E:
        path=min(B[e]);res=tuple(own[tuple(sorted((u,v)))] for u,v in zip(path,path[1:]))
        q=m["point_by_pair"][tuple(sorted((path[0][0],path[-1][0])))]
        r=m["line_by_pair"][tuple(sorted((path[0][1],path[-1][1])))]
        anc=anchor_ids(m,q,r);T=tuple(sorted(anc))
        records.append(dict(anchors=list(anc),residual=list(res),path=[list(u) for u in path],
                            pencil_max=proj[T]))
    ae=p["moments"]["anchor_squared"]
    counts=Counter(tuple(sorted(row["anchors"])) for row in records)
    assert ae==sum(v*v for v in counts.values())
    receipts=[]
    for prior in p["receipts"]:
        H=prior["h"];a=prior["a"];R=max(s,t)
        highX=sum(v for v in X.values() if v>H);highY=sum(v for v in Y.values() if v>H)
        bad_projections=sum(v>H for v in proj.values())
        assert bad_projections<=s*t*(highX+highY)
        assert (H+1)*(highX+highY)<=energy
        bad=[i for i,row in enumerate(records) if row["pencil_max"]>H]
        assert len(bad)**2<=bad_projections*ae
        good=sorted(set(prior["retained"])-set(bad));edges=[E[i] for i in good]
        loads={role:Counter() for role in ROLES};full=Counter()
        for i in good:
            row=records[i]
            for pair,role in pair_roles(row["anchors"],row["residual"]):
                loads[role][pair]+=1;full[pair]+=1
        bounds=caps(R,D,H,a,k);maxima={role:max(c.values(),default=0) for role,c in loads.items()}
        assert all(maxima[role]<=bounds[role] for role in ROLES)
        assert sum(sum(c.values()) for c in loads.values())==15*len(good)
        assert max(full.values(),default=0)==rank_max(edges,2)<=sum(bounds.values())
        assert rank_max(edges,3)<=prior["delta3"] and rank_max(edges,4)<=prior["delta4"]
        rec=degree_cap_extract(p["n"],edges,max(1,R*R),len(edges));verify_extraction(p["n"],edges,rec)
        receipts.append(dict(H=H,a=a,prior_retained=prior["retained"],high_point_mass=highX,
            high_line_mass=highY,bad_projections=bad_projections,bad=bad,
            tail_upper=isqrt(bad_projections*ae),retained=good,role_caps=bounds,role_maxima=maxima,
            role_mass={role:sum(c.values()) for role,c in loads.items()},delta2=rank_max(edges,2),
            delta3=rank_max(edges,3),delta4=rank_max(edges,4),extraction=rec))
    out={key:p[key] for key in ("kind","scheme","mask","n","s","t","available","core","flags","f","g","edges","graph_sha256")}
    out.update(energy=energy,conflicts=eJ,core_conflict_degree=K,coordinate_cap=k,
               physical_degree=D,anchor_squared=ae,records=records,receipts=receipts)
    return out


def ceil(x):return -(-x.numerator//x.denominator)


def formal_ledger(balance=1,C0=Q(1),c0=Q(1)):
    from gio_generalized_gq import balanced_ledger
    from gio_low_triple_tails import formal_ledger as parent
    base=balanced_ledger(balance,C0,c0);old=parent(balance,C0,c0)
    w=Q(old["w"]);rho=Q(old["rho"]);n=old["n"];J0=base["combined_J_upper"]
    K=base["max_source_conflict_degree"];T=int(old["T"]);a=int(old["a"])
    A=int(old["anchor_coefficient"]);B=balance**2*(4*n+2*J0)*A
    H=ceil(256*Q(B)/(w*w))
    assert Q(B,H+1)<=w*w/256
    bounds=caps(balance,T,H,a,K+1)
    return dict(balance=balance,C0=str(C0),c0=str(c0),FORMAL_ONLY=True,
        external_numeric_constants_unknown=True,base_r0=old["base_r0"],w=str(w),rho=str(rho),
        n=n,J0=J0,K=K,T=str(T),a=str(a),h=old["h"],anchor_coefficient=str(A),
        pencil_coefficient=str(B),H=str(H),retained_coefficient=str(w/16),
        predeletion_coefficient=str(rho/2),degree1_coefficient=str(12*(w/16+1)/rho+1),
        degree2_coefficient=str(sum(bounds.values())),degree3_coefficient=old["degree3_coefficient"],
        degree4_coefficient=old["degree4_coefficient"])


@lru_cache(maxsize=1)
def certificate():
    from gio_low_triple_tails import certificate as parent
    from gio_resilience import model as old
    from gio_generalized_gq import model
    from gio_pair_pencil_verify import verify,verify_ledger
    cases=[]
    for p in parent()["cases"]:
        m=dict(old(2,p["scheme"],"full"),t=2) if p["kind"]=="original-W32" else model(p["kind"],p["scheme"])
        c=analyze(p,m);verify(c);cases.append(c)
    ledgers=[formal_ledger(b) for b in (1,2,3)]
    for x in ledgers:verify_ledger(x)
    return dict(schema="mathlab.gio002.pair-pencil.v1",parent=PARENT,cases=cases,formal_ledgers=ledgers,
        claim="CONDITIONAL_LOW_BBO_LINEAR_RANK2_TO_4_PROOF_CANDIDATE",
        finite_checks_not_all_order_proof=True,uniform_subquadratic_rank2=False,
        container_theorem=False,general_ASET_exponent=False)


if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--out",default="gio-pair-pencil.json")
    c=certificate();Path(ap.parse_args().out).write_text(json.dumps(c,indent=2,sort_keys=True)+"\n")
    for x in c["cases"]:
        print("PAIR",x["kind"],x["scheme"],x["mask"],"energy",x["energy"],"coordinate",x["coordinate_cap"],
              "receipts",[(z["H"],z["bad_projections"],len(z["bad"]),len(z["retained"]),z["delta2"],
                          z["delta3"],z["delta4"],len(z["extraction"]["selected"])) for z in x["receipts"]])
