# APP-GIO-02C.2d.1 — common zero certificate and move-strata pruning

Status: RESEARCH_COMPARATOR / EXACT_RANK2_K4 / NO_DEFAULT_PROMOTION /
NO_SOTA / NO_RUST_GO. Strict child of #940 at
c61b07fb7205f1fd16e69351573df739bdde53a5. Parent exact-head workflows
all SUCCESS: specialist 49086130214, INDEX 49086130099, Research
49086130152 (5/5 jobs). Original ZIP 16664600900 downloaded and
reverified: 105263 bytes, SHA256
7510597951ed4954080fc21b5ecfca06c6c1687c5f161677c9d41bd72b7c530a,
CRC PASS, member SHA256
9227af3cdb0ee6e7fcfb3e455bab1fc24ba39ce5690324b7ebc749a005f7992e.
Main/parent branches untouched; no merge.

## Measured blocker and scope

The previous K4 specialization is exact and fast on many traces, but
64 moved distinct cells in the negative star stress took 153.788 ms
p50, with 2080 pair and 45760 triple visits per update despite zero
positive terms. Eliminate logically impossible work, not tune a
heuristic or generalize rank two to another mathematical domain.
Same rank exactly two, K={4}, arbitrary original owner IDs and repeated
supports, final assignment batches, six existing caps and atomic
UNKNOWN. Keep original strategy as a frozen control. No global
fallback or change to phase derivatives, normalization, storage,
commit, cap defaults, or mathematical predicate.

## Zero certificate

Let U be unchanged retained owners, MU their motifs, A=M0 minus MU
and B=M1 minus MU. Virtual removal and insertion phases give O=|A|
and N=|B|; common affected J=|A intersect B|. Then
0 <= J <= min(O,N), so either exact phase count zero implies J=0.
Global before/after counts and net delta are NOT this certificate.
Compute both phase totals before common census. Use unchanged
multiplicity u_e = old persistent n_e - departures_e, NOT final
staged n_e after arrivals. The persistent index is still the old
index, and all common diagonal lookups filter through u_e.
This is identical to the intermediate removal-stage count even when
new IDs replenish a support. No second index or snapshot of the
unchanged graph, no extra global scan. Persistent state remains
untouched until the entire calculation succeeds.

## Population certificate

Let m=sum off-diagonal move-cell capacities, u=number of unchanged
retained IDs = len(old owners)-sum(departures). Both are exact without
scanning old owners. A common affected four-ID motif with exactly j
moves (1 <= j <= 4) requires m>=j and u>=4-j. Restrict to those j
satisfying both bounds. New insertions and deleted IDs do not qualify.
This is a necessary condition, not a sufficient graph predicate.
The original J1/J2/J3/J4 formulas remain unchanged for enabled
strata. J3 and J4 share a triple enumeration; skip it only when
both are excluded. When just one survives, completion-pair tests
are still charged and disallowed contributions suppressed.
No claim that population bounds alone always eliminate cubic work.

## Factorial design and budgets

Use five variants with identical representation and phase derivative:
- four: original order O,J,N, no certificates.
- deferred: O,N,J, no certificates (order-only control).
- zero: deferred + zero certificate.
- strata: deferred + population certificate.
- pruned: deferred + both.

The default parent strategy uses the same order, calls and work
counters as before; only private hooks and optional strata parameter
added in this child. Deferred has equal full Result/Work on COMPLETE
but a different refusal prefix under insufficient caps.
The other variants can only remove priced common events relative
to deferred: identical phase work, no extra candidate scans, at most
four unmetered population comparisons and O(b) bounded sums under
max_edits. All six caps still checked before their named events.
Different refusal reasons/order possible; no promise same partial
ledger. If a necessary computation exceeds a cap, no rows or
persistent writes. A zero cap can succeed only when the corresponding
priced event is genuinely unnecessary. Counts exact Python integers.
No CPU/RSS/bit-cost/crash/concurrency guarantee.

## Evidence

Freeze the complete parent evidence (row hashes AND full work/record
ledgers) for all 14 original traces using SHA256 canonical JSON of
the original ZIP. Preserve input traces. Add asymmetric-zero control:
a four-owner repeated support transformed into a distinct star and
back, with a separate unaffected four-owner motif ensuring both
global totals positive. One phase count zero, not both; catches
incorrect reliance on global totals or only one phase. Keep positive
16-cell contingency, single-move bridge and repeated-support relabel.
All five variants must return same rows and full final snapshot as
independent cycle/weighted census. Compare deferred==four entire
ledger; all enabled counters componentwise <= original on COMPLETE.
Check no common pair/triple/completion visits on negative/asymmetric
zero cases; positive control must retain necessary triple work.
Three rotated/reversed timing runs, separate tracemalloc run, exact
per-step row checks, setup/p50/p95/p99/max and raw evidence.
15 cases, 5 methods, synthetic one-runner comparison; no RSS.

Tests: independent literal ID oracle over 4096 old/new small states
with fixed unchanged owner, 600 random mixed transactions across
all variants, all small population masks, zero on either phase with
nonzero global counts, preserved identity under equal totals, inserted
IDs excluded from unchanged diagonal, repeated moved cells and no
unchanged owners, 64-cell negative control with zero common caps,
positive refusal control, all six live caps at zero/complete-1 and
exact retry, invalid input and zero-budget no-op. Prior tests unchanged.

Next: if verified, stop internal K4 tuning absent measured blockers;
rank-two K5/K6 structural classification and completion bounds, then
GF(5) signed predicates. External equivalent K4/weighted comparator,
real temporal traces, independent scientific review and Rust gate
remain open. No default promotion or SOTA claim.
