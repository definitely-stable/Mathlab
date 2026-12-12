"""APP-GIO-02B.4: exact count deltas on budgeted local type neighborhoods."""
from collections import Counter, deque
from dataclasses import dataclass

from app_gio02b1_factorized import FactorizedCountDelta, CountRow
from app_gio02b2_components import _Refuse
from app_gio02b3_sparse_vectors import SparseBudget, _sparse_vectors


@dataclass(frozen=True)
class NeighborhoodBudget(SparseBudget):
    types: int = 10_000
    probes: int = 80_000
    ball_types: int = 64

    def __post_init__(self):
        super().__post_init__()
        if any(type(x) is not int or x < 0
               for x in (self.types,self.probes,self.ball_types)):
            raise ValueError("nonnegative integer neighborhood budgets required")


@dataclass(frozen=True)
class NeighborhoodWork:
    changed: int
    old_balls: int
    new_balls: int
    move_anchors: int
    peak_ball: int
    postings: int
    vectors: int
    branches: int
    cells: int
    coefficients: int
    types: int
    probes: int


@dataclass(frozen=True)
class NeighborhoodResult:
    status: str
    rows: tuple[CountRow, ...] | None
    work: NeighborhoodWork
    reason: str | None = None


class NeighborhoodCountDelta(FactorizedCountDelta):
    """No global component-size or degree invariant.

    COMPLETE exact count rows, UNKNOWN no rows/no mutation. A local
    neighborhood or work cap is a refusal, not an out-of-model verdict.
    Supports remain bounded-rank, IDs distinct, single-writer in-memory.
    """
    _counter_fields = ("postings","vectors","branches","cells",
                       "coefficients","types","probes")
    _work_type = NeighborhoodWork
    _count_vectors = staticmethod(_sparse_vectors)

    # Private storage and one-view strategy hooks. Defaults preserve the
    # original set representation and the original work ledger.
    def _posting_members(self, c):
        return self._coords.get(c, ())

    def _posting_add(self, c, g):
        self._coords.setdefault(c,set()).add(g)

    def _posting_remove(self, c, g):
        self._coords[c].remove(g)
        if not self._coords[c]:
            del self._coords[c]

    def _one_view(self, members, anchor, amount, delta, new, tick):
        cells=[]
        for g in sorted(members):
            tick("cells")
            n=amount(g,new)
            u=n-delta[g]
            if g<anchor:
                n=u
            cells.append((g,g,n,u if g==anchor else n))
        return self._count_vectors(cells,self.sizes,tick)

    def _discover_ball(self, seed, radius, neighbors, tick, admit):
        seen={seed}
        queue=deque([(seed,0)])
        admit()
        scanned=set()
        while queue:
            g,depth=queue.popleft()
            if depth==radius:
                continue
            for c in g:
                if c in scanned:
                    continue
                scanned.add(c)
                tick("probes")
                for h in neighbors(c):
                    if h not in seen:
                        admit()
                        seen.add(h)
                        queue.append((h,depth+1))
        return frozenset(seen)

    def apply(self, edits, budget=NeighborhoodBudget()):
        if not isinstance(budget,NeighborhoodBudget):
            raise ValueError("NeighborhoodBudget required")
        changed=self._normalize(edits)
        departures,arrivals,moves=Counter(),Counter(),Counter()
        for i,h in changed.items():
            g=self._owners.get(i)
            if g is not None:
                departures[g]+=1
            if h is not None:
                arrivals[h]+=1
            if g is not None and h is not None:
                moves[g,h]+=1
        touched=sorted(departures.keys() | arrivals.keys())
        final={g:self._groups.get(g,0)-departures[g]+arrivals[g] for g in touched}
        overlay={}
        for g in touched:
            if final[g] and g not in self._groups:
                for c in g:
                    overlay.setdefault(c,set()).add(g)
        used=dict.fromkeys(self._counter_fields,0)
        old_balls,new_balls={},{}
        peak=anchors=0
        radius=max(self.sizes)-1

        def tick(key):
            if used[key]>=getattr(budget,key):
                raise _Refuse("UNKNOWN",key)
            used[key]+=1

        def work():
            return self._work_type(len(changed),len(old_balls),len(new_balls),
                                    anchors,peak,**used)

        def amount(g,new):
            return final.get(g,self._groups.get(g,0)) if new else self._groups.get(g,0)

        def neighbors(c,new):
            for g in self._posting_members(c):
                tick("postings")
                if amount(g,new):
                    yield g
            if new:
                for g in overlay.get(c,()):
                    tick("postings")
                    yield g

        def ball(seed,new):
            nonlocal peak
            cache=new_balls if new else old_balls
            if seed in cache:
                return cache[seed]
            admitted=0

            def admit():
                nonlocal admitted,peak
                if admitted>=budget.ball_types:
                    raise _Refuse("UNKNOWN","ball_types")
                tick("types")
                admitted+=1
                peak=max(peak,admitted)

            cache[seed]=self._discover_ball(
                seed,radius,lambda c:neighbors(c,new),tick,admit)
            return cache[seed]

        def add(dst,src):
            for k,n in src.items():
                dst[k]+=n

        try:
            old_total=dict.fromkeys(self.sizes,0)
            new_total=dict.fromkeys(self.sizes,0)
            common=dict.fromkeys(self.sizes,0)
            for new,delta,total in ((False,departures,old_total),
                                    (True,arrivals,new_total)):
                # Canonical least type containing a genuinely changed ID,
                # not least occupied type. Earlier types may still contain
                # unchanged IDs; later types are unrestricted.
                for anchor in sorted(delta):
                    add(total,self._one_view(ball(anchor,new),anchor,
                                             amount,delta,new,tick))

            ordered_moves=sorted(moves.items())
            for j,((g,h),n) in enumerate(ordered_moves):
                anchors+=1
                left,right=ball(g,False),ball(h,True)
                cells=[]
                # Every common motif anchored at (g,h) lies in both balls.
                # Earlier move cells are forbidden; later ones unrestricted.
                # Diagonals contain only unchanged retained owners.
                for t in sorted(left):
                    tick("cells")
                    if t in right:
                        u=self._groups[t]-departures[t]
                        if u:
                            cells.append((t,t,u,u))
                for i in range(j,len(ordered_moves)):
                    tick("cells")
                    (p,q),m=ordered_moves[i]
                    if p in left and q in right:
                        cells.append((p,q,m,0 if i==j else m))
                add(common,self._count_vectors(cells,self.sizes,tick,common=True))
        except _Refuse as exc:
            return NeighborhoodResult(exc.args[0],None,work(),exc.args[1])

        rows=[]
        for k in self.sizes:
            removed=old_total[k]-common[k]
            created=new_total[k]-common[k]
            preserved=self._counts[k]-removed
            assert min(removed,created,preserved)>=0
            rows.append(CountRow(k,self._counts[k],preserved+created,
                                 created,removed,preserved))
        # All local work and refusal gates precede persistent writes.
        for g in touched:
            if g in self._groups and not final[g]:
                for c in g:
                    self._posting_remove(c,g)
                del self._groups[g]
        for g in touched:
            if final[g]:
                if g not in self._groups:
                    for c in g:
                        self._posting_add(c,g)
                self._groups[g]=final[g]
        for i,h in changed.items():
            if h is None:
                del self._owners[i]
            else:
                self._owners[i]=h
        self._counts={row.size:row.after for row in rows}
        return NeighborhoodResult("COMPLETE",tuple(rows),work())
