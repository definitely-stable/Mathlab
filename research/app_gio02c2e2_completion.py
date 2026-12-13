"""Exact rank-two completion profiles and bounded two-view reference.

K=2..6, loopless supports, arbitrary nonnegative coordinate labels.
No dynamic state or claim of production performance.
"""
from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from math import comb,prod


def _edge(e):
    if (type(e) is not tuple or len(e)!=2 or
            any(type(v) is not int or v<0 for v in e) or e[0]>=e[1]):
        raise ValueError("canonical edge (u,v), 0<=u<v required")
    return e


def _partial(edges):
    edges=tuple(_edge(e) for e in edges)
    if len(edges)>6:
        raise ValueError("at most six support occurrences")
    return edges


@dataclass(frozen=True)
class Profile:
    vertices:tuple
    leaves:tuple
    components:tuple
    minimum_edges:int


def _profile(edges):
    deg=Counter(v for e in edges for v in e)
    if not deg:
        # A nonempty leafless connected graph needs two parallel edges.
        return Profile((),(),(),2)
    adj={v:set() for v in deg}
    for u,v in edges:
        adj[u].add(v)
        adj[v].add(u)
    pending=set(deg)
    components=[]
    while pending:
        root=min(pending)
        pending.remove(root)
        todo=[root]
        seen={root}
        while todo:
            for v in adj[todo.pop()]&pending:
                pending.remove(v)
                seen.add(v)
                todo.append(v)
        components.append(tuple(sorted(seen)))
    leaves=tuple(sorted(v for v,d in deg.items() if d==1))
    c=len(components)
    if c==1:
        minimum=(len(leaves)+1)//2
    else:
        need=sum(max(1,sum(deg[v]==1 for v in block)) for block in components)
        minimum=max(c-1,(need+1)//2)
    return Profile(tuple(sorted(deg)),leaves,tuple(components),minimum)


def profile(edges):
    """Exact minimum additional edges with unrestricted support capacities."""
    return _profile(_partial(edges))


def _completions(p):
    if not p.vertices or p.minimum_edges>1:
        return ()
    leaves=set(p.leaves)
    if len(p.components)==1:
        candidates=combinations(p.vertices,2)
    elif len(p.components)==2:
        candidates=(tuple(sorted((u,v))) for u in p.components[0]
                    for v in p.components[1])
    else:
        return ()
    return tuple(sorted(e for e in candidates if leaves.issubset(e)))


def completions(edges):
    """All last supports for a nonempty prefix of length 1..5."""
    edges=_partial(edges)
    if not 1<=len(edges)<=5:
        raise ValueError("last-support completion requires 1..5 occurrences")
    return _completions(_profile(edges))


def _reason(a,b,m,d,joint):
    if max(a.minimum_edges,b.minimum_edges)>m+d:
        return "view"
    if joint:
        # At most 2m old and 2m new singleton vertices can be covered
        # by moved supports; diagonal endpoints must cover the rest.
        x=max(0,len(a.leaves)-2*m)
        y=max(0,len(b.leaves)-2*m)
        overlap=len(set(a.leaves)&set(b.leaves))
        if max(x,y,x+y-overlap)>2*d:
            return "joint"
    return None


def extension_possible(old,new,moved,diagonal,*,joint=True):
    """Necessary, NOT sufficient, remaining-cell feasibility certificate."""
    old,new=_partial(old),_partial(new)
    if (len(old)!=len(new) or any(type(x) is not int or x<0 for x in (moved,diagonal))
            or not 2<=len(old)+moved+diagonal<=6):
        raise ValueError("matched prefixes and total K=2..6 required")
    return _reason(_profile(old),_profile(new),moved,diagonal,joint) is None


def completion_cells(old,new,*,moved):
    """Exact last-cell family: off-diagonal Cartesian product or intersection."""
    old,new=_partial(old),_partial(new)
    if len(old)!=len(new) or not 1<=len(old)<=5 or type(moved) is not bool:
        raise ValueError("matched nonempty prefixes and boolean moved required")
    a,b=completions(old),completions(new)
    if moved:
        return tuple((g,h) for g in a for h in b if g!=h)
    return tuple((g,g) for g in sorted(set(a)&set(b)))


MAX_CELLS=16


@dataclass(frozen=True)
class CommonWork:
    population_skips:int
    prefixes:int
    capacity_prunes:int
    profile_checks:int
    view_prunes:int
    joint_prunes:int
    completion_queries:int
    candidate_cells:int
    terms:int


@dataclass(frozen=True)
class CommonResult:
    strata:tuple
    work:CommonWork

    @property
    def total(self):
        return sum(self.strata)


def common_strata(cells,k,mode="joint"):
    """Bounded static reference for common affected original-ID motifs.

    cells[(old,new)] = number of retained IDs in that transition cell.
    Count by exactly j moved owners, j=1..k (no all-diagonal stratum).
    Three modes differ only in optional prefix rejection certificates.
    A <=16 nonempty cell domain bound, not a dynamic resource budget.
    """
    if type(k) is not int or not 2<=k<=6 or mode not in ("none","view","joint"):
        raise ValueError("K=2..6 and mode none/view/joint required")
    if not isinstance(cells,dict):
        raise ValueError("transition cell dictionary required")
    live={}
    for c,n in cells.items():
        if type(c) is not tuple or len(c)!=2 or type(n) is not int or n<0:
            raise ValueError("invalid cell or capacity")
        _edge(c[0])
        _edge(c[1])
        if n:
            live[c]=n
    if len(live)>MAX_CELLS:
        raise ValueError("reference limited to 16 nonempty cells")
    moves=tuple(sorted(c for c in live if c[0]!=c[1]))
    diags=tuple(sorted(c for c in live if c[0]==c[1]))
    m=sum(live[c] for c in moves)
    u=sum(live[c] for c in diags)
    used=dict.fromkeys(CommonWork.__dataclass_fields__,0)
    out=[0]*k
    selected=[]
    usage=Counter()

    for j in range(1,k+1):
        if j>m or k-j>u:
            used["population_skips"]+=1
            continue
        def visit(rm,rd,lo_m,lo_d):
            if rm+rd==1:
                old=tuple(c[0] for c in selected)
                new=tuple(c[1] for c in selected)
                used["completion_queries"]+=2
                a,b=_completions(_profile(old)),_completions(_profile(new))
                if rm:
                    candidates=((g,h) for g in a for h in b if g!=h)
                    prior=moves[lo_m] if lo_m else None
                else:
                    candidates=((g,g) for g in sorted(set(a)&set(b)))
                    prior=diags[lo_d] if lo_d else None
                for c in candidates:
                    used["candidate_cells"]+=1
                    if (prior is not None and c<prior) or live.get(c,0)<=usage[c]:
                        continue
                    usage[c]+=1
                    out[j-1]+=prod(comb(live[x],n) for x,n in usage.items())
                    used["terms"]+=1
                    usage[c]-=1
                    if not usage[c]:
                        del usage[c]
                return
            # Moves first, diagonal cells last. Within each category use
            # a nondecreasing sequence; the final completion obeys it too.
            options,lo=(moves,lo_m) if rm else (diags,lo_d)
            for i in range(lo,len(options)):
                c=options[i]
                used["prefixes"]+=1
                if usage[c]>=live[c]:
                    used["capacity_prunes"]+=1
                    continue
                selected.append(c)
                usage[c]+=1
                nm,nd=rm-int(bool(rm)),rd-int(not rm)
                reason=None
                if mode!="none":
                    used["profile_checks"]+=1
                    reason=_reason(_profile(tuple(x[0] for x in selected)),
                                   _profile(tuple(x[1] for x in selected)),
                                   nm,nd,mode=="joint")
                if reason is None:
                    visit(nm,nd,i if rm else lo_m,lo_d if rm else i)
                else:
                    used[reason+"_prunes"]+=1
                selected.pop()
                usage[c]-=1
                if not usage[c]:
                    del usage[c]
        visit(j,k-j,0,0)
        assert not selected and not usage
    return CommonResult(tuple(out),CommonWork(**used))
