# APP-GIO-01 — MotifDelta / bounded atomic identity-set delta

**Disposition:** DERIVED_CLASSICAL local delta lemma; RESEARCH_REFERENCE;
NO_NOVELTY_CLAIM / NO_RUST_GO / HOSTED_CI_AND_INDEPENDENT_REVIEW_REQUIRED.
Base main f42aa108a2f9e15dadebf5c45fa4923cc435742b.
Independent additive slice; no changes to GIO, C3, main, catalog or existing gates.
Predecessor ideas: accepted #230/#791/#793 (restricted geometric obstruction);
draft #906/#908/#909 (anchored census, conditional weights, guard), not assumed
accepted dependencies. No claim that every connected leafless motif is a
historical D6/BBo or a realizable signed collision.

## Frozen model and operation

Finite distinct original owner IDs (nonnegative integers) map to nonempty sets
of distinct nonnegative coordinate IDs of rank at most r <= 8. Duplicate
supports of distinct owners are allowed; physical typed coordinates can be
encoded injectively as IDs. For fixed K subset of {2,3,4,5,6}, M(H) contains
unordered original owner sets S of size in K such that the intersection
graph of S is connected and every coordinate in their union occurs >=2
times. Not induced on the ambient graph; no quotient by support or
automorphism; no coefficient/sign classification. Connectivity intentionally
excludes disconnected trades, so M is NOT a complete general ASET verifier.
A rank cap alone does not bound posting degrees.

The input is one bounded map of final assignments (None deletes; an absent
deletion is a no-op). Let A be exactly the changed owners after normalization,
H0 the old map, H1 the final map. Output two sorted tuples of canonical owner
sets M(H1) minus M(H0) and M(H0) minus M(H1); identities persisting across
support changes do not count as created/removed. Maintain exact counts by size.
No intermediate state observable; invalid input raises ValueError.
Three explicit shared caps on unique connected states admitted, raw postings
visited (including filtered old entries), and qualifying hits before set
difference. UNKNOWN returns no partial delta and leaves map, index and counts
unchanged. Single writer, ordinary Python execution, not a durable transaction,
RSS bound, security guarantee, or external proof certificate.

## Exact local delta lemma and proof

Write T_j = {S in M(H_j): S intersects A}, j=0,1. A set of owner IDs
disjoint from A has identical existence and supports in both views; therefore
its predicate is unchanged. Consequently M(H1) minus M(H0) = T_1 minus T_0,
and symmetrically for removals. Each S in T_j has a unique anchor min(S
intersect A), even if some changed owners exist only in the other view.

In each view start with that anchor and extend a connected partial owner set
by any owner sharing a coordinate, rejecting smaller changed IDs. Every
generated set is connected, and canonical sorted tuples deduplicate
different insertion orders in the same anchor search. Conversely take any
qualifying connected S and a spanning tree of its intersection graph rooted
at its anchor. Adding vertices parent-before-child stays connected, never
adds a smaller changed ID, and reaches S before the maximum size. Dedup
cannot suppress any successor, since successors depend only on the current
set and fixed view, not the path. Do not prune an intermediate set for
singleton coordinates: a later extension can eliminate them. At terminal
sizes independently require multiplicity >=2 for every coordinate.
This proves completeness and uniqueness in each view. The overlay for the
new view removes all changed owners from base postings then adds exactly the
new support memberships, without copying unaffected posting lists.
The old view reads base postings only. All budget checks precede mutation;
after both traversals finish, exact set difference and count updates follow
by induction from the empty state. A hit cap applies before cancellation,
not just to returned output. No partial negative certificate is returned.

This is a classical locality / delta identity plus a scoped exact enumerator,
not an original theorem. For nonzero field coefficients, a singleton
coordinate cannot cancel in a signed zero sum; the converse is false, and
disconnected relations are outside this model. GIO's asymptotic resilience
cannot be transferred to arbitrary hypergraphs.

## Cost ledger and negative controls

Let b=|A|, k=max(K), D=max number of neighbors of an owner in the OLD or NEW
intersection graph, L=max raw old plus overlay posting length at a coordinate.
At each depth j the number of ordered extension sequences is at most
product_{t=1}^{j-1}(t D); the unique states are no more than those sequences.
Thus across both views at most
2 b sum_{j=1}^k (j-1)! D^(j-1) admitted states (0^0=1).
For each nonterminal state raw posting scans are at most k r L; this
accounts for filtered entries, unlike a bound solely in terms of new D.
Per state also reconstruct at most kr support incidences; candidate tuple
sorting/hash/set operations, big-integer ID costs and returned sorting are
not free. Baseline retained index O(nr) entries plus owner map; temporary
overlay O(br), per-anchor visited/stack O(states * k) IDs, both hit sets and
delta O(hits * k) IDs, excluding object overhead. Input normalization and
commit O(br) membership operations, plus output processing; no whole-state
copy in apply. These are operation/storage counts under standard dictionary
assumptions, not a byte/RSS cap, real-time deadline or worst-case hashing claim.
The snapshot diagnostic explicitly copies the state and is not part of apply.

Countermodels: n owners sharing the same one-coordinate support give
binom(n-1,k-1) newly created k-motifs on inserting the nth owner. Listing
all identities requires output-proportional work; no uniform sublinear
guarantee in n. A disconnected union of two closed components is not one
connected motif. Joint moves can preserve an identity that intermediate
single-owner edits would destroy; final-state delta is not concatenation of
intermediate events. A cap failure is not proof of absence.

## Source-model audit (initial, non-exhaustive)

- DBToaster, Higher-order Delta Processing for Dynamic, Frequently Fresh
  Views, VLDB Journal: https://vldb.org/vldb_journal/index.php/component/article_manager/article/1285
  Already establishes higher-order deltas/materialization. Our identity
  delta lemma is not novel relative to general IVM.
- Kara et al., Counting Triangles under Updates in Worst-Case Optimal Time:
  https://arxiv.org/abs/1804.02780 . Dynamic count and space/time tradeoffs,
  not a same-output witness-enumeration benchmark.
- Hanauer, Henzinger, Hua, Fully Dynamic Four-Vertex Subgraph Counting,
  SAND 2022: https://doi.org/10.4230/LIPIcs.SAND.2022.18 .
  Strong specialized counting baseline; do not compare count-only cost
  to listing all witnesses without adapting the output contract.
- F-IVM: https://pmc.ncbi.nlm.nih.gov/articles/PMC11637014/ .
  Factorized view trees and ring aggregation; investigate a relational
  formulation of the same identity output as a stronger comparator.
- An Improved Fully Dynamic Algorithm for Counting 4-Cycles in General
  Graphs using Fast Matrix Multiplication: https://arxiv.org/abs/2504.10748 .
  General-graph counting, not a verified improvement for this hypergraph task.
- Smoothed Analysis of Dynamic Graph Algorithms, ITCS 2026:
  https://doi.org/10.4230/LIPIcs.ITCS.2026.102 .
  Explicit update distribution assumptions; no transfer to adversarial batches.
- Exact and sampling methods for mining higher-order motifs in large
  hypergraphs: https://doi.org/10.1007/s00607-023-01230-5 .
  Overlapping hyperedge patterns are established prior art; audit exact
  identities vs isomorphism class frequencies before making novelty claims.

Registry exclusions: KR-005 (signed side criterion), KR-017 (naive
no-effect conjunction), KR-040 (materialized output fanout); no reopening or
new general theorem. Literature source-level comparison only, not a full
proof reproduction or exhaustive priority search. No reliance on claimed
recent breakthroughs in famous conjectures.

## Gates and next slice

Independent full combinations oracle with connectivity by reachability
and coordinate coverage by literal membership. Exhaust all 64 simple
K4 edge subsets and both directions of every single toggle; randomized
fixed-seed mixed batches; duplicate supports, joint cancellation/creation,
invalid/no-op, all three budget refusals including exact boundaries,
six-cycle, dense output and isolated-background controls. Hosted specialist
and existing Research/INDEX exact-head required; scientific review separate.
No wall-clock speedup claim. Next APP-GIO-02: compare same-output anchored
enumeration with canonical exclusion, changed-owner neighborhood combinations,
and relational/factorized IVM; add a fixed real workload with measured p50/p95
and memory including setup. Add count-only contract as separate mode only
after proving equivalence. A later guarded coefficient adapter must check
actual signs and disconnected cases independently. No production Rust
until end-to-end advantage; no main merge before explicit acceptance.
