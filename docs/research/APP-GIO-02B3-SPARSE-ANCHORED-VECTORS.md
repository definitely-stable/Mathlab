# APP-GIO-02B.3 — sparse anchored bounded vectors

Status: DERIVED_CLASSICAL / SAME_COUNT_OUTPUT / RESEARCH_COMPARATOR /
NO_NOVELTY / NO_DEFAULT_PROMOTION / NO_RUST_GO.
Strict child of #922 at b438e43dee0125f94bb3f9c794d64e49db774d0f.
All three exact-head workflows SUCCESS: Research 48955325149 (5/5),
INDEX 48955325141, specialist 48955325263. Parent chain remains draft.
No changes to main, GIO/C3, public 02B.2 defaults or its tests.

## 1. Bottleneck and alternatives

02B.2 enumerates all weak compositions of k over p nonzero cells by
combinations_with_replacement, then rejects capacity violations and
zero anchor weight. It visits C(p+k-1,k) vectors per block. The joint
block may have d^2 cells; in a batch with few moves most cells are
unchanged and some have capacity one. Prior four-type trace had p95
regression vs global census, so reducing candidates is worth measuring.
A global component size relaxation is deliberately deferred: mixing
domain changes with enumeration optimization confounds the comparison.

Options considered: dense bounded-composition DP (counts allocations,
not the structural predicate); Gray-code generation (good incremental
weight/coverage updates but more intricate cap and zero handling);
memoization of projected predicates (retained space and cache invalidation);
canonical sparse positive composition with suffix capacity. Choose last
as minimal proof-preserving change. Bounded multiset combinations are
classical (Frank Ruskey, Combinatorial Generation, section 5.7).
F-IVM (Kara, Nikolic, Olteanu, Zhang, VLDB Journal 2024,
https://doi.org/10.1007/s00778-023-00817-w) establishes factorized
aggregate maintenance; Olteanu PODS 2024 overview
https://arxiv.org/abs/2404.17679 covers fine-grained IVM. No claim that
this strategy is new or beats an external IVM engine.

## 2. Positive-anchor equivalence and canonical generation

For each block from 02B.2 use cells (g_i,h_i,n_i,u_i), n_i total
capacity, u_i unchanged capacity, 0<=u_i<=n_i. Filter zero-capacity
cells. Call i active iff n_i>u_i. For a feasible vector z with
sum z_i=k and 0<=z_i<=n_i, its anchored identity multiplicity is

    A(z) = product_i C(n_i,z_i) - product_i C(u_i,z_i).

For z_i>0 and n_i>u_i, C(n_i,z_i)>C(u_i,z_i) by strict
monotonicity (including z_i>u_i, when the second term is zero).
All total factors are positive; unchanged factors are nonnegative
and <= total factors. Thus A(z)>0 iff an occupied active cell exists.
This includes partially changed one-view cells (u_i>0): do not
multiply by the number of possible anchor IDs. Count all identities
once via A(z), not by selecting one concrete changed owner.

Stable partition active cells before inactive cells. Every eligible
vector has unique least occupied active index a, hence unique least
occupied index. Iterate only a among active indices, then pick
positive counts at strictly increasing indices. At index i with
remaining sum L choose x between max(1,L-S[i+1]) and min(n_i,L),
where S[i] is total suffix capacity. If S[i]<L no later index can
complete the allocation. This skips zero entries without branching
on them and excludes infeasible prefixes. Every chosen prefix has
at least one feasible completion (sum of intervals 0..n_j is an
integer interval). By induction on occupied indices, each feasible
positive-anchor vector is visited exactly once and every generated
leaf is such a vector. Structural predicates remain unchanged:
old connectivity/coverage and, for common blocks, BOTH projected
predicates. Precompute C(n_i,x), C(u_i,x) for x<=min(n_i,kmax)
and propagate products along DFS; no division. No self-capturing
recursive function. Old/new component discovery, sparse pair cells,
normalization and commit are shared with 02B.2 via three private
strategy hooks. Default ComponentCountDelta keeps the original
function, work schema and caps.

## 3. Resource ledger

For a block with p positive-capacity cells and k requested, leaves
L_k = [t^k](prod_i sum_{j=0}^{n_i} t^j -
                prod_{i inactive} sum_{j=0}^{n_i} t^j).
This counts vectors, NOT owner identities. Truncation at k is allowed.
Consequently 0<=L_k<=C(p+k-1,k). If only one active cell has n=1
and all other capacities >=k, L_k=C(p+k-3,k-1) for p>=2.
If all p cells have capacity one, one active, L_k=C(p-1,k-1).
Test p=12,k=6: 462 leaves vs C(17,6)=12376 parent candidates.
If all cells are active and capacities >=k, no leaf reduction.
That case is a real negative control for branching overhead.

Every visited positive-count branch extends to a leaf, depth <=k.
Thus B<=sum_k k L_k charged branch choices (including anchors).
For input list length q, charged cell inspections <=q+p+
p*(|K|+B): one input pass, one suffix/table pass, at most p
indices per root scan and each branch continuation. Coefficient
calls <=2p*kmax (skip zero unchanged factors and reuse equal
capacities). These are bounds on COMPLETE; on refusal each
counter is <= its cap. Projections, products, arithmetic bit
complexity, coordinate intersections, temporary container operations
and input/commit costs still matter; ledger not wall time.
Extra per-block scratch O(p*kmax+k*r+k) entries plus parent
component/pair scratch, excluding integer bits/allocator overhead.
DFS chosen stack depth <=k, no materialized vector set.

New SparseBudget includes postings, vectors, branches, cells and
coefficients. The vector cap now counts eligible leaves, not
parent's raw multisets; not a same-unit cap comparison. Compare
completed output and raw-vector numbers, not equality of refused
results. Additional counters cover explicitly priced work rather
than claiming all CPU costs are bounded by vectors. UNKNOWN on
any exhausted cap with no rows or mutation. OUT_OF_MODEL retains
same witnessed final oversize semantics, unless a budget refuses
first. Fixed rank/edit/size/type domain unchanged. No RSS, crash,
concurrency or adversarial hash guarantees.

## 4. Acceptance and measured comparison

Independent Cartesian capacity oracle for all 6^4=1296 four-cell
capacity/unchanged patterns, both projected predicates evaluated by
expanded type lists, direct positive-anchor analytic controls; exhaustive
three-owner transactions, 400 mixed updates/retries, complete state
and postings equivalence, old/new relabel, all five budget refusals and
exact retry, 20,000-owner overlap and isolated background. All
predecessor tests remain enabled. New work type extends old work type.

Re-download original artifact 16608926658: 65606 bytes, SHA256
53c5c2890292f965d29029a40b321cb0ab32e88d2413e5fe9630144782a865bb,
CRC PASS, JSON SHA256
dfff00882a053be13c3669e1b2a44ac7b8d63973df633ba2147de3deb4c70e3f.
Freeze four output sequence hashes and parent update-ledger hashes.
Replay identical four traces and add stress: 4 connected types with
4 owners per type; retained IDs span all 16 old/new cells (12 moved,
4 unchanged), four transpose/restore updates. For new trace use
independent global census count-row digest. All setup/update steps
compare rows and postings and assert leaf/branch bounds. One warmup,
three rotated timing rounds, separate whole-trace tracemalloc run,
p50/p95, setup, raw ledgers and exact digest. Sparse cap differences
are explicit. No large external engine, timing gate, real traffic
or RSS claim; report every regression.

Next: if qualified, APP-GIO-02B.4 replace whole-component discovery
by bounded local type neighborhoods. Need a paired old/new anchor
proof, not just radius argument for one view; preserve exact churn
and bounded work. Consider adaptive 02B.1/02B.2/02B.3 selection
only after measuring dispatch cost and domain checks. Weighted GF5
predicates later need explicit sign/identity mapping. No default
promotion, merge or scientific acceptance authorized here.
