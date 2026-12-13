# APP-GIO-02C.2e.2 — exact completion families and two-view prefix certificates

Status: RESEARCH_COMPLETION / EXACT_BOUNDED_REFERENCE /
NO_DYNAMIC_PROMOTION / NO_SOTA / NO_RUST_GO.
Strict child of #944 e0d1822c81da3e2822950dfde05526e99e3a830d.
All three exact-head parent workflows SUCCESS: catalog 49133972460,
INDEX 49133972377, Research 49133972457 (5/5 jobs).
Original ZIP 16684672110 reverified: 3765 bytes, SHA256
f01c35ea1339ef27b2634b3d599d785210b330e5c69bc921980e61b48649a932,
CRC PASS, member SHA256
e3d86695bc7eec4e79e352285938330f5a4188302d17db770d78c8187f1b3566.
Canonical catalog SHA256
c64f3e1b67bbec4652b0867ce519a5d5a8454221f69bcc6dc86064f5eded86ed.
No predecessor changes, no merge.

## Domain

Exact rank two, loopless support occurrences, repeated supports allowed,
arbitrary nonnegative integer vertex labels. The motif predicate is
nonempty connected multigraph with every used vertex of degree >=2.
Executable prefix domain <=6 occurrences, final K=2..6, no signed
GF(5) predicate. Profile can be computed without ambient graph.

## Exact minimum unrestricted augmentation theorem

For a nonempty partial multigraph P, let c be its number of connected
components, L_i the number of degree-one vertices in component i,
and L their total. At c=1, r_min=ceil(L/2): every new edge covers
at most two leaves, and pair distinct leaves, connecting an odd
remaining leaf to any other existing vertex. A nonempty component
has at least two vertices. If L=0, no additions needed.

For c>=2, define q_i=max(1,L_i), Q=sum_i q_i. Then

    r_min = max(c-1, ceil(Q/2)).

Necessity: connecting c original components takes at least c-1 edges
even if new vertices are allowed. Every component must receive at
least one new incidence; each original leaf requires one incidence.
Each added edge supplies at most two such incidences.

Sufficiency using only existing vertices:
Choose a tree on the c components with positive degree sequence d_i,
sum d_i=2(c-1). If Q>=2(c-1), choose d_i<=q_i. Such a sequence exists
because sum min(q_i,c-1)>=2(c-1): if any q_i>c-1, its truncated
contribution and the other c-1 positive entries already suffice;
otherwise no truncation. Allocate degrees starting at one. If
Q<2(c-1), choose d_i>=q_i with d_i<=c-1 (all q_i<=c-1 in this case),
adding degrees until the tree sum is reached. Every positive sequence
with sum 2(c-1) is a tree degree sequence (Pruefer construction).
Realize its edges between original components, using distinct leaf
endpoints at a component before repeating any vertex.
In the first case exactly Q-2(c-1) leaves remain uncovered, since a
leafless component uses exactly one incidence; pair those leaves,
with an odd one connected to another existing vertex. In the second
case all leaves are covered. Total additions are exactly r_min.
Parallel support occurrences allowed, no loops. Once valid, any
extra copy of an existing edge preserves validity. Empty partial
needs exactly two parallel edges, possibly with new vertices.

This is exact for unrestricted augmentation, not sufficient when
available supports, capacities or cross-view identity constraints
are prescribed. Prefix with r remaining slots impossible if r_min>r.

## Last-support family and sharp upper bound

For nonempty partial P of k-1 edges, any last edge must have both
endpoints among existing vertices (new vertex would have degree one),
cover every leaf, and if c=2 cross components. For c>2 impossible.
For c=1 with v vertices, family cardinality:
L=0 -> C(v,2); L=1 -> v-1; L=2 -> 1; L>2 -> 0.
For c=2 with component sizes v1,v2:
no leaves -> v1*v2; one leaf in first component -> v2 (vice versa);
one leaf in each -> 1; two leaves in same or >2 leaves -> 0.
This exhausts conditions, hence executable completion returns all
and only valid supports. No global adjacency search.
For k>=3, if L=0 then v<=k-1, if L=1 then 2v-1<=2(k-1)
implies v<=k-1. Thus |F_k|<=C(k-1,2) (two leaves at most one).
Sharp for a (k-1)-cycle when k>=4, doubled support at k=3.
K2 separately one completion. K5 max 6, K6 max 10.

Independent incidence identity: on fixed used label set of n
vertices, sum over all (k-1)-prefix multisets of |F_k| equals
sum over all valid labeled k-multigraphs of distinct support count.
Deleting one occurrence of any distinct support leaves all vertices
present (original degree>=2). Its inverse is unique prefix/last
support, even for repeated edges. This provides a cross-check
against #944 catalog via labeled_count times support count, not k
times labeled_count.

## Two-view extension

For paired prefixes old,new, exact last-cell families:
diagonal = {(g,g):g in F_old intersect F_new};
moved = {(g,h):g in F_old,h in F_new,g!=h}.
Counts before capacity/order filtering: intersection cardinality and
product cardinality minus intersection. For K5 at most 36 moved
candidates, K6 at most 100. Actual available cells must still be
checked; no identity preservation inferred from coordinate equality.

Let m remaining moves and d remaining diagonal slots, old and new
leaf sets A,B. Each move provides at most two leaf-covering endpoints
in each view; diagonal endpoints must cover at least
x=max(0,|A|-2m) old leaves and y=max(0,|B|-2m) new leaves.
Their union requires at least max(x,y,x+y-|A intersect B|)
distinct vertices, while d diagonals supply at most 2d endpoints.
Necessary joint condition:

    max(x,y,x+y-|A intersect B|) <= 2d.

Also both exact unrestricted minimum augmentations must be <=m+d.
These conditions are necessary, NOT sufficient; connectivity across
both views and finite capacities can prevent completion. Last-cell
family remains exact. Example old/new length-four paths on disjoint
coordinate sets: each admits one last edge, but one diagonal cannot
cover their four distinct leaves, so the joint certificate rejects.

K4's one-move closed triangle formula does NOT generalize to K5:
two unchanged doubled disjoint supports (0,1),(2,3) can be joined
by a moved bridge (0,2)->(1,3), which is a disjoint move preserving
the five-ID motif. If one unchanged support has multiplicity three
the same construction preserves K6. A leafless motive can have a
bridge. Test exact identity weights, not just net counts.

## Bounded common-strata reference

Input contingency capacities cells[(old,new)] for retained IDs,
diagonal cells unchanged, off-diagonal moved. At most 16 nonempty
cells, K=2..6, exact integer capacities, no input owner's enumeration.
Count J_j for exactly j moved owners (1..k), excluding unaffected J0.
Skip population-infeasible strata j>sum moved or k-j>sum diagonal.
Canonical ordering: all moved cells first then all diagonal cells;
within each category nondecreasing. Enumerate first k-1 cells with
replacement, but require prefix capacities. Use exact last-cell
family for remaining category, require it >= previous in category
and positive available capacity. Each multiset has unique canonical
prefix and last cell. Weight product over cells C(capacity,usage)
counts unordered original IDs. Both views qualified by completion.
No division by factorial or posthoc dedup. Repeated cells and
arbitrary integer capacities handled.

Three modes: none (no prefix structural certificates), view (minimum
unrestricted augmentation in each view), joint (also joint leaf
endpoint bound). All share population, capacity, completion and
canonical order gates. Counters prefix visits, capacity rejections,
profile checks, view/joint rejects, completion queries, candidate
cells, positive weighted terms. Optional gates may reduce search
events but cost profile computation; no universal timing claim.
This is a bounded pure reference, not a local dynamic backend,
persistent state, atomic budget or production implementation.
An eventual local engine must integrate O,N phase counts, zero
certificate, unchanged overlays, and independent budget/atomic tests.

## Qualification

All 15,503 nonempty partial multisets of length 1..5 on six vertices
against independent degree/union-find oracle and candidate edges
on seven vertices (including new-coordinate control).
Compare K3/K4 previous completion formulas. Independently exhaustive
minimum augmentation on five vertices, lengths 1..4 (1000 prefixes),
plus disconnected/high-deficit cases; paired random completion
families, positive-prefix no-false-rejection checks for every prefix
of valid catalog pairs, literal owner-ID strata on eight fixtures
and 120 random cell tables. Large synthetic billion-capacity case
checked by binomial formula, not instantiated IDs. All modes
same counts/positive terms; prefix/query/candidate nonincrease.
Portable JSON receipt: 15 exact-used-domain census rows, size and
minimum histograms, profile histograms, incidence identity against
frozen parent catalog, eight fixtures x five sizes x three modes.
No timings, RSS, dynamic availability, external weighted comparison,
GF(5) equivalence or scientific novelty claim.
Next 02C.2e.3: compile K5 rooted plans from 18 edge orbits, local
neighbor joins with explicit caps, one-view derivatives and
independent reference. Keep K6 and full dynamic churn gated.
