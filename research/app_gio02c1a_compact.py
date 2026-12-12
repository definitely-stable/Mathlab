"""APP-GIO-02C.1a: compact postings and direct-only dispatch ablations."""
from math import comb

from app_gio02b5_occupancy import _connected_occupancies
from app_gio02c1_adaptive import AdaptiveCountDelta


class _CompactPostings:
    """Missing key = empty, tuple = singleton support, set = 2+ supports.

    Supports are nonempty immutable canonical tuples. The singleton value
    is the support itself, not a one-element tuple or a second index.
    No persistent writes during discovery, including failed transactions.
    """
    def _posting_members(self, c):
        value=self._coords.get(c)
        if value is None:
            return ()
        if isinstance(value,tuple):
            return (value,)
        return value

    def _posting_add(self,c,g):
        value=self._coords.get(c)
        if value is None:
            self._coords[c]=g
        elif isinstance(value,tuple):
            assert value!=g
            self._coords[c]={value,g}
        else:
            assert g not in value
            value.add(g)

    def _posting_remove(self,c,g):
        value=self._coords[c]
        if isinstance(value,tuple):
            assert value==g
            del self._coords[c]
        else:
            value.remove(g)
            if len(value)==1:
                self._coords[c]=next(iter(value))

    def posting_snapshot(self):
        """Diagnostic O(index size); not part of apply or timed path."""
        return {c:frozenset(self._posting_members(c)) for c in self._coords}


def _direct(n,u,sizes,tick):
    tick("direct_blocks")
    totals={}
    for k in sizes:
        if k>n:
            totals[k]=0
            continue
        tick("coefficients")
        a=comb(n,k)
        if k<=u:
            tick("coefficients")
            a-=comb(u,k)
        totals[k]=a
    return totals


def _direct_only(cells,sizes,tick,common=False):
    """Stop scanning when the root is known nonisolated in both views.

    One positive anchor guaranteed by parent block construction. Do not
    build filtered list or estimate sparse search; occupancy handles all
    non-certified blocks. Price each inspected cell even if visited twice.
    """
    root=None
    for cell in cells:
        tick("dispatch")
        if cell[2]>cell[3]:
            root=cell
            break
    if root is None:
        tick("direct_blocks")
        return dict.fromkeys(sizes,0)
    if len(cells)==1:
        return _direct(root[2],root[3],sizes,tick)
    left=set(root[0])
    right=set(root[1]) if common else None
    old_adjacent=False
    new_adjacent=not common
    for cell in cells:
        tick("dispatch")
        if cell is root or not cell[2]:
            continue
        if not old_adjacent:
            old_adjacent=not left.isdisjoint(cell[0])
        if not new_adjacent:
            new_adjacent=not right.isdisjoint(cell[1])
        if old_adjacent and new_adjacent:
            tick("occupancy_blocks")
            return _connected_occupancies(cells,sizes,tick,common)
    return _direct(root[2],root[3],sizes,tick)


class CompactAdaptiveCountDelta(_CompactPostings,AdaptiveCountDelta):
    """Storage-only ablation: unchanged adaptive count kernel and caps."""


class DirectOnlyCountDelta(AdaptiveCountDelta):
    """Dispatch-only ablation: set postings; exact Direct or Occupancy."""
    _count_vectors=staticmethod(_direct_only)


class CompactDirectCountDelta(_CompactPostings,DirectOnlyCountDelta):
    """Combined storage and dispatch; unchanged one-view block assembly."""


class CompactEarlyCountDelta(CompactDirectCountDelta):
    """Singleton ball one-view shortcut; discovery/commit remain shared.

    Full radius discovery still occurs and is priced. The shortcut avoids
    sorting, allocating a cell block and dispatch scanning, not discovery.
    Common blocks must still use the two-view cell isolation certificate.
    """
    def _one_view(self,members,anchor,amount,delta,new,tick):
        if len(members)==1:
            tick("cells")  # inspect the one type in lieu of block assembly
            tick("dispatch")  # exact certificate check
            n=amount(anchor,new)
            return _direct(n,n-delta[anchor],self.sizes,tick)
        return super()._one_view(members,anchor,amount,delta,new,tick)
