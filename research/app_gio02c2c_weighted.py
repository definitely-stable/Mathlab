"""Exact rank-two size-three motif churn with repeated supports and movable IDs.

No generic fallback. A transaction uses read-only multiplicity overlays and
a bounded move-cell pair census. All named budget refusals precede commit.
"""
from collections import Counter
from dataclasses import dataclass
from math import comb

from app_gio02b1_factorized import CountRow, FactorizedCountDelta


@dataclass(frozen=True)
class WeightedBudget:
    probes: int = 1_000_000
    pairs: int = 100_000
    coefficients: int = 100_000
    terms: int = 1_000_000

    def __post_init__(self):
        if any(type(x) is not int or x<0 for x in
               (self.probes,self.pairs,self.coefficients,self.terms)):
            raise ValueError("nonnegative integer weighted budgets required")


@dataclass(frozen=True)
class WeightedWork:
    changed: int
    touched: int
    move_cells: int
    phase_edges: int
    probes: int
    pairs: int
    coefficients: int
    terms: int


@dataclass(frozen=True)
class WeightedResult:
    status: str
    rows: tuple[CountRow,...] | None
    work: WeightedWork
    reason: str | None=None


class _Limit(Exception):
    pass


def _edge(u,v):
    return (u,v) if u<v else (v,u)


def _complete(a,b):
    """Unique third support for a valid triple, or None."""
    if a==b:
        return a
    if a[0]==b[0]:
        return _edge(a[1],b[1])
    if a[0]==b[1]:
        return _edge(a[1],b[0])
    if a[1]==b[0]:
        return _edge(a[0],b[1])
    if a[1]==b[1]:
        return _edge(a[0],b[0])
    return None


def _common_affected(moves,unchanged,tick):
    """Count common motifs containing >=2 moved IDs; no owner enumeration.

    Exactly two moves: unordered move-cell pair and its unique diagonal
    completion. Exactly three: lexicographically first two cells
    (with repetition) and unique third cell >= second.
    """
    cells=sorted(moves)
    total=0
    for i,a in enumerate(cells):
        x=moves[a]
        for j in range(i,len(cells)):
            tick("pairs")
            b=cells[j]
            y=moves[b]
            if i==j and x<2:
                continue
            g=_complete(a[0],b[0])
            h=_complete(a[1],b[1])
            if g is None or h is None:
                continue
            if g==h:
                # A diagonal cannot be a moved cell. Exactly two moves.
                u=unchanged(g)
                if u:
                    tick("terms")
                    if i==j:
                        tick("coefficients")
                        total+=comb(x,2)*u
                    else:
                        total+=x*y*u
                continue
            c=(g,h)
            if c<b or c not in moves:
                continue
            z=moves[c]
            tick("terms")
            if a==b==c:
                tick("coefficients")
                total+=comb(x,3)
            elif a==b:
                tick("coefficients")
                total+=comb(x,2)*z
            elif b==c:
                tick("coefficients")
                total+=x*comb(y,2)
            else:
                total+=x*y*z
    return total


_EMPTY=frozenset()


class WeightedTriangleDelta(FactorizedCountDelta):
    """Rank EXACTLY 2, K={3}; arbitrary IDs, multiplicity, topology.

    _coords is vertex -> distinct neighboring vertices, NOT owner postings.
    Same exact COUNT fields as generic MotifDelta. Invalid rank raises
    ValueError (no silently deduplicated supports, no generic fallback).
    """
    def __init__(self,max_edits=64):
        super().__init__((3,),max_rank=2,max_edits=max_edits)

    def apply(self,edits,budget=WeightedBudget()):
        if not isinstance(budget,WeightedBudget):
            raise ValueError("WeightedBudget required")
        changed=self._normalize(edits)
        if any(g is not None and len(g)!=2 for g in changed.values()):
            raise ValueError("weighted triangle domain requires rank exactly two")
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
        used=dict.fromkeys(("probes","pairs","coefficients","terms"),0)
        phase_edges=0

        def tick(key):
            if used[key]>=getattr(budget,key):
                raise _Limit(key)
            used[key]+=1

        def work():
            return WeightedWork(len(changed),len(touched),len(moves),phase_edges,**used)

        def amount(e):
            return stage.get(e,self._groups.get(e,0))

        def mass(e,n,d,new):
            # One-view binomial difference and triangle products.
            u,v=e
            k=n+d if new else n-d
            tick("coefficients")
            first=comb(n,3)
            tick("coefficients")
            second=comb(k,3)
            value=second-first if new else first-second
            a,b=self._coords.get(u,_EMPTY),self._coords.get(v,_EMPTY)
            aa,bb=(born.get(u,_EMPTY),born.get(v,_EMPTY)) if new else (_EMPTY,_EMPTY)
            if len(a)+len(aa)>len(b)+len(bb):
                u,v=v,u
                a,b=b,a
                aa,bb=bb,aa
            # old and born sets disjoint; skip extinct and not-yet-active edges
            # via multiplicity overlay, without copying a posting.
            for neighbors in (a,aa):
                for w in neighbors:
                    tick("probes")
                    if w==v or (w not in b and w not in bb):
                        continue
                    p,q=amount(_edge(u,w)),amount(_edge(v,w))
                    if p and q:
                        tick("terms")
                        value+=d*p*q
            return value

        try:
            old=0
            for e,d in sorted(departures.items()):
                phase_edges+=1
                n=amount(e)
                old+=mass(e,n,d,False)
                stage[e]=n-d
            common=_common_affected(moves,lambda e:amount(e),tick)
            new=0
            for e,d in sorted(arrivals.items()):
                phase_edges+=1
                n=amount(e)
                new+=mass(e,n,d,True)
                stage[e]=n+d
            assert stage==final
            before=self._counts[3]
            removed=old-common
            created=new-common
            preserved=before-removed
            after=preserved+created
            assert min(removed,created,preserved)>=0
            row=CountRow(3,before,after,created,removed,preserved)
        except _Limit as exc:
            return WeightedResult("UNKNOWN",None,work(),str(exc))

        # All named refusal gates precede persistent writes.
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
        self._counts[3]=after
        return WeightedResult("COMPLETE",(row,),work())
