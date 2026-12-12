# APP-GIO-02C.2a — external exact-contract triangle qualification

Status: RESEARCH_COMPARATOR / EXACT_RESTRICTED_SUBMODEL / NO_SOTA /
NO_DEFAULT_PROMOTION / NO_RUST_GO. Strict child of #931 at
3de2e655e240d52fb0b03e02f78bd295d915afb1. All six parent exact-head
workflows SUCCESS: Research 48975840057 (5/5 jobs), INDEX
48975840098, Occupancy 48975840078, Neighborhood 48975840042,
Compact 48975840092 and Fused 48975840056. No parent edits or merge.
Original parent artifact 16617676545 rechecked: 241042 bytes,
ZIP SHA256 299622c7d25dda09e4e37617e71b43f2a71650bfce0ce423f8aa29e651915ae3,
CRC PASS, member SHA256 d5fed07629451afdc6e40ffdef4dff50640016b159d5436c9841d1d0ed220798.

## Problem and deliberately restricted contract

Stop internal micro-optimization until external matched output
qualification. Start with simple undirected graphs on nonnegative
integer vertex IDs, no loops or parallel edges. A transaction is a
bounded dict {(u,v): bool} with u<v, final assignments only, not an
ordered event stream. True inserts if absent, False deletes if
present; redundant assignments are no-ops. Stable original edge
identity is tied to endpoints, including reinsertions. Isolated
vertices carry no motif information and need not be retained.
Compare size K={3}, rank 2 ONLY, same CountRow(3,before,after,created,
removed,preserved). The generic engine still supports broader domains;
do not generalize a graph result to its other sizes, duplicate supports,
relocations or GF(5) signed collisions.

Map each canonical edge to the original owner ID
  id(u,v)=v(v-1)/2+u, 0<=u<v.
For fixed v>=1 the image is the contiguous interval from v(v-1)/2
through v(v+1)/2-1. Intervals partition nonnegative integers. Thus
this is a bijection, no auxiliary persistent ID table or collisions.
The inverse uses integer square root of 1+8*id, not floating point.
Bit complexity is not constant for unbounded integers. Adapter cost
(validation, conversion, normalization) is included in measured apply.
Reject noncanonical reversed edges rather than silently accepting
ambiguous duplicate assignments. Validate the entire batch before writes.

## Triangle equivalence and exact churn

A motif of three distinct simple graph edges with no singleton
coordinate has six incidences, each used vertex has degree >=2.
It has at most three vertices. A simple loopless graph with at most
two vertices has at most one edge, so exactly three vertices are used.
All three possible edges must occur and the graph is a triangle.
Conversely every triangle has degree two at each vertex and connected
intersection graph. The three edge IDs determine the triangle uniquely.

Because the ID map is fixed/injective, identity motif sets common to
G0 and G1 are precisely triangles of the edge intersection graph H:
  P=T(H), R=T(G0)-T(H), C=T(G1)-T(H).
This is a set identity, not merely equality of net counts. Example:
triangle 012 replaced by 013, keeping edge 01, gives before=after=1,
created=removed=1, preserved=0. Net delta alone loses this information.

Negative controls: with movable original IDs, a disjoint coordinate
relabel of a triangle preserves its three-ID motif even when H is
empty. Three distinct IDs with one repeated rank-two support also
form a generic motif but not a simple graph triangle. No such input
is admitted to this adapter. A graph library that deduplicates
supports or relabels IDs would therefore not be a valid generic
APP-GIO comparator.

## Deletion-first specialized baseline

Partition effective assignments into D=E0 minus E1 and A=E1 minus E0.
Delete every D edge, then insert every A edge (deterministic sorted
order within phases). The intermediate state is exactly H. During a
single edge deletion uv, the number of disappearing triangles is
|N(u) intersect N(v)| just before deletion. During insertion, the
number created is the same intersection just before insertion.
Every removed triangle is charged on its FIRST deleted edge;
every created triangle on its LAST inserted edge. No triangle can
be deleted and recreated during these monotone phases. Consequently
phase totals are R and C, and P=before-R. Correct for arbitrary
multi-edge batches, independent of within-phase order. The intermediate
graph is internal, not an exposed committed state.

LocalTriangles is an independently implemented specialized hash-set
adjacency baseline. No generic motif search or owner enumeration.
One set intersection per effective edge, no whole-state census.
Sum min(deg(u),deg(v)) at actual phase states is a bound on candidate
cardinality for a smaller-neighbor scan, not a measured count of hash
probes, time or bytes. Python built-in set intersection allocates a
temporary. Classical related techniques: Eppstein & Spiro,
The h-Index of a Graph and its Application to Dynamic Subgraph
Statistics, https://jgaa.info/index.php/jgaa/article/view/paper273 .
This baseline is not their h-index algorithm or a new dynamic theorem.

NetworkXTriangles independently calls the actual NetworkX static
triangles routine, summing vertex triangle counts / 3. Delete D and
recount H if needed, insert A and recount E1 if needed. Empty phases
reuse known count. Keep one graph, remove zero-degree endpoints,
no full graph copy; exact full churn, not a native dynamic NetworkX
algorithm. Pin 3.6.1 (known available for local independent audit,
not latest), wheel SHA256
d47fbf302e7d9cbbb9e2555a0d267983d2aa476bac30e90dfbe5669bd57f3762
from https://pypi.org/project/networkx/3.6.1/ . API:
https://networkx.org/documentation/networkx-3.6.1/reference/algorithms/generated/networkx.algorithms.cluster.triangles.html .
Only specialist workflow installs this optional research comparator,
with hash verification and no transitive dependencies. Standard
library core remains unchanged.

For future actual external dynamic engines exposing only a net
triangle delta, call once per nonempty monotone phase (remove then
add), not once for the mixed batch. Reconstruct R=-delta_delete,
C=delta_insert and P=before-R. Account for both calls, conversion,
setup and synchronization. This is possible only if the external
API really supports exact graph edits and exact counts under these
semantics. dynG triangle_delta documents batch ownership and exact
aggregate delta:
https://dyng-dev.github.io/dyng/algorithms/triangle_delta.html .
No dynG binary run or claim of matching hypertriad predicates yet.
Native two-phase external engines may not have transaction refusal
semantics. Compare completed outputs; do not claim atomic equivalence
on failures or exposure of intermediate state.

## Safety and evidence

MathlabTriangles reuses the unmodified LazyFused engine, default
AdaptiveBudget and stable mapping. UNKNOWN returns no rows and the
original raw state remains unchanged. Specialized and NetworkX
baselines validate inputs before writes but have no resource-cap
refusal, crash, concurrency or deadline contract. Never equate
unbounded baseline success with bounded guarantee. No hidden fallback,
budget increase or selective dropping of failures.

Tests: 4096 old/new graph transitions on 4 vertices, independent
literal vertex triples, 500 seeded 8-vertex edits against actual
NetworkX, stable ID inverse including large integers, zero-net churn,
no-op, first/last ownership and all-three-edge deletion, invalid
inputs, raw-state unchanged on UNKNOWN, duplicate-support and movable
ID counterexamples. Existing suite unchanged. NetworkX-only unit
method skipped without dependency in ordinary Research CI; specialist
requires exact pinned version before testing, so skip not accepted
there.

Six timed cases: zero-net churn, dense K9, chain of triangles,
isolated background (256 additional triangles), 24-page hub book,
and Florentine families 20-edge topology (actual dataset as distributed
by pinned NetworkX; labels lexicographically mapped, synthetic edits,
NOT a real temporal stream). Verify literal initial Florentine
fixture against library. Separate 80-edge star refusal control:
48-edge setup then 32 insertions exceed default ball_types=64;
record exact refusal index, reason, rows, before/after state and
stop that method; the unbounded baselines finish including subsequent
edge creating a triangle. No time ratio across unmatched traces.

Three same-output methods on six legal traces, untimed full replay
checks every output row/digest/final edges and records work; three
rotated timing rounds with per-step expected-row checks, separate
whole-trace tracemalloc run (excluding diagnostic snapshot), setup
median, update p50/p95/max, raw samples, full ledgers. Python
allocation peaks not RSS, single runner, no timing threshold. Input
and output validation included as documented. Record all losses,
not just favorable cases. This is first actual external library
baseline and strong elementary specialized comparator; not native
dynamic SOTA, realistic temporal traffic, formal review or product
qualification. Do not select defaults based on graph-only comparison.

Next 02C.2b: pin and execute a native exact dynamic triangle baseline
(e.g. dynG triangle_delta if verified build/API), test two-phase
adapter and compare full churn, separate net-only if labeled, widen
degree distributions and include real stream provenance plus explicit
UNKNOWN denominators, process RSS and repeated runners. If native
dependency cannot be reproduced, record exact blocker instead of
substituting self-written code under its name. Later DITCH/dynG
hypergraph projection must be independently proved; F-IVM relation
queries must match original identity churn. No Rust or merge gate
until independent scientific and external qualification.
