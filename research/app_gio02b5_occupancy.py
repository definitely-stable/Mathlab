"""APP-GIO-02B.5: connected occupied cells and exact truncated convolution."""
from dataclasses import dataclass
from math import comb

from app_gio02b4_neighborhoods import (
    NeighborhoodBudget, NeighborhoodWork, NeighborhoodCountDelta,
)


@dataclass(frozen=True)
class OccupancyBudget(NeighborhoodBudget):
    occupancies: int = 200_000
    incidences: int = 5_000_000
    convolutions: int = 5_000_000

    def __post_init__(self):
        super().__post_init__()
        if any(type(x) is not int or x < 0 for x in
               (self.occupancies,self.incidences,self.convolutions)):
            raise ValueError("nonnegative integer occupancy budgets required")


@dataclass(frozen=True)
class OccupancyWork(NeighborhoodWork):
    occupancies: int
    incidences: int
    convolutions: int


def _bits(mask):
    while mask:
        bit=mask & -mask
        mask ^= bit
        yield bit.bit_length()-1


def _connected_occupancies(cells,sizes,tick,common=False):
    """Private 02B.4 block contract: zero or ONE positive-anchor cell.

    Connected occupied cells in the old projection, then both coverage
    constraints and new connectivity (common blocks). Every occupied
    cell gets at least one original owner. Polynomial coefficients are
    anchored ID-set weights, not counts of allocations.
    """
    totals=dict.fromkeys(sizes,0)
    live=[]
    roots=[]
    for g,h,n,u in cells:
        tick("cells")
        assert 0<=u<=n
        if n:
            if n>u:
                roots.append(len(live))
            live.append((g,h,n,u))
    if not roots:
        return totals
    assert len(roots)==1, "02B.4 block must have exactly one active cell"
    root=roots[0]
    p=len(live)
    kmax=max(sizes)
    # Each projection has coordinate -> bitset of distinct CELL indices.
    # Do not collapse cells sharing the same projected type.
    views=2 if common else 1
    posts=[{} for _ in range(views)]
    for i,cell in enumerate(live):
        for v in range(views):
            for c in cell[v]:
                tick("incidences")
                posts[v][c]=posts[v].get(c,0)|(1<<i)
    adjacency=[[] for _ in range(views)]
    masks=[]
    for i,cell in enumerate(live):
        private=[]
        for v in range(views):
            adjacent=0
            for c in cell[v]:
                tick("incidences")
                m=posts[v][c]
                adjacent |= m
                private.append(m)
            adjacency[v].append(adjacent & ~(1<<i))
        masks.append(tuple(private))

    # Binomial factors, with a positive anchor built into root alone.
    weights=[]
    for i,(_,_,n,u) in enumerate(live):
        table=[0]
        for x in range(1,min(n,kmax)+1):
            tick("coefficients")
            w=comb(n,x)
            if i==root and x<=u:
                tick("coefficients")
                w-=comb(u,x)
            table.append(w)
        weights.append(table)

    def evaluate(mask):
        tick("occupancies")
        if common:
            seen=0
            frontier=1<<root
            while frontier:
                bit=frontier & -frontier
                frontier ^= bit
                seen |= bit
                tick("incidences")
                frontier |= adjacency[1][bit.bit_length()-1] & mask & ~seen
            if seen!=mask:
                return
        selected=[]
        minimum=0
        for i in _bits(mask):
            tick("cells")
            bit=1<<i
            lower=1
            for m in masks[i]:
                tick("incidences")
                if mask&m==bit:
                    lower=2
                    break
            if lower>=len(weights[i]):
                return
            minimum+=lower
            selected.append((i,lower))
        if minimum>kmax:
            return

        # Sparse positive polynomial factors, truncated at max(K).
        # Subtract unchanged anchor selections only in the root factor.
        poly={0:1}
        remaining_min=minimum
        for i,lower in selected:
            remaining_min-=lower
            nxt={}
            for degree,w in poly.items():
                hi=min(len(weights[i])-1,kmax-degree-remaining_min)
                for x in range(lower,hi+1):
                    tick("convolutions")
                    d=degree+x
                    nxt[d]=nxt.get(d,0)+w*weights[i][x]
            poly=nxt
        for k in sizes:
            totals[k]+=poly.get(k,0)

    def visit(recurse,mask,frontier,blocked,depth):
        evaluate(mask)
        if depth==kmax:
            return
        # First selected frontier member determines a unique child.
        # Earlier sibling candidates cannot re-enter later descendants.
        while frontier:
            bit=frontier & -frontier
            frontier ^= bit
            i=bit.bit_length()-1
            tick("branches")
            extended=mask|bit
            next_frontier=(frontier|adjacency[0][i]) & ~(extended|blocked)
            recurse(recurse,extended,next_frontier,blocked,depth+1)
            blocked |= bit

    root_bit=1<<root
    visit(visit,root_bit,adjacency[0][root],0,1)
    return totals


class OccupancyCountDelta(NeighborhoodCountDelta):
    """Unchanged neighborhood domain and exact COUNT result; new kernel.

    vectors is retained for schema compatibility but always zero here:
    the algorithm never generates individual multiplicity vectors.
    Occupancies, incidences and convolutions are independently capped.
    """
    _counter_fields=NeighborhoodCountDelta._counter_fields+(
        "occupancies","incidences","convolutions")
    _work_type=OccupancyWork
    _count_vectors=staticmethod(_connected_occupancies)

    def apply(self,edits,budget=OccupancyBudget()):
        if not isinstance(budget,OccupancyBudget):
            raise ValueError("OccupancyBudget required")
        return super().apply(edits,budget)
