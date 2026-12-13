# APP-GIO-02C.2c — weighted rank-two triangle specialization

Status: RESEARCH_COMPARATOR / EXACT_RANK2_K3 / NO_DEFAULT_PROMOTION /
NO_SOTA / NO_RUST_GO. Strict child of #937 at
8e533312300b70589355e3bcd7ba9075553aface. All three parent exact-head
workflows SUCCESS: native 49012073234, INDEX 49012073012, Research
49012072910 (5/5 jobs). Original ZIP 16632756381 verified:
71772 bytes, SHA256 89bf8c4028fb852bf40302a7c7236e73936e86c51322dca6eaaad8e7a7e76d02,
CRC PASS, member SHA256 14a3afc6cc5068a0ff5242f6a03d28bf6c053a5f198ab00d97f831d7a896b89c.
All eight original graph output digests frozen. No predecessor edits.

## Domain and classification

Exactly two distinct nonnegative integer coordinates per active owner
support; K={3}; original owner IDs arbitrary nonnegative integers,
repeated supports allowed and owner IDs can change support. Bounded
dict of final assignments, None deletion; no ordered event semantics.
Rank one and larger rank, other motif sizes and GF(5) signed collisions
are not admitted. No automatic fallback or promotion to the generic
engine. CountRow identity semantics unchanged.

Every selected triple has six incidences, and no singleton coordinate
requires at most three used vertices. With two vertices all three
supports coincide. With three vertices each has degree two; if a
support repeats twice the third vertex would have degree <=1 (or the
third support would be identical). Thus the three distinct supports
are the sides of a triangle. Both classes are connected and satisfy
coverage. If n_e is active owner multiplicity on support e,

    M3 = sum_e C(n_e,3) + sum_triangle n_e n_f n_g.

In particular, two supports a,b uniquely determine the third support
F(a,b): a if equal, the edge on their two unshared vertices if they
share exactly one vertex, nonexistent if disjoint. This completion
lemma does not assume multiplicities one.

## Local weighted phase deltas

Let b be the number of effective changed IDs. Remove ALL old instances
of changed IDs (including moves), then add ALL final instances of
changed IDs. These are virtual multiplicity changes on a read-only
overlay, not exposed commits. After removal the remaining state U
contains exactly unchanged retained IDs. Let O,N count the lost and
gained motifs during the two monotone phases respectively.
For an edge e=(u,v) whose multiplicity changes from n to n+d,

    gain = C(n+d,3)-C(n,3)
           + d * sum_{w in N(u) intersect N(v)} n_(u,w) n_(v,w).

The decrement formula uses the reverse binomial difference and the
same positive d. Other multiplicities are taken at the current phase
state. Terms involving e itself cannot be in the intersection because
there are no loops. Each affected identity is counted once, at its
first deleted owner type or last inserted owner type; binomial
differences account for simultaneous same-type changes. O=|M0\MU|,
N=|M1\MU|. They include identities that survive a move, so treating
these as final removed/created would be incorrect.

Use the persistent simple support graph adjacency (vertex -> distinct
neighboring vertices) and a bounded overlay of newly active supports.
Old phase scans the smaller base adjacency. New phase scans the smaller
union of base adjacency and born supports, disjoint by construction.
Lookups use current staged counts, excluding vanished and not-yet-active
types. No global census or copying of high-degree adjacency. Overlay
can overestimate current degree, so candidate bound uses its union
degree, not the instantaneous degree after deletions.

## Common affected motifs: two-move completion theorem

Let J count common original-ID triples that contain a changed ID.
A common identity cannot contain a deleted or newly created ID.
Every changed member of a common identity is therefore a genuine
move g!=h. If exactly one member moves, the other two unchanged
supports determine its support uniquely in BOTH views by F. It cannot
change. Contradiction. Thus a common affected triple has at least two
moved IDs (possibly in the same transition cell).

Let m_(g,h) be positive moved multiplicity and u_e unchanged
multiplicity. Pair of move cells a=(g1,h1), b=(g2,h2), with repetitions
allowed, determines a UNIQUE required third cell c=(F(g1,g2),F(h1,h2))
when both completions exist. This avoids forming a Cartesian product
of old and new triangle sets or enumerating all triples of move cells.

Exactly two moves: enumerate unordered a<=b, if c is diagonal (e,e)
then add m_a*m_b*u_e for distinct cells or C(m_a,2)*u_e if a=b.
The unchanged member belongs to a disjoint category. In fact a=b
cannot have diagonal completion, but the general weight is safe.
Exactly three moves: enumerate a<=b; accept only c present among
move cells with c>=b. This uniquely chooses the first two cells of the
sorted multiset of three. Weight is product C(m_cell,occupancy):
m_a*m_b*m_c if distinct, C(m_a,2)*m_c or m_a*C(m_b,2) for repeated
pair, C(m_a,3) if all equal. Insufficient capacities contribute zero.
A diagonal c and off-diagonal c are mutually exclusive. No factor
for selecting particular anchors, no double count of repeated cells.
All weights count unordered ORIGINAL owner ID triples.

This is equivalent to the four class decomposition (old single/new
single, single/triangle, triangle/single, triangle/triangle). For a
fixed pair of triangles, the last class is the permanent of the 3x3
old/new contingency matrix; unique completion counts the affected
part without enumerating pairs of triangles. Unaffected all-diagonal
motifs are already MU and need not be counted. This lemma is restricted
to exact rank 2 and K=3, not rank<=2 or larger K.

Finally removed=O-J, created=N-J, preserved=before-removed,
after=preserved+created. Proof: both M0 and M1 partition into MU
and affected sets; common affected part has size J. All arithmetic
uses Python exact integers, intermediate products not bounded to u64.

## Bounds and refusal

One persistent owner map, type multiplicities, neighbor index and total.
Only touched types (<=2b), born postings (<=4b entries), move cells
p<=b, and per-transaction counters allocated; no copies of whole graph.
O(b) temporary entries excluding input/results and integer bit sizes.
At most 2b phase-edge steps, exactly p(p+1)/2 pair visits on COMPLETE.
For W=sum smaller union-neighbor cardinalities over phase edges,
probes<=W (exact scanned cardinalities on complete phases),
coefficients<=2*phase_edges+p(p+1)/2,
terms<=probes+p(p+1)/2. Sorting touched/move keys and normalization
costs are not covered by these arithmetic counters; rank fixed,
integer/hash cost separate. No wall-time, RSS, MemoryError, crash,
thread-safety or amortized constant-time claim.

WeightedBudget caps probes, pairs, coefficients and terms, all shared
over the transaction, checked before each priced event. Terms count
actual weighted triangle or common-cell contributions; coefficients
count comb calls (including zero). Input normalization and bounded
overlay preparation precede these gates; max_edits bounds b.
UNKNOWN has no rows, no persistent changes. Invalid input raises
ValueError before commit. Remove dying types before adding new types,
maintain symmetric neighbor index; all named refusal gates before
writes. Single writer in-memory; no fallback. Budgets differ in
units from AdaptiveBudget, and comparing COMPLETE availability is
not proof of identical work or equivalent resource limits.

## Evidence

Independent literal ID triple oracle and generic LazyFused:
4096 exhaustive three-owner old/new transitions, 600 seeded mixed
transactions including large IDs, all four structural classes,
one-move negative control, two-move/diagonal and repeated-cell
ownership, 12,000 actual owners on a weighted triangle, arbitrary
integer arithmetic beyond u64 in synthetic cell capacities (not
millions of instantiated owners), 2048 unrelated support background,
all four cap boundaries zero/complete-1 and exact retry, invalid
inputs, star beyond generic ball limit. Existing APP-GIO tests remain.

Eight frozen #937 graph traces, exact digests and edits; compare
WeightedGraph (stable endpoint-ID adapter), generic MathlabTriangles,
LocalTriangles, actual hash-pinned dynG 0.3.0 sequential CPU.
Four weighted traces: dense multiplicity, four transition classes,
full ID relabel, 64 distinct moved-cell stress. Compare weighted
against generic; independent reference full cell-multiset enumeration
using coordinate coverage, connectivity and binomial weights. No
external simple graph comparator falsely applied to movable IDs or
duplicates. Untimed records for all intended transactions, UNKNOWN
with unchanged state, NOT_ATTEMPTED after refusal; no timing incomplete
traces. Three rotated timing runs with expected rows each step and
separate tracemalloc run; setup/p50/p95/p99/max and raw evidence.
No RSS rerun here (native RSS protocol qualified in #937); traced
allocations do not measure native memory. Synthetic traces, single
runner; no real streams, external general weighted comparator or
scientific acceptance. Preserve fixed generic budgets; weighted
caps independently specified. No universal speedup or SOTA claim.

Next: depending on evidence, qualify degree-skew / large batch
crossovers and rank2 K=4..6 classification; separate real stream and
external hypergraph comparison. Generalizing unique completion or
permanent decomposition to rank<=2, K>3, or signed GF(5) without proof
is forbidden. No production default, merge or Rust approval.
