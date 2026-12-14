"""K5 structural gates, shared rooted joins and all-move margin DP."""
from collections import defaultdict,Counter
from functools import lru_cache
from itertools import combinations_with_replacement,permutations
from math import comb

from app_gio02c2e3_rooted import plans,_evaluate,_edge,_EMPTY
from app_gio02c2e4_churn import WeightedK5Delta,_common
from app_gio02c2e2_completion import _profile


def _bounds(e,adj,tick):
    result=[]
    for u,v in (e,e[::-1]):
        tick("lookups")
        # Raw union degree is an upper bound on staged live degree.
        a,b=adj.base.get(u,_EMPTY),adj.born.get(u,_EMPTY)
        result.append(len(a)+len(b)-int(v in a or v in b))
    return tuple(result)


def _gate(e,n,counts,adj,tick):
    old=counts.get(e,0)
    bounds=_bounds(e,adj,tick)
    if not any(bounds):
        tick("coefficients")
        x=comb(n,5)
        tick("coefficients")
        return x-comb(old,5),bounds
    if max(old,n)==1 and min(bounds)==0:
        return 0,bounds
    return None,bounds


def _fits(requirements,bounds):
    a,b=requirements
    x,y=bounds
    return (a<=x and b<=y) or (a<=y and b<=x)


def _requirements(p):
    return tuple(sum(u==r for v,cs in p.steps for u,a in cs) for r in p.root)


@lru_cache(maxsize=1)
def _root_metadata():
    return tuple((p,_requirements(p)) for p in plans())


def _active(e,n,counts,bounds,tick):
    old=counts.get(e,0)
    diffs={}
    active={}
    for i,(p,req) in enumerate(_root_metadata()):
        tick("plans")
        a=p.multiplicity
        if a>max(old,n) or not _fits(req,bounds):
            continue
        if a not in diffs:
            tick("coefficients")
            x=comb(n,a)
            tick("coefficients")
            diffs[a]=x-comb(old,a)
        if diffs[a]:
            active[i]=diffs[a]
    return active


@lru_cache(maxsize=1)
def groups():
    """Canonical root-preserving unweighted residuals + monomials.
    Roots may swap; weighted ties choose minimum transformed weight vector.
    Each monomial retains its own original stabilizer.
    """
    grouped=defaultdict(list)
    for i,p in enumerate(plans()):
        r,s=p.root
        rest=tuple(v for v in range(p.vertices) if v not in p.root)
        residual=tuple((u,v,a) for v,cs in p.steps for u,a in cs)
        candidates=[]
        for roots in ((r,s),(s,r)):
            for tail in permutations(rest):
                labels={v:j for j,v in enumerate(roots+tail)}
                w=tuple(sorted((*_edge(labels[u],labels[v]),a) for u,v,a in residual))
                candidates.append((tuple((u,v) for u,v,a in w),tuple(a for u,v,a in w)))
        skeleton,weights=min(candidates)
        grouped[p.vertices,skeleton].append((i,weights,p.stabilizer))
    out=[]
    for (vertices,edges),monomials in sorted(grouped.items()):
        bound={0,1}
        steps=[]
        while len(bound)<vertices:
            options=[]
            for v in range(vertices):
                if v in bound:
                    continue
                cs=tuple((u,edges.index(_edge(u,v))) for u in sorted(bound)
                         if _edge(u,v) in edges)
                if cs:
                    options.append((v,cs))
            v,cs=max(options,key=lambda item:(len(item[1]),-item[0]))
            steps.append((v,cs))
            bound.add(v)
        out.append((vertices,edges,tuple(steps),tuple(monomials)))
    assert len(out)==12
    assert len({(v,e,w) for v,e,s,ms in out for i,w,t in ms})==18
    return tuple(out)


def _shared(group,active,e,counts,adj,tick):
    vertices,edges,steps,monomials=group
    live=tuple((i,w,t) for i,w,t in monomials if i in active)
    if not live:
        return 0
    if len(live)==1:
        i,w,t=live[0]
        return active[i]*_evaluate(plans()[i],e,counts,adj,tick,False)
    labels=[None]*vertices
    used=set(e)
    caps=[0]*len(edges)
    numerators=dict.fromkeys((i for i,w,t in live),0)

    def visit(step,feasible):
        if step==len(steps):
            tick("embeddings")
            cache={}
            for i,weights,t in feasible:
                weight=1
                for pos,a in enumerate(weights):
                    key=(pos,a)
                    if key not in cache:
                        tick("coefficients")
                        cache[key]=comb(caps[pos],a)
                    weight*=cache[key]
                numerators[i]+=weight
            return
        v,cs=steps[step]
        u,_=cs[0]
        for w in adj.get(labels[u],_EMPTY):
            tick("probes")
            if w in used:
                continue
            current=feasible
            for u,pos in cs:
                tick("lookups")
                n=counts.get(_edge(labels[u],w),0)
                caps[pos]=n
                current=tuple(m for m in current if m[1][pos]<=n)
                if not current:
                    break
            else:
                tick("bindings")
                labels[v]=w
                used.add(w)
                visit(step+1,current)
                used.remove(w)
    for a,b in (e,e[::-1]):
        tick("orientations")
        labels[0],labels[1]=a,b
        visit(0,live)
    result=0
    for i,w,t in live:
        q,rem=divmod(numerators[i],t)
        assert not rem
        result+=active[i]*q
    return result


def _root_delta(e,n,counts,adj,tick,grouped):
    direct,bounds=_gate(e,n,counts,adj,tick)
    if direct is not None:
        return direct
    active=_active(e,n,counts,bounds,tick)
    if grouped:
        return sum(_shared(g,active,e,counts,adj,tick) for g in groups())
    return sum(d*_evaluate(plans()[i],e,counts,adj,tick,False)
               for i,d in active.items())


def _margins(supports,capacities,tick):
    """Enumerate feasible 5-occurrence marginal vectors once per view."""
    for selection in combinations_with_replacement(range(len(supports)),5):
        tick("prefixes")
        used=Counter(selection)
        if any(capacities[i]<a for i,a in used.items()):
            continue
        tick("completions")
        if _profile(tuple(supports[i] for i in selection)).minimum_edges==0:
            yield tuple(used[i] for i in range(len(supports)))


def _margin5(moves,tick):
    """Exact J5 via old margins and truncated row-polynomial products."""
    left=tuple(sorted({g for g,h in moves}))
    right=tuple(sorted({h for g,h in moves}))
    matrix=tuple(tuple(moves.get((g,h),0) for h in right) for g in left)
    rs=tuple(map(sum,matrix))
    cs=tuple(sum(row[j] for row in matrix) for j in range(len(right)))
    valid_new=set(_margins(right,cs,tick))
    if not valid_new:
        return 0
    zero=(0,)*len(right)
    cache={}
    total=0

    def choices(i,q):
        key=(i,q)
        if key not in cache:
            row=matrix[i]
            options=tuple(j for j,n in enumerate(row) if n)
            out=[]
            for selection in combinations_with_replacement(options,q):
                tick("candidates")
                used=Counter(selection)
                if any(row[j]<a for j,a in used.items()):
                    continue
                weight=1
                for j,a in used.items():
                    tick("coefficients")
                    weight*=comb(row[j],a)
                out.append((tuple(used[j] for j in range(len(right))),weight))
            cache[key]=tuple(out)
        return cache[key]

    for margin in _margins(left,rs,tick):
        dp={zero:1}
        for i,q in enumerate(margin):
            if not q:
                continue
            nxt=defaultdict(int)
            for x,v in dp.items():
                for y,w in choices(i,q):
                    tick("candidates")
                    z=tuple(a+b for a,b in zip(x,y))
                    nxt[z]+=v*w
            dp=nxt
        for z,w in dp.items():
            tick("candidates")
            if z in valid_new:
                tick("terms")
                total+=w
    return total


def _common_delta(moves,unchanged,base,strata,tick):
    # Fixed experimental crossover: tiny projection domains only.
    # No asymptotic or timing dominance is asserted.
    if 5 not in strata or len(moves)<12 or len({g for g,h in moves})>6 or len({h for g,h in moves})>6:
        return _common(moves,unchanged,base,strata,tick)
    other=tuple(j for j in strata if j!=5)
    return _common(moves,unchanged,base,other,tick)+_margin5(moves,tick)


class GatedK5Delta(WeightedK5Delta):
    def _phase_delta(self,e,n,counts,adj,tick):
        return _root_delta(e,n,counts,adj,tick,False)


class GroupedK5Delta(GatedK5Delta):
    def __init__(self,max_edits=64):
        super().__init__(max_edits)
        groups()
        _root_metadata()

    def _phase_delta(self,e,n,counts,adj,tick):
        return _root_delta(e,n,counts,adj,tick,True)


class MarginK5Delta(WeightedK5Delta):
    def _common_delta(self,moves,unchanged,base,strata,tick):
        return _common_delta(moves,unchanged,base,strata,tick)


class FactorizedK5Delta(GroupedK5Delta):
    def _common_delta(self,moves,unchanged,base,strata,tick):
        return _common_delta(moves,unchanged,base,strata,tick)
