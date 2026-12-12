"""APP-GIO-02C.1b: equivalent fused dispatch, factorial controls, lazy balls."""
from collections import deque
from math import comb

from app_gio02b3_sparse_vectors import _sparse_vectors
from app_gio02b5_occupancy import _connected_occupancies
from app_gio02c1a_compact import CompactAdaptiveCountDelta, _direct


def _select(cells,sizes,tick,common=False,*,zero=True,sparse=True):
    """Return policy label and root. One active cell or none by contract.

    Original order of decisions: zero, isolated, sparse, occupancy.
    On a nonisolated block with enough capacity and irrevocably failed
    sparse eligibility, unexamined cells cannot change the decision.
    No filtered copy; selected kernel receives original cells and meters
    its own zero-capacity filtering.
    """
    for root_index,root in enumerate(cells):
        tick("dispatch")
        if root[2]>root[3]:
            break
    else:
        return "zero",None

    g,h,n,u=root
    capacity=n
    p=1
    left=set(g)
    right=set(h) if common else None
    old_adjacent=False
    new_adjacent=not common
    clique=left.copy() if sparse and n==1 else set()
    kmin=min(sizes)
    for i,cell in enumerate(cells):
        if i==root_index:
            continue
        tick("dispatch")
        a,b,m,_=cell
        if not m:
            continue
        capacity+=m
        p+=1
        if not old_adjacent:
            old_adjacent=not left.isdisjoint(a)
        if not new_adjacent:
            new_adjacent=not right.isdisjoint(b)
        if clique:
            if m!=1:
                clique.clear()
            else:
                clique.intersection_update(a)
        if old_adjacent and new_adjacent and not clique and (
                not zero or capacity>=kmin):
            return "occupancy",root

    if zero and capacity<kmin:
        return "zero",root
    if not old_adjacent or not new_adjacent:
        return "isolated",root
    if clique:
        v=s=0
        for k in range(1,min(p,max(sizes))+1):
            tick("dispatch")
            tick("coefficients")
            c=comb(p-1,k-1)
            s+=c
            if k in sizes:
                v+=c
        if v<=32 and s>=4*v:
            return "sparse",root
    return "occupancy",root


def _fused_count(cells,sizes,tick,common=False,*,zero=True,sparse=True):
    strategy,root=_select(cells,sizes,tick,common,zero=zero,sparse=sparse)
    if strategy=="zero":
        tick("direct_blocks")
        return dict.fromkeys(sizes,0)
    if strategy=="isolated":
        return _direct(root[2],root[3],sizes,tick)
    if strategy=="sparse":
        tick("sparse_blocks")
        return _sparse_vectors(cells,sizes,tick,common)
    tick("occupancy_blocks")
    return _connected_occupancies(cells,sizes,tick,common)


class CompactFusedCountDelta(CompactAdaptiveCountDelta):
    """Same full 02C.1 policy; metered work may differ."""
    _count_vectors=staticmethod(_fused_count)


class NoSparseCountDelta(CompactFusedCountDelta):
    """Factorial control: disable ONLY sparse decision."""
    @staticmethod
    def _count_vectors(cells,sizes,tick,common=False):
        return _fused_count(cells,sizes,tick,common,sparse=False)


class NoZeroCountDelta(CompactFusedCountDelta):
    """Factorial control: disable ONLY insufficient-capacity zero gate."""
    @staticmethod
    def _count_vectors(cells,sizes,tick,common=False):
        return _fused_count(cells,sizes,tick,common,zero=False)


class NeitherCountDelta(CompactFusedCountDelta):
    """Factorial control: disable both independent policy gates."""
    @staticmethod
    def _count_vectors(cells,sizes,tick,common=False):
        return _fused_count(cells,sizes,tick,common,zero=False,sparse=False)


class LazyFusedCountDelta(CompactFusedCountDelta):
    """Discover the root layer once; allocate BFS containers only if needed.

    Same active view, radius, posting/probe/type charges and cache keys.
    Singleton return is a tuple of ONE support (not a support tuple).
    No shortcut on common cells, no extra preliminary probe or fallback.
    """
    def _discover_ball(self,seed,radius,neighbors,tick,admit):
        admit()
        if radius==0:
            return (seed,)
        seen=queue=None
        for c in seed:
            tick("probes")
            for h in neighbors(c):
                if h==seed:
                    continue
                if seen is None:
                    seen={seed}
                    queue=deque()
                if h not in seen:
                    admit()
                    seen.add(h)
                    queue.append((h,1))
        if seen is None:
            return (seed,)
        scanned=set(seed)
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
