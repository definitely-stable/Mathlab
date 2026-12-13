"""Exact (2,2) completion contexts and common-neighbor tail certificates."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from fractions import Fraction as Q
from pathlib import Path
import argparse
import json

PARENT="b2b1c7e803ce1695a6389c5e800e9e237b05c25d"
THRESHOLDS=(1,2,4,8)


def edge(u,v):
    return tuple(sorted((u,v)))


def typed_path(pairs):
    """Ordered pairs forming one simple path; return its vertex sequence."""
    joins=[set(a)&set(b) for a,b in zip(pairs,pairs[1:])]
    if any(len(z)!=1 for z in joins):
        return None
    inner=[next(iter(z)) for z in joins]
    a=set(pairs[0])-{inner[0]}
    b=set(pairs[-1])-{inner[-1]}
    if len(a)!=1 or len(b)!=1:
        return None
    vertices=(next(iter(a)),*inner,next(iter(b)))
    if len(set(vertices))!=len(vertices) or any(set(p)!=set(vertices[j:j+2]) for j,p in enumerate(pairs)):
        return None
    return vertices


def opposite_pair(pairs,w):
    return tuple(next(a for a in p if a!=x) for p,x in zip(pairs,w))


def retained_context(m,T,owner):
    """Construct the unique retained context using only four original IDs.
    Input is an occurring (2,2) four-set, not arbitrary motif membership.
    """
    f=m["flags"]; labels=lambda i:(m["f"][f[i][0]],m["g"][f[i][1]])
    cp=Counter(f[i][0] for i in T);cl=Counter(f[i][1] for i in T)
    if len(cp)==len(cl)==4:
        # Order the four distinct edges of the retained typed path by
        # their point intersections; the line intersections must align.
        nb={i:[j for j in T if j!=i and set(labels(i)[0])&set(labels(j)[0])] for i in T}
        assert sorted(map(len,nb.values()))==[1,1,2,2]
        order=[min(i for i in T if len(nb[i])==1)]
        while len(order)<4:
            nexts=set(nb[order[-1]])-set(order)
            assert len(nexts)==1
            order.append(nexts.pop())
        x,y=(typed_path([labels(i)[j] for i in order]) for j in (0,1))
        assert x is not None and y is not None
        path=tuple(zip(x,y))
        assert [owner[edge(u,v)] for u,v in zip(path,path[1:])]==order
        return "D6",path,edge(path[0],path[-1]),None
    assert sorted(cp.values())==sorted(cl.values())==[1,1,2]
    p=next(x for x,n in cp.items() if n==2)
    l=next(x for x,n in cl.items() if n==2)
    middle=m["flag_to_id"][p,l]
    left=next(i for i in T if f[i][1]==l and f[i][0]!=p)
    right=next(i for i in T if f[i][0]==p and f[i][1]!=l)
    residual,=set(T)-{left,middle,right}
    q,r=f[left][0],f[right][1]
    assert m["projection"][q,r]==(p,l)
    closure=(m["f"][q],m["g"][r]); outer=labels(residual)
    inter=[set(a)&set(b) for a,b in zip(closure,outer)]
    assert all(len(z)==1 for z in inter)
    w=tuple(next(iter(z)) for z in inter)
    u=opposite_pair(closure,w);v=opposite_pair(outer,w)
    assert owner[edge(v,w)]==residual
    path=(u,v,w)
    assert all(len({x[j] for x in path})==3 for j in (0,1))
    forbidden=(m["f"][p],m["g"][l])
    assert all(not set(forbidden[j])&{x[j] for x in path} for j in (0,1))
    return "BBo_produced",path,edge(u,v),forbidden


def common_pair_index(adj):
    """All unordered off-coordinate pairs, via middle-corner posting."""
    counts=Counter()
    for z,nb in adj.items():
        for u,v in combinations(sorted(nb),2):
            if u[0]!=v[0] and u[1]!=v[1]:
                counts[u,v]+=1
    return counts


def parity_pair_index(m,C):
    from gio_joint_codegrees import syndrome
    out=defaultdict(set)
    for i,j in combinations(sorted(C),2):
        sx,sy=syndrome(m,(i,j))
        if len(sx)==len(sy)==2:
            out[sx,sy].add((i,j))
    return out


def parity_paths(adj,owner,sx,sy):
    """All parity-compatible unordered original pairs via both diagonals."""
    a,b=sx;c,d=sy
    result=set()
    for u,v in (((a,c),(b,d)),((a,d),(b,c))):
        for z in adj.get(u,set())&adj.get(v,set()):
            pair=tuple(sorted((owner[edge(u,z)],owner[edge(z,v)])))
            assert len(set(pair))==2 and pair not in result
            result.add(pair)
    return result


def completion_pairs(T,kind,path,endpoints,forbidden,adj,owner):
    u,v=endpoints
    out=[]
    common=adj.get(u,set())&adj.get(v,set())
    for z in sorted(common):
        ids=tuple(sorted((owner[edge(u,z)],owner[edge(z,v)])))
        if set(ids)&set(T):
            continue
        if any(z[j] in {x[j] for x in path} for j in (0,1)):
            continue
        if kind=="BBo_produced" and any(z[j] in forbidden[j] for j in (0,1)):
            continue
        out.append(ids)
    assert len(out)==len(set(out))
    return len(common),sorted(out)


def mixing_bound(m,adj,common):
    """Exact rational check of the full-GQ incidence mixing inequality.
    The active source set may be arbitrary; no random map assumption.
    """
    s,t=m["s"],m["t"]
    pf=Counter(x for pair in m["f"] for x in pair)
    lf=Counter(y for pair in m["g"] for y in pair)
    Vp=len(m["f"]);Vl=len(m["g"])
    assert Vp==(s+1)*(s*t+1) and Vl==(t+1)*(s*t+1)
    def check(e,X,Y):
        mean=Q((t+1)*X*Y,Vl)
        assert max(Q(0),e-mean)**2<=(s+t)*X*Y
    for (x,y),nb in adj.items():
        check(len(nb),pf[x],lf[y])
    # Each common neighbor is a distinct incident owner at either endpoint;
    # remove the two closure labels from its fibres if actually present.
    P=m["point_by_pair"];L=m["line_by_pair"]
    for (u,v),c in common.items():
        xp=int(tuple(sorted((u[0],v[0]))) in P)
        yl=int(tuple(sorted((u[1],v[1]))) in L)
        for x,y in (u,v):
            check(c,pf[x]-xp,lf[y]-yl)
    return dict(s=s,t=t,Vp=Vp,Vl=Vl,point_fibres=dict(pf),line_fibres=dict(lf))


def tail_receipt(rows,common,adj,h):
    bad={"D6":set(),"BBo_produced":set()}
    inc=Counter()
    for row in rows:
        if row["common"]>h:
            k=row["kind"];T=row["four"]
            inc[k]+=len(row["completions"])
            bad[k].update(tuple(sorted((*T,*p))) for p in row["completions"])
    local=sum(c*(len(adj[u])+len(adj[v])) for (u,v),c in common.items() if c>h)
    energy=sum(c*c for c in common.values())
    D=max(map(len,adj.values()),default=0)
    moment=2*D*energy//(h+1)
    assert len(bad["BBo_produced"])<=inc["BBo_produced"]<=local<=moment
    return dict(h=h,D6_removed=len(bad["D6"]),BBo_removed=len(bad["BBo_produced"]),
                D6_incidences=inc["D6"],BBo_incidences=inc["BBo_produced"],
                BBo_local_upper=local,BBo_moment_upper=moment)


def analyze(m,A,C,edges):
    from gio_joint_codegrees import syndrome
    from hyp105_aa4_branch_a_integrated_referee import actual_edges
    from gio_fractional_motif_verify import graph_hash
    adj,owner=actual_edges(m,C)
    n=len(m["flags"])
    actual=defaultdict(list)
    by_kind=Counter()
    for kind,ids0 in edges:
        ids=tuple(ids0);by_kind[kind]+=1
        for T in combinations(ids,4):
            sx,sy=syndrome(m,T)
            if len(sx)==len(sy)==2:
                actual[T].append((kind,tuple(sorted(set(ids)-set(T)))))
    common=common_pair_index(adj)
    pair_index=parity_pair_index(m,C)
    for (sx,sy),pairs in pair_index.items():
        assert parity_paths(adj,owner,sx,sy)==pairs
    # Converse: every two-step off-coordinate path corresponds to one such pair.
    assert sum(common.values())==sum(map(len,pair_index.values()))
    rows=[]
    contexts={"D6":Counter(),"BBo_produced":Counter()}
    seen=Counter()
    for T,expected in sorted(actual.items()):
        kind,path,ep,forbidden=retained_context(m,T,owner)
        c,pairs=completion_pairs(T,kind,path,ep,forbidden,adj,owner)
        assert c==common[ep]
        assert sorted((kind,p) for p in pairs)==sorted(expected)
        sx,sy=syndrome(m,T)
        assert set(pairs)<=pair_index[sx,sy]
        assert all(set(T)|set(p)<=A for p in pairs)
        contexts[kind][ep]+=1;seen[kind]+=len(pairs)
        rows.append(dict(four=list(T),kind=kind,path=[list(x) for x in path],
                         endpoints=[list(x) for x in ep],common=c,
                         completions=[list(p) for p in pairs]))
    assert seen["D6"]==6*by_kind["D6"]
    assert seen["BBo_produced"]==2*by_kind["BBo_produced"]
    for (u,v),k in contexts["BBo_produced"].items():
        assert k<=len(adj[u])+len(adj[v])
    result=dict(n=n,available=sorted(A),core=sorted(C),edges=edges,
                graph_sha256=graph_hash(n,sorted(A),edges),
                flags=[list(p) for p in m["flags"]],
                f=[list(p) for p in m["f"]],g=[list(p) for p in m["g"]],
                rows=rows,counts=dict(by_kind),incidences=dict(seen),
                physical_max_degree=max(map(len,adj.values()),default=0),
                off_coordinate_pairs=len(common),energy=sum(c*c for c in common.values()),
                parity_pair_count=sum(map(len,pair_index.values())),
                mixing=mixing_bound(m,adj,common),
                tails=[tail_receipt(rows,common,adj,h) for h in THRESHOLDS])
    return result


@lru_cache(maxsize=1)
def certificate():
    from gio_joint_codegrees import certificate as parent
    from gio_resilience import model as original_model,source_first_d6,source_first_bbo,physical_d6,physical_bbo
    from gio_generalized_gq import model
    cases=[]
    for p in parent()["cases"]:
        kind,scheme=p["kind"],p["scheme"]
        m=dict(original_model(2,scheme,"full"),t=2) if kind=="original-W32" else model(kind,scheme)
        A=frozenset(p["available"])
        result=analyze(m,A,A,p["edges"])
        assert result["graph_sha256"]==p["graph_sha256"]
        assert len(result["rows"])==p["parity"]["strata"].get("2,2",{}).get("subsets",0)
        cases.append(dict(result,kind=kind,scheme=scheme,mask=p["mask"],parent_bound=True))
    # Additional FULL/CORE separation: anchors remain in A; only residual
    # owners (and the D6 cycles in this fixture) are restricted to C.
    m=model("W33","lex")
    A=frozenset(range(len(m["flags"])))
    C=frozenset(i for i in A if i%2==0)
    d=source_first_d6(m,C);b=source_first_bbo(m,A,C)
    assert d==physical_d6(m,C) and b==physical_bbo(m,A,C)
    assert set(d).isdisjoint(b) and any(not set(e)<=C for e in b)
    edges=[[("D6" if e in d else "BBo_produced"),list(e)] for e in sorted(set(d)|set(b))]
    cases.append(dict(analyze(m,A,C,edges),kind="W33",scheme="lex",mask="even_core_FULL_anchors",
                      parent_bound=False))
    return dict(schema="mathlab.gio002.double-path.v1",parent=PARENT,cases=cases,
                claim="EXACT_DOUBLE_PATH_AND_CONDITIONAL_LOW_BBO_TAIL_PROOF_CANDIDATE",
                finite_checks_not_all_order_proof=True,container_theorem=False,
                general_ASET_exponent=False)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",default="gio-double-path.json")
    args=ap.parse_args()
    c=certificate()
    Path(args.out).write_text(json.dumps(c,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    for x in c["cases"]:
        print("DOUBLE_PATH",x["kind"],x["scheme"],x["mask"],"edges",len(x["edges"]),
              "foursets",len(x["rows"]),"incidences",x["incidences"],"D",x["physical_max_degree"],
              "energy",x["energy"],"tails",[(z["h"],z["D6_removed"],z["BBo_removed"]) for z in x["tails"]])
