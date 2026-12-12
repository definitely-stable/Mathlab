"""APP-GIO-02C.1: deterministic, metered per-anchor kernel selection.

One neighborhood transaction, one index, no retries and no shadow state.
Selection is a research heuristic, never a correctness certificate except
for the exact direct cases. A selected kernel can refuse on its own cap.
"""
from dataclasses import dataclass
from math import comb

from app_gio02b3_sparse_vectors import _sparse_vectors
from app_gio02b5_occupancy import (
    OccupancyBudget, OccupancyWork, OccupancyCountDelta,
    _connected_occupancies,
)


@dataclass(frozen=True)
class AdaptiveBudget(OccupancyBudget):
    dispatch: int = 1_000_000
    direct_blocks: int = 192
    sparse_blocks: int = 192
    occupancy_blocks: int = 192

    def __post_init__(self):
        super().__post_init__()
        if any(type(x) is not int or x < 0 for x in
               (self.dispatch,self.direct_blocks,self.sparse_blocks,
                self.occupancy_blocks)):
            raise ValueError("nonnegative integer adaptive budgets required")


@dataclass(frozen=True)
class AdaptiveWork(OccupancyWork):
    dispatch: int
    direct_blocks: int
    sparse_blocks: int
    occupancy_blocks: int


def _adaptive_count(cells,sizes,tick,common=False):
    """Single positive-anchor block; dispatch once, no speculative execution.

    The direct cases are exact certificates, not global disjointness tests.
    Dense unit-capacity clique estimate: exact counts of raw sparse leaves
    and old-connected occupancy candidates, not a time prediction.
    """
    live=[]
    root=None
    capacity=0
    unit=True
    for cell in cells:
        tick("dispatch")
        g,h,n,u=cell
        assert 0<=u<=n
        if n:
            live.append(cell)
            capacity+=n
            unit &= n==1
            if n>u:
                assert root is None
                root=cell
    if root is None or capacity<min(sizes):
        tick("direct_blocks")
        return dict.fromkeys(sizes,0)

    # In a common block, isolation in EITHER projection is sufficient.
    # Any qualifying connected selection containing root must use it alone.
    old_adjacent=new_adjacent=False
    left,right=set(root[0]),set(root[1])
    clique_coords=left.copy() if unit else None
    for cell in live:
        tick("dispatch")
        if cell is root:
            continue
        g,h,_,_=cell
        old_adjacent |= not left.isdisjoint(g)
        if common:
            new_adjacent |= not right.isdisjoint(h)
        if unit:
            clique_coords.intersection_update(g)
    if not old_adjacent or (common and not new_adjacent):
        tick("direct_blocks")
        _,_,n,u=root
        rows={}
        for k in sizes:
            tick("coefficients")
            a=comb(n,k)
            if k<=u:
                tick("coefficients")
                a-=comb(u,k)
            rows[k]=a
        return rows

    # A shared old coordinate is a sufficient certificate of an old
    # cell clique (not necessary). Only unit capacities here. Then
    # V=sum C(p-1,k-1) and S=sum_{j<=kmax} C(p-1,j-1).
    # Frozen conservative threshold, not fitted to measured times.
    if unit and clique_coords:
        p=len(live)
        candidates={}
        for k in range(1,min(p,max(sizes))+1):
            tick("dispatch")
            tick("coefficients")
            candidates[k]=comb(p-1,k-1)
        v=sum(candidates.get(k,0) for k in sizes)
        s=sum(candidates.values())
        if v<=32 and s>=4*v:
            tick("sparse_blocks")
            return _sparse_vectors(live,sizes,tick,common)
    tick("occupancy_blocks")
    return _connected_occupancies(live,sizes,tick,common)


class AdaptiveCountDelta(OccupancyCountDelta):
    """Same exact COUNT domain as 02B.5; shared transaction-wide caps."""
    _counter_fields=OccupancyCountDelta._counter_fields+(
        "dispatch","direct_blocks","sparse_blocks","occupancy_blocks")
    _work_type=AdaptiveWork
    _count_vectors=staticmethod(_adaptive_count)

    def apply(self,edits,budget=AdaptiveBudget()):
        if not isinstance(budget,AdaptiveBudget):
            raise ValueError("AdaptiveBudget required")
        return super().apply(edits,budget)
