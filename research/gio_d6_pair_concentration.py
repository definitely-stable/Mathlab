"""D6 pair roles, proper-path tail energy, and ordinary graph obstruction."""
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import combinations,permutations,product
from pathlib import Path
import argparse,json

PARENT="6a39b48b1ec37182f41d2b35ddbee126fb6c7d62"
ROLES=("adjacent","distance2","opposite")
THRESHOLDS=(1,2,4,8)


def edge(u,v):
    return tuple(sorted((u,v)))


def proper(path):
    return all(len({u[j] for u in path})==len(path) for j in (0,1))


def path_tables(adj):
    """Only store 4-paths whose endpoints have a 2-path; enough for C6."""
    P={j:defaultdict(list) for j in (2,3,4)}
    for u in sorted(adj):
        def visit(path):
            j=len(path)-1
            if j>=2 and u<path[-1]:
                P[j][u,path[-1]].append(path)
            if j==3:return
            for v in adj[path[-1]]:
                if proper(path+(v,)):visit(path+(v,))
        visit((u,))
    for u,v in P[2]:
        for x,z in product(adj[u],adj[v]):
            if x==z:continue
            for y in adj[x]&adj[z]:
                p=(u,x,y,z,v)
                if proper(p):P[4][u,v].append(p)
    return P


def oriented(P,j,u,v):
    if j==1:raise ValueError("use actual edge lookup")
    rows=P[j].get(edge(u,v),())
    return rows if u<v else (p[::-1] for p in rows)


def pair_join(T,adj,own,P,by_owner):
    """Exact source sixsets via the two fixed physical edges and gap paths."""
    out={k:set() for k in ROLES}
    def add(k,path):
        if len(path)!=6 or not proper(path):return
        ids=tuple(sorted(own[edge(u,v)] for u,v in zip(path,path[1:]+path[:1])))
        assert len(set(ids))==6 and set(T)<=set(ids)
        out[k].add(ids)
    for a,b in product(by_owner[T[0]],by_owner[T[1]]):
        common=set(a)&set(b)
        if common:
            x,=common;u,=set(a)-common;v,=set(b)-common
            for path in oriented(P,4,u,v):
                add("adjacent",(u,x,v)+path[-2:0:-1])
            continue
        for (u,v),(w,z) in product((a,a[::-1]),(b,b[::-1])):
            if w in adj[v]:
                for tail in oriented(P,3,z,u):add("distance2",(u,v,w)+tail[:-1])
            if u in adj[z]:
                for middle in oriented(P,3,v,w):add("distance2",(u,)+tuple(middle)+(z,))
            for middle in oriented(P,2,v,w):
                for tail in oriented(P,2,z,u):add("opposite",(u,)+tuple(middle)+tail[:-1])
    return out


def role_rows(cycles,own):
    rows=defaultdict(lambda:defaultdict(set))
    for ids,cycle in cycles.items():
        order=[own[edge(u,v)] for u,v in zip(cycle,cycle[1:]+cycle[:1])]
        for i,j in combinations(range(6),2):
            k=ROLES[min(j-i,6-j+i)-1]
            rows[tuple(sorted((order[i],order[j])))][k].add(ids)
    return rows


def metrics(P):
    eps=sorted(set(P[2])|set(P[3]))
    rows=[dict(endpoints=[list(u) for u in ep],c=len(P[2].get(ep,())),
               p=len(P[3].get(ep,())),q=len(P[4].get(ep,()))) for ep in eps]
    A2=sum(z["c"]**2*z["q"] for z in rows)
    A4=sum(z["c"]*z["q"]**2 for z in rows)
    U3=sum(z["p"]**3 for z in rows)
    return rows,dict(A2=A2,A4=A4,U3=U3)


def bad_sets(cycles,P,h2,h3,h4):
    bad={j:set() for j in (2,3,4)}
    for ids,cycle in cycles.items():
        for j,h in ((2,h2),(3,h3),(4,h4)):
            if any(len(P[j].get(edge(cycle[i],cycle[(i+j)%6]),()))>h for i in range(6)):
                bad[j].add(ids)
    return bad


def rankmax(E,j):
    return max(Counter(T for e in E for T in combinations(e,j)).values(),default=0)


def caps(D,h2,h3,h4):
    return dict(adjacent=h4,distance2=32*h3,opposite=16*h2*h2,
                rank3=h3+8*D+128,rank4=max(h2,18),rank5=1)


def analyze(case,m):
    from gio_resilience import source_first_d6
    from hyp105_aa4_branch_a_integrated_referee import actual_edges
    from gio_rooted_codegrees import degree_cap_extract
    C=frozenset(case["core"]);adj,own=actual_edges(m,C)
    cycles=source_first_d6(m,C)
    assert sorted(cycles)==[tuple(e) for k,e in case["edges"] if k=="D6"]
    P=path_tables(adj);endpoints,energy=metrics(P)
    by_owner=defaultdict(list)
    for e,i in own.items():by_owner[i].append(e)
    table=role_rows(cycles,own);pairs=[];mass=Counter()
    for T,E in sorted(table.items()):
        recovered=pair_join(T,adj,own,P,by_owner)
        assert all(recovered[k]==E.get(k,set()) for k in ROLES)
        counts={k:len(E.get(k,())) for k in ROLES}
        mass.update(counts)
        assert not counts["adjacent"] or counts["distance2"]==counts["opposite"]==0
        pairs.append(dict(pair=list(T),roles=counts,completions={k:[list(e) for e in sorted(E.get(k,()))] for k in ROLES}))
    assert dict(mass)==dict(zip(ROLES,(6*len(cycles),6*len(cycles),3*len(cycles))))
    D=max(map(len,adj.values()),default=0);receipts=[]
    for h in THRESHOLDS:
        bad=bad_sets(cycles,P,h,h,h)
        limits={2:energy["A2"]//(h+1),3:energy["U3"]//(h+1),4:energy["A4"]//(h+1)}
        assert all(len(bad[j])<=limits[j] for j in bad)
        # Exact proper two- and four-path endpoint mass, tighter than moments.
        direct={2:sum(z["c"]*z["q"] for z in endpoints if z["c"]>h),
                3:sum(z["p"]**2 for z in endpoints if z["p"]>h),
                4:sum(z["c"]*z["q"] for z in endpoints if z["q"]>h)}
        assert all(len(bad[j])<=direct[j]<=limits[j] for j in bad)
        E=sorted(set(cycles)-set.union(*bad.values()))
        bound=caps(D,h,h,h)
        good=set(E);maxima={k:max((len(v.get(k,set())&good) for v in table.values()),default=0) for k in ROLES}
        assert all(maxima[k]<=bound[k] for k in ROLES)
        ranks={str(j):rankmax(E,j) for j in range(1,7)}
        assert ranks["2"]<=sum(bound[k] for k in ROLES) and ranks["3"]<=bound["rank3"]
        # For D6 rank-four: adjacent missing pair -> proper 2-path;
        # nonadjacent missing pair -> two disjoint typed pairs, <=18.
        assert ranks["4"]<=bound["rank4"] and ranks["5"]<=1
        rec=degree_cap_extract(case["n"],E,max(1,min(case["s"],case["t"])**2),len(E))
        receipts.append(dict(h=h,bad={str(j):len(bad[j]) for j in bad},limits={str(j):v for j,v in limits.items()},
                             direct={str(j):v for j,v in direct.items()},retained=[list(e) for e in E],
                             role_maxima=maxima,caps=bound,ranks=ranks,extraction=rec))
    return dict(**{k:case[k] for k in ("kind","scheme","mask","n","s","t","available","core","flags","f","g","edges","graph_sha256")},
                physical_degree=D,pairs=pairs,role_mass=dict(mass),endpoints=endpoints,energy=energy,receipts=receipts)


def clone_control(flags):
    """Clone each LEFT vertex three times; right vertices unchanged."""
    points=defaultdict(list)
    for i,(p,l) in enumerate(flags):points[p].append((l,i))
    dset={len(x) for x in points.values()};assert len(dset)==1
    d=dset.pop();N=len(flags);E=[]
    for p,ls in points.items():
        for triple in combinations(sorted(ls),3):
            # Each K3,3 has 6 distinct Hamilton cycles; each right vertex
            # omits a different left clone.
            for omitted in permutations(range(3)):
                ids=tuple(sorted(3*i+a for (_,i),o in zip(triple,omitted) for a in range(3) if a!=o))
                E.append(ids)
    E.sort();assert len(E)==len(set(E))==N*(d-1)*(d-2)
    ranks={str(j):rankmax(E,j) for j in range(1,7)}
    assert d>=3 and ranks["1"]==2*(d-1)*(d-2) and ranks["2"]==max(d-1,3)*(d-2)
    # Each cycle hits exactly 3 of 3N clone-pair contexts.
    assert all(sum(a//3==b//3 for a,b in combinations(e,2))==3 for e in E)
    return dict(base_flags=[list(x) for x in flags],degree=d,vertices=3*len(points)+len({l for p,l in flags}),
                edges=3*N,cycles=len(E),rank_max=ranks,blocker_pairs=3*N,
                deletion_budget=N//4,retained_lower=len(E)-(N//4)*ranks["1"])


@lru_cache(maxsize=1)
def certificate():
    from gio_signed_palette import certificate as parent
    from gio_resilience import model as old
    from gio_generalized_gq import model
    from gio_d6_pair_concentration_verify import verify,verify_clone
    cases=[]
    for p in parent()["cases"]:
        m=dict(old(2,p["scheme"],"full"),t=2) if p["kind"]=="original-W32" else model(p["kind"],p["scheme"])
        c=analyze(p,m);verify(c);cases.append(c)
    controls=[clone_control(model(k)["flags"]) for k in ("W32","W33","Qminus24","dualQminus42")]
    for c in controls:verify_clone(c)
    return dict(schema="mathlab.gio002.d6-pair-concentration.v1",parent=PARENT,cases=cases,
                clone_controls=controls,claim="D6_PAIR_CONTEXT_AND_ORDINARY_GRAPH_OBSTRUCTION",
                conditional_joint_tail_criterion=True,uniform_subquadratic_rank2=False,
                general_container_theorem=False,general_ASET_exponent=False)


if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--out",default="gio-d6-pair-concentration.json")
    c=certificate();Path(ap.parse_args().out).write_text(json.dumps(c,sort_keys=True,separators=(",",":"))+"\n")
    for x in c["cases"]:
        print("D6PAIR",x["kind"],x["scheme"],x["mask"],len(x["pairs"]),x["energy"],
              [(z["h"],len(z["retained"]),z["ranks"]["2"],z["bad"]) for z in x["receipts"]])
    for x in c["clone_controls"]:print("CLONE",x["vertices"],x["edges"],x["cycles"],x["rank_max"])
