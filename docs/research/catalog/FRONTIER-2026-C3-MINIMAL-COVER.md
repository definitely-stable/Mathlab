# Frontier 2026 C3 — minimum universal triple covers and weighted star policy

RESEARCH_INPUT / EXACT_FINITE_CARDINALITY_CERTIFICATE. Strict child of #895
exact HEAD 6a67099bcee30c28d026da485d6b0e11e9bfbd8f; Research 48239612218, INDEX 48239612185,
specialist 48239612237 SUCCESS. Parallel #896 untouched.

## Universal model and exact cardinality

Eight required slots, four of each type. Any three representing columns
cover them, so assign each required slot to one covering owner, obtaining
a partition into three blocks (empty allowed), each with <=2 slots of
each type. A selected mixed triple contained in a block supplies a pivot.
Conversely all such abstract partitions are allowed in the universal
support-only model; necessity is for this model, NOT every actual GQ or
coefficient instance. Direct 3^8 assignment census gives 486 unordered
partitions: 18 of size (4,4,0), 144 (4,3,1), 108 (4,2,2), 216 (3,3,2).
There are 48 mixed triples. The cover hits every partition iff:
1. for every disjoint pair of mixed triples select at least one (216 clauses);
2. for every 2P+2L quadruple select at least one of its four triples
   (36 clauses).
Necessity: a disjoint pair leaves two slots, each type <=2, and each
quadruple's complement can be split into two pairs. Sufficiency follows
from the four size classes. Independent direct partition enumeration
reduces to exactly these 252 inclusion-minimal clauses.

The complement of a cover is an intersecting family of mixed triples.
Exact finite certificate: enumerate maximal cliques of the intersection
graph of 48 triples via Bron-Kerbosch with pivoting. Maintain R clique,
P unprocessed common neighbors, X processed common neighbors. A maximal
clique is emitted iff P and X empty. Every maximal extension contains a
vertex of P outside the pivot neighborhood (otherwise pivot can extend);
branch on each such vertex, intersect P and X with its neighborhood,
then transfer vertex from P to X. This is exhaustive without duplicates.
Histogram (size:count) 6:48, 9:2400, 10:2280, 11:720, 12:872, 13:96,
14:192, 18:8, total 6616. All eight size-18 families are full stars
(triples containing one specified slot); no larger family. Thus any
universal cover has >=30 triples. Selecting all mixed triples avoiding
one fixed slot hits all 252 clauses (each quad has a triple avoiding it).
Exactly eight minimum-cardinality covers, all such star complements.
No claim of novelty or global optimality over arbitrary kinds of postings.

## Weighted optimum and practical policy

For nonnegative raw posting lengths w_U, total W=sum w_U. For slot i
let R_i=sum_{U contains i} w_U. Sum_i R_i=3W. Cheapest star complement
has weight W-max R_i<=5W/8. This is exact optimum among eight
minimum-cardinality covers; not general weighted optimum. Counterexample:
weight 1 on triples {0,1,4},{0,2,5},{1,2,6}, zero elsewhere.
They intersect pairwise with no common slot and contain no full quad
clause. All zero-weight triples form a feasible cover of cost zero;
best star costs one. Exact bounded Python weighted branch-and-bound:
select all zero weights, start from valid star incumbent, branch on one
unhit clause, deduplicate chosen masks, lower bound by disjoint clause
packing and their minimum costs. Every feasible completion hits branch
clause; bound admissible, cost determined by mask. OPTIMAL only after
full search/pruning, UNKNOWN returns valid incumbent upper only. Node
cap explicit; no per-target exact optimization in native hot path.
Compare with exhaustive subset oracle on 12 active weights.

## Native implementation

Compute all 48 posting lengths once, accumulate eight removed sums in
one pass (48 map probes and 192 counted weight additions per double-high
target, including total). Choose cheapest star, compare against original
#893 policy with strict improvement, preserve ties. Forced star policy
for positive collision tests. Store only selected 30 posting pointers
when visiting; 48 lookups still required for selection. Exact old #895
adaptive count reconstructed per target, native adaptive raw visits
never greater. Forced star visits <=5/8 full triple visits, retaining
#895 O_B(r^(17/2)) counted visit theorem. Selection counters now visible,
not included in original visit budget; no measured wall-time speedup.
Canonical eligible pivot and exact marginal rows unchanged, no triple
sum store. All pair/work/matched caps preserved, UNKNOWN fails closed.
Tests: exact finite certificate, independent partition clauses, weighted
counterexample and bounded exhaustive comparisons, inherited forced
positive collision, random/full-stream and five genuine differential
fixtures against #895, no-C4 bound, zero/budget controls.
No W38 extension/main/GIO/parent/sibling edits, no ASET exponent claim.
Independent scientific review and exact-head CI required.
