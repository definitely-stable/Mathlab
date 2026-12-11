"""APP-GIO-02B.1: exact count deltas on disjoint identical-support classes.

Count-only contract, not identity enumeration. Single writer, in-memory.
No whole-state scan in apply; snapshots are deliberately diagnostic.
"""
from collections import Counter
from dataclasses import dataclass
from math import comb


@dataclass(frozen=True)
class CountRow:
    size: int
    before: int
    after: int
    created: int
    removed: int
    preserved: int


@dataclass(frozen=True)
class Work:
    edits: int
    changed: int
    groups: int
    moved_cells: int
    coordinate_checks: int
    binomials: int


@dataclass(frozen=True)
class CountResult:
    status: str
    rows: tuple[CountRow, ...] | None
    work: Work
    reason: str | None = None


def _id(value):
    if type(value) is not int or value < 0:
        raise ValueError("IDs must be nonnegative integers")
    return value


class FactorizedCountDelta:
    """Different active support classes must be coordinate-disjoint.

    Original owner identity is preserved across support replacement.
    None deletes, absent deletion is a no-op, support upserts.
    OUT_OF_MODEL returns no rows and changes no state. Invalid input
    raises ValueError. No enumeration fallback; no concurrent/crash claim.
    """

    def __init__(self, sizes=(4, 6), max_rank=8, max_edits=64):
        if (not isinstance(sizes, (tuple, list, set, frozenset)) or not sizes
                or any(type(k) is not int or not 2 <= k <= 6 for k in sizes)):
            raise ValueError("motif sizes must be in [2,6]")
        if (type(max_rank) is not int or not 1 <= max_rank <= 8 or
                type(max_edits) is not int or max_edits < 1):
            raise ValueError("invalid rank or edit bound")
        self.sizes = tuple(sorted(set(sizes)))
        self.max_rank = max_rank
        self.max_edits = max_edits
        self._owners = {}  # owner -> canonical immutable support tuple
        self._groups = {}  # support -> strictly positive multiplicity
        self._coords = {}  # coordinate -> unique active support
        self._counts = {k: 0 for k in self.sizes}

    def snapshot(self):
        return ({i: frozenset(g) for i, g in self._owners.items()},
                dict(self._counts))

    def counts(self):
        return dict(self._counts)

    def _normalize(self, edits):
        if not isinstance(edits, dict) or len(edits) > self.max_edits:
            raise ValueError("bounded dict of final assignments required")
        changed = {}
        for i, g in edits.items():
            _id(i)
            if g is not None:
                if (not isinstance(g, (tuple, list, set, frozenset))
                        or not 1 <= len(g) <= self.max_rank):
                    raise ValueError("invalid support rank")
                g = tuple(sorted(_id(c) for c in g))
                if len(set(g)) != len(g):
                    raise ValueError("repeated coordinate")
            if self._owners.get(i) != g:
                changed[i] = g
        return changed

    def apply(self, edits):
        changed = self._normalize(edits)
        departures, arrivals, moves = Counter(), Counter(), Counter()
        for i, new in changed.items():
            old = self._owners.get(i)
            if old is not None:
                departures[old] += 1
            if new is not None:
                arrivals[new] += 1
            if old is not None and new is not None:
                # Normalization guarantees old != new.
                moves[old, new] += 1

        groups = sorted(departures.keys() | arrivals.keys())
        old_n = {g: self._groups.get(g, 0) for g in groups}
        final_n = {g: old_n[g] - departures[g] + arrivals[g] for g in groups}
        assert all(n >= 0 for n in final_n.values())

        # Validate FINAL active support classes before mutating any index.
        # Untouched classes already satisfy the invariant. An incumbent may
        # disappear in this same batch, which allows coordinate reuse.
        overlay = {}
        checks = 0

        def work(binomials):
            return Work(len(edits), len(changed), len(groups), len(moves),
                        checks, binomials)

        for g in groups:
            if final_n[g] == 0:
                continue
            for c in g:
                checks += 1
                incumbent = self._coords.get(c)
                if (incumbent is not None and incumbent != g and
                        final_n.get(incumbent, self._groups[incumbent]) > 0):
                    return CountResult("OUT_OF_MODEL", None, work(0),
                                       "overlapping final support classes")
                if c in overlay and overlay[c] != g:
                    return CountResult("OUT_OF_MODEL", None, work(0),
                                       "overlapping final support classes")
                overlay[c] = g

        # Each retained original ID belongs to one old/new cell. Only
        # touched diagonal cells and nonzero off-diagonal cells are needed.
        diag = tuple(old_n[g] - departures[g] for g in groups)
        assert all(n >= 0 for n in diag)
        moved = tuple(moves.values())
        rows = []
        calls = 0
        for k in self.sizes:
            old_local = sum(comb(n, k) for n in old_n.values())
            new_local = sum(comb(n, k) for n in final_n.values())
            common_local = sum(comb(n, k) for n in diag) + sum(
                comb(n, k) for n in moved)
            calls += 3 * len(groups) + len(moved)
            before = self._counts[k]
            removed = old_local - common_local
            created = new_local - common_local
            preserved = before - removed
            after = preserved + created
            assert min(removed, created, preserved) >= 0
            rows.append(CountRow(k, before, after, created, removed, preserved))

        # No model refusal or input validation can occur below this point.
        # Remove dying classes FIRST; then install new coordinate ownership.
        for g in groups:
            if old_n[g] and not final_n[g]:
                for c in g:
                    del self._coords[c]
                del self._groups[g]
        for g in groups:
            n = final_n[g]
            if n:
                if not old_n[g]:
                    for c in g:
                        self._coords[c] = g
                self._groups[g] = n
        for i, new in changed.items():
            if new is None:
                del self._owners[i]
            else:
                self._owners[i] = new
        self._counts = {row.size: row.after for row in rows}
        return CountResult("COMPLETE", tuple(rows), work(calls))
