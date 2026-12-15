# APP-GIO-02C.2e.5b — shared residual skeletons K6

Status: RESEARCH_LOCAL_CAPACITY_DELTA / NO_IDENTITY_CHURN /
NO_DEFAULT_PROMOTION / NO_RUST_GO. Strict child of #957
1a01e249073a651462f06044aa44bba697bdd9bc. All four parent workflows
SUCCESS: 49361544669, 49361544754, 49361544707, 49361544753.
Original ZIP 16793214600 verified: 113603 bytes, CRC PASS,
SHA256 724983446840782ffd9b263b859920ebebb29cbb6e86a0569e3b7eea7fe96b68,
member SHA256 81c30f173b109f5138c3c742ec04f0b1da5b6182bb5da3a33e80fa0f3ff3904d.
Parent plan hash 42ee277c1b589a3aad8cf7971003124dba9bf2306a76ab62eef39d499d5bd18f.
No predecessor changes, no merge.

## Scope and theorem

Exactly rank two K6, single support capacity assignment, exact
26-component signed before/after/delta vectors. No owner IDs, batch
churn, signed GF5, external comparator, Rust or product claim.
The 61 original weighted root plans are partitioned by unweighted
residual topology with the unordered root endpoints distinguished.
Canonicalize by both root endpoint orders and all permutations of
remaining vertices. Minimize edge tuple first and residual
multiplicity vector second. Relabeling is a bijection of oriented
injective embeddings; retain the original plan index, its root
multiplicity, pattern slot and setwise stabilizer.

31 groups: 20 singletons, 2 groups of size 2, 5 of size 3,
one each of size 4,5,6,7. No identical weighted residual rooted types
across distinct orbits because the missing root multiplicity is
6 minus residual total. A shared skeleton traversal does not merge
weighted numerators or symmetry quotients. For each original plan i,
Q_i = sum_phi product_f C(capacity(phi(f)),a_i,f).
Add (C(n_new,a_i,root)-C(n_old,a_i,root))*Q_i/t_i to that
plan's original type slot. Divide exactly by its own stabilizer t_i.
Both root orientations, a global used-coordinate set, and all
required nonroot edges checked once. Root-support deletion bridges
remain complete because both endpoints are prebound.

Compile a shared fixed order by most bound neighbors then lowest
canonical label. Each accepted prefix has a nonempty set of
feasible monomials. For each newly checked edge position p with
capacity n, intersect that set with {i:a_i,p<=n}. At a full
embedding each surviving monomial contributes its own binomial
product; cache equal (position,multiplicity) coefficients within
this embedding. All positive candidates and only valid candidates
are enumerated, each once in its numerator. A single active
monomial uses original evaluator, zero active skips. Root structural
certificates and degree-fit checks from #957 retained.

## Tuple vs bitmask identity

For each group (size <=7) and residual edge position p, precompute
mask A[p,c] for c=0..6, bit i iff a_i,p<=c.
All required multiplicities <=6, hence clipping capacity to 6 is
exact ONLY for feasibility. Actual capacity remains intact for
binomial weights. At each check B <- B & A[p,min(n,6)].
Induction on checked edges gives identical feasible sets as tuple
filtering. Iterate set bits in increasing index order at leaf.
With same anchor strategy, tuple and mask versions must have
identical full seven-event ledgers (including refusal prefix),
signed rows, and final state. No arithmetic truncation, no
approximation, no assumed timing improvement.

First vs smallest: same fixed shared binding order, choose driving
constraint either first or minimum posting size (ties abstract
vertex). Accepted prefix sets identical; each minimum posting is
no larger. On COMPLETE, raw probes nonincrease; plans,
orientations, bindings, embeddings equal. Failed constraint order
can change lookups; grouped vs independent plans have different
binding and embedding event units and no componentwise guarantee.

## Budget and integration contract

Reuse RootBudget and exact single-assign commit; defaults
61 plans/122 orientations, 1e6 probes/bindings/embeddings,
2e6 lookups/coefficients. All named events checked before increment.
Two degree bounds priced as lookups. Each original plan examined
priced, root binomial cache per root multiplicity. Shared bindings
and embeddings count skeleton traversal events, not original
weighted monomial visits; mask operations and at most seven
monomial weight products per embedding are fixed-size unpriced
bookkeeping. No time, memory, hash or bigint bit-cost guarantee.
No global graph scan. Scratch depth <=4, fixed group metadata,
per-embedding coefficient cache. All refusal gates before commit,
UNKNOWN returns no vectors, unchanged raw state. No cap defaults
changed and no fallback after refusal. Ordinary single-writer
in-memory commit, not crash/concurrency safety.

Pure grouped_delta receives capacity lookup and neighbor posting
superset plus safe nonroot degree upper bounds. Exact live index
is the current public caller. For future staged overlay, every
live support must appear in postings, capacities nonnegative,
stale entries rejected by their capacity; safe bounds may be
loose but never exclude live neighbors. Test extinct and unborn
entries now, without claiming batch integration. Kernel accumulates
into caller-owned scratch delta; discard it after any refusal.

## Qualification

Eight methods: frozen first/smallest/gated, gated-smallest,
grouped tuple first/smallest, grouped mask first/smallest.
11 frozen #957 traces with entire reference and original three
method ledgers hashed from original ZIP. New weighted K4 case
with capacities 6/7 to exercise many simultaneous monomials.
All 26 patterns and every support insertion/decrement/reinsert,
100 seeded weighted assignments, literal original-ID oracle for
small motifs, static and rooted #944 oracle, all 61 weighted
isomorphisms, 31 group masks and constraints, bigint capacity
and labels, all seven live caps at zero and complete-1 with exact
retry, invalid input, zero-budget no-op, 2048 unrelated supports,
skewed anchor and staged superset. Four timing repetitions with
two opposite starting orders and their reversals, separate
traced Python allocation runs; full raw samples, p50/p95/p99/max.
Stop after UNKNOWN, record NOT_ATTEMPTED, do not time incomplete
traces. Exact-head full APP-GIO regression and independent
original artifact audit required. No RSS or real-stream claim.

Next 02C.2e.5c: staged exact K6 identity-aware churn, reuse local
pure kernel and #947 completion families, O/N zero certificate,
population strata, shared caps, literal and generic K6 comparison.
Keep grouping strategies as research controls; do not promote
universally based on one synthetic runner. J6 margin DP follows
separately. Scientific acceptance and signed GF5 remain gated.
