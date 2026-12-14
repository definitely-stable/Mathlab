"""Exact rank-two K5 identity churn using compiled rooted derivatives."""
from collections import Counter
from dataclasses import dataclass
from math import comb
from itertools import chain

from app_gio02b1_factorized import CountRow,FactorizedCountDelta
from app_gio02c2e3_rooted import plans,_evaluate,_Limit,_edge,_EMPTY
from app_gio02c2e2_completion import completion_cells


@dataclass(frozen=True)
class K5Budget:
    plans:int=2304
    orientations:int=4608
    probes:int=2_000_000
    lookups:int=4_000_000
    coefficients:int=4_000_000
    bindings:int=2_000_000
    embeddings:int=2_000_000
    ball_probes:int=1_000_000
    ball_types:int=100_000
    prefixes:int=1_000_000
    completions:int=500_000
    candidates:int=2_000_000
    terms:int=1_000_000

    def __post_init__(self):
        if any(type(x) is not int or x<0 for x in vars(self).values()):
            raise ValueError("nonnegative integer batch caps required")


@dataclass(frozen=True)
class K5Work:
    changed:int
    touched:int
    phase_edges:int
    move_cells:int
    zero_common:bool
    strata:tuple
    plans:int
    orientations:int
    probes:int
    lookups:int
    coefficients:int
    bindings:int
    embeddings:int
    ball_probes:int
    ball_types:int
    prefixes:int
    completions:int
    candidates:int
    terms:int


@dataclass(frozen=True)
class K5Result:
    status:str
    rows:tuple[CountRow,...]|None
    work:K5Work
    reason:str|None=None


class _Posting:
    """Disjoint base and born sets. Stale entries filtered by capacity."""
    def __init__(self,a,b):
        self.a,self.b=a,b

    def __len__(self):
        return len(self.a)+len(self.b)

    def __iter__(self):
        return chain(self.a,self.b)


class _Adj:
    def __init__(self,base,born):
        self.base,self.born=base,born

    def get(self,v,default=None):
        a,b=self.base.get(v,_EMPTY),self.born.get(v,_EMPTY)
        return _Posting(a,b) if b else a


class _Capacity:
    def __init__(self,base,stage):
        self.base,self.stage=base,stage

    def get(self,e,default=0):
        return self.stage.get(e,self.base.get(e,default))


def _derivative(e,n,counts,adj,tick,smallest):
    old=counts.get(e,0)
    diffs={}
    result=0
    for p in plans():
        tick("plans")
        a=p.multiplicity
        if a not in diffs:
            tick("coefficients")
            x=comb(n,a)
            tick("coefficients")
            diffs[a]=x-comb(old,a)
        if diffs[a]:
            result+=diffs[a]*_evaluate(p,e,counts,adj,tick,smallest)
    return result


def _diagonal_ball(root,base,unchanged,tick):
    """Old-view support distance <=4 from root. No ambient census.

    A connected five-occurrence motif containing root has every
    support within four support-intersection steps of root.
    Scan vertex layers 0..3, including old moved/deleted supports
    for reachability, retaining only unchanged positive capacities.
    """
    seen=set(root)
    front=set(root)
    result=set()
    for _ in range(4):
        nxt=set()
        for v in sorted(front):
            for w in base.get(v,_EMPTY):
                tick("ball_probes")
                e=_edge(v,w)
                if unchanged(e) and e not in result:
                    tick("ball_types")
                    result.add(e)
                if w not in seen:
                    seen.add(w)
                    nxt.add(w)
        front=nxt
        if not front:
            break
    return tuple(sorted(result))


def _common(moves,unchanged,base,strata,tick):
    """Canonical move-first multiset prefix, exact last-cell completion.

    For j<=3, diagonal prefix candidates use a bounded old-view ball
    of the first moved cell. j>=4 requires no ball. Only one cached
    ball retained, per first moved old support within each stratum.
    """
    cells=tuple(sorted(moves))
    selected=[]
    usage=Counter()
    total=0

    def capacity(c):
        return unchanged(c[0]) if c[0]==c[1] else moves.get(c,0)

    for j in strata:
        cached_root=None
        cached_ball=()
        def visit(rm,rd,lo_m,lo_d):
            nonlocal total,cached_root,cached_ball
            if rm+rd==1:
                tick("completions")
                family=completion_cells(tuple(c[0] for c in selected),
                                        tuple(c[1] for c in selected),moved=bool(rm))
                prior=selected[-1]
                for c in family:
                    tick("candidates")
                    # All moves precede diagonals; compare only within class.
                    if (prior[0]!=prior[1])==bool(rm) and c<prior:
                        continue
                    if capacity(c)<=usage.get(c,0):
                        continue
                    usage[c]+=1
                    weight=1
                    for x,n in usage.items():
                        tick("coefficients")
                        weight*=comb(capacity(x),n)
                    tick("terms")
                    total+=weight
                    usage[c]-=1
                    if not usage[c]:
                        del usage[c]
                return
            if rm:
                options=cells
                lo=lo_m
            else:
                root=selected[0][0]
                if cached_root!=root:
                    cached_ball=_diagonal_ball(root,base,unchanged,tick)
                    cached_root=root
                options=cached_ball
                lo=lo_d
            for i in range(lo,len(options)):
                tick("prefixes")
                c=options[i] if rm else (options[i],options[i])
                if usage.get(c,0)>=capacity(c):
                    continue
                selected.append(c)
                usage[c]+=1
                visit(rm-int(bool(rm)),rd-int(not rm),
                      i if rm else lo_m,lo_d if rm else i)
                selected.pop()
                usage[c]-=1
                if not usage[c]:
                    del usage[c]
        visit(j,5-j,0,0)
        assert not selected and not usage
    return total


class WeightedK5Delta(FactorizedCountDelta):
    """Exact total COUNT K5 on arbitrary rank-two owners, one atomic batch.

    No generic fallback or per-edge persistent commit.
    """
    smallest=False

    def _phase_delta(self,e,n,counts,adj,tick):
        return _derivative(e,n,counts,adj,tick,self.smallest)

    def _common_delta(self,moves,unchanged,base,strata,tick):
        return _common(moves,unchanged,base,strata,tick)

    def __init__(self,max_edits=64):
        super().__init__((5,),max_rank=2,max_edits=max_edits)
        plans()

    def apply(self,edits,budget=K5Budget()):
        if not isinstance(budget,K5Budget):
            raise ValueError("K5Budget required")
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
        counts=_Capacity(self._groups,stage)
        used=dict.fromkeys(vars(budget),0)
        phase_edges=0
        zero=False
        strata=()

        def tick(key):
            if used[key]>=getattr(budget,key):
                raise _Limit(key)
            used[key]+=1

        def work():
            return K5Work(len(changed),len(touched),phase_edges,len(moves),
                          zero,strata,**used)

        try:
            old=new=0
            for edits_by_type,sign,adj in (
                    (departures,-1,_Adj(self._coords,{})),
                    (arrivals,1,_Adj(self._coords,born))):
                for e,d in sorted(edits_by_type.items()):
                    phase_edges+=1
                    n=counts.get(e)+sign*d
                    delta=self._phase_delta(e,n,counts,adj,tick)
                    assert sign*delta>=0
                    if sign<0:
                        old-=delta
                    else:
                        new+=delta
                    stage[e]=n
            assert stage==final
            m=sum(moves.values())
            u=len(self._owners)-sum(departures.values())
            strata=tuple(j for j in range(1,6) if j<=m and 5-j<=u)
            zero=min(old,new)==0
            common=0 if zero or not strata else self._common_delta(
                moves,lambda e:self._groups.get(e,0)-departures.get(e,0),
                self._coords,strata,tick)
            assert 0<=common<=min(old,new)
            before=self._counts[5]
            removed,created=old-common,new-common
            preserved=before-removed
            after=preserved+created
            assert min(removed,created,preserved)>=0
            row=CountRow(5,before,after,created,removed,preserved)
        except _Limit as exc:
            return K5Result("UNKNOWN",None,work(),str(exc))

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
        self._counts[5]=after
        return K5Result("COMPLETE",(row,),work())


class SmallestWeightedK5Delta(WeightedK5Delta):
    smallest=True
