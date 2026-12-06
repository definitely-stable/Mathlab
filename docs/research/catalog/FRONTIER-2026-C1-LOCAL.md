# Frontier 2026 C1-local — bounded-weight hypercontractivity and exact projection lift

**Status:** RESEARCH_INPUT / CLASSICAL_HYPERCONTRACTIVE_TRANSFER / FIXED_K_ALL_LARGE_SPARSE_SETS_STOP / CHECKSUM_PROJECTION_LIFT / MULTISET_GATE_OPEN. Parent C1 #855 at ac95dab50782ea1a38597dbfa42a0f3f71ad9cc3. All 9 prior A/B1/C1 exact-head workflows succeeded, but independent acceptance remains pending. Related #794, #95, #176. No new ASET exponent, originality claim, external proof reproduction, Lean certification or Rust authorization.

## 1. Provenance and exact theorem

Historical foundation: A. Bonami, *Étude des coefficients de Fourier des fonctions de L^p(G)*, Annales de l'Institut Fourier 20(2), 335–402 (1970), DOI [10.5802/aif.357](https://doi.org/10.5802/aif.357); modern finite-product-space framework: Mossel–O'Donnell–Oleszkiewicz, [Noise stability of functions with low influences: Invariance and optimality](https://annals.math.princeton.edu/2010/171-1/p05), Annals 171(1), 295–341 (2010). Publisher metadata checked; no claim of independently reproducing their complete papers. These are method-level source references, not new canonical LIT IDs; audited parent has no matching title/DOI in its 409 entries. Candidate later bibliography import requires identity dedup, aliases, and catalog gates. Below is a self-contained, deliberately non-optimal GF(5) specialization of classical hypercontractivity, not a novelty claim.

Let f(x)=sum_v c_v zeta^{<v,x>} for x,v in GF(5)^m, with arbitrary complex coefficients; uniform probability measure. Write wt(v) for Hamming weight. Then

    ||f||_4^2 <= sum_v 4^{wt(v)} |c_v|^2.

Proof in one coordinate: write f=a+g with mean g=0, b²=E|g|². The four nonconstant characters are orthonormal, hence |g|<=2b by Cauchy. Expand |a+g|^4, discard the zero linear term and use (Re(a* g))²<=|a|²|g|². This gives
    E|a+g|^4 <= |a|^4+6|a|²b²+4|a| E|g|³+E|g|⁴
               <= |a|⁴+6|a|²b²+8|a|b³+4b⁴
               <= |a|⁴+8|a|²b²+12b⁴
               <= (|a|²+4b²)².
The penultimate step is 8|a|b³<=2|a|²b²+8b⁴. For m variables decompose f=sum_{j=0}^4 f_j(x') zeta^{j x_m}. Apply the one-coordinate bound pointwise in x', then take the L2 norm of |f_0|²+4 sum_{j≠0}|f_j|² and use its triangle inequality. Induct on m, starting with constants (m=0). This proves the claimed weighted Fourier norm inequality for complex coefficients; no assumption on supports being different.

For a finite nonempty distinct set A of maximum weight w, Fourier orthogonality (C1) gives

    E2(A) = ||sum_{a∈A} chi_a||_4^4 <= 16^w |A|²,
    K(A) = |A+A|/|A| >= |A|/16^w,
    E2(A)/|A|³ <= min(1,16^w/|A|).

The doubling lower bound follows from E2(A)|A+A|>=|A|⁴. Thus all growing bounded-weight distinct sets, including arbitrary local subfamilies with coordinate load Delta=n, fail the fixed-K and fixed-positive-normalized-energy input regimes of LIT-403 PFR and the standard BSG route. This strengthens C1; it says nothing about whether an ASET exponent improvement exists, growing-K inverse theory, arbitrary linear maps increasing weight, or useful weighted structure. For GIO w=4 the conservative constant is 65536; for typed weight-2 projections it is 256. Constants are dimension independent, not claimed sharp. Keep the smaller of the two C1/C1-local upper bounds when both apply.

## 2. Projection is not automatically a reduction

Let source IDs i identify distinct original columns v_i and split coordinates into kept I and removed J. Set u_i=pi_I(v_i), z_i=pi_J(v_i). For disjoint k-subsets S,T of IDs (k=2 or 3),

    sum_{i∈S} v_i=sum_{i∈T} v_i
    iff sum_{i∈S} u_i=sum_{i∈T} u_i AND sum_{i∈S} z_i=sum_{i∈T} z_i.

For each projected sum, group k-subsets by removed sum. Count unordered disjoint pairs inside each group (true trades), and between different residual groups (false projected trades). Exact ledger: T_projected=T_original+T_false; the count is of signed partitions, not distinct union sixsets. This holds even if u_i coincide. A projection injective on individual columns need not reflect balanced trades: take four projected distinct weight-2 vectors corresponding to edges (0,1),(2,3),(0,2),(1,3) of a four-cycle and append pairwise disjoint two-coordinate private supports. All coefficients are 1, each original weight=4 and checksum=4. Projecting away private supports produces a 2-vs-2 equality absent in the original. This is an abstract valid-column counterexample, not a claim about a specific GQ instance.

Weighted energy must use actual multiplicities mu(u)=# original IDs with image u. Fourier coefficients are now mu(u), not 1:

    E2(mu)=sum_x (sum_{u+v=x}mu(u)mu(v))²
         <= (sum_u 4^{wt(u)} mu(u)²)²
         <= 16^w (sum_u mu(u)²)².

N=sum mu(u) and M=|supp mu| are different. E2(mu) counts ordered source IDs including repetitions; it is not E2(supp mu), and the set-PFR theorem has not been applied to a weighted multiset. If L=max mu(u), then E2(mu)/N³<=16^w L²/N. High multiplicity may make this bound useless. For coordinate projections with growing M, the distinct image set itself still has K>=M/16^w. The extreme projection to zero gives M=1 and E2(mu)=N⁴, which gives no evidence of real source trades.

## 3. Exact checksum-based lift

Suppose all original columns have the same coordinate sum c in GF(5). Delete any coordinates J. If every removed coordinate except possibly one is constant across the considered source family, then projection reflects all balanced equal-cardinality sum equalities. Proof: the residual difference is zero on the fixed coordinates; its total coordinate sum is zero because the original checksum difference and the retained difference both vanish. The sole remaining coordinate is therefore zero. If J is empty this is tautological. In particular removing one arbitrary coordinate is lossless for balanced relations on the full checksum-4 model. Individual injectivity follows by the same argument with k=1. This is not a reduction for unequal side sizes without accounting for the checksum difference.

For an actual point star p in GIO, all flags have the same typed point support f(p) of size 2. Keeping the entire line alphabet and deleting the point alphabet is injective on this star because the lines and their pair labels are distinct and coefficients are nonzero. BUT balanced relations may be false unless the two removed point coefficient sums also agree. Partition the star by the first of its two nonzero point coefficients (at most four classes, not sixteen). On each class the other removed nonzero coordinate is recovered for balanced sums from checksum=4, and all other removed coordinates are zero. Hence exact reflection of 2-vs-2 and 3-vs-3 on each class, for any dependent coefficient assignment in the 51-pattern palette. The dual line-star result is identical after swapping typed sides. No conclusion across classes; those require residual buckets. The projected distinct weight-2 set in every growing class still fails fixed-K PFR. Small classes are not a nontrivial asymptotic inverse-theory result.

## 4. Decision and next gate

- STOP only the global/local **fixed-K** route on growing bounded-weight distinct sets, and unqualified projected-set-to-source transfer.
- OPEN: dense linear embeddings (weight no longer bounded) with proved reflection, quotient/fibre multiplicities and residual-aware extraction, algebraic constructions and dependent GF(5) palettes. A projection with genuinely growing weight or a weighted method requires separate assumptions and source review.
- Use checksum lift as an exact dimension-reduction primitive for finite signed-trade enumeration; no performance claim until measured.
- Proceed to C2 (balanced supersaturation / source-owner codegrees) after C1-local review, rather than repeatedly trying the disproved fixed-K local strategy. A separately justified weighted/embedding idea may reopen C1.
- Hosted exact-head CI and independent review remain mandatory; no root status or GIO proof changes.

## 5. Evidence

Reference `research/frontier_c1_local.py`, independent `research/test_frontier_c1_local.py`: exact integer weighted energy with multiplicity, partition counts retaining source IDs, fail-closed domains, literal artificial counterexample and genuine W32/W33/Qminus24/dualQminus42/W34 star classes on both sides, dependent and constant checksum-4 coefficients. Exhaustive small projection masks and independent literal signed-relation enumeration; finite tests do not establish the analytic proof for all dimensions. No canonical bibliography change.
