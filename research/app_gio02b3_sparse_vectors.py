"""APP-GIO-02B.3: sparse anchored bounded compositions, same count contract."""
from collections import Counter
from dataclasses import dataclass
from math import comb

from app_gio02b2_components import (
    ComponentBudget, ComponentWork, ComponentCountDelta, _qualifies,
)


@dataclass(frozen=True)
class SparseBudget(ComponentBudget):
    branches: int = 1_000_000
    cells: int = 5_000_000
    coefficients: int = 1_000_000

    def __post_init__(self):
        super().__post_init__()
        if any(type(x) is not int or x < 0
               for x in (self.branches, self.cells, self.coefficients)):
            raise ValueError("nonnegative integer budgets required")


@dataclass(frozen=True)
class SparseWork(ComponentWork):
    branches: int
    cells: int
    coefficients: int


def _sparse_vectors(cells, sizes, tick, common=False):
    """Enumerate exactly capacity-feasible vectors with positive anchor weight.

    An active cell has n>u (total vs unchanged capacity).
    Active cells precede inactive cells. Assign each vector uniquely to
    its least occupied active cell, then use increasing cell indices.
    No extra multiplicity factor for choosing a changed ID.
    """
    totals = dict.fromkeys(sizes, 0)
    active, inactive = [], []
    for g,h,n,u in cells:
        tick("cells")
        assert 0 <= u <= n
        if n:
            (active if n > u else inactive).append((g,h,n,u))
    if not active:
        return totals
    a = len(active)
    cells = active + inactive
    p = len(cells)
    suffix = [0]*(p+1)
    weights = [None]*p
    kmax = max(sizes)
    for i in range(p-1,-1,-1):
        tick("cells")
        _,_,n,u = cells[i]
        suffix[i] = suffix[i+1]+n
        table = []
        for x in range(1,min(n,kmax)+1):
            tick("coefficients")
            w = comb(n,x)
            if n == u:
                v = w
            elif x > u:
                v = 0
            else:
                tick("coefficients")
                v = comb(u,x)
            table.append((w,v))
        weights[i] = table

    chosen = []
    # Pass recursive callable explicitly, not via a self-capturing closure.
    def extend(recurse, start, left, all_weight, unchanged_weight, k):
        if not left:
            tick("vectors")
            left_types = Counter()
            right_types = Counter() if common else None
            for i,x in chosen:
                g,h,_,_ = cells[i]
                left_types[g] += x
                if common:
                    right_types[h] += x
            if _qualifies(left_types) and (not common or _qualifies(right_types)):
                totals[k] += all_weight-unchanged_weight
            return
        for i in range(start,p):
            tick("cells")
            if suffix[i] < left:
                break
            lo = max(1,left-suffix[i+1])
            hi = min(left,len(weights[i]))
            for x in range(lo,hi+1):
                tick("branches")
                w,v = weights[i][x-1]
                chosen.append((i,x))
                recurse(recurse,i+1,left-x,all_weight*w,unchanged_weight*v,k)
                chosen.pop()

    for k in sizes:
        for i in range(a):
            tick("cells")
            if suffix[i] < k:
                break
            lo = max(1,k-suffix[i+1])
            hi = min(k,len(weights[i]))
            for x in range(lo,hi+1):
                tick("branches")
                w,v = weights[i][x-1]
                chosen.append((i,x))
                extend(extend,i+1,k-x,w,v,k)
                chosen.pop()
    return totals


class SparseComponentCountDelta(ComponentCountDelta):
    """Same bounded component domain; new explicitly priced vector strategy."""
    _counter_fields = ("postings","vectors","branches","cells","coefficients")
    _work_type = SparseWork
    _count_vectors = staticmethod(_sparse_vectors)

    def apply(self, edits, budget=SparseBudget()):
        if not isinstance(budget,SparseBudget):
            raise ValueError("SparseBudget required")
        return super().apply(edits,budget)
