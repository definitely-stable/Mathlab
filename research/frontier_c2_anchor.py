"""C2-next: original projection bucket and mixed-role codegree certificates."""
from collections import Counter, defaultdict
from itertools import combinations
from math import comb

from frontier_c2_codegrees import role_ledger, max_codegrees
from hyp105_aa4_branch_a_integrated_referee import actual_edges


def _positive_int(x):
    return type(x) is int and x>0


def _ceildiv(a,b):
    return -(-a//b)


def anchor_pair_count(model,i,j):
    """Exact full-GQ pair extension count; no deletion/reprojection."""
    flags=model["flags"]
    if (type(i) is not int or type(j) is not int or
            not 0<=i<len(flags) or not 0<=j<len(flags) or i==j):
        raise ValueError("two distinct original IDs required")
    p,l=flags[i]
    q,z=flags[j]
    if l==z:
        return 2*model["t"]
    if p==q:
        return 2*model["s"]
    cross=int((p,z) in model["flag_to_id"])+int((q,l) in model["flag_to_id"])
    if cross>1:
        raise ValueError("not a girth-eight original source")
    return cross


def anchor_projection_table(model):
    """Full unique projection; three source IDs identify an endpoint pair."""
    table={}
    for (q,z),(p,l) in model["projection"].items():
        ids=tuple(sorted(model["flag_to_id"][flag] for flag in ((q,l),(p,l),(p,z))))
        if len(set(ids))!=3 or ids in table:
            raise ArithmeticError("nonunique original anchor triple")
        table[ids]=(q,z)
    return table


def select_representatives(buckets):
    """Each edge occurs in exactly one endpoint bucket; retain one per bucket."""
    seen=set()
    chosen=[]
    moment=0
    sizes={}
    for key,edges in sorted(buckets.items()):
        e=tuple(sorted(tuple(sorted(x)) for x in edges))
        if not e:
            continue
        for edge in e:
            if len(edge)!=6 or len(set(edge))!=6 or any(type(i) is not int or i<0 for i in edge):
                raise ValueError("six distinct original source IDs required")
            if edge in seen:
                raise ValueError("duplicate original edge across or inside bucket")
            seen.add(edge)
        sizes[key]=len(e)
        chosen.append(e[0])
        moment+=len(e)**2
    total=len(seen)
    lower=_ceildiv(total**2,moment) if moment else 0
    if len(chosen)<lower:
        raise ArithmeticError("Cauchy certificate failed")
    return dict(edges=tuple(sorted(chosen)),total=total,moment=moment,
                cauchy_lower=lower,bucket_sizes=sizes)


def proper_path_counts(model,core):
    """All proper directed physical 3-paths, including unproduced."""
    adj,_=actual_edges(model,core)
    counts=Counter()
    for u in adj:
        for v in adj[u]:
            for w in adj[v]:
                if len({u[0],v[0],w[0]})!=3 or len({u[1],v[1],w[1]})!=3:
                    continue
                for z in adj[w]:
                    path=(u,v,w,z)
                    if len({a[0] for a in path})==4 and len({a[1] for a in path})==4:
                        counts[u,z]+=1
    return counts


def role_bounds(s,t,d):
    if any(not _positive_int(x) for x in (s,t,d)):
        raise ValueError("positive integer s,t,d required")
    R={1:6*d*d,2:max(2*d,16),3:1}
    A={1:3*s*t,2:2*max(s,t),3:1}
    mixed={}
    for a in range(4):
        for b in range(4):
            if a+b:
                mixed[a,b]=min(R[a],A[b]) if a and b else R[a] if a else A[b]
    total={j:sum(comb(j,a)*mixed[a,j-a] for a in range(max(0,j-3),min(3,j)+1))
           for j in range(1,6)}
    total[6]=1
    return dict(residual=R,anchor=A,mixed=mixed,total=total)


def role_counts(rows):
    counts=defaultdict(Counter)
    for ids,res,anc in rows:
        if len(res)!=3 or len(anc)!=3 or set(res)&set(anc) or set(ids)!=set(res)|set(anc):
            raise ValueError("disjoint typed original roles required")
        for a in range(4):
            for b in range(4):
                if a+b:
                    counts[a,b].update((x,y) for x in combinations(res,a)
                                       for y in combinations(anc,b))
    return {key:max(c.values(),default=0) for key,c in counts.items()}


def endpoint_certificate(model,available,core=None):
    """Exact bounded finite oracle, not the all-order moment theorem."""
    raw=role_ledger(model,available,core)
    table=anchor_projection_table(model)
    buckets=defaultdict(list)
    by_edge={}
    for ids,res,anc in raw["role_rows"]:
        key=table[anc]
        buckets[key].append(ids)
        by_edge[ids]=(ids,res,anc)
    sel=select_representatives(buckets)
    paths=proper_path_counts(model,raw["core"])
    pm=sum(n*n for n in paths.values())
    if sel["moment"]>pm:
        raise ArithmeticError("endpoint second moment violated")
    # Check each of four physical endpoint orientations, not only global totals.
    seen=set()
    for (q,z),edges in buckets.items():
        x,y=model["f"][q]
        a,b=model["g"][z]
        group=(((x,a),(y,b)),((y,b),(x,a)),((x,b),(y,a)),((y,a),(x,b)))
        if len(set(group))!=4 or seen.intersection(group):
            raise ArithmeticError("endpoint groups not disjoint")
        seen.update(group)
        if 2*len(edges)>sum(paths[e] for e in group) or len(edges)**2>sum(paths[e]**2 for e in group):
            raise ArithmeticError("endpoint group moment violated")
    F=sel["edges"]
    selected=tuple(by_edge[e] for e in F)
    raw_counts=role_counts(raw["role_rows"])
    sc=role_counts(selected)
    bounds=role_bounds(model["s"],model["t"],raw["d"])
    for j in range(1,4):
        if raw_counts.get((j,0),0)>bounds["residual"][j]:
            raise ArithmeticError("untrimmed residual bound violated")
    for key,value in sc.items():
        if value>bounds["mixed"][key]:
            raise ArithmeticError("endpoint-simple mixed bound violated")
    deg=max_codegrees(raw["vertices"],F,6)
    if any(deg[j]>bounds["total"][j] for j in deg):
        raise ArithmeticError("endpoint-simple total bound violated")
    return dict(selection=sel,path_moment=pm,
                path_cauchy_lower=_ceildiv(sel["total"]**2,pm) if pm else 0,
                selected_rows=selected,raw_rows=raw["role_rows"],
                selected_max=deg,selected_role_max=sc,raw_role_max=raw_counts,
                bounds=bounds,d=raw["d"],available=raw["available"],core=raw["core"])
