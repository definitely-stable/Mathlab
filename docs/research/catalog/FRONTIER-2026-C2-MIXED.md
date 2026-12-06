# Frontier 2026 C2-mixed — bounded pencils, mixed codegrees and a one-step container transfer

**Status:** RESEARCH_INPUT / CONDITIONAL_SMALL_D6_LOW_BALANCED_SUPERSATURATION / CONTAINER_THEOREM_C_TRANSFER_CANDIDATE. Parent #860 exact head 883898b31c93e2749a07da0e3914650b271408cb; 15/15 earlier exact-head CI successful, independent review pending. Related #791, #792, #793, #794, #795. No main/GIO proof mutation, no new ASET exponent, external proof reproduction, Lean or Rust authorization.

## 1. Literal inherited model and hypotheses

Use only actual thick GQ(s,t), r=min(s,t), fixed balance b with s,t<=br, fixed complete separately pair-injective typed maps f,g, full original flags I, A=I minus allowed original deletions, paired physical owner core C subset A. In the small-D6 LOW subcase of the inherited GIO-003 proof (sections 2,3,5,8), the physical simple graph H_C has maximum degree d<=Tr (use max(1,d)); original conflict graph J_C has maximum degree K bounded only by inherited constants. Each owner has two opposite rectangle diagonals. GIO-001 equal dyadic version has its own constants; do not identify them with the balance ledger. Parent C2-anchor extracts F0 of at least a r^6 distinct produced aligned BBo sixsets, one per nonincident source endpoint pair (q,z), with a>0 depending only on those constants. All residual owners belong to C; all anchors belong to A; full original projection q--ell--p--z supplies left (q,ell), middle (p,ell), right (p,z). Each sixset has exactly two inverse directed physical paths, reversals. Roles unique. No coefficient randomness, no resampling or reprojection on damaged geometry.

## 2. Neighbor-symbol cap

For a fixed physical corner u=(x,y) and a fixed first symbol x', every neighbor (x',y') has a distinct owner with point label {x,x'}. Injectivity forces the same original point for all these owners. Their line labels all contain y; thus every two such owners are adjacent in J_C. They form a clique, so at most L=K+1 neighbors have first symbol x'. Dual argument for a fixed second symbol. This is valid for both edges per owner, since at a given corner an owner has only one opposite edge. No assumption on maximum degree of the full physical graph.

## 3. Spectral pencil truncation with explicit loss

Define full-geometry pencil occupancies c(ell,x)=#{q on ell: x in f(q)}, h(p,y)=#{z through p: y in g(z)}. Include all original flags, not only C or A. By pair-injective maps and the unique line of a collinear point pair,
    S_P=sum_(ell,x)c(ell,x)^2=2N+2 e_col,P(f);
    S_L=sum_(p,y)h(p,y)^2=2N+2 e_col,L(g).
Here e_col counts unordered collinear pairs whose labels intersect. The inherited SRG estimate bounds each by O_b(r^4); thus S_P+S_L<=C_* r^4 for a constant C_* independent of f/g. Equality of moment identities holds by counting diagonal contributions 2N and ordered distinct pairs sharing a symbol; distinct pair labels share at most one symbol.

Choose an integer H>=1. Call a full nonincident pair (q,z) good if in its full projection q--ell--p--z both symbols x of f(q) satisfy c(ell,x)<=H and both symbols y of g(z) satisfy h(p,y)<=H. Otherwise call it bad. For a fixed heavy (ell,x) with c>H, there are c possible q, at most s other points p on ell and t other lines z through p. Thus the number of bad endpoint pairs is at most
    st [sum_(c>H)c+sum_(h>H)h] <= st(S_P+S_L)/(H+1).
The dual argument uses t then s. This is a union upper bound on distinct source endpoint pairs, not a sum of physical paths. Because F0 is endpoint-simple, discarding all bad buckets removes no more than this many sixsets. In particular with H fixed sufficiently large that H+1 >= 2 b² C_*/a, the retained family F has >= (a/2)r^6 edges. H is fixed BEFORE geometry, maps and deletion; no dependence on r in the asymptotic theorem. The finite reference may compute an instance-specific H for a certificate only. Upper |F|<=V_P V_L=O_b(r^6). Goodness for both symbols ensures either path orientation is valid.

## 4. M11: one fixed residual and one fixed anchor

For fixed residual owner R and anchor flag A0 (distinct source IDs), split by whether R is an end edge or the middle physical edge, and by the three possible anchor roles. Four directed choices for the physical edge of R suffice, since there are two actual diagonals. Overcount harmlessly.

End R: orient the path to start at that edge. If A0 is the left projection anchor, q is fixed. Start corner x determines the other x of f(q) (or impossible); choose next edge in <=d ways and last neighbor with this fixed x in <=L ways. Same right anchor argument using fixed z and y. If A0 is middle (p,ell), with start corner (x,y) fixed, a good endpoint pair has q on ell with x in f(q), z through p with y in g(z). Each relevant pencil has occupancy <=H for any good pair, so <=H² candidate pairs. Endpoint simplicity gives at most one sixset per such pair, regardless of multiple physical paths. Sum over four orientations: <=8dL+4H².

Middle R: fix directed middle edge. Its outer endpoints are neighbors of the two ends of R. For a fixed q, assigning the two distinct symbols of f(q) to outer endpoints has two possibilities, each permitting <=L² choices by neighbor-symbol cap. Likewise fixed z. Left and right anchors fix q and z respectively. Middle anchor permits at most s choices for q on ell other than p. Thus <=8(s+2)L² across four middle orientations and three anchor roles.

Consequently
    M11 <= 8dL+4H²+8(s+2)L² = O_b(r).
The asymmetric use of s is valid because q is point-typed; one may use min(s,t) in this last middle-middle term by the dual argument, not needed here. No independence or average over f/g.

## 5. M22: two fixed residuals and two fixed anchors

If the anchor flags have distinct points and lines, the parent exact projection-chain lemma gives at most one endpoint pair. Endpoint simplicity gives <=1 sixset. If the two residual owners are nonadjacent on the proper path, the parent residual lemma gives <=16 paths/witnesses. If adjacent, their unique common corner determines the two-edge subpath up to reversal; the missing edge can extend at either end (two possibilities). Two anchors sharing a line have to be left and middle in either order (two possibilities), fixing q in each case. The opposite endpoint's x coordinate is forced by f(q) and the already fixed outer corner, or impossible. At most L possible last edges. Two anchors sharing a point fix z analogously and use y. Hence
    M22 <= max(1,16,4L)=O_b(1).
The argument uses no pencil truncation for M22; endpoint simplicity and conflict cap suffice. It covers all possible anchor pair types; no other types occur. All counts on original IDs.

## 6. Complete codegree envelope for this subcase

Keep parent R1=6d²,R2=max(2d,16),R3=1, A1=3st,A2=2max(s,t),A3=1. For role counts use min(R_a,A_b) (one finite term when one index is zero), except cap (1,1) by M11 and (2,2) by M22. For each fixed j-set sum over its possible role allocations with binom(j,a); Delta6<=1 by simplicity. This gives
    Delta_j(F)=O_b(r^beta_j), beta=(2,1,1,0,0,0).
In particular all exponents of the C2 sufficient target (2,8/5,6/5,4/5,2/5,0) hold simultaneously in one F. Keep the actual quantitative constants; no numerical onset claimed. This is a conditional full balanced supersaturation transfer in the inherited small-D6 LOW subcase, NOT the HEAVY or large-D6 subcases and NOT uniform balanced supersaturation across all GIO labelings without the case premise. Independent mathematical review required.

## 7. Modern container theorem transfer — exact statement gate

Existing LIT-368, Marcelo Campos and Wojciech Samotij, *Towards an Optimal Hypergraph Container Lemma*, [Combinatorica publisher HTML, Theorem C, Eq. (2)](https://link.springer.com/article/10.1007/s00493-026-00214-1#Sec3), DOI 10.1007/s00493-026-00214-1. Publisher theorem statement directly checked (not full proof). For a k-uniform finite hypergraph on V, Theorem C requires 0<tau<1, B>=k, and for every j=1..k
    Delta_j <= B [tau/(32 B k²)]^(j-1) e(F)/|V|.
It yields fingerprints S contained in their associated independent sets, each of size <=tau|V|, and containers containing those sets of size <=(1-1/(2B))|V|. The source's uniformity r is our k=6, not geometry parameter r. This is a one-step theorem, not an iteration on arbitrary induced subgraphs.

Apply on all N original flags (including isolates), k=6, e=|F|=Theta(r^6), N=Theta(r^4). Let u=floor((r²)^(1/5)); choose an integer B>=6 dominating N Delta_j u^(j-1)/e for j=1..6. The codegree exponents above imply such B can be fixed uniformly in r for the case premises. Set tau=32 B*36/u. For sufficiently large r, tau<1; then the six exact degree inequalities follow, and the theorem applies. Fingerprints have O_b(r^(18/5)) vertices, and the number of containers is at most sum_(i<=floor(tau N)) binom(N,i)=exp(O_b(r^(18/5) log r)). Each container omits a fixed positive fraction 1/(2B) of original flags. No lower bound on practical onset, no explicit construction of external theorem maps implemented here. Finite integer gate computes B,tau and rejects tau>=1 as not applicable. The source HTML statement has been inspected directly; the DOI is authoritative if anchor changes.

This constrains independent sets of the **structural** hypergraph F, i.e. sets avoiding every selected produced BBo motif, not all sets avoiding realized GF5 collisions. Coefficient-dependent collisions may vanish on present structural edges. No ASET upper bound, no dependent coefficient obstruction, no container theorem applied to an uncertified weighted multiset. Iteration would need case-specific new supersaturation or restriction results, not inferred from a single application. HEAVY/large-D6 and actual collision model remain open.

## 8. Evidence and next gate

Reference `research/frontier_c2_mixed.py`, independent `research/test_frontier_c2_mixed.py`: full pencil moments and explicit bad-bucket loss, literal original conflict cap and neighbor-symbol counts, genuine endpoint-simple selections under original masks, all role counts, exact rational container gate including nonapplicable cases. Finite tests on actual W32, W33, Qminus24, dualQminus42 and bounded W34; direct incidence moments independent of the spectral expression. No claim finite tests prove asymptotic estimates. Exact-head hosted Research/INDEX and independent analytic review required. Next: D6/HEAVY codegree route, or separate actual signed-assignment hypergraph with certified transfer. No modification of canonical bibliography or existing GIO proof.
