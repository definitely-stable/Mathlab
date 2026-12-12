"""Exact integer/rational certificates for scoped GIO coefficient deductions."""
from fractions import Fraction
from math import prod
from pathlib import Path
import argparse
import json

PALETTE = 51
WIDTH = 6
FLOOR = 5175
BASE = "f42aa108a2f9e15dadebf5c45fa4923cc435742b"


def checked_ids(ids, n, width=None):
    ids = tuple(ids)
    if (not ids or (width is not None and len(ids) != width)
            or any(type(i) is not int or not 0 <= i < n for i in ids)
            or len(set(ids)) != len(ids)):
        raise ValueError("invalid original IDs")
    return ids


def disjoint_ledger(n, blocks, bad_counts, palette=PALETTE, width=WIDTH):
    if (type(n) is not int or n < 0 or type(palette) is not int
            or palette < 2 or type(width) is not int or width < 1):
        raise ValueError("invalid dimensions")
    blocks, bad_counts = tuple(blocks), tuple(bad_counts)
    if len(blocks) != len(bad_counts):
        raise ValueError("one count per block")
    used = set()
    states = palette ** width
    for ids, count in zip(blocks, bad_counts):
        ids = checked_ids(ids, n, width)
        if used.intersection(ids):
            raise ValueError("overlap: no product certificate")
        used.update(ids)
        if type(count) is not int or not 1 <= count <= states:
            raise ValueError("invalid positive bad count")
    m = len(blocks)
    allowed = prod(states - c for c in bad_counts)
    total = palette ** n
    support = palette ** (n - width*m) * allowed
    box = palette ** (n-m) * (palette-1) ** m
    return dict(n=n, blocks=m, total_assignments=str(total),
                selected_event_support_upper=str(support),
                reference_avoidance_upper=str(Fraction(allowed, states**m)),
                cartesian_volume_upper=str(min(box, support)),
                restricted_columns_lower=m,
                kl_lower_nats_rational=str(sum((Fraction(c, states) for c in bad_counts), Fraction(0))))


def fractional_ledger(n, rows, palette=PALETTE):
    """For zero event mass under Q: sum weights * p lower bounds KL.
    Bad counts must have been certified separately. No independence claim.
    """
    if type(n) is not int or n < 0 or type(palette) is not int or palette < 2:
        raise ValueError("invalid dimensions")
    loads = [Fraction(0) for _ in range(n)]
    bound = Fraction(0)
    for ids, weight, count in rows:
        ids = checked_ids(ids, n)
        states = palette ** len(ids)
        if (not isinstance(weight, Fraction) or weight < 0
                or type(count) is not int or not 1 <= count <= states):
            raise ValueError("invalid fractional row")
        for i in ids:
            loads[i] += weight
            if loads[i] > 1:
                raise ValueError("fractional capacity exceeded")
        bound += weight * Fraction(count, states)
    return dict(loads=[str(x) for x in loads], kl_lower_nats_rational=str(bound))


def certificate():
    from gio_resilience import (model, source_first_d6, source_first_bbo,
                                physical_d6, physical_bbo, greedy_pack)
    cases = []
    for scheme in ("lex", "reverse", "correlated"):
        geometry = model(2, scheme, "full")
        n = len(geometry["flags"])
        available = frozenset(range(n))
        d = source_first_d6(geometry, available)
        b = source_first_bbo(geometry, available)
        if d != physical_d6(geometry, available) or b != physical_bbo(geometry, available) or set(d)&set(b):
            raise AssertionError("independent original motif mismatch")
        packing = greedy_pack(set(d)|set(b))
        ledger = disjoint_ledger(n, packing, [FLOOR]*len(packing))
        fractional = fractional_ledger(n, [(ids, Fraction(1), FLOOR) for ids in packing])
        if ledger["kl_lower_nats_rational"] != fractional["kl_lower_nats_rational"]:
            raise AssertionError("fractional/disjoint mismatch")
        cases.append(dict(scheme=scheme, D6=len(d), produced_BBo=len(b),
                          packing=[list(ids) for ids in packing], ledger=ledger,
                          fractional=fractional))
    return dict(schema="mathlab.gio002.coefficient-entropy.v1", base=BASE,
                claim="CLASSICAL_DEDUCTION_PROOF_CANDIDATE",
                probability_floor=str(Fraction(FLOOR, PALETTE**WIDTH)),
                bad_counts_are_lower_bounds=True, finite_checks_not_all_order_proof=True,
                general_ASET_exponent=False, cases=cases)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="gio-coefficient-entropy.json")
    args = parser.parse_args()
    Path(args.out).write_text(json.dumps(certificate(), indent=2, sort_keys=True)+"\n", encoding="utf-8")
