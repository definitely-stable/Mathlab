"""Exact rank-two K6 original-ID churn, staged shared-budget transaction."""
from collections import Counter
from dataclasses import dataclass
from math import comb

from app_gio02b1_factorized import CountRow,FactorizedCountDelta
from app_gio02c2e3_rooted import _edge,_EMPTY,_Limit,_evaluate
from app_gio02c2e4_churn import K5Budget,_Adj,_Capacity
from app_gio02c2e4a_factorized import _bounds
from app_gio02c2e5a_rooted import plans6
from app_gio02c2e5b_grouped import grouped_delta,skeletons6,_active
from app_gio02c2e2_completion import completion_cells


@dataclass(frozen=True)
class K6BatchBudget(K5Budget):
    plans:int=7808
    orientations:int=15616


@dataclass(frozen=True)
class K6Work:
    changed:int
    touched:int
    phase_edges:int
    move_cells:int
    zero_common:bool
    strata:tuple
    old_affected:int|None
    new_affected:int|None
    common_by_stratum:tuple|None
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
class K6Result:
    status:str
    rows:tuple[CountRow,...]|None
    work:K6Work
    reason:str|None=None


def diagonal_ball6(root,base,unchanged,tick):
    """Old-view support intersection radius five; scan vertex layers 0..4."""
    seen=set(root)
    front=set(root)
    result=set()
    for _ in range(5):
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


def common6(moves,unchanged,base,strata,tick):
    """Canonical five-cell prefix and exact F6 final cell; no global census."""
    cells=tuple(sorted(moves))
    selected=[]
    usage=Counter()
    out=[0]*6

    def capacity(c):
        return unchanged(c[0]) if c[0]==c[1] else moves.get(c,0)

    for j in strata:
        cached_root=None
        cached_ball=()
        def visit(rm,rd,lo_m,lo_d):
            nonlocal cached_root,cached_ball
            if rm+rd==1:
                tick("completions")
                family=completion_cells(tuple(c[0] for c in selected),
                                        tuple(c[1] for c in selected),moved=bool(rm))
                prior=selected[-1]
                for c in family:
                    tick("candidates")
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
                    out[j-1]+=weight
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
                    cached_ball=diagonal_ball6(root,base,unchanged,tick)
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
        visit(j,6-j,0,0)
        assert not selected and not usage
    return tuple(out)


class WeightedK6Delta(FactorizedCountDelta):
    """Research candidate: grouped mask-first rooted phases and exact churn."""
    smallest=False
    grouped=True

    def __init__(self,max_edits=64):
        super().__init__((6,),max_rank=2,max_edits=max_edits)
        skeletons6()

    def _phase_delta(self,e,n,counts,adj,tick):
        old=counts.get(e)
        bounds=_bounds(e,adj,tick)
        delta=[0]*26
        if self.grouped:
            grouped_delta(e,n,old,counts,adj,bounds,delta,tick,
                          smallest=self.smallest,bitmask=True)
        elif not any(bounds):
            tick("coefficients")
            x=comb(n,6)
            tick("coefficients")
            delta[0]=x-comb(old,6)
        elif not (max(old,n)==1 and min(bounds)==0):
            for i,d in _active(e,n,old,bounds,tick).items():
                p=plans6()[i]
                delta[p.pattern]+=d*_evaluate(p,e,counts,adj,tick,self.smallest)
        return sum(delta)

    def _common_delta(self,moves,unchanged,base,strata,tick):
        return common6(moves,unchanged,base,strata,tick)

    def apply(self,edits,budget=K6BatchBudget()):
        if type(budget) is not K6BatchBudget:
            raise ValueError("K6BatchBudget required")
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
        old_affected=new_affected=by_stratum=None

        def tick(key):
            if used[key]>=getattr(budget,key):
                raise _Limit(key)
            used[key]+=1

        def work():
            return K6Work(len(changed),len(touched),phase_edges,len(moves),
                          zero,strata,old_affected,new_affected,by_stratum,**used)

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
                if sign<0:
                    old_affected=old
                else:
                    new_affected=new
            assert stage==final
            m=sum(moves.values())
            u=len(self._owners)-sum(departures.values())
            strata=tuple(j for j in range(1,7) if j<=m and 6-j<=u)
            zero=min(old,new)==0
            by_stratum=(0,)*6 if zero or not strata else self._common_delta(
                moves,lambda e:self._groups.get(e,0)-departures.get(e,0),
                self._coords,strata,tick)
            assert len(by_stratum)==6 and min(by_stratum)>=0
            assert all(not x or j in strata for j,x in enumerate(by_stratum,1))
            common=sum(by_stratum)
            assert 0<=common<=min(old,new)
            before=self._counts[6]
            removed,created=old-common,new-common
            preserved=before-removed
            after=preserved+created
            assert min(removed,created,preserved)>=0
            row=CountRow(6,before,after,created,removed,preserved)
        except _Limit as exc:
            return K6Result("UNKNOWN",None,work(),str(exc))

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
        self._counts[6]=after
        return K6Result("COMPLETE",(row,),work())


class SmallestWeightedK6Delta(WeightedK6Delta):
    smallest=True


class GatedWeightedK6Delta(WeightedK6Delta):
    grouped=False


class GatedSmallestWeightedK6Delta(GatedWeightedK6Delta):
    smallest=True
