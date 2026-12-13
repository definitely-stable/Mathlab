"""Exact rank-three role strata and hard-context reconstruction."""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import combinations,product
from pathlib import Path
import argparse
import json

PARENT="2ed34083c9b4fb7246cb779559950f866fab960f"
HARD={(2,2),(2,4),(4,2)}
CLASSES={"D6_path3":6,"D6_path2_edge":12,"D6_matching":2,
         "BBo_residual3":1,"BBo_anchor3":1,"BBo_anchor1":9,
         "BBo_outer_anchors":3,"BBo_adjacent_middle":2,"BBo_adjacent_outer":4}


def edge(u,v):
    return tuple(sorted((u,v)))


def upper_bounds(s,t,D):
    R=max(s,t);D=max(1,D)
    return dict(D6_path3=D*D,D6_path2_edge=8*D,D6_matching=128,
                BBo_residual3=1,BBo_anchor3=2*D*D,BBo_anchor1=864*D,
                BBo_outer_anchors=288*D,BBo_adjacent_middle=192*R,
                BBo_adjacent_outer=384*R*D)


def triple_roles(cycle,anchors,residual):
    if cycle:
        for idx in combinations(range(6),3):
            links=sum((i+1)%6 in idx for i in idx)
            yield tuple(sorted(cycle[i] for i in idx)),("D6_matching","D6_path2_edge","D6_path3")[links]
    else:
        L,M,R=anchors
        for T in combinations(sorted((*anchors,*residual)),3):
            a=set(T)&set(anchors)
            if len(a)==0:k="BBo_residual3"
            elif len(a)==3:k="BBo_anchor3"
            elif len(a)==1:k="BBo_anchor1"
            elif a=={L,R}:k="BBo_outer_anchors"
            elif residual[1] in T:k="BBo_adjacent_middle"
            else:k="BBo_adjacent_outer"
            yield T,k


def path3(m,T,owner):
    """The unique aligned typed simple three-edge path, up to reversal."""
    from gio_double_path import typed_path
    labels=lambda i,j:m[("f","g")[j]][m["flags"][i][j]]
    nb={i:[k for k in T if i!=k and set(labels(i,0))&set(labels(k,0))] for i in T}
    ends=sorted(i for i in T if len(nb[i])==1)
    assert len(ends)==2
    middle,=set(T)-set(ends)
    order=(ends[0],middle,ends[1])
    x,y=(typed_path([labels(i,j) for i in order]) for j in (0,1))
    assert x is not None and y is not None
    path=tuple(zip(x,y))
    assert [owner[edge(u,v)] for u,v in zip(path,path[1:])]==list(order)
    return path,order


def walks3(adj,owner,u,v):
    for x in sorted(adj.get(u,set())):
        for y in sorted(adj.get(x,set())&adj.get(v,set())):
            path=(u,x,y,v)
            if any(len({z[j] for z in path})!=4 for j in (0,1)):continue
            yield path,tuple(owner[edge(a,b)] for a,b in zip(path,path[1:]))


def anchors_for(m,q,r):
    from gio_resilience import anchor_ids
    return anchor_ids(m,q,r)


def hard_completions(m,A,T,sy,adj,owner):
    """Only for occurring hard triples. Exact on the genuine motif family.
    Distinct-factor (2,4)/(4,2) triples are easy, not pencil contexts.
    """
    from gio_resilience import six_from_path
    f=m["flags"];cp=Counter(f[i][0] for i in T);cl=Counter(f[i][1] for i in T)
    result=set();context="none";raw=0
    if sy==(2,2) and len(cp)==len(cl)==3:
        context="residual_path3"
        path,order=path3(m,T,owner)
        z=six_from_path(m,path,order,A)
        if z is not None:result.add(("BBo_residual3",z))
        for p,ids in walks3(adj,owner,path[0],path[-1]):
            raw+=1
            if set(ids)&set(T) or any(set(x[j] for x in p[1:3])&set(x[j] for x in path) for j in (0,1)):continue
            result.add(("D6_path3",tuple(sorted((*T,*ids)))))
    elif sy==(2,2) and len(cp)==len(cl)==2:
        context="anchor3"
        p=next(x for x,n in cp.items() if n==2);l=next(x for x,n in cl.items() if n==2)
        q,=set(cp)-{p};r,=set(cl)-{l}
        assert m["projection"][q,r]==(p,l) and set(anchors_for(m,q,r))==set(T)
        a,b=m["f"][q];c,d=m["g"][r]
        for u,v in (((a,c),(b,d)),((a,d),(b,c))):
            for path,ids in walks3(adj,owner,u,v):
                raw+=1
                e=six_from_path(m,path,ids,A)
                if e is not None:result.add(("BBo_anchor3",e))
    elif sy in ((2,4),(4,2)) and (len(cp)==2 or len(cl)==2):
        context="adjacent_anchor_outer"
        # Enumerate FULL pencil by the missing original anchor, not by
        # recomputing projection in the damaged source graph.
        if len(cl)==2:
            l=next(x for x,n in cl.items() if n==2)
            pair=[i for i in T if f[i][1]==l]
            residual,=set(T)-set(pair)
            candidates=[]
            for q,p in (tuple(f[i][0] for i in pair),tuple(f[i][0] for i in pair)[::-1]):
                for r in range(len(m["g"])):
                    if m["projection"].get((q,r))==(p,l):
                        candidates.append((q,r))
        else:
            p=next(x for x,n in cp.items() if n==2)
            pair=[i for i in T if f[i][0]==p]
            residual,=set(T)-set(pair)
            candidates=[]
            for l,r in (tuple(f[i][1] for i in pair),tuple(f[i][1] for i in pair)[::-1]):
                for q in range(len(m["f"])):
                    if m["projection"].get((q,r))==(p,l):
                        candidates.append((q,r))
        for q,r in candidates:
            anchors=anchors_for(m,q,r)
            if not set(pair)<=set(anchors)<=A:continue
            a,b=m["f"][q];c,d=m["g"][r]
            for w in product((a,b),(c,d)):
                rp,rl=f[residual]
                if w[0] not in m["f"][rp] or w[1] not in m["g"][rl]:continue
                v=tuple(next(x for x in m[key][idx] if x!=w[j]) for j,(key,idx) in enumerate((("f",rp),("g",rl))))
                if owner.get(edge(v,w))!=residual:continue
                u=(b if w[0]==a else a,d if w[1]==c else c)
                for z in sorted(adj.get(u,set())&adj.get(v,set())):
                    raw+=1
                    path=(u,z,v,w)
                    ids=(owner[edge(u,z)],owner[edge(z,v)],residual)
                    e=six_from_path(m,path,ids,A)
                    if e is not None and set(T)<=set(e):result.add(("BBo_adjacent_outer",e))
    return context,raw,result


def block_control(r):
    if type(r) is not int or not 2<=r<=4:raise ValueError("bounded control")
    n=r**4;d=r*r
    edges=sorted(tuple(range(3*i,3*i+3))+tuple(range(3*n+3*((i+k)%n),3*n+3*((i+k)%n)+3))
                 for i in range(n) for k in range(d))
    ranks={str(j):max(Counter(z for e in edges for z in combinations(e,j)).values()) for j in range(1,7)}
    assert ranks=={"1":d,"2":d,"3":d,"4":1,"5":1,"6":1}
    return dict(r=r,n=6*n,edges=len(edges),maxima=ranks,budget=n//2,retained_lower=(n-n//2)*d)


def analyze(m,p):
    from gio_resilience import source_first_bbo,source_first_d6
    from hyp105_aa4_branch_a_integrated_referee import actual_edges
    from gio_joint_codegrees import syndrome
    A=frozenset(p["available"]);C=frozenset(p["core"]);adj,owner=actual_edges(m,C)
    d=source_first_d6(m,C);b=source_first_bbo(m,A,C)
    assert set(d).isdisjoint(b) and sorted(set(d)|set(b))==[tuple(e) for k,e in p["edges"]]
    incidence=defaultdict(set)
    for e,cycle in d.items():
        ids=tuple(owner[edge(u,v)] for u,v in zip(cycle,cycle[1:]+cycle[:1]))
        for T,k in triple_roles(ids,None,None):incidence[T].add((k,e))
    for e,paths in b.items():
        path=min(paths);res=tuple(owner[edge(u,v)] for u,v in zip(path,path[1:]))
        q=m["point_by_pair"][tuple(sorted((path[0][0],path[-1][0])))]
        r=m["line_by_pair"][tuple(sorted((path[0][1],path[-1][1])))]
        for T,k in triple_roles(None,anchors_for(m,q,r),res):incidence[T].add((k,e))
    D=max(map(len,adj.values()),default=0);bounds=upper_bounds(m["s"],m["t"],D)
    rows=[];mass=Counter();strata=defaultdict(Counter)
    hard_count=Counter()
    for T,E in sorted(incidence.items()):
        sy=tuple(map(len,syndrome(m,T)))
        counts=Counter(k for k,e in E)
        assert all(v<=bounds[k] for k,v in counts.items())
        assert not set(counts)&{"D6_path3","BBo_anchor3"} or sy==(2,2)
        assert "BBo_adjacent_outer" not in counts or sy in ((2,4),(4,2))
        context,raw,reconstructed=hard_completions(m,A,T,sy,adj,owner)
        if context!="none":
            assert reconstructed==E
            hard_count[context]+=1
        else:
            assert not set(counts)&{"D6_path3","BBo_anchor3","BBo_adjacent_outer"}
        mass.update(counts)
        key=",".join(map(str,sy));q=strata[key];q["triples"]+=1;q["incidences"]+=len(E);q["maximum"]=max(q["maximum"],len(E))
        rows.append(dict(triple=list(T),syndrome=list(sy),classes=dict(counts),context=context,
                         raw_candidates=raw,completions=[[k,list(e)] for k,e in sorted(E)]))
    for k,n in CLASSES.items():assert mass[k]==n*(len(d) if k.startswith("D6") else len(b))
    result={k:p[k] for k in ("kind","scheme","mask","n","available","core","flags","f","g","edges","graph_sha256")}
    result.update(s=m["s"],t=m["t"],physical_degree=D,bounds=bounds,rows=rows,mass=dict(mass),
                  strata={k:dict(v) for k,v in strata.items()},hard_contexts=dict(hard_count))
    return result


@lru_cache(maxsize=1)
def certificate():
    from gio_uniform_four_codegree import certificate as parent
    from gio_resilience import model as old
    from gio_generalized_gq import model
    from gio_triple_contexts_verify import verify
    cases=[]
    for p in parent()["cases"]:
        m=dict(old(2,p["scheme"],"full"),t=2) if p["kind"]=="original-W32" else model(p["kind"],p["scheme"])
        case=analyze(m,p);verify(case);cases.append(case)
    return dict(schema="mathlab.gio002.triple-contexts.v1",parent=PARENT,cases=cases,
                abstract_controls=[block_control(r) for r in (2,3,4)],
                claim="RANK3_STRATIFICATION_AND_EXACT_HARD_CONTEXT_PROOF_CANDIDATE",
                finite_checks_not_all_order_proof=True,uniform_subquadratic_rank3=False,
                general_ASET_exponent=False,container_theorem=False)


if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--out",default="gio-triple-contexts.json")
    c=certificate();Path(ap.parse_args().out).write_text(json.dumps(c,indent=2,sort_keys=True)+"\n")
    for x in c["cases"]:
        print("TRIPLE",x["kind"],x["scheme"],x["mask"],"triples",len(x["rows"]),
              "mass",sum(x["mass"].values()),"hard",x["hard_contexts"],"strata",x["strata"])
