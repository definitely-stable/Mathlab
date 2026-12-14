# APP-GIO-02C.2e.4a — K5 structural gates and margin factorization

Status: RESEARCH_EXACT_RANK2_K5 / NO_DEFAULT_PROMOTION / NO_RUST_GO.
Strict child of #950 a5c8ea1e93a9f1f1ff99d6efc5c5227f046bdcdf.
Parent 49150024926, 49150024767, 49150024898 all SUCCESS, Research 5/5.
Original ZIP 16691591585: 56232 bytes, CRC PASS,
SHA256 fbc2af6de4d672185cbbfb08ff7e5d52c98b4d35fedaa2b55ae5d8230950d4b8;
JSON SHA256 4ae67c8a7fd6703efee934b74090b00ac131fa8c1b6b95a8b4ddfc3d141fb789.
Nine frozen traces and complete three-method ledgers hashed from this
original artifact. No change of public contract, index, caps, commit or
baseline algorithms; only two private kernel hooks added to #950.

## Motivation
#950 first-anchor K5 slower than Generic on all eight complete common
traces, 1.63–7.09x. Negative star completes but expensive root joins;
positive 25-cell common prefix enumeration has high negative search.
Do not blindly transfer K4 or claim an asymptotic improvement.

## Root certificates
Let B_u,B_v be sizes of raw base+born neighbor postings excluding the
opposite endpoint. They upper-bound live nonroot distinct neighbor
counts, since all live edges present and stale entries allowed.
Two zero bounds imply only the identical-support pattern:
D=C(n',5)-C(n,5). If max(n,n')=1 and either bound zero, every motif
containing e would have a singleton endpoint, so D=0. No scan.
For a root plan with multiplicity a, necessary a<=max(n,n'), and
its nonroot required distinct degree pair (d_r,d_s) must fit (B_u,B_v)
in at least one orientation. Otherwise numerator is zero. Stale
entries only cause missed pruning, never false rejection.
One root capacity difference per feasible multiplicity; preserve
both orientations when a plan survives. The gate-only control uses
original first-anchor evaluator.

## Shared residual skeletons
Exact weighted rooted residual duplicates cannot arise among the
distinct root orbits: the missing root multiplicity is 5 minus the
sum of residual multiplicities, so reinserting that root reconstructs
a weighted rooted type. Canonicalization of unweighted residuals with
the unordered root endpoint pair fixed, however, groups 18 plans into
12 classes: nine singleton classes and classes of sizes 2,3,4.
For each class relabel to canonical vertex indices, choose a fixed
connected join order starting with both root endpoints, retain each
original weight vector a and setwise stabilizer t_a.
For each injective oriented residual embedding phi, evaluate all
still feasible monomials W_a(phi)=product_f C(n_phi(f),a_f).
One shared topology traversal checks capacities once per required
support at each step, prunes a monomial if a capacity insufficient,
and shares identical binomial terms at a leaf. Let Q_a be the sum of
W_a over these embeddings; the derivative is sum_a D_a Q_a/t_a,
NOT a common stabilizer quotient or a single shared weight.
Root endpoints prebound even if residual disconnected. A monomial
survives precisely when all required capacities hold; every valid
embedding appears once in its numerator under the fixed order.
The canonical relabeling is a bijection of rooted assignments, hence
same numerator/stabilizer as #948. Grouped traversal may visit more
partial assignments than some individual plan; no monotonicity of
work or timings asserted. When only one active monomial remains in
a group, execute original evaluator.

## All-move common factorization (J5)
For off-diagonal capacities M_gh, a 5-ID all-move motif determines a
nonnegative integer matrix X with sum X=5 and X_gh<=M_gh. Its old
and new support multiplicities are row and column margins. Both
must satisfy the connected leafless predicate. Weight
product_gh C(M_gh,X_gh) counts actual unordered ID selections.
For each feasible old margin r, let
 P_g,r_g(z) = sum_(sum_h x_h=r_g) product_h C(M_gh,x_h) z^x.
Then J5 = sum_valid_r sum_valid_c [z^c] product_g P_g,r_g(z).
Row polynomials enumerate each allocation once; sparse convolution
sums distinct allocations with the same column exponents. The
coefficient counts all matrices with those margins exactly once.
No factorial division, no assumption all cells nonzero/unit.
Compute both feasible marginal domains by finite multiset enumeration,
then DP per old margin. Cache row polynomials by row/quota only within
the call. Final column exponents must be valid in new projection.
J1..J4 unchanged. Root zero and population certificates unchanged.
Experimental dispatch: only if J5 enabled, at least 12 move cells,
and each projection has <=6 distinct support types. Otherwise use
original completion kernel. This is a fixed bounded research policy,
not an optimized crossover or guarantee on all dense inputs.
At most C(10,5)=252 margins/exponent vectors per projection for
total degree 5 on 6 coordinates; intermediate degrees <=5 have at
most 252 states each. Row cache <=6*5 distinct nonzero quotas,
each <=252 entries. Product states/candidates explicitly charged.
No global diagonal enumeration, no stored owner lists in J5.

## Budget and ablation
Reuse 13 K5Budget fields and shared batch tick; baseline full ledgers
identical. Two root degree bound queries charged as lookups; direct
binomial work charged coefficients. plans count examined original
plans (zero on direct certificate), grouped orientations/bindings/
embeddings count shared traversal events, not original monomials.
DP prefixes count margin candidates, completions count qualifying
predicate checks, candidates count row allocation attempts,
convolution products and final coefficient lookups, terms count
positive accepted aggregated coefficients. All comb calls charged.
These are different named units from literal prefix/last-cell events:
compare event counts descriptively, not equal-resource or strict
componentwise dominance. No cap defaults changed, no hidden fallback
after refusal. Necessary gates and computations precede commit.
All caps retain atomic UNKNOWN, exact retry; memory bounded as above
not a byte cap. Input normalization and fixed-size compilation unpriced.

Seven variants: parent first, smallest, generic; gated (root gates),
grouped (gates + shared skeletons), margin (only J5 DP), factorized
(both grouped and margin). Preserve exact rows, final snapshots,
complete frozen parent evidence including refusal and original work.
Three rotated timing runs, separate traced Python peaks, same nine
cases. No timing incomplete traces. Root and common effects isolated
by controls, no new external comparator/RSS/real stream evidence.

Tests: 4096 small transitions, 400 mixed seeded updates, independent
isomorphisms of all 18 plans, literal original-ID rows, 50 sparse
weighted contingency matrices against full census, large synthetic
capacity, positive 16/25 cells, mixed J1..J5, stale overlay, negative
star zero root search, all live caps and margin-specific refusal/retry.
Full APP-GIO regression and independent artifact audit required.

Next: if verified, stop arbitrary K5 tuning; select K6 scope using
measured results. No default promotion or Rust until representative
workloads, external equivalent comparator and scientific review.
