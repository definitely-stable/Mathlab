"""APP-GIO-01: exact identity-set deltas of connected leafless owner motifs.

Research reference, not a production or cryptographic certificate.
Single writer, in-memory, no concurrency or crash guarantees.
"""
from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class Budget:
    states: int = 100_000
    postings: int = 1_000_000
    hits: int = 100_000

    def __post_init__(self):
        if any(type(x) is not int or x < 0 for x in
               (self.states, self.postings, self.hits)):
            raise ValueError("nonnegative integer budgets required")


@dataclass(frozen=True)
class Result:
    status: str
    created: tuple | None
    removed: tuple | None
    states: int
    postings: int
    hits: int
    reason: str | None = None


class _Limit(Exception):
    pass


class _Meter:
    def __init__(self, budget):
        self.budget = budget
        self.used = dict(states=0, postings=0, hits=0)

    def tick(self, name):
        if self.used[name] >= getattr(self.budget, name):
            raise _Limit(name)
        self.used[name] += 1


def _id(x):
    if type(x) is not int or x < 0:
        raise ValueError("IDs must be nonnegative integers")
    return x


class MotifDelta:
    """Owner IDs map to nonempty distinct coordinate sets (rank <= max_rank).

    A motif is an unordered set of k distinct owners, connected in their
    intersection graph, with every used coordinate occurring >=2 times.
    Distinct owners may have identical supports. Only identity changes are
    returned; changing a support while preserving membership is not a delta.
    """

    def __init__(self, sizes=(4, 6), max_rank=8, max_edits=64):
        if (not sizes or any(type(k) is not int or not 2 <= k <= 6
                             for k in sizes)):
            raise ValueError("motif sizes must be in [2,6]")
        if (type(max_rank) is not int or not 1 <= max_rank <= 8 or
                type(max_edits) is not int or max_edits < 1):
            raise ValueError("invalid rank or edit bound")
        self.sizes = tuple(sorted(set(sizes)))
        self.max_rank = max_rank
        self.max_edits = max_edits
        self._owners = {}
        self._posts = {}
        self._counts = {k: 0 for k in self.sizes}

    def snapshot(self):
        return dict(self._owners), dict(self._counts)

    def _normalize(self, edits):
        if not isinstance(edits, dict) or len(edits) > self.max_edits:
            raise ValueError("bounded dict of final assignments required")
        changed = {}
        for i, support in edits.items():
            _id(i)
            if support is not None:
                if (not isinstance(support, (tuple, list, set, frozenset))
                        or not 1 <= len(support) <= self.max_rank):
                    raise ValueError("invalid support rank")
                values = tuple(_id(x) for x in support)
                if len(set(values)) != len(values):
                    raise ValueError("repeated coordinate")
                support = frozenset(values)
            if self._owners.get(i) != support:
                changed[i] = support
        return changed

    def _anchored(self, changed, overlay, new, meter):
        """Both views share the base postings; new view filters/readds edits."""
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
            root = (anchor,)
            meter.tick("states")
            seen = {root}
            stack = [root]
            while stack:
                owners = stack.pop()
                multiplicity = Counter(c for i in owners for c in support(i))
                if (len(owners) in self.sizes and
                        all(v >= 2 for v in multiplicity.values())):
                    meter.tick("hits")
                    hits.add(owners)
                if len(owners) == self.sizes[-1]:
                    continue
                # Every extension intersects the current connected set.
                # Dedup states by their canonical sorted original IDs.
                for c in sorted(multiplicity):
                    for i in neighbors(c):
                        if i in owners or (i in changed and i < anchor):
                            continue
                        candidate = tuple(sorted((*owners, i)))
                        if candidate in seen:
                            continue
                        meter.tick("states")
                        seen.add(candidate)
                        stack.append(candidate)
        return hits

    def apply(self, edits, budget=Budget()):
        """Atomic for budget refusal; None deletes, support upserts.

        COMPLETE returns exact created/removed ID tuples and commits.
        UNKNOWN returns no delta and preserves all prior state.
        Invalid inputs raise ValueError before mutation. MemoryError/process
        crash and concurrent access are outside the contract.
        """
        if not isinstance(budget, Budget):
            raise ValueError("Budget required")
        changed = self._normalize(edits)
        overlay = {}
        for i, support in changed.items():
            if support is not None:
                for c in support:
                    overlay.setdefault(c, set()).add(i)
        meter = _Meter(budget)
        try:
            old = self._anchored(changed, overlay, False, meter)
            new = self._anchored(changed, overlay, True, meter)
        except _Limit as exc:
            return Result("UNKNOWN", None, None, **meter.used, reason=str(exc))
        created = tuple(sorted(new - old))
        removed = tuple(sorted(old - new))
        counts = dict(self._counts)
        for motif in created:
            counts[len(motif)] += 1
        for motif in removed:
            counts[len(motif)] -= 1
        # Commit only after both exact searches and delta construction.
        for i, support in changed.items():
            previous = self._owners.pop(i, None)
            if previous is not None:
                for c in previous:
                    self._posts[c].remove(i)
                    if not self._posts[c]:
                        del self._posts[c]
            if support is not None:
                self._owners[i] = support
                for c in support:
                    self._posts.setdefault(c, set()).add(i)
        self._counts = counts
        return Result("COMPLETE", created, removed, **meter.used)
