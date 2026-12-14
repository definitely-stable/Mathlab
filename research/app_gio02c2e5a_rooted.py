"""K6 exact single-capacity rooted derivatives, no ID churn."""
from functools import lru_cache
from math import comb

from app_gio02c2e1_catalog import catalog
from app_gio02c2e3_rooted import (
    compile_rooted,LocalRootedK5,RootBudget,_evaluate,_EMPTY)
from app_gio02c2e4a_factorized import _fits,_requirements

K6Budget=RootBudget(plans=61,orientations=122)


@lru_cache(maxsize=1)
def plans6():
    return compile_rooted(6)


@lru_cache(maxsize=1)
def metadata6():
    return tuple((p,_requirements(p)) for p in plans6())


class LocalRootedK6(LocalRootedK5):
    """Reuse the exact single-assignment transaction and join evaluator.

    The only persistent totals are the 26 K6 pattern counts. All
    original-ID and batch semantics are explicitly outside this API.
    """
    smallest=True

    def __init__(self):
        self._plans=plans6()
        self._counts={}
        self._adj={}
        self._totals=(0,)*len(catalog(6))

    def assign(self,e,n,budget=K6Budget):
        return super().assign(e,n,budget)


class FirstAnchorK6(LocalRootedK6):
    smallest=False


class GatedRootedK6(FirstAnchorK6):
    """Transfer #955 structural certificates, keeping per-type deltas."""
    def __init__(self):
        super().__init__()
        metadata6()

    def _compute_delta(self,e,n,old,delta,tick):
        bounds=[]
        for u,v in (e,e[::-1]):
            tick("lookups")
            posting=self._adj.get(u,_EMPTY)
            bounds.append(len(posting)-int(v in posting))
        if not any(bounds):
            tick("coefficients")
            x=comb(n,6)
            tick("coefficients")
            delta[0]=x-comb(old,6)
            return
        if max(old,n)==1 and min(bounds)==0:
            return
        diffs={}
        for p,req in metadata6():
            tick("plans")
            a=p.multiplicity
            if a>max(old,n) or not _fits(req,bounds):
                continue
            if a not in diffs:
                tick("coefficients")
                x=comb(n,a)
                tick("coefficients")
                diffs[a]=x-comb(old,a)
            if diffs[a]:
                delta[p.pattern]+=diffs[a]*_evaluate(
                    p,e,self._counts,self._adj,tick,self.smallest)
