# Frontier 2026 C3-magnitude — global magnitude selection and a full finite W32 witness

**Status:** RESEARCH_INPUT / EXACT_FINITE_W32_WITNESS / GLOBAL_MAGNITUDE_RELAXATION. Parent #873 exact head 5b7078adae2d3238c0a3d82653071b2fe5b65f40; 31/31 previous current-head workflow successes (including repaired #869 and #871). Independent acceptance and new hosted exact-head CI pending. Related #794 A1–A4, #793, #169/#176. Main last verified f42aa108a2f9e15dadebf5c45fa4923cc435742b. Keep the #873 signed-cycle and lazy affine solver intact. No external theorem, Lean certification, novelty/record claim or unrestricted ASET exponent.

## 1. From the parent degree-two circuit to all occupancy types

Use named original flag IDs and the same ordered typed weight-four supports as #873. For each of the 51 checksum-four nonzero GF5 patterns write magnitude bit 0 for coefficients in {1,4}={+1,-1} and 1 for coefficients in {2,3}={+2,-2}. Parent #873 establishes all 16 masks are feasible, with numbers of patterns per mask of Hamming weight 0,1,2,3,4 equal to 1,4,3,3,4 respectively. This permits free independent choice of a magnitude bit on every original coordinate incidence. Independent fair magnitude bits are NOT the full uniform 51-pattern law.

For any set S of 2k distinct owners, k=2,3, a coordinate of multiplicity one rules out EVERY nonzero signed balanced trade on S. On a coordinate covered exactly twice, at incidences a,b, cancellation for either sign requires equality of their magnitude bits. Coordinates covered three or more times impose no restriction in this relaxation (they still need literal verification). Let Q_S be the list of double-incidence pairs of a no-singleton support, d(S)=|Q_S|. These pairs are disjoint as incidence variables even if an owner is in several pairs. Under independent fair incidence bits, probability all pairs agree is exactly 2^(-d(S)). For d=0 the bound is 1. There are c_k=binom(2k,k)/2 possible balanced signs up to reversal, c_2=3,c_3=10. Define the integer surrogate

    Z(m)=sum_(no-singleton S) c_k * 1[all Q_S equal].

For any checksum-valid completion of m, the number of actual disjoint 2v2 and 3v3 signed trades together is <=Z(m), including all occupancy types. The analogous per-order bound holds. This is an upper certificate conditional on a complete census, NOT actual risk equality. In particular no positive-probability inference from candidate shapes.

Deterministically assign magnitude incidence bits in increasing 4*owner+slot order. For an unresolved row with no mismatch, its conditional contribution is c_k 2^(-u), with u the number of double pairs not yet assigned at both ends. The first fixed endpoint leaves its contribution unchanged; the second doubles or zeros it. The two choices average to the previous expectation. Select the smaller (tie 0), using denominator 2^12 throughout. The final objective is no larger than sum_S c_k 2^(-d(S)). Each row touches at most 24 incidence variables; after candidate generation the incidence bookkeeping uses linear total row-incidence operations, excluding bit complexity. No measured speed claim.

The bounded complete structural census enumerates all original 4-/6-subsets; update union U and repeated R by U'=U|mask, R'=R|(U&mask). U==R iff no singleton exists. Reconstruct actual double pairs; budget overflow fails explicitly, never returns a truncated census. The optimizer accepts a supplied census and checks its individual rows, but does not independently establish its completeness; only use the complete generator for an all-event upper bound. This enumeration is not a scalable all-order algorithm.

## 2. Completion and exact finite verification

Each selected magnitude mask has at most four full palette patterns. Choose lex-first valid pattern, then perform a bounded deterministic first-improvement sign repair: try alternative patterns within the same mask on owners in actual current trades, accepting strictly smaller literal signed-trade count. No UNSAT/optimality claim from this heuristic. Any support failing a double equality is safe for every such completion. The complete verification is nonetheless on ALL original 2-/3-subsets, independent of the structural and magnitude filter. The new dense GF5 sum join returns exact named signed-event keys; compare with the parent sparse `trade_census` on the same IDs and a separate direct dense all-subset oracle in tests. Checksum four distinguishes sizes 0..3, and distinct original supports distinguish individual columns. Equal sums of overlapping distinct subsets can be cancelled to a smaller disjoint equality. Thus no 2v2/3v3 implies all distinct subsets of size <=3 have different sums, not a claim about repeated-column multisets.

## 3. Full W(3,2) certificate, correlated maps

Use actual `model("W32","correlated")`, lexicographic original projective points/lines/flags, N=45, aP=aL=6, f(p)=pair[(2p+1) mod15], g(l)=pair[(2l+3) mod15], ambient dimension 12, no source deletion. Independent literal finite JavaScript reconstruction of PG(3,2), enumeration and GF5 sum joins gives:
- four-owner no-singleton histogram d:count = {2:18,3:9,5:94,6:23,8:100}; total 244.
- six-owner histogram = {0:52,1:667,2:2246,3:4454,4:16407,5:12910,6:37100,7:22528,8:4127,9:7803,10:2345,12:520}; total 111159.
- conditional expectation signed surrogate 19071409/512 = 37248.845703125 initially, 22932 finally, with 4 unresolved four-owner and 2292 unresolved six-owner supports. The latter is a very loose upper bound.
- lex-first mask completion: 0 actual 2v2, 1 actual 3v3, ([4,22,25],[6,8,39]).
- change only owner 4 from (1,2,2,4) to (4,2,2,1), preserving its mask. Final literal audit: 0 actual 2v2 and 0 actual 3v3.

The exact original-order 45-pattern indices, masks, histogram and repair are frozen in [frontier-2026-c3-magnitude-w32.json](frontier-2026-c3-magnitude-w32.json). All 990 two-subsets and 14190 three-subsets were checked by equal-sum grouping; new hosted tests also check all 15226 distinct subsets of size 0..3 directly (1+45+990+14190). This is an independently counted finite witness, pending hosted confirmation and independent review, not a claim of novelty or superiority to every other finite solver in #794. It gives no all-r existence.

## 4. Arbitrary binary comparator, not a substitute for the full palette

Parent #873 compiles a union-of-signs affine flat for fixed-magnitude two-pattern domains. Extend the *fixed sign* rank gate to arbitrary distinct pairs of valid patterns (possibly different magnitudes): on a double-covered coordinate, relation on two bits is equality of two two-valued or constant maps after multiplying coefficients by fixed signs. If both maps injective, it is a partial bijection (empty, singleton, equality or disequality); if one is constant, it is a unary constraint, full or empty. Every nonempty relation is affine over GF2, never a three-point relation. Combine rows by elimination, yielding exact probability 2^(-rank) for a consistent event, zero otherwise. Singleton coordinate forces zero. Non-double multiplicity beyond two is explicitly outside this rank gate.

For all occupancy types compile exact forbidden binary event cubes by enumerating every concrete indexed k-subset sum, k=2,3, and joining equal sums on disjoint original IDs. Each cube fixes all 2k involved bits; each event's distinct cubes are disjoint. Multiple signed events on the same support are distinct events. Complete under explicit partial-sum, equal-pair and cube budgets. Derandomize actual binary expected event count via the same integer conditional-expectation technique (denominator 64). Optionally send the cube flats to the existing #873 `solve_flats` (reuse exact finite search; UNKNOWN when budget exhausted); SAT witness requires literal verification, UNSAT only for the chosen binary domains. No unrestricted UNSAT transfer.

Two restricted-palette diagnostics:
- (1111,2223): each shared double coordinate demands equal bit because magnitudes differ. Connected D6/BBo collision only if all bits coincide. The all-zero tuple collides (balanced bipartite dual), all-one may or may not, hence union risk 1/64 or 2/64.
- (1134,1143): every double cancellation forces opposite signs (point coefficients 1, line values in {3,4} have no opposite partner within this set). The connected bipartite D6/BBo dual has a unique balanced sign up to reversal. Each line dual edge gives an xor of choice bits equal to the xor of its endpoint slot indices. On each even cycle this is consistent, because the two line slots of every owner contribute one to total parity. D6 line graph is C6 (rank 5), BBo doubled pair+C4 (rank 4). Exact union probabilities 1/32 and 1/16.

Both are much worse than full iid D6/BBo probabilities 54162/51^6 and 53838/51^6 from #869. Binary iid on these pairs is not uniform 51-pattern sampling. They are deterministic search comparators.

Full W32 literal binary enumeration, fixed owner order, tie 0, unit event weights:
    magnitude pair: 109 and 4146 forbidden cubes, 76 and 3413 signed events with nonzero risk, iid risks 109/16 and 4146/64, output actual counts 2 and 17.
    line-swap pair: 195 and 19396 cubes, 95 and 10406 positive signed events, iid risks 195/16 and 19396/64, output actual counts 9 and 207.
The full-mask sign repair gives (0,0) on the SAME finite instance. This is not a proof of binary optimality nor a global full-iid risk comparison.

## 5. Next gates

The method acts on overlapping candidates globally without a private-owner restriction, but does not preserve five-wise independence, marginals or unselected collision probabilities. No uniform bound on the magnitude surrogate below the required risk exponents; d=0 cores and higher multiplicities remain. A full-palette general SAT/SMT solver with complete separation and independently checkable UNSAT is still open; finite certificate here is SAT only. Next target bounded W34 and actual residual constraint/dependency analysis using the exact degree-two circuit from #873 plus full literal checks for all other occupancies. Keep all-order #794 and ASET exponent open. No changes to canonical literature or main/GIO proofs.

Reference `research/frontier_c3_magnitude.py` and `research/test_frontier_c3_magnitude.py`: full W32 structural census and deterministic magnitude plan, frozen witness, independent dense and parent sparse checks, binary all-shape compilation, fixed-sign rank for arbitrary pairs, bounded parent affine search integration, actual D6/BBo and additional small genuine geometries, explicit failure gates. New hosted CI and independent scientific review mandatory.
