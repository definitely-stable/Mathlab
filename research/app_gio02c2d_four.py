"""Exact rank-two K=4 completion and phase specialization."""
from collections import Counter
from dataclasses import dataclass
from itertools import combinations_with_replacement
from math import comb

from app_gio02b1_factorized import CountRow,FactorizedCountDelta
from app_gio02c2c_weighted import _edge,_complete,_EMPTY,_Limit


@dataclass(frozen=True)
class FourBudget:
    probes:int=2_000_000
    pairs:int=100_000
    triples:int=200_000
    completions:int=500_000
    coefficients:int=1_000_000
    terms:int=1_000_000

    def __post_init__(self):
        if any(type(x) is not int or x<0 for x in vars(self).values()):
            raise ValueError("nonnegative integer four-motif caps required")


@dataclass(frozen=True)
class FourWork:
    changed:int
    touched:int
    move_cells:int
    phase_edges:int
    probes:int
    pairs:int
    triples:int
    completions:int
    coefficients:int
    terms:int


@dataclass(frozen=True)
class FourResult:
    status:str
    rows:tuple[CountRow,...] | None
    work:FourWork
    reason:str | None=None


def _complete4(a,b,c,tick):
    """All fourth supports, exact rank two, at most three answers."""
    tick("completions")
    if a==b==c:
        return (a,)
    if a==b or a==c or b==c:
        repeated,other=(a,c) if a==b else ((a,b) if a==c else (b,a))
        third=_complete(repeated,other)
        return () if third is None else (other,third)
    deg=Counter(v for e in (a,b,c) for v in e)
    if len(deg)==3:
        return (a,b,c)
    leaves=[v for v,n in deg.items() if n==1]
    if len(deg)==4 and len(leaves)==2:
        return (_edge(*leaves),)
    return ()


def _choose(n,k,tick):
    tick("coefficients")
    return comb(n,k)


def _weight(cells,moves,tick):
    result=1
    for cell,k in Counter(cells).items():
        n=moves[cell]
        if n<k:
            return 0
        result*=n if k==1 else _choose(n,k,tick)
    return result


def _common4(moves,amount,neighbors,tick,strata=(1,2,3,4)):
    """Exact common affected identities by number of moved members.

    neighbors(v) yields old support neighbors (may include extinct
    supports); amount is unchanged multiplicity after departures.
    """
    cells=sorted(moves)
    total=0

    def add(x):
        nonlocal total
        if x:
            tick("terms")
            total+=x

    # Exactly one move. For distinct incident g,h the third edge t
    # determines the only three possible unchanged support multisets.
    for g,h in (cells if 1 in strata else ()):
        t=_complete(g,h)
        if t is not None:
            x,y,z=amount(g),amount(h),amount(t)
            m=moves[g,h]
            add(m*x*y*z)
            if z>=2 and x+y:
                add(m*_choose(z,2,tick)*(x+y))

    # Exactly two moves. At least one unchanged edge is incident to
    # the union of the old moved supports by connectedness.
    for i,a in enumerate(cells if 2 in strata else ()):
        for j in range(i,len(cells)):
            tick("pairs")
            b=cells[j]
            weight=_weight((a,b),moves,tick)
            if not weight:
                continue
            vertices=set(a[0]+b[0])
            for v in sorted(vertices):
                for w in neighbors(v):
                    tick("probes")
                    if w in vertices and w<v:
                        continue
                    e=_edge(v,w)
                    n=amount(e)
                    if not n:
                        continue
                    left=_complete4(a[0],b[0],e,tick)
                    if not left:
                        continue
                    right=_complete4(a[1],b[1],e,tick)
                    for f in left:
                        if f not in right:
                            continue
                        # First incident diagonal edge in sorted order.
                        if f<e and not vertices.isdisjoint(f):
                            continue
                        m=amount(f)
                        if e==f:
                            if n>=2:
                                add(weight*_choose(n,2,tick))
                        elif m:
                            add(weight*n*m)

    # Exactly three or four moves. The first three sorted moved
    # cells determine <=3 completions in each view.
    for a,b,c in combinations_with_replacement(
            cells if 3 in strata or 4 in strata else (),3):
        tick("triples")
        weight=_weight((a,b,c),moves,tick)
        if not weight:
            continue
        left=_complete4(a[0],b[0],c[0],tick)
        if not left:
            continue
        right=_complete4(a[1],b[1],c[1],tick)
        for g in left:
            for h in right:
                tick("completions")
                if g==h:
                    if 3 in strata:
                        add(weight*amount(g))
                elif 4 in strata and (g,h)>=c and (g,h) in moves:
                    add(_weight((a,b,c,(g,h)),moves,tick))
    return total


def _mass4(e,n,d,new,amount,base,born,tick):
    """Positive count lost/gained by changing just multiplicity of e."""
    u,v=e
    k=n+d if new else n-d
    lo,hi=sorted((n,k))
    delta2=_choose(hi,2,tick)-_choose(lo,2,tick)
    value=_choose(hi,4,tick)-_choose(lo,4,tick)

    def postings(x):
        return base.get(x,_EMPTY),born.get(x,_EMPTY) if new else _EMPTY

    def degree(x):
        return sum(map(len,postings(x)))

    def scan(x):
        for posting in postings(x):
            for w in posting:
                tick("probes")
                yield w

    def add(x):
        nonlocal value
        if x:
            tick("terms")
            value+=x

    # Two distinct doubled incident types, counted once each.
    if delta2:
        for x,y in ((u,v),(v,u)):
            for w in scan(x):
                if w==y:
                    continue
                m=amount(_edge(x,w))
                if m>=2:
                    add(delta2*_choose(m,2,tick))

    # Orient path u--w--x--v from smaller union-degree endpoint.
    if degree(u)>degree(v):
        u,v=v,u
    for w in scan(u):
        if w==v:
            continue
        p=amount(_edge(u,w))
        if not p:
            continue
        q=amount(_edge(v,w))
        if q:
            # Triangle with one doubled edge, including the two
            # cases in which the changed edge appears only once.
            add(delta2*p*q)
            if p>=2:
                add(d*_choose(p,2,tick)*q)
            if q>=2:
                add(d*p*_choose(q,2,tick))
        # Four-cycle: common neighbor of w and v other than u.
        # Scan the smaller posting union without allocating copies.
        first,second=(w,v) if degree(w)<=degree(v) else (v,w)
        for x in scan(first):
            if x==u or x==v or x==w:
                continue
            a,b=amount(_edge(w,x)),amount(_edge(v,x))
            if a and b:
                add(d*p*a*b)
    return value


class WeightedFourDelta(FactorizedCountDelta):
    """Exact rank 2 K=4; no automatic fallback or global scan."""
    _defer_common=False

    def _after_phases(self,moves,unchanged,neighbors,tick,old,new,unchanged_ids):
        return _common4(moves,unchanged,neighbors,tick)

    def __init__(self,max_edits=64):
        super().__init__((4,),max_rank=2,max_edits=max_edits)

    def apply(self,edits,budget=FourBudget()):
        if not isinstance(budget,FourBudget):
            raise ValueError("FourBudget required")
        changed=self._normalize(edits)
        if any(g is not None and len(g)!=2 for g in changed.values()):
            raise ValueError("rank exactly two required")
        departures,arrivals,moves=Counter(),Counter(),Counter()
        for i,new in changed.items():
            old=self._owners.get(i)
            if old is not None:
                departures[old]+=1
            if new is not None:
                arrivals[new]+=1
            if old is not None and new is not None:
                moves[old,new]+=1
        touched=sorted(departures.keys()|arrivals.keys())
        old_n={e:self._groups.get(e,0) for e in touched}
        stage=old_n.copy()
        final={e:old_n[e]-departures[e]+arrivals[e] for e in touched}
        born={}
        for u,v in touched:
            if not old_n[u,v] and final[u,v]:
                born.setdefault(u,set()).add(v)
                born.setdefault(v,set()).add(u)
        used=dict.fromkeys(vars(budget),0)
        phase_edges=0

        def tick(key):
            if used[key]>=getattr(budget,key):
                raise _Limit(key)
            used[key]+=1

        def work():
            return FourWork(len(changed),len(touched),len(moves),phase_edges,**used)

        def amount(e):
            return stage.get(e,self._groups.get(e,0))

        try:
            old=0
            for e,d in sorted(departures.items()):
                phase_edges+=1
                n=amount(e)
                old+=_mass4(e,n,d,False,amount,self._coords,born,tick)
                stage[e]=n-d
            if not self._defer_common:
                common=_common4(moves,amount,lambda v:self._coords.get(v,_EMPTY),tick)
            new=0
            for e,d in sorted(arrivals.items()):
                phase_edges+=1
                n=amount(e)
                new+=_mass4(e,n,d,True,amount,self._coords,born,tick)
                stage[e]=n+d
            assert stage==final
            if self._defer_common:
                # The common diagonal is the unchanged retained population,
                # NOT the final overlay after arrivals.
                common=self._after_phases(
                    moves,lambda e:self._groups.get(e,0)-departures.get(e,0),
                    lambda v:self._coords.get(v,_EMPTY),tick,old,new,
                    len(self._owners)-sum(departures.values()))
            before=self._counts[4]
            removed,created=old-common,new-common
            preserved=before-removed
            after=preserved+created
            assert min(removed,created,preserved)>=0
            row=CountRow(4,before,after,created,removed,preserved)
        except _Limit as exc:
            return FourResult("UNKNOWN",None,work(),str(exc))

        for u,v in touched:
            e=(u,v)
            if old_n[e] and not final[e]:
                for a,b in ((u,v),(v,u)):
                    self._coords[a].remove(b)
                    if not self._coords[a]:
                        del self._coords[a]
                del self._groups[e]
        for u,v in touched:
            e=(u,v)
            if final[e]:
                if not old_n[e]:
                    self._coords.setdefault(u,set()).add(v)
                    self._coords.setdefault(v,set()).add(u)
                self._groups[e]=final[e]
        for i,g in changed.items():
            if g is None:
                del self._owners[i]
            else:
                self._owners[i]=g
        self._counts[4]=after
        return FourResult("COMPLETE",(row,),work())
