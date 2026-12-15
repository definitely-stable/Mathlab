"""Shared K6 residual joins with independent weighted numerators."""
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import permutations
from math import comb

from app_gio02c2e3_rooted import _edge,_EMPTY,_evaluate
from app_gio02c2e4a_factorized import _fits
from app_gio02c2e5a_rooted import GatedRootedK6,plans6,metadata6


@dataclass(frozen=True)
class Skeleton:
    vertices:int
    edges:tuple
    steps:tuple
    monomials:tuple # (original plan index, residual multiplicities, stabilizer)
    masks:tuple # per edge position, capacity clipped at 6 -> admissible bits


@lru_cache(maxsize=1)
def skeletons6():
    grouped=defaultdict(list)
    for i,p in enumerate(plans6()):
        r,s=p.root
        rest=tuple(v for v in range(p.vertices) if v not in p.root)
        residual=tuple((u,v,a) for v,cs in p.steps for u,a in cs)
        candidates=[]
        for roots in ((r,s),(s,r)):
            for tail in permutations(rest):
                labels={v:j for j,v in enumerate(roots+tail)}
                w=tuple(sorted((*_edge(labels[u],labels[v]),a) for u,v,a in residual))
                candidates.append((tuple((u,v) for u,v,a in w),tuple(a for u,v,a in w)))
        edges,weights=min(candidates)
        grouped[p.vertices,edges].append((i,weights,p.stabilizer))
    out=[]
    for (vertices,edges),ms in sorted(grouped.items()):
        bound={0,1}
        steps=[]
        while len(bound)<vertices:
            options=[]
            for v in range(vertices):
                if v not in bound:
                    cs=tuple((u,edges.index(_edge(u,v))) for u in sorted(bound)
                             if _edge(u,v) in edges)
                    if cs:
                        options.append((v,cs))
            v,cs=max(options,key=lambda item:(len(item[1]),-item[0]))
            steps.append((v,cs))
            bound.add(v)
        masks=tuple(tuple(sum(1<<j for j,(_,w,_) in enumerate(ms) if w[pos]<=n)
                          for n in range(7)) for pos in range(len(edges)))
        out.append(Skeleton(vertices,edges,tuple(steps),tuple(ms),masks))
    assert len(out)==31
    assert sorted(i for g in out for i,w,t in g.monomials)==list(range(61))
    return tuple(out)


def _bits(mask):
    while mask:
        bit=mask&-mask
        yield bit.bit_length()-1
        mask^=bit


def _active(e,n,old,bounds,tick):
    diffs={}
    active={}
    for i,(p,req) in enumerate(metadata6()):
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


def _shared(g,active,e,counts,adj,delta,tick,smallest,bitmask):
    ms=g.monomials
    live=tuple(j for j,(i,w,t) in enumerate(ms) if i in active)
    if not live:
        return
    if len(live)==1:
        i,w,t=ms[live[0]]
        p=plans6()[i]
        delta[p.pattern]+=active[i]*_evaluate(p,e,counts,adj,tick,smallest)
        return
    labels=[None]*g.vertices
    used=set(e)
    caps=[0]*len(g.edges)
    numerators=[0]*len(ms)

    def visit(step,feasible):
        if step==len(g.steps):
            tick("embeddings")
            cache={}
            for j in (_bits(feasible) if bitmask else feasible):
                _,weights,_=ms[j]
                weight=1
                for pos,a in enumerate(weights):
                    key=(pos,a)
                    if key not in cache:
                        tick("coefficients")
                        cache[key]=comb(caps[pos],a)
                    weight*=cache[key]
                numerators[j]+=weight
            return
        v,cs=g.steps[step]
        anchor=(min(cs,key=lambda x:(len(adj.get(labels[x[0]],_EMPTY)),x[0]))
                if smallest else cs[0])
        constraints=(anchor,)+tuple(c for c in cs if c!=anchor)
        for w in adj.get(labels[anchor[0]],_EMPTY):
            tick("probes")
            if w in used:
                continue
            current=feasible
            for u,pos in constraints:
                tick("lookups")
                n=counts.get(_edge(labels[u],w),0)
                caps[pos]=n
                if bitmask:
                    current &= g.masks[pos][min(n,6)]
                else:
                    current=tuple(j for j in current if ms[j][1][pos]<=n)
                if not current:
                    break
            else:
                tick("bindings")
                labels[v]=w
                used.add(w)
                visit(step+1,current)
                used.remove(w)
    initial=sum(1<<j for j in live) if bitmask else live
    for a,b in (e,e[::-1]):
        tick("orientations")
        labels[0],labels[1]=a,b
        visit(0,initial)
    for j in live:
        i,w,t=ms[j]
        q,rem=divmod(numerators[j],t)
        assert not rem
        delta[plans6()[i].pattern]+=active[i]*q


def grouped_delta(e,n,old,counts,adj,bounds,delta,tick,*,smallest,bitmask):
    """Pure precommit kernel; caller supplies safe nonroot degree upper bounds.

    Supports both exact adjacency and a future staged superset. Capacities
    must be nonnegative and all live neighbors must occur in postings.
    """
    if not any(bounds):
        tick("coefficients")
        x=comb(n,6)
        tick("coefficients")
        delta[0]+=x-comb(old,6)
        return
    if max(old,n)==1 and min(bounds)==0:
        return
    active=_active(e,n,old,bounds,tick)
    for g in skeletons6():
        _shared(g,active,e,counts,adj,delta,tick,smallest,bitmask)


class GatedSmallestK6(GatedRootedK6):
    smallest=True


class GroupedFirstK6(GatedRootedK6):
    bitmask=False

    def __init__(self):
        super().__init__()
        skeletons6()

    def _compute_delta(self,e,n,old,delta,tick):
        bounds=[]
        for u,v in (e,e[::-1]):
            tick("lookups")
            posting=self._adj.get(u,_EMPTY)
            bounds.append(len(posting)-int(v in posting))
        grouped_delta(e,n,old,self._counts,self._adj,bounds,delta,tick,
                      smallest=self.smallest,bitmask=self.bitmask)


class GroupedSmallestK6(GroupedFirstK6):
    smallest=True


class MaskFirstK6(GroupedFirstK6):
    bitmask=True


class MaskSmallestK6(GroupedSmallestK6):
    bitmask=True
