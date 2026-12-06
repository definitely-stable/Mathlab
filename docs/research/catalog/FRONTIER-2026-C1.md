# Frontier 2026 C1 — exact additive-energy interface and sparse-support PFR gate

**Status:** RESEARCH_INPUT / DERIVED_CLASSICAL_IDENTITIES / GLOBAL_FIXED_K_ROUTE_STOP / LOCAL_ROUTE_OPEN. Parent B PR #854 at 8f8a693ec27a6dda8bdd7244d1bed225cd8992cb; acceptance pending. Related #794, #95, #176. No new ASET exponent, external proof reproduction, Lean certification or priority claim. Do not treat this as part of the accepted GIO proof.

## 1. Primary theorem and transfer boundary

LIT-403, Gowers–Green–Manners–Tao, [arXiv:2404.02244v2, Theorem 1.1](https://arxiv.org/html/2404.02244v2), DOI 10.5802/afst.1839. The pinned author HTML theorem was inspected (not its complete proof). For an abelian group of torsion t>=2 and finite nonempty A with |A+A|<=K|A|, there is a subgroup H of size at most |A| whose cosets cover A using at most (2K)^{O(t^3)} cosets; the source also locates H inside lA-lA with l bounded in terms of t and log K. In GF(5)^m, t=5, and H is an F5-linear subspace. Ambient m is not torsion. This is a cited external theorem, not an independently reproduced result.

The classical BSG route needs normalized **full** energy E2(A)/|A|^3 bounded below by a positive constant for a fixed-parameter conclusion about a positive-fraction subset of bounded doubling; the sumset form follows from BSG difference-set and Ruzsa calculus. See e.g. [Gowers 1998, original polynomial-bound paper](https://doi.org/10.1007/s000390050065). We do not import a new BSG theorem, select constants or use this as a premise. High raw counts of selected signed trades do not certify its hypothesis. The other direction E2>=|A|^4/|A+A| is Cauchy–Schwarz, not a converse.

## 2. Exact definitions and multiplicities

Let A be a nonempty finite **set of distinct** columns in GF(5)^m, n=|A|; no duplicate source values are silently deduplicated. For k=2,3 define R_k(x) as the number of ordered k-tuples (repetitions permitted) whose sum is x; E_k=sum_x R_k(x)^2. Define S_k(x) as the number of k-element subsets with sum x; I_k=(k!)^2 sum_x S_k(x)^2 is energy with each side injective. Let T_k count unordered pairs of disjoint k-subsets with equal sums, counted by signed partition (not merely union sixset). A sixset can admit more than one partition. Let P count pairs ({a,c},b) with three distinct elements and a+c=2b. This is not a two-vs-two trade.

Exact identities:
- E2 = 2 n^2 - n + 4 P + 8 T2.
- I2 = 4 binom(n,2) + 8 T2.
- I3 = 36 [binom(n,3) + 2 T3 + 2 max(n-4,0) T2].

Proof: an equality between two ordered pairs is either equality of multisets (2n²−n), a repeated-side equality (one diagonal and an unordered distinct pair, four orientations), or two disjoint distinct pairs (eight orientations). Both diagonals cannot differ because 2 is invertible. Two equal-sum three-element subsets with two shared elements coincide, and with one shared element cancel to a unique disjoint 2-vs-2 trade; each T2 can be extended by any element outside its four IDs. The other case is disjoint. Each subset ordering has 3! possibilities per side. These statements require distinct columns; they do not count E3's repeated-side terms as T3.

If ζ is a primitive fifth root of unity and F(ξ)=sum_{a in A} ζ^{<ξ,a>}, then
E_k=5^{-m} sum_{ξ in GF(5)^m} |F(ξ)|^{2k}.
Proof: expand the product and use additive-character orthogonality. Integer verification uses polynomials modulo X^5-1: sum the coefficient vectors of (F_ξ(X)F_ξ(X^{-1}))^k over ξ. By scaling ξ by all nonzero scalars, coefficients c1=c2=c3=c4. Evaluating at ζ yields c0-c1, so E_k=(c0-c1)/5^m exactly; no complex rounding. This is a bounded small-dimensional reference, not a scalable Fourier algorithm.

## 3. Sparse-support gate (elementary deterministic bound)

Assume every column has exactly four nonzero coordinates and supports are pairwise distinct. No randomness or checksum is needed. Put Δ=max coordinate load and D=number of ordered pairs of columns with disjoint supports. For each column at most 4(Δ-1) other columns share a coordinate. Consequently

D >= n max(0, n-1-4(Δ-1)).

Any disjoint pair gives a sum of support size eight. Conversely any sum with eight nonzero coordinates comes from disjoint supports. For fixed such sum there are at most binom(8,4)=70 ordered representations: choose the first support and its complement; each support determines at most one column. Thus

|A+A| >= D/70,
K(A)=|A+A|/n >= max(0,n-1-4(Δ-1))/70.

For any sum there are at most n ordered representations, since the first element uniquely determines the second. Therefore

E2 <= 70 D + n(n^2-D) <= (70+4Δ-3)n^2.

The last step uses n²-D<=n[1+4(Δ-1)] and D<=n². In particular E2/n³ <= min(1,(67+4Δ)/n). This is an upper bound on full energy, not an estimate of T2 or T3 from below. The support uniqueness premise is necessary for the 70 cap (with repeated supports more coefficient possibilities may occur); the validator rejects duplicate supports rather than extrapolating.

## 4. Literal transfer to the existing balanced GQ model

Use the accepted GIO-003 T1/T2 source definitions, fixed complete injective pair maps f,g, separately typed symbol alphabets a_P,a_L, and actual flags e=(p,l). A flag support is f(p) plus the offset g(l). It has exactly four coordinates and identifies the flag because the maps are injective. Any independent or dependent assignment in the nonzero checksum-4 palette retains this property.

A first-side symbol occurs in at most a_P-1 distinct point pairs, and each point has t+1 flags. The dual side has at most (a_L-1)(s+1). Hence every subfamily of flags has

Δ <= max((a_P-1)(t+1),(a_L-1)(s+1)).

For fixed balance b, r=min(s,t), we have a_P,a_L=O_b(r^{3/2}), Δ=O_b(r^{5/2}) and full n=Θ_b(r^4). For **any** sequence of subfamilies with n/r^{5/2}→∞, the above deterministic inequalities imply K(A)=Θ(n) and E2/n³→0. Upper K<= (n+1)/2 holds by counting unordered pairs with repetition. In particular this applies at the n=Θ(m^{12/5}) target scale (m=a_P+a_L=Θ_b(r^{3/2})); Δ/n=O_b(r^{-11/10}). The global bounded-K PFR and fixed-positive-energy BSG route therefore cannot be justified on such unprojected column sets. PFR is not false and is applicable with actual growing K, but its quoted cover bound does not yield a uniform bounded number of cosets. Nor is this a NO-GO for local fibres, other embeddings, growing K, higher moments, dependent coefficients or ASET improvement.

For a subfamily with a fixed symbol, Δ can be as large as n; the bound is then uninformative. Next C1-local: choose a specific projected fibre, prove a lossless map for signs and multiplicities (including duplicate projected values), compute exact normalized E2 and K, then decide PFR/BSG eligibility. A projection losing source IDs or checksum information must not be used as if it preserved all trades.

## 5. Evidence / gates

- `research/frontier_c1_energy.py`: exact pair and triple ledgers, integer Fourier oracle (dimension <=3), support gate and genuine GQ column adaptor with 51 checksum-4 patterns.
- Independent tests: direct ordered-tuple and subset enumerators, exhaustive 256 nonempty/empty masks over eight GF(5)^2 vectors (empty rejected), repeated-side and six-ID regressions, support-load and exact sumset caps, actual W32/W33/Qminus24/dualQminus42 and W34 with deterministic dependent coefficients. No exhaustive large triple census.
- No changes to prior source claims, canonical bibliography, workflows or GIO proof stack. Hosted exact-head Research and INDEX required; C1 is a candidate until B is accepted and independent review completes. No Rust authorization.
