# APP-GIO-02B.5 — Connected Occupancy Factorization

Status: DERIVED_CLASSICAL / EXACT_COUNT_ONLY / RESEARCH_COMPARATOR /
NO_NOVELTY / NO_DEFAULT_PROMOTION / NO_RUST_GO.
Strict child of #924 at 595281fd70db41cbc612e48136ad75bee4f6b22d.
All three exact-head workflows SUCCESS: Research 48959239760 (5/5),
INDEX 48959239736, neighborhood 48959239863. Parent chain stays draft.

## Problem and choice

02B.4 eliminates the global component bound but explores all feasible
anchored multiplicity vectors within radius max(K)-1. On a low-multiplicity
chain it was ~24x slower than the exact explicit comparator. Avoid this
structural waste before arithmetic, rather than shrink radius unsafely.
Keep the same local discovery, canonical old/new anchors, final-view
overlay, count rows and commit. Add a private strategy hook to 02B.4
on this child only; its default and tests remain unchanged.

Relevant classical prior art: Komusiewicz and Sommer, Enumerating
connected induced subgraphs: Improved delay and experimental comparison,
Discrete Applied Mathematics 303 (2021), 262–282,
https://doi.org/10.1016/j.dam.2020.04.036 .
Their delay results concern explicit graphs and connected induced
subgraph enumeration, not our weighted two-view count or work ledger.
F-IVM and factorized aggregate maintenance are also established.
We use a simple frontier exclusion search, not a reproduction of their
delay-optimal algorithms. No external same-task benchmark or priority claim.

## Cell occupancy, not just projected type occupancy

Each canonical 02B.4 block has exactly one active cell e (n_e>u_e)
unless empty; others have n_i=u_i. Filter zero-capacity cells.
A cell (g_i,h_i) represents distinct original IDs with those support
projections and capacity n_i. In one view g_i=h_i. The anchor contains
some changed IDs; for a common block u_e=0. Earlier changed identities
were already excluded by 02B.4; later allowed cells are unrestricted.

Fix a nonempty occupied CELL set J containing e. Each x_i>=1 for i in
J, x_i=0 elsewhere. In each relevant projection v form the graph on
J, with edges for intersecting projected supports (including identical
supports of distinct cells). The induced original-owner intersection
graph is connected iff this cell graph is connected: each cell forms a
clique and adjacent cells form complete cross edges. This is equivalent
to occupied projected-type connectivity but preserves transition cell
identity. For common counts require old and new connectivity separately.
Requiring connectivity in the intersection of edge sets is not valid:
two connected projected graphs can have disconnected edge intersection.

For coordinate c in view v define d_v(c)=number of distinct occupied
cells whose projected support includes c. If d_v(c)>=2, the selected
owner coverage of c is already >=2. If d_v(c)=1 and cell i is unique,
coverage is >=2 iff x_i>=2. Thus for each occupied cell define

    l_i = 2 if it is the unique occupied cell covering any coordinate
              in either required view; otherwise 1.

Coverage in both views is equivalent to x_i>=l_i for all i in J.
IMPORTANT: count occupied CELLS, not distinct projected types. A type
with private coordinates but two occupied transition cells of capacity
one already has sufficient coverage in that projection. This avoids
the previously anticipated multidimensional marginal DP. The lower
bound can decrease as more cells are occupied; neither failure of
coverage, capacity at l_i, nor new connectivity at a partial old-
connected set can safely prune all descendants. Only skip evaluation
of the current set; recurse up to max(K).

## Exact polynomial weights

Let F_i(t)=sum_{x=l_i}^{min(n_i,Kmax)} C(n_i,x)t^x for non-anchor cells.
For the anchor use F_e(t)=sum (C(n_e,x)-C(u_e,x))t^x on the same
range. This single difference is valid because the block has exactly
one active cell. Each coefficient of prod_i F_i(t) counts original ID
sets with that fixed occupancy and at least one changed anchor member.
All factors nonnegative; no individual anchor ID selected. Truncate
at Kmax. Compute all requested sizes with one sparse convolution per
occupied set. No enumeration of individual allocations. Distinct
occupied sets partition the feasible vectors; anchor blocks partition
affected ID sets as proved in 02B.4. This yields exactly its O,N,I,
and hence the same five output fields, including churn and preserved
identities. Same arbitrary topology, bounded work not bounded global
component, and no signed-field claim.

## Rooted connected enumeration

Use bitsets for block-local coordinate postings and adjacency in each
projection, built by OR of coordinate posting masks. Starting from
the sole active root, DFS maintains connected selected mask, eligible
frontier (neighbors of selected minus blocked/selected), and blocked
mask for earlier excluded siblings. In increasing bit order, choose a
frontier member, inherit remaining candidates plus its neighbors, mask
out selected and blocked. After the child returns block that candidate
for all later siblings. For any connected target containing root,
first frontier member belonging to target chooses a unique child;
earlier siblings were not in target, and connectivity guarantees a
frontier member until all target cells chosen. Induction proves every
rooted connected occupied set of size <=Kmax exactly once. No global
seen table; recursion depth <=Kmax. New graph connectivity tested only
at evaluation. Private-coordinate checks use mask intersections with
projected posting masks. No self-capturing recursive closure.

## Explicitly priced work

Let p be positive-capacity cells, k=Kmax, r support rank, S number of
rooted old-connected occupied sets of size <=k. Then

    S <= sum_{j=1..min(p,k)} C(p-1,j-1)
    branches = S-1 (per nonempty block)
    incidences <= 4pr + S*(2kr+k)
    coefficients <= (p+1)*k
    convolutions <= S*k*(k+1)^2

Incidences include index/adjacency construction, each visited right
connectivity vertex, and private-coordinate probes. Cell counter
includes block assembly, input scanning and selected-cell inspections.
Convolution counts each coefficient multiply-add, not every bit op.
Inherited neighborhood ball admission, probe, posting and cell-prep
bounds are unchanged. Extra block scratch uses O(pr) coordinate/cell
mask references of p bits each, O(p*k) coefficient entries, O(k) sparse
polynomial entries and DFS masks (O(k*p) bits), excluding integer bits,
container overhead, original indices and ball caches. No constant
bit complexity, RSS, deadline or concurrency promise. Worst case dense
occupancy search still combinatorial. No uniform dominance over vector
search, since coverage-failing sets and repeated polynomial products
have costs. In a chain, connected occupied sets are short intervals
containing anchor, vs many disconnected combinations of local types.

Budget extends 02B.4 with occupancies, incidences, convolutions. Retain
vectors field for compatibility, but always zero: no multiplicity
vector is generated, and vectors=0 does not constrain this strategy.
Branches now mean occupancy extensions, not count-vector branches.
Ten live caps (including per-ball size); compare only completed results,
not equal cap values or equal refusal reasons between strategies.
All gates occur before writes, UNKNOWN no rows/no mutation. No
automatic fallback. Input validation, exact integers and ordinary
single-writer semantics unchanged.

## Qualification

Independent Cartesian capacity oracle for 432 patterns with exactly one
active cell; explicit occupancy combinations count; old/new graph
edge-intersection counterexample, projected twins, private-coordinate
repair by extension, separate dense binomial closed form >uint64.
Exhaustive 4096 old/new small transactions, 500 seeded updates, exact
shared discovery ledger, all ten live cap refusals/retry, vectors=0
compatibility and 32/160 chain locality. All previous tests retained.

Original #924 artifact 16610228405 reverified in container: size 70626,
ZIP SHA256 3c0208059b745dabfdf50498e024b52f5686b11acfe80b82b0957713b79c0c3f,
CRC PASS, JSON SHA256 2ca68ca503fc32347f049807715dd036a354f03ceb7c244890b21a03d0795c0f.
Freeze all seven output sequence digests. Replay same seven traces
against 02B.4 and, on same runner, 02B.3 on five small-component traces
or Lifetime explicit count adapter on long chains. Full shared
discovery ledger and exact rows differential; same chain work ledger
for 32 and 160; one warmup, three rotated timing rounds, independent
whole-trace tracemalloc run; raw JSON. Report any regressions. No
timing gate, external F-IVM comparison, real traffic or RSS claim.
Exact-head specialist, predecessor specialist, Research and INDEX
success plus independent scientific review required.

Next: if chain gap persists, isolate per-block setup/coverage/convolution
costs and consider a bounded explicit vs occupancy dispatch or connected
cell search directly from implicit type postings, without ball
materialization. If beneficial, qualify adaptive same-transaction count
engine (02C), with charged strategy selection and refusal semantics;
no production default/Rust until external comparator and realistic
workloads. GF(5) sign/coefficient mapping remains a separate proof.
