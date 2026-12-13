# GIO-002 P4D.1 — joint-codegree limits and typed parity refinement

Proof candidate; strict child of #939 at 7656edc6befa34bc0c5ebab63b4182f7f707aa7f (all three CI gates passed). Original D6 and produced aligned BBo only. No scientific acceptance, new ASET exponent, or general container theorem claimed.

## 1. Abstract no-go: resilience and Delta5<=1 do not imply subquadratic higher codegrees

For any integer r>=2, let n=r^4, d=r^2. Take n mutually disjoint two-vertex blocks L_i and n mutually disjoint four-vertex blocks R_j, disjoint also across sides. Put one edge L_i union R_j whenever j-i modulo n belongs to {0,...,d-1}. Thus an actual six-uniform simple hypergraph on 6n vertices, nd=r^6 edges. Each vertex belongs to exactly d edges. Two distinct edges intersect in either 0,2,4 vertices, so Delta5=1. Deleting any B<=floor(n/2) vertices destroys at most Bd edges by the union bound, leaving >=(n-B)d>=nd/2. All quantitative premises of P4C's abstract balancing implication hold, with explicit constants.

For EVERY subfamily with M edges, sum over all right blocks R_j of their codegree in this subfamily equals M. Thus at least one R_j has codegree >=ceil(M/n), and every 2- or 3-subset of that block has at least that codegree. Consequently Delta2, Delta3 AND Delta4 are each >=ceil(M/n). For any M=Omega(r^6), all three are Omega(r^2); in particular a cap Delta4=o(r^2) forces o(r^6) edges. This counterexample rules out a stronger inference from the abstract hypotheses alone, not the desired GIO-specific theorem. No claim that these block families arise from typed pair maps or actual GQ geometry.

## 2. Joint-cap extraction and an exact sufficient criterion

Fix ranks J subset {1,2,3,4}, positive integral caps L_j, integer target T>=1. Scan distinct original sixsets once, accepting iff every j-subset has current load below L_j. Stop at T selected. If maximal shortfall m<T, every unselected edge contains a saturated subset of some rank j. Let S_j be those saturated subsets. Since each selected edge contributes binom(6,j) incidences, |S_j|<=floor(binom(6,j)m/L_j). A vertex set C meeting every member of every S_j therefore hits every unselected edge. In particular choose one vertex per saturated subset; |C|<=sum_j |S_j|. More efficient covers are allowed, verified literally, not claimed minimum.

If the original family retains >=T edges after every deletion of at most B vertices and
sum_j floor(binom(6,j)(T-1)/L_j)<=B,
then shortfall is impossible: deleting C leaves at most m<T edges. This recovers P4C for rank one and gives simultaneous O(r^2) caps with explicit constant choices when T=Theta(r^6), B=Theta(r^4); does NOT guarantee o(r^2) caps for ranks 2..4. A particular shortfall certificate with |C|<=B and a claimed resilience premise refutes the premise on that finite input. Maximal shortfall is not an optimum certificate or a no-go for alternative scans.

## 3. Geometry-specific four-owner parity theorem

For a fixed four-element original set T, write P(T), L(T) for the sets of physical symbols of odd multiplicity in its four point-pair and line-pair labels. Every genuine D6 has even typed degrees (C6), and every produced BBo has even typed degrees (C4 plus disjoint doubled edge), in both types. Therefore the two missing original owners must supply in each type two unordered pairs whose symmetric difference is the corresponding syndrome. Each syndrome has size 0,2 or 4.

For any type with size 4, two missing pairs partition its four symbols into disjoint pairs, with three unordered partitions and six possible first ordered pair choices. With size 2, the missing pairs are {a,x},{b,x} for the two odd symbols a,b and a third symbol x distinct from both. With size 0, the missing pairs must be equal. All pair-to-original-factor lookups are unique by global injectivity. Missing flags distinct from T and each other are required.

In D6 the syndrome cannot vanish in either type because its six distinct typed edges are a simple cycle. In produced BBo a zero point syndrome means both missing flags carry the repeated point (middle and right anchor). Their line pairs are the isolated repeated line and closure line, disjoint and distinct, so the line syndrome has size 4. The dual case is identical. In particular (0,0),(0,2),(2,0) never occur among four-subsets of the actual motif family.

Let aP,aL be the numbers of symbols available in the two typed maps (unused alphabet symbols can be ignored). For the full balanced GQ(s,t) or any mask, the following rigorous upper bounds hold for d4(T):
- (4,4): at most 18 = 6*6/2 unordered flag pairs, by the choices of first missing typed labels and forced second.
- (2,4): at most 3(s+1), because at most six choices of first line factor and at most s+1 incident point factors per line, then both second pairs are forced; divide ordered completions by two. (4,2): at most 3(t+1).
- (0,4) and (4,0): at most 3, since the two distinct lines (or points) fixed by each unordered partition have at most one common point (or line) by partial linearity. The equal factor is forced.
- (2,2): at most min((aP-2)(t+1),(aL-2)(s+1)). Choose the first point pair (at most 2(aP-2) possibilities), then its incident line (at most t+1), force the second pairs and divide by two; dual argument. This is only an upper bound on parity-compatible completions, not a sufficient motif test.

Thus outside the (2,2) stratum, Delta4=O_b(r) holds uniformly for the actual full motif family, no physical low-degree assumption. Inside (2,2), P4C's cap O_b(r^2) for the extracted subfamily may be stronger than this crude bound O_b(r^(5/2)). The main unresolved Delta4 obstruction is now localized to the double path-completion stratum. A high-codegree (2,2) set is not automatically a counterexample to a geometry-specific extraction theorem; one must control its global incidence mass or a cover of saturated sets. No Delta2/3 improvement follows automatically.

## 4. Executable evidence

Independent rank-cap verifier recomputes all chosen subset loads, saturation, cover and maximality from literal original sixsets. Eight parent fixtures reconstructed through P4C; exact rank-one regression; nine joint cap receipts per fixture (L=2,4,8 and three cap profiles). Typed parity census on every occurring four-subset; independently enumerate unordered pairs of actual original flags in unequal GQ(2,4) to test nonzero-syndrome bounds and zero-vs-four bounds. 256 synthetic edge subfamilies, malformed/mutated certificates, explicit block obstructions r=2,3,4. The synthetic general hypergraph is explicitly NOT GIO. All computations are bounded falsifiers, not the proofs. Next P4D.2: analyze actual (2,2) completion mass via physical common-neighbor and source anchor roles, separately LOW and HEAVY; only then attempt joint codegree extraction with improved ranks and container conditions.
