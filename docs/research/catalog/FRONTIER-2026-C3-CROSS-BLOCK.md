# Frontier 2026 C3-cross-block — maximal proper-marginal independence and exact risk preservation

**Status:** RESEARCH_INPUT / FIVE_WISE_SAFE_BLOCK_PROOF_CANDIDATE / EXACT_CROSS_BLOCK_RISK_LEDGER. Parent #867 exact head d32745e9f7ba76ad038c69ea9e86753b6da80175; prior 25/25 exact-head CI SUCCESS. Independent scientific acceptance pending. Related #791, #792, #793, #794 (dependent coefficients), #795. No main/GIO proof change, new unrestricted ASET exponent, external theorem reproduction or Lean authorization.

## 1. Fixed model and the precise result

P is the ordered 51-pattern palette of nonzero GF5^4 vectors with checksum 4. Each original flag uses its two first-axis and two second-axis symbols, in the frozen sorted coordinate order. Let E be a genuine historical D6 or constructively produced aligned BBo sixset. Its six column supports have twelve distinct typed coordinates, each used twice; the connected 4-regular owner multigraph T has six vertices, twelve edges, and parallel multiplicity at most two (the two supports intersect in at most two coordinates). These properties were used in C3; check them literally. Let B be the set of six-index tuples in P^6 that realize ANY balanced 3v3 relation on E. Proper nonempty subsets expose a unique coordinate by connectivity and therefore cannot realize distinct-column balanced relations internally. B is finite.

**Theorem candidate.** There is a rational probability distribution on P^6 whose marginals on every proper subset of the six columns are exactly uniform independent, whose probability is zero on B, and strictly positive on every other tuple. Thus it is exactly five-wise independent. The result is not six-wise independent (B is nonempty for these motifs). It is stronger than the finite pairwise OA in C3, but does not assert a compact uniform seed of comparable size or an efficient exact sampler.

## 2. Complete forbidden-tuple fibre bound

For each of the ten balanced signs (global reversal identified), nonzero currents on the twelve dual edges satisfy the signed checksum incidence equations. Fixing patterns of owners outside U forces all crossing currents and outside consistency. On each connected component of the induced multigraph T[U], spanning-tree elimination leaves at most 4^(number of edges minus number of vertices plus one) completions, since each independent non-tree current has four nonzero values. For U proper and nonempty, every induced component has a positive even boundary size (4-regular connected full graph), hence at least two boundary edges. For a component of size m its internal edge count is <=2m-1, and its cycle rank <=m. Therefore for |U|=d<=5 the total exponent is <=d. For d=2 the parallel cap two sharpens the exponent to <=1. For U all six the rank is 12-6+1=7. These bounds apply to any fixed outside tuple, not just forbidden tuples.

For d=1 there is a stronger bound across ALL signs together: at most one forbidden completion. To see it, deleting any vertex from T leaves a connected graph. Otherwise its five remaining vertices split into components; no singleton is possible because its four edges would all lead to the deleted vertex, contradicting multiplicity <=2. The only possible disconnected partition is 2+3. The two-vertex component has at most two internal edges, so at least four boundary edges, all going to the deleted vertex. This exhausts its degree four, preventing attachment of the other component, a contradiction. On the connected five-owner graph, every nonzero coordinate equation for an already fixed pair determines the relative signs uniquely (or is inconsistent). All five signs are therefore fixed up to simultaneous reversal; balance determines the sixth sign if possible, and every coordinate of the sixth pattern is then uniquely determined by its already fixed neighbor. If that pattern is invalid there is no completion. This proves the claimed bound. In particular two distinct forbidden tuples have Hamming distance at least two. Also, on the full connected T, a given tuple satisfies at most one of the ten balanced signs: the signs are forced up to reversal by the relative signs along all edges.

For an arbitrary x in P^6 write n_d(x)=#{b in B: Hamming distance(x,b)=d}. By choosing the d locations and using the fibre bounds (allowing some selected locations to agree only increases the bound),
    n_1 <= 6,
    n_2 <= 10 binom(6,2) 4,
    n_d <= 10 binom(6,d) 4^d for d=3,4,5,
    n_6 <= 10*4^7.
Let
    R=6/50+600/50²+12800/50³+38400/50⁴+61440/50⁵+163840/50⁶
     =0.46875109376 <1/2.
For every x, sum_(b in B,b!=x) 50^(-dist(x,b)) <=R. This is a uniform, explicit and rational bound, not a heuristic density estimate.

## 3. Exact five-wise repair by a tensor zero-marginal kernel

Use integer palette indices 0..50. For b in B define
    h_b(x)=product_(i=1..6) [ 1 if x_i=b_i else -1/50 ]
          =(-1/50)^dist(x,b).
For each coordinate i, summing h_b over all 51 values of x_i is zero while all other coordinates are fixed. Hence every proper-subset marginal of h_b is zero. This includes total sum zero.

Form the square rational matrix M indexed by B, M_(x,b)=h_b(x). Its diagonal is 1 and its off-diagonal absolute row sum is at most R<1/2 (in fact distance-one term vanishes on B). Thus M=I+L is invertible: Neumann series in the induced infinity norm, or strict diagonal dominance. Let a=M^(-1) 1. All entries are rational, and ||a||_infty <=1/(1-R). Define the relative density with respect to uniform counting probability on P^6:
    f(x)=1-sum_(b in B) a_b h_b(x).
For x in B, M a=1 implies f(x)=0 exactly. For x outside B the absolute sum is <=R/(1-R)<1, so
    (1-2R)/(1-R) <= f(x) <= 1/(1-R) <2.
The same nonnegative upper bound holds on B. Summing over any omitted coordinate, the correction vanishes exactly. Consequently f/51^6 is a probability distribution and every marginal on at most five columns is iid uniform. No conditioning on success, deletion of seed rows, independence approximation or negative probability is used. If B is empty choose uniform. A rational finite probability distribution can be realized by a finite uniform seed with an appropriate common denominator, but no small denominator or practical runtime is claimed.

**Certified numerical representation.** Define a^(0)=1 and a^(k+1)=1-(M-I)a^(k). The exact rational error is
    ||a^(k)-a||_infty <= R^(k+1)/(1-R).
For safe x, the approximate relative density has error <=R^(k+2)/(1-R). All operations can be expressed with integer numerators using D=50^6. To avoid a dense |B|² matrix, expand
    D h_b(x)=product_i (51*1_(x_i=b_i)-1)
      =sum_(S subset [6]) 51^|S| (-1)^(6-|S|) 1_(x_S=b_S).
For each subset S, aggregate coefficients indexed by the projection b_S and query x_S. Streaming the 64 subsets gives O(64*6*|B|) fixed-arity operations for a full matrix-vector product and O(|B|) auxiliary entries, ignoring big-integer bit complexity; a single query can use direct O(6*|B|) evaluation. Approximate iterates are NOT themselves asserted to be exact safe distributions. Reference implements full forbidden enumeration, exact structured matvec/iteration and certified density intervals; it does not explicitly solve a 54k by 54k rational system or benchmark an exact sampler. An exact rejection sampler could use the true density bounded by 2 and refine rational intervals until a uniform random threshold is decided, but that sampler is not part of this slice.

## 4. Exact forbidden cardinalities for D6 and BBo

Independently enumerate all sign-current solutions with seven free non-tree currents, reconstruct every original pattern, and encode the six indices. Distinct signs cannot overlap (Section 2). The ten sign representatives on the canonical owner order, positive owner 0 plus the lexicographic two-subset of 1..5, give:

D6 doubled cycle:
    5265,5454,5454,5265,5454,5643,5454,5454,5454,5265
    sum=54162.
Produced BBo (left anchor, middle anchor, right anchor, three residuals):
    5175,5346,5436,5346,5436,5535,5436,5346,5436,5346
    sum=53838.
Relabeling owners permutes the sign representatives up to reversal; reordering a column's four coordinates permutes the palette. Thus these totals are invariant for the stated actual topologies. The existing frozen `gf5_nonzero_flows` is used as a separate count oracle; the new enumerator retains the actual forbidden tuples. These are counts of the union, not only a union bound, because the relative signs are unique. Neither count is zero. This confirms five-wise independence is maximal if all internal 3v3 events are suppressed.

## 5. All cross-block 2v2/3v3 risks are exactly preserved

Freeze any pairwise original-ID-disjoint family of genuine D6/BBo blocks (e.g. C3 J-separated packing), independently choose one repaired distribution per block, and choose independent uniform P for all other owners. Then any set of at most five distinct owners has fully independent uniform coefficients. More strongly any set of six distinct owners which is NOT exactly one selected block has fully independent uniform coefficients: it uses at most five owners of each repaired block, and different blocks and unused owners are mutually independent. This includes profiles 5+1, 4+2, 4+1+1, 3+3, etc. For any balanced distinct-column 2v2 or disjoint 3v3 event, probability is therefore exactly its iid value unless the six owners are one selected block, in which case every internal event vanishes. No claims for seven or more owners, overlapping event correlations or general high-order tail probabilities.

Define R2 and R3 here as sums of probabilities over all unordered pairs of disjoint 2- or 3-subsets of original IDs, respectively (equivalently one sign up to reversal), with actual typed GF5 vector equality. If R2/R3 are restricted to particular event families, subtract only the selected signs actually included. For the full sums:
    R2_repair=R2_iid;
    R3_repair=R3_iid-(54162 n_D6+53838 n_BBo)/51^6,
where n_D6,n_BBo count selected disjoint blocks of their actual classes. Same subtraction applies to the sum of per-sixset union probabilities because within each selected block sign events are disjoint, and every other sixset has exactly the same full joint law as iid. This is an exact improvement, not a bound based on pairwise independence. It preserves all cross-block event probabilities, not their mutual independence.

**Scale limitation / NO exponent gain by this mechanism alone.** At most floor(N/6)=O(r^4) blocks can be chosen. The inherited robust two-class theorem gives Omega(r^6) structural motifs with a fixed positive iid sign probability, hence R3_iid>=c r^6 for its full event sum in the valid regime. The absolute decrease here is O(r^4), and relative decrease is at most O(r^(-2)); it cannot change the leading lower exponent 6 in r (4 in m for m=Theta(r^1.5)). R2 is unchanged exactly. This does not meet the strict alteration-risk exponents needed for improved ASET by itself, does not suppress cross-block risks, and does not prove a global deterministic coefficient obstruction for other distributions. It identifies a clean comparator: selective local suppression with no redistribution of any 2v2 or 3v3 marginal risk.

Next research: overlapping constraint families or larger blocks whose size/degree balances positivity, with explicit influence accounting; do not assume overlapping copies of the independent-block construction preserve marginals. Independent full proof review and exact-head CI required. No new external theorem used in this slice. No source/canonical catalog promotion, no mutation of earlier results.

## 6. Implementation and finite falsifiers

`research/frontier_c3_cross_block.py` implements owner-dual checks, all exact forbidden tuple witnesses, rational fibre bound, matrix-free integer matvec, iterative inverse with certified density intervals, block-profile and exact risk ledger. `research/test_frontier_c3_cross_block.py` compares full sign counts for both actual topologies to the independent frozen count oracle, tests every forbidden tuple against direct signed sums/parent checker, checks matrix-free products against literal kernels on bounded subsets, exact zero marginal cancellation and convergence arithmetic, checks all integer partitions of 4 and 6 and actual disjoint block IDs. Finite tests are not proof of all-order GIO resilience or a measured performance gain.
