# APP-GIO-02B.2 — bounded component-pair contingency factorization

Status: DERIVED_CLASSICAL / RESTRICTED_COUNT_ONLY / NO_NOVELTY /
NO_DEFAULT_PROMOTION / NO_RUST_GO. Strict child of #919 at
26c77c025af4257acba1ddb2e8c49686bd27446a. Exact-head Research
48807939804 (5/5 jobs), INDEX 48807939807 and specialist 48807940234
all SUCCESS. Entire parent chain remains draft; no independent
scientific acceptance recorded. No main/predecessor/GIO/C3 changes.

## Frozen model and API

Same named-owner connected leafless identity motifs and count rows
(k,before,after,created,removed,preserved) as #919. Nonempty supports,
rank r<=8, k in selected K subset of 2..6, bounded final assignment
batch. Different support types may now intersect. The type graph has
one vertex for each distinct active support; adjacency means nonempty
intersection. Every connected component has at most d=max_types
distinct types (1<=d<=8, default 4), but each type can have arbitrarily
many owners. This is not a degree bound on the owner graph. Equal
supports are true twins in the owner graph, but arbitrary graph twins
need not share coordinate multiplicities; cannot quotient merely by
adjacency. Final state validation, single writer, exact integer counts,
no identities returned, no signed-field equivalence.

OUT_OF_MODEL witnesses an oversized final component. UNKNOWN means
raw posting or vector budget exhausted, not a conclusion about counts
or domain. Either returns no rows and changes no persistent state.
Input validation raises ValueError. Not a byte/deadline cap, durable
transaction or concurrent protocol. Parent count-only implementation
remains unchanged and is a simpler d=1 fast-path candidate.

## Single-view weighted quotient

For a multiplicity vector x on support types with sum x_g=k, let
Q(x) require the occupied type graph connected and every coordinate
in occupied supports have total multiplicity at least 2. A single
occupied type is connected. Owners with equal support are interchangeable
for this predicate only. Connectivity of their selected induced
intersection graph is equivalent to connectivity of occupied types:
each type is a clique and adjacent types have complete cross edges.
Coordinate coverage follows by summing x_g over types containing c.
Thus the number of identity motifs represented by x is exactly
Q(x) * product_g C(n_g,x_g). All vectors partition identity sets.

Let A be the genuinely changed owner IDs (not no-op edits). Old-view
anchor counts O_k are motifs meeting A in the old state, new-view
counts N_k analogous. In a component of either view let u_g be the
unchanged owner count (n_g minus departures in old view, n_g minus
arrivals in new view). A qualifying vector contributes
product C(n_g,x_g) minus product C(u_g,x_g), exactly counting sets
containing at least one changed owner. Only components seeded by old
departures/new arrivals are needed. This counts each identity once,
even if it includes multiple changed owners.

## Two-view common anchored motifs: component-pair lemma

A common motif meeting A must include a retained changed owner, hence
a genuine move (g,h), g!=h. Every common motif has a unique pair of
old and new components (P,Q), because it is connected in BOTH views.
Every retained owner in it has old type in P and new type in Q.
A changed owner determines this pair. For each pair induced by a
nonzero move, build only its nonzero contingency cells:
- off-diagonal (g,h), capacity m_gh (# moved owners), unchanged cap 0;
- diagonal (g,g) for types in P intersect Q, capacity n_g^0-d_g,
  unchanged cap equal to capacity.
All possible retained IDs in the pair are covered exactly; insertions
and deletions cannot be common IDs. For a cell multiplicity vector z
with sum k, project it onto each view by summing over the other index.
Test Q on BOTH projections. Multiply binomial factors of cell capacities,
subtract the product over unchanged caps, to require at least one moved
ID. Sum over vectors and over pairs to obtain C_k^anchor. Distinct
vectors and pairs partition common anchored identity sets, so no
duplicate accounting of a set containing multiple moved IDs.

Then removed=O_k-C_k^anchor, created=N_k-C_k^anchor,
preserved=stored_before-removed, after=preserved+created.
Proof: unchanged-ID-only sets have identical predicate in both views
and cancel, by APP-GIO-01 locality. No global recomputation, no
enumeration of original owner tuples. No need for alternating closure
over the bipartite graph of old/new components. Even if that graph is
one long chain or cycle, any common motif belongs to one pair. Test:
12 singleton old/new types with two owners each, move one from every
type to cyclic successor; diagonal and moved edges connect 24 component
vertices, but 12 moved pairs suffice and exactly 12 pair motifs are
removed and 12 created.

## Local invariant check and costs

Maintain owner->support, support->multiplicity, coordinate->set of
active support types and totals. Normalize b changed IDs, construct
final multiplicity overlay for <=2b touched types. Old postings are
filtered by final multiplicities in new view; overlay contains only
newly active types. Discover components by coordinate BFS from
departures in old view and arrivals in new view; cache complete
components only. Each coordinate scanned once per component. If final
state has an oversized component, it must contain a newly active type:
removing types cannot enlarge a component, and unchanged topology was
valid. Such a type has an arrival seed. Discovery fails on witnessing
d+1 types, or refuses UNKNOWN on a work cap. Old component size is an
invariant. Splits caused solely by deletion need not discover every
new piece: none can have grown, and no new motif meeting A exists
there unless an arrival seed exists. Count/validate before committing.
Remove extinct types from postings, then insert newly active types,
update owners and totals. No persistent component-ID rebuild.

For COMPLETE: at most b old components, b new components, b moved
pairs, <=d types in each, <=d^2 nonzero cells per pair. Old coordinate
posting length <=d; newly active overlay at a coordinate <=d in a
legal final view. Raw old+overlay scan <=2d, even counting filtered
dead types. Each component has <=dr coordinates. Thus total raw visits
<=3 b d^2 r. For each k enumerate multisets of k cell indices (including
vectors later rejected for capacity, coverage or connectivity), at most

    b * [2*C(d+k-1,k) + C(d^2+k-1,k)]

vector visits, summed over K. On refusal actual work counters are
bounded by explicit budget. A vector touches <=k occupied cells;
coverage/projection/connectivity and binomial products cost additional
polynomial work in fixed k,r, plus exact integer arithmetic and
hash/sort costs. Bound is independent of total owner count for fixed
b,d,r,k, not constant bit complexity or a practical guarantee at d=8.
For example d=8,k=6 gives C(69,6)=119877472 joint candidates per full
64-cell block; hence explicit work caps are essential. Actual cells
are sparse (at most d diagonals and b moves globally); no dense matrix
allocated. Scratch: touched maps O(br), component cache O(b d^2)
key references plus support storage, coordinate scans O(dr), paired
cells O(b d + b), current vector O(k r+k); excludes returned rows,
persistent indices, Python overhead and integer bits. No RSS claim.

Negative controls: mixed {0,1},{1,2} types require coverage of private
coordinates; two of each form a motif missed by separate binomial sums.
A new bridge can merge two legal components into an oversized one.
A move can preserve all IDs of a motif yet change every support; both
projections and off-diagonal cells are necessary. A long component of
many singleton support types, including ordinary sparse graphs with no
duplicates, is outside the present model regardless of small degree.

## Source and novelty boundary

F-IVM (Kara, Nikolic, Olteanu, Zhang, VLDB Journal 2024),
https://doi.org/10.1007/s00778-023-00817-w, uses factorized keys,
payloads and update processing; implementation at
https://github.com/fdbresearch/FIVM generates C++ from SQL and a
variable order. Classical type/twin compression (neighborhood
diversity, https://mathworld.wolfram.com/NeighborhoodDiversity.html)
is relevant, but graph twins alone do not retain private coordinate
coverage. Our direct binomial projection identity and component
locality are scoped classical derivations, not new world results.
No claim of beating F-IVM or transferring its complexity guarantees;
an external same-output query encoding and comparison are open.

## Evidence contract and next steps

Independent literal original-ID oracle and independently rebuilt full
type components; exhaustive three-owner old/new transitions including
illegal targets; 500 seeded batches/retries; mixed motifs, component
split/merge, whole relabel, cyclic cross-time components, both budget
refusals and exact retry, d=1 parent differential, 20,000 owners across
two intersecting types with independent closed-form counts and 2048
isolated background owners. Assert exact index reconstruction and
complete ledger bounds. No-op with zero caps.

Matched legal synthetic count-row replay: two types with six owners
each, two types with 10,000 owners each, four-type chain of three
owners each, and 512 isolated background types. Global comparator
rebuilds the entire owner/type census and component pairs and sums
bounded allocations with independent expanded-list predicate, not
the local anchor subtraction. Explicit Lifetime adapter measured
only on small cases; larger cases unmeasured, not assumed impossible.
Same digest of all setup/update rows; one warmup, three rotated timing
rounds, separate traced allocation run, setup/p50/p95/peak, raw JSON
and local work ledger. Global comparator legal traces only, no domain
refusal cost, no recursive self-capture. No timing gate, no RSS,
external engine or production trace. Exact-head specialist + full
Research/INDEX and independent scientific review required.

Next 02B.3: sparse anchored vector generation (avoid capacity-invalid
and unchanged-only candidates before generation, with priced ledger),
then general local type-neighborhood search when global components
are large but degree/size-k balls are bounded. Compare against
02B.1 fast path and Lifetime count adapter; retain exact refusal and
both-view semantics. Consider GF5 weighted motifs only after
incidence/sign mapping is proved. No Rust/default/merge authorization.
