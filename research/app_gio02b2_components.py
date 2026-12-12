"""APP-GIO-02B.2: local factorized counts for bounded support-type components."""
from collections import Counter
from dataclasses import dataclass
from itertools import combinations_with_replacement
from math import comb, prod

from app_gio02b1_factorized import FactorizedCountDelta, CountRow


@dataclass(frozen=True)
class ComponentBudget:
    postings: int = 100_000
    vectors: int = 200_000

    def __post_init__(self):
        if any(type(x) is not int or x < 0 for x in (self.postings,self.vectors)):
            raise ValueError("nonnegative integer budgets required")


@dataclass(frozen=True)
class ComponentWork:
    changed: int
    old_components: int
    new_components: int
    transition_pairs: int
    postings: int
    vectors: int


@dataclass(frozen=True)
class ComponentResult:
    status: str
    rows: tuple[CountRow, ...] | None
    work: ComponentWork
    reason: str | None = None


class _Refuse(Exception):
    pass


def _qualifies(weights):
    """weights maps occupied nonempty support types to positive multiplicities."""
    cover = Counter()
    for g, n in weights.items():
        for c in g:
            cover[c] += n
    if not cover or min(cover.values()) < 2:
        return False
    remaining = set(weights)
    reached_coords = set(remaining.pop())
    while remaining:
        adjacent = {g for g in remaining if reached_coords.intersection(g)}
        if not adjacent:
            return False
        for g in adjacent:
            reached_coords.update(g)
        remaining.difference_update(adjacent)
    return True


def _weighted_vectors(cells, sizes, tick, common=False):
    """Cells: (old type, new type, capacity, unchanged capacity).

    For one-view use identical old/new type. Sum exactly those selections
    containing at least one changed owner. For common both projections
    must qualify, and changed retained IDs reside only in off-diagonal cells.
    """
    cells = tuple(c for c in cells if c[2])
    totals = dict.fromkeys(sizes, 0)
    for k in sizes:
        for indices in combinations_with_replacement(range(len(cells)), k):
            tick("vectors")
            x = Counter(indices)
            if any(n > cells[i][2] for i,n in x.items()):
                continue
            all_weight = prod(comb(cells[i][2],n) for i,n in x.items())
            unchanged_weight = prod(comb(cells[i][3],n) for i,n in x.items())
            weight = all_weight - unchanged_weight
            if not weight:
                continue
            left, right = Counter(), Counter()
            for i,n in x.items():
                g,h,_,_ = cells[i]
                left[g] += n
                right[h] += n
            if _qualifies(left) and (not common or _qualifies(right)):
                totals[k] += weight
    return totals


class ComponentCountDelta(FactorizedCountDelta):
    """A distinct-support component contains at most max_types types.

    Same count rows as 02B.1, with expanded domain. OUT_OF_MODEL only
    for witnessed oversize final component; UNKNOWN for exhausted work.
    No mutation on either. No implicit enumeration fallback.
    """
    def __init__(self, sizes=(4,6), max_rank=8, max_edits=64, max_types=4):
        super().__init__(sizes, max_rank, max_edits)
        if type(max_types) is not int or not 1 <= max_types <= 8:
            raise ValueError("max_types must be in [1,8]")
        self.max_types = max_types
        # _coords now maps coordinate to SET of distinct support keys.
        # Parent validation/normalization and snapshot are reused, not apply.

    # Private extension points; the default strategy and meter are unchanged.
    _counter_fields = ("postings", "vectors")
    _work_type = ComponentWork
    _count_vectors = staticmethod(_weighted_vectors)

    def apply(self, edits, budget=ComponentBudget()):
        if not isinstance(budget, ComponentBudget):
            raise ValueError("ComponentBudget required")
        changed = self._normalize(edits)
        departures, arrivals, moves = Counter(), Counter(), Counter()
        for i,h in changed.items():
            g = self._owners.get(i)
            if g is not None:
                departures[g] += 1
            if h is not None:
                arrivals[h] += 1
            if g is not None and h is not None:
                moves[g,h] += 1
        touched = sorted(departures.keys() | arrivals.keys())
        final = {g:self._groups.get(g,0)-departures[g]+arrivals[g] for g in touched}
        overlay = {}
        for g in touched:
            if final[g] and g not in self._groups:
                for c in g:
                    overlay.setdefault(c,set()).add(g)
        used = dict.fromkeys(self._counter_fields, 0)
        old_map, new_map = {}, {}
        pairs = {}

        def tick(key):
            if used[key] >= getattr(budget,key):
                raise _Refuse("UNKNOWN",key)
            used[key] += 1

        def work():
            return self._work_type(len(changed),len(set(old_map.values())),
                                 len(set(new_map.values())),len(pairs),**used)

        def amount(g,new):
            return final.get(g,self._groups.get(g,0)) if new else self._groups.get(g,0)

        def neighbors(c,new):
            for g in self._coords.get(c,()):
                tick("postings")
                if amount(g,new):
                    yield g
            if new:
                for g in overlay.get(c,()):
                    tick("postings")
                    yield g

        def component(seed,new,cache):
            if seed in cache:
                return cache[seed]
            seen = {seed}
            queue = [seed]
            scanned = set()
            while queue:
                g = queue.pop()
                for c in g:
                    if c in scanned:
                        continue
                    scanned.add(c)
                    for h in neighbors(c,new):
                        if h not in seen:
                            seen.add(h)
                            if len(seen) > self.max_types:
                                if not new:
                                    raise AssertionError("old component invariant")
                                raise _Refuse("OUT_OF_MODEL","final component exceeds max_types")
                            queue.append(h)
            key = tuple(sorted(seen))
            for g in key:
                cache[g] = key
            return key

        try:
            # Only components containing genuinely changed owners can
            # contribute to the anchored counts. New oversized components
            # must contain an arriving type (otherwise only removals).
            for g in sorted(departures):
                component(g,False,old_map)
            for h in sorted(arrivals):
                component(h,True,new_map)

            old_totals = dict.fromkeys(self.sizes,0)
            new_totals = dict.fromkeys(self.sizes,0)
            common = dict.fromkeys(self.sizes,0)
            for new, mapping, delta, totals in (
                    (False,old_map,departures,old_totals),
                    (True,new_map,arrivals,new_totals)):
                for comp in sorted(set(mapping.values())):
                    cells = [(g,g,amount(g,new),amount(g,new)-delta[g]) for g in comp]
                    counts = self._count_vectors(cells,self.sizes,tick)
                    for k,n in counts.items():
                        totals[k] += n

            # A common anchored motif contains a moved retained owner.
            # Its old and new occupied types lie in ONE component pair.
            # Do not traverse alternating components across time.
            for (g,h),n in sorted(moves.items()):
                pairs.setdefault((old_map[g],new_map[h]),[]).append((g,h,n,0))
            for (old_comp,new_comp),cells in sorted(pairs.items()):
                for g in sorted(set(old_comp).intersection(new_comp)):
                    n = self._groups[g]-departures[g]
                    if n:
                        cells.append((g,g,n,n))
                counts = self._count_vectors(cells,self.sizes,tick,common=True)
                for k,n in counts.items():
                    common[k] += n
        except _Refuse as exc:
            return ComponentResult(exc.args[0],None,work(),exc.args[1])

        rows = []
        for k in self.sizes:
            removed = old_totals[k]-common[k]
            created = new_totals[k]-common[k]
            preserved = self._counts[k]-removed
            assert min(removed,created,preserved) >= 0
            rows.append(CountRow(k,self._counts[k],preserved+created,
                                 created,removed,preserved))
        # Commit only after every structural and work gate completed.
        for g in touched:
            if g in self._groups and not final[g]:
                for c in g:
                    self._coords[c].remove(g)
                    if not self._coords[c]:
                        del self._coords[c]
                del self._groups[g]
        for g in touched:
            if final[g]:
                if g not in self._groups:
                    for c in g:
                        self._coords.setdefault(c,set()).add(g)
                self._groups[g] = final[g]
        for i,h in changed.items():
            if h is None:
                del self._owners[i]
            else:
                self._owners[i] = h
        self._counts = {row.size:row.after for row in rows}
        return ComponentResult("COMPLETE",tuple(rows),work())
