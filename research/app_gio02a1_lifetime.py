"""APP-GIO-02A.1: same canonical search without recursive closure cycle.

Same identity output, operation caps and transaction contract as APP-GIO-01.
No global seen set. This is a research comparator, not a production default.
"""
from collections import Counter

from app_gio01_motif_delta import MotifDelta


class LifetimeMotifDelta(MotifDelta):
    """Reuse the frozen parent's validation, overlay and atomic commit."""

    def _anchored(self, changed, overlay, new, meter):
        def support(i):
            if new and i in changed:
                return changed[i]
            return self._owners.get(i)

        def neighbors(c):
            for i in self._posts.get(c, ()):
                meter.tick("postings")
                if not new or i not in changed:
                    yield i
            if new:
                for i in overlay.get(c, ()):
                    meter.tick("postings")
                    yield i

        hits = set()
        for anchor in sorted(changed):
            if support(anchor) is None:
                continue

            def visit(recurse, owners, multiplicity, prior_coords, frontier, added):
                meter.tick("states")
                if (len(owners) in self.sizes and
                        all(v >= 2 for v in multiplicity.values())):
                    meter.tick("hits")
                    hits.add(tuple(sorted(owners)))
                if len(owners) == self.sizes[-1]:
                    return

                # New vertices must be exclusive neighbors of the last
                # inserted owner: no adjacency to ANY previous owner.
                # This prevents previously excluded siblings reappearing.
                fresh = set()
                for c in sorted(support(added) - prior_coords):
                    for i in neighbors(c):
                        if (i in owners or (i in changed and i < anchor)
                                or i in fresh):
                            continue
                        if support(i).isdisjoint(prior_coords):
                            fresh.add(i)
                # The inherited frontier and fresh are disjoint by proof.
                remaining = sorted(set(frontier) | fresh)
                coords = frozenset(multiplicity)
                while remaining:
                    i = remaining.pop()
                    next_multiplicity = multiplicity.copy()
                    next_multiplicity.update(support(i))
                    # Only still-unassigned siblings are inherited.
                    # Parent's remaining list is never mutated by a child.
                    # Pass the recursive callable as an argument, not a
                    # captured cell. No function -> cell -> function cycle.
                    recurse(recurse, (*owners, i), next_multiplicity, coords,
                            tuple(remaining), i)

            visit(visit, (anchor,), Counter(support(anchor)), frozenset(), (), anchor)
        return hits
