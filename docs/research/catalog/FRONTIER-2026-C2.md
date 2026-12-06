# Frontier 2026 C2 — robust owner hypergraphs, capped extraction and codegree STOP

**Status:** RESEARCH_INPUT / CONDITIONAL_CLASSICAL_TRANSFER / DEGREE_CAP_PROVED_CANDIDATE / HIGHER_CODEGREE_OPEN. Parent C1-local #857 at 3c8e93cc8afd2718944368148f3922bc0665386f. A/B1/C1/C1-local exact-head hosted CI 11/11 SUCCESS; independent acceptance pending. Related #791, #792, #793, #794, #795. No root proof mutation, no new ASET exponent, external theorem reproduction, Lean or Rust authorization. All asymptotic statements refer to existing geometries and fixed admissible f/g, not random labeling.

## 1. Exact source and external method boundary

Main at f42aa108a2f9e15dadebf5c45fa4923cc435742b; #791 closed internally reviewed and merged. The inherited [resilience manuscript](../GIO-001-RESILIENCE.md) and [balanced GQ manuscript](../GIO-003-GENERALIZED-INCIDENCE.md) give the following input: for each fixed balance b (or dyadic W(3,s) with r=s), there exist positive constants rho,delta and r0 such that for every sufficiently large actual geometry and every fixed complete separately pair-injective f,g, after deleting ANY set of at most floor(rho r^4) original flags, there remain at least delta r^6 distinct historical D6 or constructively produced aligned BBo sixsets. D6 and produced BBo are disjoint by source factor multiplicities (D6 has six distinct factors of each type, BBo repeats a factor in each type). Define H on full original flags with the union of those distinct sixsets as edges. A produced witness for a surviving set is also a full witness, hence H[V\Z] contains all witnesses counted in the resilience lower bound. No physical-edge duplication or signed-partition multiplicity is an edge of H.

LIT-366 (Saxton–Thomason), LIT-367 (Balogh–Morris–Samotij), LIT-368 (Campos–Samotij) and LIT-369 are existing canonical citations, not reimports. In particular the BMS author preprint [arXiv:1204.6530](https://arxiv.org/abs/1204.6530), publisher DOI 10.1090/S0894-0347-2014-00816-X, contains a typical degree input Delta_j <= C p^(j-1) e(H)/v(H). We checked that input in the available author-text search excerpt; the complete theorem and its other conditions are NOT certified here. The Saxton–Thomason co-degree function uses average local maximum j-degrees, not just global maxima. No container theorem is invoked as a proof step below. The target p=r^(-2/5) is a natural candidate (six-uniform, simple, average degree Theta(r^2)), not a proven container parameter. Target exponents for j=1..6: 2, 8/5, 6/5, 4/5, 2/5, 0.

## 2. General hybrid saturation lemma (self-contained)

Let H=(V,E) be a finite simple k-uniform hypergraph (k>=2), on named vertices including isolates. Assume e(H[V\Z])>=M for every |Z|<=q, with integers M>=1 and 0<=q<|V|. Choose a nonempty collection of capped orders J subset {1,...,k}, each positive integer b_j. Let F be any inclusion-maximal subfamily satisfying Delta_j(F)<=b_j for j in J, obtained for example by greedy acceptance in a fixed edge order. Let U_j be the family of saturated j-subsets with degree b_j in F. Then |U_j| b_j<=binom(k,j)|F| by incidence counting. Every unselected edge contains some saturated j-subset, since F is maximal.

Split J into disjoint parts A and B. Use vertex deletion for j in A, and any valid original degree upper bound D_j>=Delta_j(H) for j in B. Define

    S = sum_(j in A) j binom(k,j)/b_j,
    R = 1 + sum_(j in B) binom(k,j) max(0,D_j-b_j)/b_j.

Then, with the first term omitted if S=0,

    |F| >= min( ceil((q+1)/S), ceil(M/R) ).

Proof: if |F| S>=q+1 the first term holds. Otherwise Z=union of all U_j for j in A has |Z|<=|F|S<q+1, so |Z|<=q. Every unselected edge avoiding Z contains a saturated set of a B-order. Each such saturated set has at most max(0,D_j-b_j) original incident edges outside F. Count with repetition to bound e(H[V\Z])<=|F|+sum_(j in B)|U_j| max(0,D_j-b_j)<=R|F|. Combine with resilience. S,R are rational and all roundings exact. With A=empty only the second argument is used. No assumption of regularity, independence, GQ or known exact M beyond the input. Greedy maximal is not maximum; no polynomial enumeration of all motifs is promised.

## 3. Degree-1 extraction and robust iid collision consequence

Take k=6, q=floor(rho r^4), M=ceil(delta r^6), A={1}, B=empty, b=ceil(6M/(q+1)). For large r, b=Theta(r^2). The bound gives |F|>=M because 6M/b<=q+1. Truncate F to exactly M edges; all caps survive. Thus there exists a named-source subfamily F of exactly M distinct motifs with Delta_1(F)<=b, uniformly for each legal f/g. All higher degrees are <=b, but this alone does not give the needed decay by j. For every deletion Z, e(F[V\Z])>=M-b|Z|. In particular |Z|<=floor(M/(2b)) preserves >=M/2 motifs, an explicit robust bounded-degree certificate. Isolates remain in the original vertex set.

This sharpens the available **count of distinct realized motifs** in the independent 51-pattern GF5 coefficient model, beyond the disjoint-packing count from #791/#792. Fix F and one legal sign per edge BEFORE coefficients, using the accepted produced-class lower bound p*=5175/51^6. Let X count the distinct edges of F whose chosen sign is realized. Then E X>=p*M. Changing one independent original-flag coefficient changes X by at most d_F(i), irrespective of dependence among overlapping edge events. By the classical bounded-differences inequality (McDiarmid), sum_i d_F(i)^2<=b sum_i d_F(i)=6bM. Thus

    Pr[X < p*M/2] <= exp(-p^2 M/(12b)) = exp(-Omega(r^4)).

This gives at least Omega(r^6) **distinct** realized chosen-sign sixsets with high probability. No independence of overlapping motifs assumed, no exp(-Omega(r^6)) claim, no dependent coefficient conclusion. Hitting every realized witness still requires at least X/b=Omega(r^4) source deletions, not Omega(r^6) deletions. The bounded-differences inequality is standard external input, not a new formal proof; the displayed application and exact rational exponent are derived here. Finite tests verify sensitivity and arithmetic, not the distributional limit. The earlier disjoint packing theorem remains valid and has a better p dependence in its own tail.

## 4. Explicit NO-GO: resilience plus degree balance cannot imply small higher codegrees

For integer r>=2, let m=r^4, L=r^2. Construct m disjoint 2-vertex blocks C_i and m disjoint 4-vertex blocks P_i, all 6m vertices distinct. Include exactly C_i union P_(i+j mod m) for 0<=i<m, 0<=j<L. Then N=6m=Theta(r^4), e=mL=r^6, every vertex has degree L. Deleting any q vertices loses <=qL edges, so |Z|<=floor(m/2) leaves >=r^6/2. There is even a perfect matching using j=0. Nevertheless every nonempty subfamily F has

    Delta_2(F) >= ceil(|F|/m),

since its edges contain one of the m fixed C_i pairs. Thus any Omega(r^6) subfamily has Delta_2=Omega(r^2), incompatible with Delta_2=O(p r^2) for p=o(1). Stronger: every nonisolated vertex has a fixed other vertex in the same block belonging to ALL incident edges; hence its maximum local 2-degree equals its degree. For every nonempty F, the standard unweighted Saxton–Thomason local numerator sum_v d^(2)(v) equals 6|F|; its normalized order-2 coefficient before convention-dependent positive prefactors is 1/p, also obstructing a small co-degree function at p=o(1). This is an abstract 6-uniform counterexample, NOT a valid GQ construction, NOT a counterexample to the source theorem, and NOT an impossibility of all container algorithms. It proves that the known resilience and bounded degree alone cannot establish the target small-p hypotheses. A quotient merging the fixed blocks changes the vertex/deletion model and is not allowed as an automatic transfer.

## 5. Geometry-specific conditional role envelopes (starting point for C2-next)

For actual available named flags C, the literal simple physical graph has two edges per owner; maximum physical vertex degree d>=1. Every actual D6 in C maps to its unique proper physical C6 with six distinct owners. For a fixed j-set of owners (1<=j<=5), inject them into j distinct cycle positions in at most (6)_j ways, choose one of two real edges and orientation for each (at most 4^j). The remaining 6-j cycle edges split into g>=1 nonempty runs with endpoints already fixed. A run of length ell admits at most d^(ell-1) completions, since its last vertex is fixed and the physical graph is simple. Ignore all other restrictions for an upper bound. Therefore

    Delta_j(D6_C) <= (6)_j 4^j d^(5-j), j=1..5;
    Delta_6(D6_C)<=1.

The bound is crude; e.g. for d=O(r) it gives O(r^4), O(r^3), O(r^2), O(r), O(1), so only the last orders improve on the common degree cap. No such d=O(r) is asserted in HEAVY or in the full graph.

For produced BBo with its three **residual** physical path owners in C (all six original flags surviving, anchors may be outside C), fix j residual owners for 1<=j<=3. At most (3)_j 4^j choices of positions/edge/orientation, and at most d^(3-j) ways to fill remaining path edges by extending from already fixed edges, ignoring endpoint constraints as needed. An oriented proper path determines its projected endpoints and hence the three original anchors uniquely, by the true full GQ projection. Therefore

    Delta_j^res(BBo_prod(A;C)) <= (3)_j 4^j d^(3-j), j=1..3.

This is NOT total BBo codegree: constraints may involve anchors, which do not need to be physical edges of the residual path. The exact source inverse recovers residual owners and anchors, so finite codegree tables must separate these roles. For j>=4 there cannot be an all-residual j-set; no total bound is inferred. Next task C2-next: establish role-mixed anchor/residual bounds with actual incidence and unique projection, and a compatible extraction (possibly hybrid lemma) for both HEAVY and LOW. Only after that evaluate container criteria and conflict-free matching. In parallel one can seek a direct source-model method avoiding the maximum-codegree bottleneck.

## 6. Implementation and acceptance

- `research/frontier_c2_codegrees.py`: generic strict simple-uniform named hypergraph validator, exact codegrees, deterministic cap extraction, exact hybrid bound, robust degree cap plan and iid tail ledger, regular paired-block counterexample, role-specific conditional bounds, actual source fixture census.
- `research/test_frontier_c2_codegrees.py`: independent literal cap/maximality and robustness checks on all 1024 simple 3-graphs of 5 vertices; exact synthetic obstruction; sensitivity enumeration on a small independent-bit toy (not GF5 source proof); independent source-first vs physical-first D6/BBo fixture comparison and role ledger W32 (both lex/correlated) plus bounded W34 original subset. No exhaustive large-order census. Test code verifies integer arithmetic, not the analytic premises or external theorem.
- All source provenance fixed; no canonical catalog edits, no main/GIO proof stack changes. Hosted exact-head Research/INDEX and independent review required; no acceptance before parents.
