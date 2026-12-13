"""K4 common zero and move-strata certificates, factorial controls.

All variants share the parent derivative, input validation, index and
commit. Only the order and necessity of common-count work differ.
"""
from app_gio02c2d_four import WeightedFourDelta,_common4


def _strata(moved,unchanged):
    """Necessary population bounds, not a sufficient motif predicate."""
    return tuple(j for j in (1,2,3,4) if j<=moved and 4-j<=unchanged)


class DeferredFourDelta(WeightedFourDelta):
    """Order-only control: compute both phase totals before common census."""
    _defer_common=True
    _zero=False
    _prune=False

    def _after_phases(self,moves,unchanged,neighbors,tick,old,new,unchanged_ids):
        if self._zero and min(old,new)==0:
            return 0
        strata=_strata(sum(moves.values()),unchanged_ids) if self._prune else (1,2,3,4)
        if not strata:
            return 0
        return _common4(moves,unchanged,neighbors,tick,strata)


class ZeroFourDelta(DeferredFourDelta):
    """Skip common census when either exact phase count is zero."""
    _zero=True


class StrataFourDelta(DeferredFourDelta):
    """Skip only impossible moved/unchanged population strata."""
    _prune=True


class PrunedFourDelta(DeferredFourDelta):
    """Both independently justified certificates."""
    _zero=True
    _prune=True
