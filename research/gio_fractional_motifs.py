"""GIO finite motif codegrees and certified fractional primal/dual bounds."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations
from math import comb, floor, ceil
from pathlib import Path
import argparse
import json

from gio_fractional_motif_verify import COST, DENOMINATOR, graph_hash, parse_graph, verify_case

SCALE = 2**20
PARENT = "3c0b3c69d098ad0d5d5a9ec3fb9162a661e924f4"


def profiles(parsed):
    counts = [Counter() for _ in range(7)]
    postings = defaultdict(list)
    for idx, (ids, _) in enumerate(parsed):
        for i in ids:
            postings[i].append(idx)
        for j in range(1,7):
            counts[j].update(combinations(ids,j))
    # Independent intersection-side second moment identity, no signed event multiplicities.
    pair_overlap = Counter()
    for posting in postings.values():
        pair_overlap.update(combinations(posting,2))
    overlap = Counter(pair_overlap.values())
    overlap[0] = comb(len(parsed),2)-len(pair_overlap)
    out = {}
    for j in range(1,7):
        c = counts[j]
        assert sum(c.values()) == comb(6,j)*len(parsed)
        assert sum(comb(v,2) for v in c.values()) == sum(
            count*comb(k,j) for k,count in overlap.items() if k >= j)
        out[str(j)] = dict(positive_subsets=len(c), max_codegree=max(c.values(),default=0),
                           histogram={str(k):v for k,v in sorted(Counter(c.values()).items())})
    return out, {str(k):overlap.get(k,0) for k in range(7)}


def greedy(parsed, order):
    used = set()
    chosen = []
    for j in order:
        ids = set(parsed[j][0])
        if not ids & used:
            used |= ids
            chosen.append(j)
    return sorted(chosen)


def lp_bounds(n, parsed, weighted, use_lp):
    m = len(parsed)
    costs = [COST[kind] if weighted else 1 for _,kind in parsed]
    degree = Counter(i for ids,_ in parsed for i in ids)
    active = sorted(degree)
    p_candidates, d_candidates = [], []
    def add_p(x):
        if len(x)!=m or any(v<0 for v in x):
            return
        load = [Q(0)]*n
        for (ids,_),v in zip(parsed,x):
            for i in ids:
                load[i] += v
        if max(load,default=Q(0)) <= 1:
            p_candidates.append((sum(c*v for c,v in zip(costs,x)),x))
    def add_d(y):
        if len(y)!=n or any(v<0 for v in y) or any(y[i] for i in range(n) if i not in degree):
            return
        if all(sum(y[i] for i in ids)>=c for (ids,_),c in zip(parsed,costs)):
            d_candidates.append((sum(y),y))
    orders = [range(m), sorted(range(m),key=lambda j:(-costs[j],parsed[j])),
              sorted(range(m),key=lambda j:(sum(degree[i] for i in parsed[j][0]),-costs[j],parsed[j]))]
    for order in orders:
        selected = set(greedy(parsed,order))
        add_p([Q(int(i in selected)) for i in range(m)])
        cover = {i for j in selected for i in parsed[j][0]}
        y = [Q(0)]*n
        for (ids,_),c in zip(parsed,costs):
            for i in ids:
                if i in cover:
                    y[i] = max(y[i],Q(c))
        add_d(y)
    add_p([Q(1,max(degree.values(),default=1))]*m)
    # Per-vertex max incident cost /6 is a valid cover, tighter than global max.
    y = [Q(0)]*n
    for (ids,_),c in zip(parsed,costs):
        for i in ids:
            y[i] = max(y[i],Q(c,6))
    add_d(y)

    if use_lp and m:
        import numpy as np
        from scipy.optimize import linprog
        from scipy.sparse import coo_matrix
        rows, cols = zip(*[(i,j) for j,(ids,_) in enumerate(parsed) for i in ids])
        matrix = coo_matrix((np.ones(len(rows)),(rows,cols)),shape=(n,m)).tocsr()
        result = linprog(-np.asarray(costs,dtype=float), A_ub=matrix, b_ub=np.ones(n),
                         bounds=(0,None),method="highs")
        dual = linprog(np.ones(n),A_ub=-matrix.T,b_ub=-np.asarray(costs,dtype=float),
                       bounds=(0,None),method="highs")
        # Solver is a proposer only. Rational reconstruction is accepted only
        # by exact feasibility; conservative repairs provide fallback bounds.
        if result.success and np.isfinite(result.x).all():
            x = [max(Q(0),Q(float(v)).limit_denominator(4096)) for v in result.x]
            add_p(x)
            x = [Q(max(0,floor(float(v)*SCALE)),SCALE) for v in result.x]
            load = [Q(0)]*n
            for (ids,_),v in zip(parsed,x):
                for i in ids:
                    load[i] += v
            scale = max(Q(1),max(load,default=Q(0)))
            add_p([v/scale for v in x])
        if dual.success and np.isfinite(dual.x).all():
            y = [max(Q(0),Q(float(v)).limit_denominator(4096)) if i in degree else Q(0)
                 for i,v in enumerate(dual.x)]
            add_d(y)
            y = [Q(max(0,ceil(float(v)*SCALE)),SCALE) if i in degree else Q(0)
                 for i,v in enumerate(dual.x)]
            for (ids,_),c in zip(parsed,costs):
                deficit = c-sum(y[i] for i in ids)
                if deficit>0:
                    y[ids[0]] += deficit
            add_d(y)
    lower,p = max(p_candidates,key=lambda item:item[0])
    upper,d = min(d_candidates,key=lambda item:item[0])
    return dict(lower=str(lower),upper=str(upper),status="EXACT" if lower==upper else "BOUNDED",
                primal=list(map(str,p)),dual=list(map(str,d)))


def analyze(n, available, d6, bbo, use_lp=False):
    if set(d6)&set(bbo):
        raise ValueError("duplicate cross-class motif")
    edges = [[kind,list(ids)] for ids,kind in sorted(
        [(tuple(ids),"D6") for ids in d6]+[(tuple(ids),"BBo_produced") for ids in bbo])]
    available = sorted(available)
    parsed = parse_graph(n,available,edges)
    profile, overlap = profiles(parsed)
    plain = lp_bounds(n,parsed,False,use_lp)
    weighted = lp_bounds(n,parsed,True,use_lp)
    lo = Q(plain["lower"])
    case = dict(n=n,available=available,edges=edges,graph_sha256=graph_hash(n,available,edges),
                D6=len(d6),produced_BBo=len(bbo),codegrees=profile,pair_intersection_histogram=overlap,
                unweighted=plain,weighted=weighted,greedy_packing=greedy(parsed,range(len(parsed))),
                restricted_columns_lower=(lo.numerator+lo.denominator-1)//lo.denominator,
                entropy_lower_nats=str(Q(weighted["lower"])/DENOMINATOR))
    verify_case(case)
    return case


@lru_cache(maxsize=2)
def certificate(use_lp=False):
    from gio_resilience import model as original_model, source_first_d6, source_first_bbo, physical_d6, physical_bbo
    from gio_generalized_gq import model
    from hyp105_aa4_branch_a_integrated_referee import flow_catalog
    flow = flow_catalog()
    assert flow["palette"]==51 and flow["d6_alternating"]==COST["D6"]
    assert min(flow["bbo_sign_counts"])>=COST["BBo_produced"]
    cases = []
    for kind,scheme in (("original-W32","lex"),("original-W32","reverse"),("original-W32","correlated"),
                        ("W33","lex"),("Qminus24","lex"),("dualQminus42","lex"),("W34","lex")):
        m = original_model(2,scheme,"full") if kind=="original-W32" else model(kind,scheme)
        n = len(m["flags"])
        A = frozenset(i for i in range(n) if kind!="W34" or i%3==0)
        d = source_first_d6(m,A)
        b = source_first_bbo(m,A)
        assert d==physical_d6(m,A) and b==physical_bbo(m,A)
        case = analyze(n,A,d,b,use_lp)
        cases.append(dict(case,kind=kind,scheme=scheme,mask="i%3==0" if kind=="W34" else "full"))
        if kind=="W33":
            degree = Counter(i for e in list(d)+list(b) for i in e)
            removed = min(degree,key=lambda i:(-degree[i],i))
            live = A-{removed}
            dd = physical_d6(m,live);bb = physical_bbo(m,live)
            assert dd=={k:v for k,v in d.items() if removed not in k}
            assert bb=={k:v for k,v in b.items() if removed not in k}
            sub = analyze(n,live,dd,bb,use_lp)
            assert Q(sub["unweighted"]["lower"])<=Q(case["unweighted"]["upper"])
            cases.append(dict(sub,kind=kind,scheme=scheme,mask="max_degree_singleton",removed=removed))
    return dict(schema="mathlab.gio002.fractional-motifs.v1",parent=PARENT,
                mode="lp_proposals" if use_lp else "standard_library",
                finite_checks_not_all_order_proof=True, general_ASET_exponent=False,cases=cases)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--lp",action="store_true")
    ap.add_argument("--out",default="gio-fractional-motifs.json")
    args=ap.parse_args()
    c=certificate(args.lp)
    Path(args.out).write_text(json.dumps(c,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    for x in c["cases"]:
        print(x["kind"],x["scheme"],x["mask"],"motifs",len(x["edges"]),
              "max_codegrees",[x["codegrees"][str(i)]["max_codegree"] for i in range(1,7)],
              "greedy",len(x["greedy_packing"]),"fractional",x["unweighted"]["lower"],
              x["unweighted"]["upper"],x["unweighted"]["status"],"weighted",
              x["weighted"]["lower"],x["weighted"]["upper"],x["weighted"]["status"])
