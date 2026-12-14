"""K5 compiled local rooted derivatives, exact capacity counts only."""
from dataclasses import dataclass
from functools import lru_cache
from itertools import permutations
from math import comb

from app_gio02c2e1_catalog import catalog

_EMPTY=frozenset()


def _edge(u,v):
    return (u,v) if u<v else (v,u)


def _validate(e,n):
    if (type(e) is not tuple or len(e)!=2 or
        any(type(v) is not int or v<0 for v in e) or e[0]>=e[1] or
        type(n) is not int or n<0):
        raise ValueError("canonical edge and nonnegative integer capacity required")


@dataclass(frozen=True)
class Plan:
    pattern:int
    vertices:int
    root:tuple
    multiplicity:int
    stabilizer:int
    steps:tuple # (new vertex, ((already bound vertex, multiplicity), ...))
    bridge:bool


@lru_cache(maxsize=2)
def compile_rooted(k):
    """Each step binds a vertex adjacent to an already bound vertex.
    Root removal may disconnect the pattern; both root endpoints are bound.
    Choose max bound constraints, then sum of their multiplicities,
    then lowest abstract label. Every nonroot edge is checked once.
    """
    if type(k) is not int or k not in (5,6):
        raise ValueError("root compiler supports K5/K6")
    result=[]
    for i,p in enumerate(catalog(k)):
        weights={(u,v):a for u,v,a in p.edges}
        for orbit in p.edge_orbits:
            r,s=orbit[0]
            seen={r}
            while True:
                more=seen|{b for (u,v) in weights if (u,v)!=(r,s)
                           for a,b in ((u,v),(v,u)) if a in seen}
                if more==seen:
                    break
                seen=more
            bridge=s not in seen
            bound={r,s}
            steps=[]
            while len(bound)<p.vertices:
                options=[]
                for v in range(p.vertices):
                    if v in bound:
                        continue
                    constraints=tuple((u,weights[_edge(u,v)])
                        for u in sorted(bound) if _edge(u,v) in weights)
                    if constraints:
                        options.append((v,constraints))
                assert options
                v,cs=max(options,key=lambda item:(len(item[1]),
                               sum(a for u,a in item[1]),-item[0]))
                steps.append((v,cs))
                bound.add(v)
            assert sum(len(cs) for v,cs in steps)==len(weights)-1
            result.append(Plan(i,p.vertices,(r,s),weights[r,s],
                               p.automorphisms//len(orbit),tuple(steps),bridge))
    assert len(result)=={5:18,6:61}[k]
    return tuple(result)


def plans():
    return compile_rooted(5)


@dataclass(frozen=True)
class RootBudget:
    plans:int=18
    orientations:int=36
    probes:int=1_000_000
    lookups:int=2_000_000
    coefficients:int=2_000_000
    bindings:int=1_000_000
    embeddings:int=1_000_000

    def __post_init__(self):
        if any(type(x) is not int or x<0 for x in vars(self).values()):
            raise ValueError("nonnegative integer root budgets required")


@dataclass(frozen=True)
class RootWork:
    plans:int
    orientations:int
    probes:int
    lookups:int
    coefficients:int
    bindings:int
    embeddings:int


@dataclass(frozen=True)
class RootResult:
    status:str
    delta:tuple|None
    before:tuple|None
    after:tuple|None
    work:RootWork
    reason:str|None=None


class _Limit(Exception):
    pass


def _evaluate(plan,e,counts,adj,tick,smallest):
    """Sum over oriented rooted embeddings, with early capacity checks."""
    labels=[None]*plan.vertices
    used=set(e)
    r,s=plan.root

    def visit(i,weight):
        if i==len(plan.steps):
            tick("embeddings")
            return weight
        v,cs=plan.steps[i]
        # All constraints join a previously bound label to v.
        anchor=(min(cs,key=lambda x:(len(adj.get(labels[x[0]],_EMPTY)),x[0]))
                if smallest else cs[0])
        total=0
        for w in adj.get(labels[anchor[0]],_EMPTY):
            tick("probes")
            if w in used:
                continue
            value=weight
            # Check the driving edge first, then other required edges.
            for u,a in (anchor,)+tuple(c for c in cs if c!=anchor):
                tick("lookups")
                n=counts.get(_edge(labels[u],w),0)
                if n<a:
                    break
                tick("coefficients")
                value*=comb(n,a)
            else:
                tick("bindings")
                labels[v]=w
                used.add(w)
                total+=visit(i+1,value)
                used.remove(w)
                labels[v]=None
        return total

    numerator=0
    for a,b in (e,e[::-1]):
        tick("orientations")
        labels[r],labels[s]=a,b
        numerator+=visit(0,1)
    q,rem=divmod(numerator,plan.stabilizer)
    assert rem==0
    return q


class LocalRootedK5:
    """Single multiplicity assignment; no original IDs or churn semantics.

    Persistent index is positive capacity map and simple neighbor sets.
    Exact per-pattern count vector. All budget gates before mutation.
    """
    smallest=True

    def __init__(self):
        self._plans=plans() # compile outside transaction timing
        self._counts={}
        self._adj={}
        self._totals=(0,)*len(catalog(5))

    def snapshot(self):
        return dict(self._counts),self._totals

    def _compute_delta(self,e,n,old,delta,tick):
        # One difference per root multiplicity, reused by all plans.
        diffs={}
        for p in self._plans:
            tick("plans")
            a=p.multiplicity
            if a not in diffs:
                tick("coefficients")
                x=comb(n,a)
                tick("coefficients")
                diffs[a]=x-comb(old,a)
            if not diffs[a]:
                continue
            delta[p.pattern]+=diffs[a]*_evaluate(
                p,e,self._counts,self._adj,tick,self.smallest)

    def assign(self,e,n,budget=RootBudget()):
        _validate(e,n)
        if not isinstance(budget,RootBudget):
            raise ValueError("RootBudget required")
        used=dict.fromkeys(RootWork.__dataclass_fields__,0)
        def tick(key):
            if used[key]>=getattr(budget,key):
                raise _Limit(key)
            used[key]+=1
        old=self._counts.get(e,0)
        before=self._totals
        delta=[0]*len(before)
        try:
            if old!=n:
                self._compute_delta(e,n,old,delta,tick)
            after=tuple(x+d for x,d in zip(before,delta))
            assert min(after)>=0
        except _Limit as exc:
            return RootResult("UNKNOWN",None,None,None,RootWork(**used),str(exc))
        if old!=n:
            u,v=e
            if old and not n:
                del self._counts[e]
                for a,b in ((u,v),(v,u)):
                    self._adj[a].remove(b)
                    if not self._adj[a]:
                        del self._adj[a]
            elif n:
                self._counts[e]=n
                if not old:
                    self._adj.setdefault(u,set()).add(v)
                    self._adj.setdefault(v,set()).add(u)
            self._totals=after
        return RootResult("COMPLETE",tuple(delta),before,after,RootWork(**used))


class FirstAnchorK5(LocalRootedK5):
    """Identical plan/order/storage, fixed first driving constraint."""
    smallest=False
